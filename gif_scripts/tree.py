import json, math, random
from PIL import Image, ImageDraw
L=json.load(open('layout.json')); M=json.load(open('ledmap.json'))
W,H,grid=M['width'],M['height'],M['map']; path=L['path']
ARCH0=1190
def phys(i):
    x,r,y=path[i]; return x,(y if r=='R' else ARCH0+y)
cells=[(c,)+phys(v) for c,v in enumerate(grid) if v>=0]
random.seed(7)
F=60; DUR=120; HT=1800
flakes=[(random.uniform(-460,460),random.uniform(0,HT),random.choice([1,1,1,2]),random.uniform(0,6.28),random.uniform(15,40)) for _ in range(46)]
def in_tree(x,y):
    if abs(x)<95 and 175<=y<300: return 'trunk'
    for (yb,yt,hw) in [(290,800,400),(700,1180,320),(1100,1520,230)]:
        if yb<=y<=yt and abs(x)<=hw*(yt-y)/(yt-yb)+8: return 'green'
    return None
bauble={}
for c,x,y in cells:
    if in_tree(x,y)=='green' and random.random()<0.16:
        bauble[c]=(random.choice([(255,30,20),(255,180,20),(40,90,255),(255,255,255)]),random.uniform(0,6.28),random.choice([1,2]))
frames=[]
for t in range(F):
    ph=2*math.pi*t/F
    img=Image.new('RGB',(W,H),(0,0,0)); px=img.load()
    for c,x,y in cells:
        col=(0,0,0); kind=in_tree(x,y)
        if math.hypot(x,y-1590)<95: col=(255,200,40)
        elif kind=='trunk': col=(110,45,10)
        elif kind=='green':
            col=(0,150,20)
            if c in bauble:
                bc,bp,bm=bauble[c]; k=0.7+0.3*math.sin(bm*ph+bp); col=tuple(int(v*k) for v in bc)
        else:
            if y<200: col=(200,200,210)
            best=0
            for fx,fy,sp,fp,amp in flakes:
                yy=(fy-sp*HT*t/F)%HT; xx=fx+amp*math.sin(ph+fp)
                d=math.hypot((x-xx)/1.0,(y-yy)/1.3)
                if d<34: best=max(best,1-d/34)
            if best>0:
                v=int(90+165*best); col=(max(col[0],v),max(col[1],v),max(col[2],v))
        px[c%W,c//W]=col
    frames.append(img)
frames[0].save('gif/tree_snow.gif',save_all=True,append_images=frames[1:],duration=DUR,loop=0,disposal=1)
# preview
S=0.42; PW,PH=int(1000*S),int(1800*S)
prev=[]
for img in frames:
    p=Image.new('RGB',(PW,PH),(12,14,22)); d=ImageDraw.Draw(p); px=img.load()
    for c,x,y in cells:
        col=px[c%W,c//W]; X=PW/2+x*S; Y=PH-40*S-y*S
        if col==(0,0,0): d.ellipse([X-2,Y-2,X+2,Y+2],fill=(35,35,40))
        else: d.ellipse([X-5,Y-5,X+5,Y+5],fill=col)
    prev.append(p)
prev[0].save('gif/tree_snow_preview.gif',save_all=True,append_images=prev[1:],duration=DUR,loop=0)
prev[20].save('gif/frame.png')
print('ok',len(cells))
