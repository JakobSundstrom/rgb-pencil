import json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

G=json.load(open("geom.json")); parts=G["parts"]; K=G["k"]
SHEET_W,SHEET_H=420.0,297.0
TH=math.radians(22.0)          # descending slope
CS,SN=math.cos(-TH),math.sin(-TH)
FONT="Liberation Sans"
out=[]
def add(s): out.append(s)

def all_polys(cats): return [l for c in cats.values() for l in c]

# ---------- weight classification (outer contour thick, inner thin) ----------
def subdivide(l,maxlen=1.5):
    r=[l[0]]
    for a,b in zip(l[:-1],l[1:]):
        n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/maxlen))
        for i in range(1,n+1): r.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    return r
INSIDE=[]
def inside_any(p):
    for x0,y1,res,f in INSIDE:
        ix=int((p[0]-x0)*res); iy=int((y1-p[1])*res)
        if 0<=iy<f.shape[0] and 0<=ix<f.shape[1] and f[iy,ix]: return True
    return False
def classify(polys,res=10.0,close=2):
    """returns list of (points, thick_flag). res = px per model unit"""
    pts=[p for l in polys for p in l]
    x0=min(p[0] for p in pts)-3; y0=min(p[1] for p in pts)-3
    x1=max(p[0] for p in pts)+3; y1=max(p[1] for p in pts)+3
    W=int((x1-x0)*res)+2; H=int((y1-y0)*res)+2
    im=Image.new("L",(W,H),0); dr=ImageDraw.Draw(im)
    def px(p): return ((p[0]-x0)*res,(y1-p[1])*res)
    for l in polys: dr.line([px(p) for p in l],fill=255,width=2)
    m=np.array(im)>0
    m=ndimage.binary_dilation(m,iterations=close)
    lab,n=ndimage.label(~m)
    outside=(lab==lab[0,0])
    # distance of outside pixels
    near=ndimage.binary_dilation(outside,iterations=int(res*0.45)+3)
    filled=~outside
    INSIDE.append((x0,y1,res,filled))
    res_l=[]
    for l in polys:
        sl=subdivide(l)
        flags=[]
        for a,b in zip(sl[:-1],sl[1:]):
            mx,my=px(((a[0]+b[0])/2,(a[1]+b[1])/2))
            ix,iy=int(mx),int(my)
            flags.append(bool(near[min(max(iy,0),H-1),min(max(ix,0),W-1)]))
        # group runs
        i=0
        while i<len(flags):
            j=i
            while j+1<len(flags) and flags[j+1]==flags[i]: j+=1
            res_l.append((sl[i:j+2],flags[i])); i=j+1
    return res_l

# ---------- sheet transform ----------
def rot(p): return (p[0]*CS-p[1]*SN, p[0]*SN+p[1]*CS)   # axis frame (math, y up) -> rotated (y up)
pts_all=[p for k in parts for l in all_polys(parts[k]["cats"]) for p in l]
R=[rot(p) for p in pts_all]
rx0,rx1=min(p[0] for p in R),max(p[0] for p in R)
ry0,ry1=min(p[1] for p in R),max(p[1] for p in R)
AVAIL_W=374.0
S=AVAIL_W/(rx1-rx0)          # sheet mm per model unit
OX=22.0-rx0*S                # sheet x = OX + rx*S
OY=0.0                       # set below
TOP_Y=47.0                   # sheet y of top of rotated pencil bbox
OY=TOP_Y+ry1*S               # sheet y = OY - ry*S
def T(p):
    r=rot(p); return (OX+r[0]*S, OY-r[1]*S)
def Tdir(angle_vec=(1,0)):
    r=rot(angle_vec); return (r[0],-r[1])

def poly_svg(pl,cls,sw):
    d="M"+" L".join(f"{x:.3f},{y:.3f}" for x,y in (T(p) for p in pl))
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'

THICK,THIN=0.42,0.17
def draw_cats(cats,Tfun_poly):
    polys=all_polys(cats)
    for pl,thick in classify(polys):
        add(Tfun_poly(pl,thick))

# ---------- sheet frame ----------
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" viewBox="0 0 {SHEET_W} {SHEET_H}" font-family="{FONT}">')
add(f'<rect width="{SHEET_W}" height="{SHEET_H}" fill="#fff"/>')
add(f'<rect x="10" y="10" width="{SHEET_W-20}" height="{SHEET_H-20}" fill="none" stroke="#000" stroke-width="0.7"/>')
add(f'<rect x="5" y="5" width="{SHEET_W-10}" height="{SHEET_H-10}" fill="none" stroke="#000" stroke-width="0.18"/>')
# zone ticks
for i in range(1,8):
    x=10+(SHEET_W-20)*i/8
    add(f'<line x1="{x}" y1="5" x2="{x}" y2="10" stroke="#000" stroke-width="0.18"/><line x1="{x}" y1="{SHEET_H-10}" x2="{x}" y2="{SHEET_H-5}" stroke="#000" stroke-width="0.18"/>')
for i in range(1,6):
    y=10+(SHEET_H-20)*i/6
    add(f'<line x1="5" y1="{y}" x2="10" y2="{y}" stroke="#000" stroke-width="0.18"/><line x1="{SHEET_W-10}" y1="{y}" x2="{SHEET_W-5}" y2="{y}" stroke="#000" stroke-width="0.18"/>')

# ---------- parts ----------
ORDER=["spets","kropp_a","koppling","kropp_b","esp","kond1","kond2","d4001","d5819","ptc","tvs","encoder","hylsa","skruv1","skruv2","mutter","ledring","reflektor","schims","sudd"]
def pfun(pl,thick): return poly_svg(pl,None,THICK if thick else THIN)
add('<g id="delar">')
info={}
for k in ORDER:
    cats=parts[k]["cats"]
    polys=all_polys(cats)
    for pl,thick in classify(polys): add(pfun(pl,thick))
    P=[p for l in polys for p in l]
    info[k]=dict(xmin=min(p[0] for p in P),xmax=max(p[0] for p in P),ymin=min(p[1] for p in P),ymax=max(p[1] for p in P),pts=P)
add('</g>')

# ---------- centre line (gaps only) ----------
def zx(z): return z*K
def axline(xa,xb):
    a=T((xa,0)); b=T((xb,0))
    add(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="#000" stroke-width="0.16" stroke-dasharray="6 1.2 0.8 1.2"/>')
chain=[("spets",None),("kropp_a",None),("koppling",None),("kropp_b",None),("esp",None),("kond1",None),("kond2",None),("d4001",None),("d5819",None),("ptc",None),("tvs",None),("encoder",None),("hylsa",None),("skruv1",None),("mutter",None),("ledring",None),("reflektor",None),("schims",None),("sudd",None)]
add('<g id="centrumlinje">')
xs0=zx(parts["spets"]["z0"])-9/S; xs1=zx(parts["sudd"]["z1"])+9/S
N=int((xs1-xs0)/0.2); runs=[]; cur=None
for i in range(N+1):
    x=xs0+i*0.2
    ins=inside_any((x,0))
    if not ins:
        if cur is None: cur=[x,x]
        else: cur[1]=x
    else:
        if cur: runs.append(cur); cur=None
if cur: runs.append(cur)
for xa,xb in runs:
    if (xb-xa)*S>3.0: axline(xa+0.6/S,xb-0.6/S)
add('</g>')

# ---------- balloons ----------
NAMES=[("spets","1"),("kropp_a","2"),("koppling","3"),("kropp_b","4"),("esp","5"),("kond1","6"),("d4001","7"),("d5819","8"),("ptc","9"),("tvs","10"),("encoder","11"),("hylsa","12"),("skruv1","13"),("mutter","14"),("ledring","15"),("reflektor","16"),("schims","17"),("sudd","18")]
gymin=min(i["ymin"] for i in info.values()); gymax=max(i["ymax"] for i in info.values())
BR=3.3; MINSP=8.4/S
ROWY=gymin-17.0/S
tg=[]
for key,num in NAMES:
    keys=[key]+(["skruv2"] if key=="skruv1" else [])+(["kond2"] if key=="kond1" else [])
    P=[p for kk in keys for p in info[kk]["pts"]]
    xc=(min(p[0] for p in P)+max(p[0] for p in P))/2
    if key=="spets": xc=info[key]["xmin"]+ (info[key]["xmax"]-info[key]["xmin"])*0.45
    near=[p for p in P if abs(p[0]-xc)<2.0/S*1.0]
    if not near: near=sorted(P,key=lambda p:abs(p[0]-xc))[:3]
    t=min(near,key=lambda p:p[1])
    tg.append(dict(num=num,key=key,x=t[0],y=t[1]))
# relax balloon x positions
bx=[t["x"] for t in tg]
for _ in range(2000):
    ch=False
    for i in range(len(bx)-1):
        d=bx[i+1]-bx[i]
        if d<MINSP:
            m=(MINSP-d)/2+1e-6; bx[i]-=m; bx[i+1]+=m; ch=True
    if not ch: break
add('<g id="ballonger">')
def extra_target(key):
    P=info[key]["pts"]; xc=(min(p[0] for p in P)+max(p[0] for p in P))/2
    near=[p for p in P if abs(p[0]-xc)<2.0/S]
    return min(near,key=lambda p:p[1])
for t,x in zip(tg,bx):
    if t["key"]=="kond1":
        e=extra_target("kond2"); cx,cy=T((x,ROWY)); tx,ty=T(e)
        dx,dy=tx-cx,ty-cy; L=math.hypot(dx,dy)
        add(f'<line x1="{cx+dx/L*BR:.2f}" y1="{cy+dy/L*BR:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="#000" stroke-width="0.2"/>')
        add(f'<circle cx="{tx:.2f}" cy="{ty:.2f}" r="0.55" fill="#000"/>')
    cx,cy=T((x,ROWY)); tx,ty=T((t["x"],t["y"]))
    # leader: from circle edge toward target
    dx,dy=tx-cx,ty-cy; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    sx,sy=cx+ux*BR,cy+uy*BR
    add(f'<line x1="{sx:.2f}" y1="{sy:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="#000" stroke-width="0.2"/>')
    add(f'<circle cx="{tx:.2f}" cy="{ty:.2f}" r="0.55" fill="#000"/>')
    add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{BR}" fill="#fff" stroke="#000" stroke-width="0.4"/>')
    add(f'<text x="{cx:.2f}" y="{cy+1.15:.2f}" font-size="3.4" text-anchor="middle" font-weight="bold">{t["num"]}</text>')
add('</g>')

# ---------- dimensions (above) ----------
def arrow(x,y,dx,dy,size=2.0,w=0.55):
    # arrow tip at (x,y) pointing along (dx,dy)
    px,py=-dy,dx
    return f'<path d="M{x:.2f},{y:.2f} L{x-dx*size+px*w:.2f},{y-dy*size+py*w:.2f} L{x-dx*size-px*w:.2f},{y-dy*size-py*w:.2f} Z" fill="#000"/>'
DIMY=gymax+8.5/S
def dim(key,label,xl,xr,ylow_l,ylow_r,level=0,ytop=None):
    yd=DIMY+level*7/S if ytop is None else ytop
    add(f'<g class="dim">')
    for x,y0 in ((xl,ylow_l),(xr,ylow_r)):
        a=T((x,y0+1.0/S)); b=T((x,yd+1.8/S))
        add(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="#000" stroke-width="0.15"/>')
    a=T((xl,yd)); b=T((xr,yd))
    add(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="#000" stroke-width="0.2"/>')
    ux,uy=Tdir((1,0))
    add(arrow(a[0],a[1],-ux,-uy)); add(arrow(b[0],b[1],ux,uy))
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    ang=math.degrees(math.atan2(uy,ux))
    add(f'<text transform="translate({mx:.2f},{my:.2f}) rotate({ang:.2f})" y="-1.1" font-size="3.2" text-anchor="middle">{label}</text>')
    add('</g>')
def topedge(key):
    i=info[key]; P=i["pts"]
    top=[p for p in P if p[1]>=i["ymax"]-0.6]
    return min(p[0] for p in top),max(p[0] for p in top),i["ymax"]
# explicit end x from axis geometry + constant top-edge offset
def span(key,fromtop=True):
    xl,xr,yt=topedge(key); return xl,xr,yt
for key,label in [("spets","89,4"),("kropp_a","195"),("koppling","49,4"),("kropp_b","197"),("hylsa","22"),("sudd","29")]:
    xl,xr,yt=span(key)
    if key=="spets":
        xl=min(p[0] for p in info[key]["pts"]); 
        # tip: apex at start; use axis geometry for right end: top edge end
        xr=xl+89.4*K+0  # tip length along axis incl. apex at z=-1? shift so length=89.4
        # apex is z=-1 -> base z=89.4 -> distance 90.4; spets measured 0..89.4: start at z=0
        xl=xl+1.0*K; xr=xl+89.4*K
        _,xr_top,_=topedge(key); xr=xr_top; xl=xr-89.4*K
    else:
        xr=xl+ (parts[key]["z1"]-parts[key]["z0"])*K
    dim(key,label,xl,xr,info[key]["ymax"],info[key]["ymax"])

# ================= extra views =================
def draw_view(cats,mapper,thick=THICK,thin=THIN):
    for pl,th in classify(all_polys(cats)):
        d="M"+" L".join(f"{x:.3f},{y:.3f}" for x,y in (mapper(p) for p in pl))
        add(f'<path d="{d}" fill="none" stroke="#000" stroke-width="{thick if th else thin}" stroke-linecap="round" stroke-linejoin="round"/>')
def text(x,y,t,size=3.0,anchor="start",weight="normal",extra=""):
    add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{t}</text>')
def line(x1,y1,x2,y2,w=0.2,extra=""):
    add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#000" stroke-width="{w}" {extra}/>')

# ---- end view of Kropp B (VY A) ----
ES=0.9
ecx,ecy=300.0,64.0
em=lambda p:(ecx+p[0]*ES, ecy-p[1]*ES)
add('<g id="andvy">')
draw_view(G["end"],em)
# centre marks
line(ecx-21,ecy,ecx+21,ecy,0.14,'stroke-dasharray="5 1 0.8 1"'); line(ecx,ecy-19,ecx,ecy+19,0.14,'stroke-dasharray="5 1 0.8 1"')
# vertical dim 30 (across flats) right side
xr=ecx+17.32*ES+7
line(ecx+17.32*ES*0.5,ecy-15*ES,xr+2,ecy-15*ES,0.15); line(ecx+17.32*ES*0.5,ecy+15*ES,xr+2,ecy+15*ES,0.15)
line(xr,ecy-15*ES,xr,ecy+15*ES,0.2)
add(arrow(xr,ecy-15*ES,0,-1)); add(arrow(xr,ecy+15*ES,0,1))
add(f'<text transform="translate({xr+3.2:.2f},{ecy:.2f}) rotate(-90)" font-size="3.2" text-anchor="middle">30</text>')
# horizontal dim 34,6 below
yb=ecy+15*ES+7
line(ecx-17.32*ES,ecy+15*ES*0.6,ecx-17.32*ES,yb+2,0.15); line(ecx+17.32*ES,ecy+15*ES*0.6,ecx+17.32*ES,yb+2,0.15)
line(ecx-17.32*ES,yb,ecx+17.32*ES,yb,0.2)
add(arrow(ecx-17.32*ES,yb,-1,0)); add(arrow(ecx+17.32*ES,yb,1,0))
text(ecx,yb-1.1,"34,6",3.2,"middle")
text(ecx,yb+6.2,"ÄNDVY, KROPP B",3.0,"middle","bold")
text(ecx,yb+9.8,"sexkant 30 (nyckelvidd)",2.6,"middle")
add('</g>')

# ---- assembled mini view ----
MS=0.165
TOPMINI=(330.0,40.0)
mp_all=[rot(p) for l in all_polys(G["mini"]) for p in l]
mx0=min(p[0] for p in mp_all); my1=max(p[1] for p in mp_all); my0=min(p[1] for p in mp_all); mx1=max(p[0] for p in mp_all)
mox=TOPMINI[0]-mx0*MS; moy=TOPMINI[1]+my1*MS
def mm_(p):
    r=rot(p); return (mox+r[0]*MS, moy-r[1]*MS)
add('<g id="monterad">')
draw_view(G["mini"],mm_,0.3,0.12)
# centre line
a=mm_((-1*K-6,0)); b=mm_((500*K+6,0))
line(a[0],a[1],b[0],b[1],0.12,'stroke-dasharray="4 0.8 0.6 0.8"')
# dim 500 below
mpa=[p for l in all_polys(G['mini']) for p in l]
my0a=min(p[1] for p in mpa)
ymd=my0a-9/MS
for z in (0,500):
    p0=mm_((z*K,my0a-1/MS)); p1=mm_((z*K,ymd-1.5/MS)); line(p0[0],p0[1],p1[0],p1[1],0.14)
a=mm_((0,ymd)); b=mm_((500*K,ymd)); line(a[0],a[1],b[0],b[1],0.2)
ux,uy=Tdir((1,0)); add(arrow(a[0],a[1],-ux,-uy,1.8,0.5)); add(arrow(b[0],b[1],ux,uy,1.8,0.5))
ang=math.degrees(math.atan2(uy,ux)); mxx,myy=(a[0]+b[0])/2,(a[1]+b[1])/2
add(f'<text transform="translate({mxx:.2f},{myy:.2f}) rotate({ang:.2f})" y="-1.1" font-size="3.4" text-anchor="middle">500</text>')
text(TOPMINI[0]-2,TOPMINI[1]-8,'MONTERAD PENNA',3.0,'start','bold')
add('</g>')

# ---- BOM ----
BOM=[("1","Spets","Svart PLA","1"),("2","Kropp A (hex 30)","Gul PETG","1"),("3","Koppling (limfog)","Gul PETG","1"),("4","Kropp B (elektronikfack)","Gul PETG","1"),
("5","ESP32-C3 SuperMini","Mikrokontroller","1"),("6","Kondensator 100 µF 35 V","Ø6,3 × 12 mm","2"),("7","Diod 1N4001","LED-ringens +5 V","1"),("8","Diod 1N5819","Schottky, matning ESP","1"),("9","PTC-säkring RXEF050","Återställbar","1"),
("10","TVS-diod 1N5908","Överspänningsskydd","1"),("11","Encoder EC11 med M7-bussning","Axel + tryckknapp","1"),("12","Hylsa","Svart PETG","1"),("13","Skruv M2.5 × 20","DIN 912","2"),
("14","Mutter M7 + bricka","Stål","1"),("15","LED-ring WS2812, 8 LED","RGB, 5 V","1"),("16","Reflektor","Vit PETG/PLA","1"),("17","Schims 2,0 mm","Justerbricka","1"),("18","Sudd","Klar PETG, 100 %","1")]
RH=6.0; BX=14.0; BY=287.0-RH*10-1.0
CW=[8.0,52.0,37.0,9.0]
HDR=("POS","BENÄMNING","MATERIAL / ANM.","ANT")
add('<g id="stycklista">')
for c in range(2):
    x0=BX+c*(sum(CW)+4)
    rows=[HDR]+BOM[c*9:(c+1)*9]
    add(f'<rect x="{x0}" y="{BY}" width="{sum(CW)}" height="{RH*len(rows)}" fill="none" stroke="#000" stroke-width="0.5"/>')
    add(f'<rect x="{x0}" y="{BY}" width="{sum(CW)}" height="{RH}" fill="#000"/>')
    xx=x0
    for w in CW[:-1]:
        xx+=w; line(xx,BY,xx,BY+RH*len(rows),0.2)
    for i,row in enumerate(rows):
        y=BY+RH*i
        if i>0: line(x0,y,x0+sum(CW),y,0.18)
        xx=x0
        for j,(w,t) in enumerate(zip(CW,row)):
            col='fill="#fff"' if i==0 else ''
            anchor="middle" if j in (0,3) else "start"
            tx=xx+w/2 if anchor=="middle" else xx+1.5
            text(tx,y+RH*0.68,t,2.9 if i else 2.7,anchor,"bold" if i==0 or j==0 else "normal",col)
            xx+=w
add('</g>')

# ---- notes ----
NX=14.0; NY=BY-30
text(NX,NY,"ANMÄRKNINGAR",3.0,"start","bold")
notes=["1. Alla mått i mm. Måtten anger verklig delmåttlängd, inte den projicerade sprängda längden.",
"2. Delarna är utdragna längs en gemensam centrumlinje (streckprickad) i monteringsordning.",
"3. Skruvarna (13) fäster hylsan (12) i kropp B (4) via 2 st M2.5-insatser. Pos 6 och 13: 2 st per penna.",
"4. Ej ritade: DC-kabel Ø3,6 (genom spets, kropp A och koppling), M2.5-insatser, lim, kaptontejp, motstånd.",
"5. ENDAST 5 V-adapter (5,5 × 2,1, mitten +)."]
for i,n in enumerate(notes): text(NX,NY+5+i*4.4,n,2.7)

# ---- title block ----
TX,TY,TW,THH=232.0,287.0-40.0,178.0,40.0
add(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{THH}" fill="none" stroke="#000" stroke-width="0.7"/>')
line(TX,TY+12.5,TX+TW,TY+12.5,0.4); line(TX,TY+23.5,TX+TW,TY+23.5,0.4); line(TX,TY+31.75,TX+TW,TY+31.75,0.25)
text(TX+TW/2,TY+8.9,"LYSANDE BLYERTSPENNA RGB v4.1 — SPRÄNGSKISS",6.2,"middle","bold")
text(TX+TW/2,TY+19.6,"Längd monterad: 500 mm | Sexkant: 30 mm | Mått i mm",4.0,"middle")
cols=[(TX,45),(TX+45,45),(TX+90,45),(TX+135,43)]
for x,_ in cols[1:]: line(x,TY+23.5,x,TY+THH,0.25)
def cell(ci,row,lab,val):
    x=cols[ci][0]; y=TY+23.5+row*8.25
    text(x+1.4,y+2.8,lab,2.0); text(x+1.4,y+6.7,val,3.0,"start","bold")
cell(0,0,"RITAD AV","Penna Design"); cell(1,0,"DATUM","2026-12-02"); cell(2,0,"SKALA",f"ca 1:{1/S:.1f}".replace(".",",")); cell(3,0,"BLAD","1 / 1  (A3)")
cell(0,1,"RITNINGSNR","PENNA-RGB-v4.1-SK01"); cell(1,1,"VERSION","v4.1 (efter Rättaren v4)"); cell(2,1,"PROJEKTION","Axonometrisk sprängvy"); cell(3,1,"MÅTT","mm")
text(TX+1.4,TY+THH+0,"",2)
add('</svg>')
open("sprangskiss_ritning_v4_1.svg","w").write("\n".join(out))
json.dump(dict(S=S),open("layout.json","w"))
print("S",S,"scale 1:",1/S,"sheet bbox y",OY-ry1*S,OY-ry0*S)
