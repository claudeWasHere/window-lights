from PIL import Image, ImageDraw
import math, random, json
W,H=22,32
RA=[".......#.#.#",
    ".......####.",
    "........##..",
    "........###.",
    "........####",
    "#......###..",
    ".########...",
    ".########...",
    ".#######....",
    ".##....##...",
    "#.#....#.#..",
    "#........#.."]
RB=RA[:9]+["..##..##....",
           "..#....#....",
           "..#....#...."]
S=[".........##.....",
   "........###.....",
   "........####....",
   "........###.....",
   "...##..######...",
   "..####.#######..",
   ".#####.######.#.",
   "################",
   "################",
   ".##############.",
   ".#............#.",
   "###############."]
RX=19; SW=RX+12          # sprite width 34
N=SW+W                   # one pixel per frame -> 56 frames, seamless loop
OY=8
NOSE=(RX+11,4)
random.seed(3)
stars=[(random.randrange(W),random.randrange(0,22),random.randrange(28)) for _ in range(16)]
def pts(f):
    leg=RA if (f//2)%2==0 else RB
    out=[]
    for dx,img in ((0,S),(RX,leg)):
        for y,row in enumerate(img):
            out+=[(dx+x,y) for x,c in enumerate(row) if c=='#']
    out+=[(16,7),(17,7),(18,7)]   # reins
    return out
def frame(f):
    im=Image.new('RGB',(W,H));p=im.load()
    for y in range(H):
        t=y/H
        for x in range(W):p[x,y]=(int(10+20*t),int(30+40*t),int(120+40*t))
    for sx,sy,ph in stars:
        b=0.5+0.5*math.sin((ph+f)*2*math.pi/28)
        if b>0.35:p[sx,sy]=(int(150+105*b),int(150+105*b),int(120+80*b))
    cx,cy,r=11,14,10.5
    for y in range(H):
        for x in range(W):
            d=math.hypot(x+0.5-cx,y+0.5-cy)
            if d<r:p[x,y]=(255,225,140) if d<r-1 else (230,190,110)
    for x in range(W):
        h=28+round(1.4*math.sin(x/3.2+1))
        for y in range(h,H):p[x,y]=(235,240,255)
    pos=f-SW
    for x,y in pts(f):
        X,Y=pos+x,OY+y
        if 0<=X<W and 0<=Y<H:p[X,Y]=(0,0,0)
    X,Y=pos+NOSE[0],OY+NOSE[1]
    if 0<=X<W:p[X,Y]=(255,0,0)
    return im
fr=[frame(f) for f in range(N)]
strip=Image.new('RGB',(W,H*N))
for i,im in enumerate(fr):strip.paste(im,(0,i*H))
pal=strip.quantize(colors=48,method=Image.Quantize.MEDIANCUT)
q=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in fr]
q[0].save('santa.gif',save_all=True,append_images=q[1:],duration=120,loop=0,optimize=False)
# window preview
c=json.load(open('../app/cells.json'));cells=[i for i,_,_ in c['cells']]
pv=[]
for im in fr:
    o=Image.new('RGB',(230,330),(12,12,12));d=ImageDraw.Draw(o)
    for g in cells:
        x,y=g%22,g//22;d.ellipse([x*10+6,y*10+6,x*10+13,y*10+13],fill=im.getpixel((x,y)))
    pv.append(o)
pv[0].save('/tmp/santa_preview.gif',save_all=True,append_images=pv[1:],duration=120,loop=0)
sheet=Image.new('RGB',(8*230,330))
for k,f in enumerate(range(6,N,7)):sheet.paste(pv[f],(k*230,0))
sheet.save('/tmp/sheet.png')
print(N,Image.open('santa.gif').n_frames)
