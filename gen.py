import json,math
P=1000/30; C0=51.5; NC=10; R=6; M=100
pane=[(0,363.33),(383.33,746.67),(766.67,1130)]
cols=[C0+k*P for k in range(NC)]
rect=[]
G=80; B1=390; B2=770   # bar centres (glass coords = panel coords - 10); panes 360, bars 20
PV=(B2-B1-G)/7
zrow=[]
bot=[B1-G/2-k*PV for k in range(5)][::-1]
mid=[B1+G/2+k*PV for k in range(8)]
top=[B2+G/2+k*PV for k in range(8)]
for zi,L in enumerate([bot,mid,top]):
    for y in L: rect.append(y); zrow.append(zi)
rx=450-M; ry=540-M; arch=[]; y=40
while y<=440:
    n=len([c for c in cols if c*c+y*y<=440**2])
    if n>=2: arch.append((y,n))
    y+=PV
# chain (OUTSIDE view, x>0 = right). start bottom-right outer end.
segs=[]  # (region,side,yidx,y,n,dir) dir: +1 outward... store list of x
path=[]
def addrow(side,region,y,n,outer_first):
    xs=[c for c in cols[:n]]
    xs = xs[::-1] if outer_first else xs   # outer first => start at outer end
    xs=[side*x for x in xs]
    segs.append(dict(side=side,region=region,y=y,n=n,start=len(path)))
    for x in xs: path.append((x,region,y))
# right rect bottom->top, first row outer->inner
of=True
for y in rect: addrow(1,'R',y,NC,of); of=not of
for y,n in arch: addrow(1,'A',y,n,of); of=not of
# left arch top->bottom, starting at inner end
of=False
for y,n in reversed(arch): addrow(-1,'A',y,n,of); of=not of
for y in reversed(rect): addrow(-1,'R',y,NC,of); of=not of
N=len(path); print('LEDs',N,'rows',len(segs))
# rolls
rolls=[];used=0;r=0
for s in segs:
    if used+s['n']>150: r+=1;used=0
    s['roll']=r; used+=s['n']
tot=[0]*(r+1)
for s in segs: tot[s['roll']]+=s['n']
print('rolls',tot)
FLIP=set(range(48,63))  # chain rows laid reversed on the panel (as built)
for k,s in enumerate(segs):
    if k+1 in FLIP: path[s['start']:s['start']+s['n']]=path[s['start']:s['start']+s['n']][::-1]
# ledmap grid: outside view => mirror x. column index from x/P
def cidx(x): return int(round(x/P+10.5))  # x in [-351.5..351.5] -> 0..21 approx
# rows: rect rows index from top; arch rows above with gap
GAP=2
ry_rect=[j for j in range(len(rect))]
top_rect=max(ry_rect)
rows_all={}
for i,y in enumerate(rect): rows_all[('R',round(y,2))]=ry_rect[i]
for j,(y,n) in enumerate(arch): rows_all[('A',round(y,2))]=top_rect+GAP+j
maxr=max(rows_all.values())
H=maxr+1
xs_out=sorted(set(cidx(p[0]) for p in path))
W=max(xs_out)+1
lm=[-1]*(W*H)
for i,(x,reg,y) in enumerate(path):
    c=cidx(x); rr=maxr-rows_all[(reg,round(y,2))]
    assert lm[rr*W+c]==-1
    lm[rr*W+c]=i
json.dump({"n":"centre window v3","width":W,"height":H,"map":lm},open('ledmap.json','w'))
print('matrix',W,'x',H)
json.dump(dict(path=path,segs=segs,rect=rect,arch=arch,cols=cols),open('layout.json','w'))
print('rect rows',[round(y) for y in rect]); print('arch',[(round(y),n) for y,n in arch])
pieces={}
for s in segs: pieces[s['n']]=pieces.get(s['n'],0)+1
print('cut list',sorted(pieces.items(),reverse=True))
for k in range(len(tot)):
    print('roll',k+1,[ (s['region']+('R' if s['side']>0 else 'L'),s['n']) for s in segs if s['roll']==k])
