import json, math, random
from PIL import Image, ImageDraw
L=json.load(open('layout.json')); M=json.load(open('ledmap.json'))
W,H,grid=M['width'],M['height'],M['map']; path=L['path']
ARCH0=1190
def phys(i):
    x,r,y=path[i]; return x,(y if r=='R' else ARCH0+y)
cells=[(c,)+phys(v) for c,v in enumerate(grid) if v>=0]
F=60; DUR=120; HT=1800
def mk_flakes(n,seed):
    r=random.Random(seed)
    return [(r.uniform(-460,460),r.uniform(0,HT),r.choice([1,1,1,2]),r.uniform(0,6.28),r.uniform(15,40)) for _ in range(n)]
def snow_at(x,y,t,flakes):
    ph=2*math.pi*t/F; best=0
    for fx,fy,sp,fp,amp in flakes:
        yy=(fy-sp*HT*t/F)%HT; xx=fx+amp*math.sin(ph+fp)
        d=math.hypot(x-xx,(y-yy)/1.3)
        if d<34: best=max(best,1-d/34)
    return best
def mix(a,b,k): return tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))
def render(name,fn):
    frames=[]
    for t in range(F):
        img=Image.new('RGB',(W,H),(0,0,0)); px=img.load()
        for c,x,y in cells: px[c%W,c//W]=fn(c,x,y,t)
        frames.append(img)
    frames[0].save(f'gif/{name}.gif',save_all=True,append_images=frames[1:],duration=DUR,loop=0,disposal=1)
    S=0.42; PW,PH=int(1000*S),int(1800*S); prev=[]
    for img in frames:
        p=Image.new('RGB',(PW,PH),(12,14,22)); d=ImageDraw.Draw(p); px=img.load()
        for c,x,y in cells:
            col=px[c%W,c//W]; X=PW/2+x*S; Y=PH-40*S-y*S
            if sum(col)<20: d.ellipse([X-2,Y-2,X+2,Y+2],fill=(35,35,40))
            else: d.ellipse([X-5,Y-5,X+5,Y+5],fill=col)
        prev.append(p)
    prev[0].save(f'gif/{name}_preview.gif',save_all=True,append_images=prev[1:],duration=DUR,loop=0)
    prev[15].save(f'gif/{name}_frame.png')

# 1 snow on blue
fl1=mk_flakes(70,3)
def snow_blue(c,x,y,t):
    bg=(0,18,80) if y>200 else (200,205,220)
    k=snow_at(x,y,t,fl1)
    return mix(bg,(255,255,255),min(1,0.35+0.65*k)) if k>0 else bg
render('snow_blue',snow_blue)

# 2 wreath
CY=640; RO=380; RI=215
rw=random.Random(5)
berry={c for c,x,y in cells if RI<=math.hypot(x,y-CY)<=RO and rw.random()<0.12}
lights={c:rw.uniform(0,6.28) for c,x,y in cells if RI<=math.hypot(x,y-CY)<=RO and c not in berry and rw.random()<0.22}
stars={c:(rw.uniform(0,6.28),rw.choice([1,2])) for c,x,y in cells if y>1200 and rw.random()<0.25}
def wreath(c,x,y,t):
    ph=2*math.pi*t/F; r=math.hypot(x,y-CY); a=math.atan2(y-CY,x)
    # bow at bottom
    bx,by=x,y-(CY-RO+20)
    if abs(by)<70 and abs(bx)<200 and abs(by)<70*(1-abs(bx)/220)+25: return (230,0,10)
    if -260<by<-40 and abs(bx)<60+(-by-40)*0.5 and abs(bx)>20 and by>-260: return (180,0,8) if abs(abs(bx)-60)<60 else (0,0,0)
    if RI<=r<=RO:
        if c in berry: return (220,0,0)
        if c in lights:
            k=0.5+0.5*math.sin(ph*2+lights[c]); return mix((40,25,0),(255,200,60),k)
        shade=0.75+0.25*math.cos(a*6+ (r-RI)/40)
        return (0,int(120*shade),int(20*shade))
    if c in stars:
        p,m=stars[c]; k=max(0,math.sin(m*ph+p)); return mix((0,0,0),(255,210,90),k**3)
    return (0,0,0)
render('wreath',wreath)

# 3 nice tree
rt=random.Random(11)
FL3=mk_flakes(40,9)
TIERS=[(300,760,410),(650,1150,330),(1050,1500,240)]
def tree_kind(x,y):
    if abs(x)<95 and 175<=y<310: return 'trunk',0
    for i,(yb,yt,hw) in enumerate(TIERS):
        if yb<=y<=yt:
            w=hw*(yt-y)/(yt-yb)+10
            if abs(x)<=w: return 'green',(1-abs(x)/max(w,1))
    return None,0
gcells=[c for c,x,y in cells if tree_kind(x,y)[0]=='green']
baub={c:(rt.choice([(230,20,20),(255,170,0),(60,110,255),(200,0,160)]),rt.uniform(0,6.28)) for c in gcells if rt.random()<0.11}
pres=[(-300,-170,(200,0,0)),(-140,-60,(0,90,220)),(170,300,(220,170,0))]
def nicetree(c,x,y,t):
    ph=2*math.pi*t/F
    kind,cen=tree_kind(x,y)
    sd=math.hypot(x,(y-1580)*0.8)
    if sd<110:
        k=0.85+0.15*math.sin(ph*2); return mix((0,0,0),(255,215,60),k*min(1,1.4-sd/110))
    if kind=='trunk': return (100,40,8)
    if kind=='green':
        if c in baub:
            bc,bp=baub[c]; k=0.7+0.3*math.sin(ph+bp); return mix((0,0,0),bc,k)
        # spiral garland moving upward
        g=math.sin(y/55 - x/90*1.0 - ph*2)
        if g>0.985: return (255,215,120)
        base=mix((0,70,10),(10,170,40),0.35+0.65*cen)
        return base
    for x0,x1,col in pres:
        if x0<=x<=x1 and y<300:
            if abs(x-(x0+x1)/2)<18 or abs(y-235)<22: return (255,230,140)
            return col
    k=snow_at(x,y,t,FL3)
    bg=(0,6,30)
    if y<200: bg=(180,185,200)
    return mix(bg,(255,255,255),min(1,0.3+0.7*k)) if k>0 else bg
render('xmas_tree',nicetree)
print('done')
