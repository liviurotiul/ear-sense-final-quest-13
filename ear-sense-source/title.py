# EAR SENSE FINAL QUEST 13: the title logo, forged as geometry (shapely) and written out as layered inline SVG.
# title_html() -> markup, title_css() -> styles. python3 title.py renders the previews into shots/.
import math,os,random,sys
HERE=os.path.dirname(os.path.abspath(__file__))
try:import shapely
except ImportError:raise RuntimeError('title.py cuts its letters with shapely: pip install shapely')
from shapely.geometry import Polygon,MultiPolygon,MultiPoint,LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity,voronoi_polygons,delaunay_triangles
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
W,H=1000,930
# ---------- blade alphabet, drawn by hand for this logo. y runs down, cap height 100
G={
'e':(50,[(-30,-22),(4,-9),(55,-4),(41,16),(20,15),(20,39),(46,36),(35,54),(20,55),(20,82),(57,74),(38,101),(8,100),(-40,132),(-3,96),(1,80),(1,12)],[]),
'z':(50,[(-9,-8),(30,-7),(86,-34),(43,16),(20,15),(20,39),(58,31),(36,54),(20,55),(20,82),(60,76),(108,48),(44,101),(5,100),(-7,112),(1,86),(1,9)],[]),
'r':(52,[(-9,-8),(38,-2),(50,11),(48,44),(39,55),(48,84),(70,128),(35,101),(24,64),(20,64),(20,92),(-2,126),(1,86),(1,9)],[[(20,16),(31,17),(31,41),(20,45)]]),
't':(50,[(-14,-10),(18,-3),(96,-14),(50,17),(35,16),(34,88),(14,134),(16,86),(16,16),(-2,20)],[]),
'q':(54,[(-22,-14),(16,-3),(38,-2),(51,11),(50,82),(64,116),(38,101),(12,101),(0,87),(1,12)],[[(20,17),(31,17),(31,66),(25,60),(27,80),(20,81)]]),
'E':(50,[(-9,-8),(53,-3),(41,16),(20,15),(20,39),(44,36),(35,54),(20,55),(20,82),(55,75),(38,101),(5,100),(-7,112),(1,86),(1,9)],[]),
'A':(54,[(15,2),(23,-14),(36,3),(54,84),(64,110),(37,101),(33,81),(21,81),(17,100),(-9,111),(1,86)],[[(26,28),(31,63),(23,63)]]),
'R':(52,[(-9,-8),(38,-2),(50,11),(48,44),(39,55),(48,84),(62,109),(35,101),(24,64),(20,64),(20,92),(4,112),(1,86),(1,9)],[[(20,16),(31,17),(31,41),(20,45)]]),
'S':(51,[(57,-12),(43,19),(21,16),(21,34),(43,42),(50,53),(47,88),(36,101),(9,99),(-10,112),(5,79),(28,83),(29,62),(7,54),(0,43),(2,11),(12,-1),(40,-2)],[]),
'N':(53,[(-10,-9),(17,-2),(33,47),(33,8),(57,-13),(52,10),(51,100),(37,101),(19,53),(19,90),(3,113),(1,86),(1,9)],[]),
'F':(49,[(-9,-8),(55,-3),(42,17),(20,16),(20,41),(45,37),(35,56),(20,57),(20,88),(3,114),(1,86),(1,9)],[]),
'I':(22,[(-8,-8),(21,-1),(20,90),(3,113),(1,88),(1,9)],[]),
'L':(47,[(-8,-10),(20,1),(20,80),(55,72),(38,101),(5,100),(-7,112),(1,86),(1,8)],[]),
'Q':(54,[(12,-2),(38,-2),(51,11),(50,82),(64,116),(38,101),(12,101),(0,87),(1,12)],[[(20,17),(31,17),(31,66),(25,60),(27,80),(20,81)]]),
'U':(53,[(-9,-9),(20,1),(20,80),(32,80),(32,8),(58,-13),(51,10),(50,87),(38,101),(12,101),(1,87),(1,8)],[]),
'T':(50,[(-14,-10),(18,-3),(64,-4),(49,17),(35,16),(34,88),(18,115),(16,86),(16,16),(-2,20)],[]),
'1':(44,[(-16,42),(15,1),(46,-16),(42,80),(25,126),(12,86),(12,36)],[]),
'3':(62,[(-16,-12),(50,-3),(63,10),(60,38),(50,49),(63,61),(61,90),(47,103),(16,103),(-16,120),(4,78),(36,81),(37,63),(12,61),(25,39),(36,38),(37,20),(0,26)],[]),
}
R=random.Random(13)
def pt(p):return f'{round(p[0])} {round(p[1])}'
def polys(g):
    if g.is_empty:return []
    return [g] if g.geom_type=='Polygon' else [q for s in getattr(g,'geoms',[]) for q in polys(s)]
def ring(c):
    c=[(round(x),round(y)) for x,y in c];o=[c[0]]
    for q in c[1:]:
        if q!=o[-1]:o.append(q)
    if len(o)>1 and o[0]==o[-1]:o.pop()
    if len(o)<3:return ''
    s=f'M{o[0][0]} {o[0][1]}l'
    return s+' '.join(f'{b[0]-a[0]} {b[1]-a[1]}' for a,b in zip(o,o[1:])).replace(' -','-')+'z'
def d(g,simp=.5,least=3):
    s=''
    for q in polys(g):
        if q.area<least:continue
        q=q.simplify(simp) if simp else q
        s+=ring(q.exterior.coords)+''.join(ring(h.coords) for h in q.interiors)
    return s
def P(g,fill,extra='',simp=.5):
    s=d(g,simp);return f'<path d="{s}" fill="{fill}"{extra}/>' if s else ''
def grow(g,r,lim=2.6):return g.buffer(r,join_style='mitre',mitre_limit=lim)
def mix(a,b,t):
    a,b=[[int(c[i:i+2],16) for i in(1,3,5)] for c in(a,b)];return '#'+''.join(f'{round(x+(y-x)*t):02x}' for x,y in zip(a,b))
def ramp(cs,t):t=max(0,min(.9999,t))*(len(cs)-1);i=int(t);return mix(cs[i],cs[i+1],t-i)
# ---------- letters come from several faces; every one is thrown into its own four corners (tl,tr,br,bl)
PK=os.path.join(HERE,'fonts','%s-latin-400-normal.woff2')
FW={}
def shape(ch,font=None):
    """a letter in a unit box: cap line 0, baseline 1, width 0..1"""
    if not font:
        w,o,hs=G[ch];return affinity.scale(Polygon(o,hs).buffer(0),1/w,.01,origin=(0,0))
    p=PK%font
    if font not in FW:
        e=glyph('E',p,1).bounds;FW[font]=(e[1],e[3])
    y0,y1=FW[font];g=glyph(ch,p,9);x0,_,x1,_=g.bounds;return affinity.affine_transform(g,[1/(x1-x0),0,0,1/(y1-y0),-x0/(x1-x0),-y0/(y1-y0)])
def corners(x,y,w,h,rot=0,skew=0,persp=0):
    """box centred on x,y, turned, sheared, one side taller than the other"""
    c=[(-w/2,-h/2-persp),(w/2,-h/2+persp),(w/2,h/2-persp),(-w/2,h/2+persp)];a=math.radians(rot);o=[]
    for u,v in c:u-=skew*v;o.append((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)))
    return o
def turn(c,a,dx=0,dy=0):
    x=sum(p[0] for p in c)/4;y=sum(p[1] for p in c)/4;a=math.radians(a);return [(x+dx+(u-x)*math.cos(a)-(v-y)*math.sin(a),y+dy+(u-x)*math.sin(a)+(v-y)*math.cos(a)) for u,v in c]
def cast(spec):
    """spec: (letter,font,fatten,corners) -> polygons and the axis each letter's metal runs along"""
    q=[];ax=[]
    for ch,font,fat,c in spec:
        g=quad(shape(ch,font),0,0,1,1,c)
        if fat:g=g.buffer(fat,join_style='mitre',mitre_limit=3)
        q.append(max(polys(g),key=lambda p:p.area).simplify(1));ax.append(((c[0][0]+c[1][0])/2,(c[0][1]+c[1][1])/2,(c[2][0]+c[3][0])/2,(c[2][1]+c[3][1])/2))
    return q,ax
# ---------- metal
LX,LY=-.5,-.866
def rings(q):return [list(q.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in q.interiors]
def edges(q):
    """every edge with its outward normal"""
    for k,c in enumerate(rings(q)):
        s=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]));s=(1 if s>0 else -1)*(1 if k==0 else -1)
        for a,b in zip(c,c[1:]+c[:1]):
            L=math.dist(a,b)
            if L<.6:continue
            yield a,b,((b[1]-a[1])/L*s,-(b[0]-a[0])/L*s)
def bevel(q,w,cols,step=3.2,nb=7):
    """chisel the rim: each edge gets its own facet, lit from the upper left"""
    inner=q.buffer(-w,join_style='mitre',mitre_limit=8);band=q.difference(inner);pts=[];own=[];shade=[]
    for a,b,n in edges(q):
        L=math.dist(a,b);k=max(2,int(L/step))
        for j in range(k):
            t=(j+.5)/k;pts.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t));own.append(len(shade))
        shade.append(round((n[0]*LX+n[1]*LY+1)/2*(nb-1)))
    cells=voronoi_polygons(MultiPoint(pts),extend_to=q.buffer(60),ordered=True).geoms;bk={}
    for c,o in zip(cells,own):bk.setdefault(shade[o],[]).append(c)
    return inner,{k:unary_union(v).buffer(.01).intersection(band) for k,v in bk.items()}
def extrude(qs,vp,k,drop,cols,nb=6):
    """push the outline back toward a vanishing point; returns shaded side walls and their union"""
    f=lambda p:(p[0]+(vp[0]-p[0])*k,p[1]+(vp[1]-p[1])*k+drop);bk={};allq=[]
    for q in qs:
        for a,b,n in edges(q):
            A,B=f(a),f(b);m=((A[0]+B[0]-a[0]-b[0])/2,(A[1]+B[1]-a[1]-b[1])/2)
            if n[0]*m[0]+n[1]*m[1]<=0:continue
            w=Polygon([a,b,B,A]).buffer(0);allq.append(w);bk.setdefault(round((1-n[1]*.55-n[0]*.8)/2.2*(nb-1)),[]).append(w)
    s=''.join(P(unary_union(v),ramp(cols,k/(nb-1)),simp=1) for k,v in sorted(bk.items()))
    return s,unary_union(allq+list(qs))
def crack(x,y,a,n,L,w,r,br=.5):
    """a jagged crack as a thin tapering polygon"""
    p=[(x,y)];out=[]
    for i in range(n):
        a2=a+r.uniform(-.9,.9);x+=math.cos(a2)*L*r.uniform(.6,1.2);y+=math.sin(a2)*L*r.uniform(.6,1.2);p.append((x,y))
        if i and r.random()<br:out+=crack(x,y,a+r.choice((-1,1))*r.uniform(.8,1.3),max(1,n-i-1),L*.7,w*.6,r,0)
    u=[];v=[]
    for i,(px,py) in enumerate(p):
        t=w*(1-i/n);q=p[min(i+1,n)];o=p[max(i-1,0)];l=math.dist(o,q) or 1;nx,ny=-(q[1]-o[1])/l,(q[0]-o[0])/l;u.append((px+nx*t,py+ny*t));v.append((px-nx*t,py-ny*t))
    return [Polygon(u+v[::-1]).buffer(0)]+out
def chips(qs,n,r,size=9):
    """knock splinters out of the edges"""
    o=[]
    for q in qs:
        es=[e for e in edges(q) if math.dist(e[0],e[1])>45];cut=[]
        for _ in range(n):
            a,b,m=r.choice(es);t=r.uniform(.25,.75);x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;L=math.dist(a,b);ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;s=size*r.uniform(.6,1.2);k=r.uniform(-.5,.5)*s
            cut.append(Polygon([(x-ux*s*.8+m[0]*2,y-uy*s*.8+m[1]*2),(x+ux*s*.8+m[0]*2,y+uy*s*.8+m[1]*2),(x+ux*k-m[0]*s,y+uy*k-m[1]*s)]))
        z=q.difference(unary_union(cut));o.append(max(polys(z),key=lambda g:g.area))
    return o
def grad(id,st,x2=0,y2=1,ex=''):return f'<linearGradient id="{id}" x2="{x2}" y2="{y2}"{ex}>'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in st)+'</linearGradient>'
# ---------- Japanese glyphs as paths
FT={}
def glyph(ch,font='reggae-one.ttf',tol=5):
    if font not in FT:
        f=TTFont(next(p for p in(font,os.path.join(HERE,'fonts',font)) if os.path.exists(p)));FT[font]=(f.getGlyphSet(),f.getBestCmap(),1000/f['head'].unitsPerEm)
    gs,cm,u=FT[font];p=DecomposingRecordingPen(gs);gs[cm[ord(ch)]].draw(p);cs=[];c=[]
    for op,a in p.value:
        if op=='moveTo':c=[a[0]]
        elif op=='lineTo':c.append(a[0])
        elif op=='qCurveTo':
            pts=list(a);p0=c[-1]
            for i in range(len(pts)-1):
                q=pts[i];e=pts[i+1] if i==len(pts)-2 else ((q[0]+pts[i+1][0])/2,(q[1]+pts[i+1][1])/2)
                for t in(.33,.67,1):c.append(tuple((1-t)**2*p0[k]+2*t*(1-t)*q[k]+t*t*e[k] for k in(0,1)))
                p0=e
        elif op=='curveTo':
            p0=c[-1];q,r,e=a
            for t in(.25,.5,.75,1):z=1-t;c.append(tuple(z**3*p0[k]+3*z*z*t*q[k]+3*z*t*t*r[k]+t**3*e[k] for k in(0,1)))
        elif op in('closePath','endPath'):cs.append([(x*u,880-y*u) for x,y in c])
    g=Polygon()
    for c in sorted((Polygon(c).buffer(0) for c in cs if len(c)>2),key=lambda g:-g.area):g=g.symmetric_difference(c)
    return g.simplify(tol)
def text(t,x,y,size,font='reggae-one.ttf',tol=9,adv=.94,vert=False):
    o=[]
    for i,ch in enumerate(t):
        s=size/1000;q=affinity.affine_transform(glyph(ch,font,tol),[s,0,0,s,x+(0 if vert else i*size*adv),y+(i*size*adv if vert else 0)])
        if vert and ch=='ー':q=affinity.rotate(affinity.scale(q,-1,1),90,origin=(x+size/2,y+i*size*adv+size/2))
        o.append(q)
    return o
def warp(g,f,step=1e9):
    def c(r):
        o=[];r=list(r)
        for a,b in zip(r,r[1:]):
            n=max(1,int(math.dist(a,b)//step));o+=[f(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n) for j in range(n)]
        return o
    return unary_union([Polygon(c(q.exterior.coords),[c(h.coords) for h in q.interiors]).buffer(0) for q in polys(g)])
def quad(g,x0,y0,x1,y1,c):
    """map a box onto four corners (tl,tr,br,bl), projectively"""
    (ax,ay),(bx,by),(cx,cy),(dx,dy)=c;sx=ax-bx+cx-dx;sy=ay-by+cy-dy;d1x,d1y,d2x,d2y=bx-cx,by-cy,dx-cx,dy-cy;D=d1x*d2y-d2x*d1y;g1=(sx*d2y-d2x*sy)/D;h1=(d1x*sy-sx*d1y)/D
    m=(bx-ax+g1*bx,dx-ax+h1*dx,ax,by-ay+g1*by,dy-ay+h1*dy,ay)
    def f(x,y):u=(x-x0)/(x1-x0);v=(y-y0)/(y1-y0);w=g1*u+h1*v+1;return ((m[0]*u+m[1]*v+m[2])/w,(m[3]*u+m[4]*v+m[5])/w)
    return warp(g,f)
# ---------- layers: one cropped svg each, so the browser can move them on the compositor
def layer(id,b,body,cls=''):
    x0,y0,x1,y1=[math.floor(b[0]),math.floor(b[1]),math.ceil(b[2]),math.ceil(b[3])];w,h=x1-x0,y1-y0
    return f'<svg id="{id}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} viewBox="{x0} {y0} {w} {h}" style="left:{x0/W*100:.2f}%;top:{y0/H*100:.2f}%;width:{w/W*100:.2f}%;height:{h/H*100:.2f}%" aria-hidden="true">{body}</svg>'
def bounds(*g):
    b=[q.bounds for q in g];return min(v[0] for v in b),min(v[1] for v in b),max(v[2] for v in b),max(v[3] for v in b)
def crumple(I,seed,n=9,amp=1):
    """dent the plate: a broken low-relief of triangles, some catching the light, some falling dark"""
    r=random.Random(seed);x0,y0,x1,y1=I.bounds;pts=[(r.uniform(x0,x1),r.uniform(y0,y1)) for _ in range(n)]+[(x0-9,y0-9),(x1+9,y0-9),(x1+9,y1+9),(x0-9,y1+9)]
    out={}
    for t in delaunay_triangles(MultiPoint(pts)).geoms:
        k=r.choice((-2,-1,-1,0,1,1,2))
        if k:out.setdefault(k,[]).append(t.intersection(I))
    return out
def metal(qs,face,cols,bw,own=None,seed=0,dents=9,amp=1,hi='#fff',lo='#0a0014',gloss=0):
    """faces of one word: bevel facets, the flat of the blade, then the dents"""
    bk={};inn={};dn={}
    for n,q in enumerate(qs):
        i,b=bevel(q,bw,cols);inn.setdefault(own[n] if own else n,[]).append(i)
        for k,v in b.items():bk.setdefault(k,[]).append(v)
    s=''
    for k,v in sorted(bk.items()):c=ramp(cols,k/6);s+=P(unary_union(v),c,f' stroke="{c}" stroke-width=".8"')
    for n,v in inn.items():
        I=unary_union(v);s+=f'<path d="{d(I)}" fill="url(#{face}{n})"/>'
        if dents and not I.is_empty:
            for k,v in crumple(I,seed*31+n,dents).items():dn.setdefault(k,[]).extend(v)
    for k,v in sorted(dn.items()):s+=P(unary_union(v),hi if k>0 else lo,f' opacity="{(.26 if abs(k)==1 else .5)*amp:.2f}"',simp=1)
    if gloss:
        I=unary_union([i for v in inn.values() for i in v]);s+=P(I.difference(affinity.translate(I,gloss*.7,gloss)),hi,' opacity=".75"')
    return s,unary_union([i for v in inn.values() for i in v])
def axes(id,ax):return ''.join(f'<linearGradient id="{id}{n}" href="#{id}" gradientUnits="userSpaceOnUse" x1="{a:.0f}" y1="{b:.0f}" x2="{c:.0f}" y2="{e:.0f}"/>' for n,(a,b,c,e) in enumerate(ax))
# five metals: face gradient, bevel ramp, side walls, rim
ICE=([(0,'#e9ffff'),(.12,'#8df0ff'),(.28,'#1597e6'),(.36,'#0b4fae'),(.38,'#f4ffff'),(.41,'#050a2c'),(.6,'#0f3f9c'),(.85,'#35c9ff'),(1,'#d8ffff')],['#020a2a','#0b3380','#1d8ad8','#6fe4ff','#d2ffff','#ffffff'],['#01030c','#020c26','#05235a','#0a4690','#1478c0'])
NEON=([(0,'#fff0b8'),(.13,'#ffa0c8'),(.42,'#ff1f9a'),(.62,'#b80cc8'),(.7,'#4a04a0'),(.72,'#ffc8ff'),(.76,'#7a10d0'),(.92,'#ff3fc0'),(1,'#ffd0f0')],['#1c0038','#5a0890','#c414b4','#ff5ac8','#ffc4ec','#fff8d8'],['#07000e','#16002c','#300052','#520480','#8a10a8'])
ACID=([(0,'#ffffd0'),(.2,'#fff000'),(.48,'#ffb000'),(.52,'#fffbd0'),(.56,'#5a1400'),(.72,'#e85a00'),(1,'#ffe41a')],['#4a1002','#a03a02','#e88a08','#ffd81c','#fff87a','#ffffe8'],['#0c0300','#2c0a00','#5a1802','#963404','#d06408'])
GORE=([(0,'#ffc0a0'),(.14,'#ff4a2c'),(.42,'#d80414'),(.52,'#7a0010'),(.6,'#38000a'),(.78,'#b80014'),(1,'#ff2a1c')],['#2a0008','#6a000e','#b80014','#ff3420','#ff9a78','#fff0e0'],['#0c0004','#2a0008','#5a000c','#8a0010','#c80a18'])
LAVA=([(0,'#fffbd0'),(.16,'#ffd21c'),(.4,'#ff5a0a'),(.52,'#b00410'),(.57,'#2c0004'),(.76,'#b80a10'),(1,'#ff7a1c')],['#3c0004','#7c0208','#c81410','#ff5a1c','#ffc04a','#fff6d0'],['#120106','#3a030c','#6d0712','#a80d18','#e02a22'])
# ---------- the oni: half a mask by hand, mirrored
def sym(p,fill,ex=''):
    q=p+[(-x,y) for x,y in p[::-1] if x];return f'<path d="{ring(q)}" fill="{fill}"{ex}/>'
def half(*a):
    h=''.join(f'<path d="{ring(p) if isinstance(p,list) else p}" fill="{f}"/>' for p,f in a);half.n+=1;i=f'tlh{half.n}'
    return f'<g id="{i}">{h}</g><use href="#{i}" transform="scale(-1 1)"/>'
half.n=0
def bez(p,t):
    u=1-t;return tuple(u**3*p[0][k]+3*u*u*t*p[1][k]+3*u*t*t*p[2][k]+t**3*p[3][k] for k in(0,1))
def horn(c,w,n=9):
    """ridged horn along a bezier: each ring has a lit and a shaded side"""
    o=[];ps=[]
    def at(t,side,b=0):
        x,y=bez(c,t);e=.01;x2,y2=bez(c,min(1,t+e));x1,y1=bez(c,max(0,t-e));l=math.dist((x1,y1),(x2,y2));k=(w*(1-t)**.8+b)*side;return (x-(y2-y1)/l*k,y+(x2-x1)/l*k)
    sil=[at(i/24,1,3) for i in range(24)]+[bez(c,1)]+[at(i/24,-1,3) for i in range(23,-1,-1)]
    for i in range(n):
        a,b=1-(1-i/n)**1.25,1-(1-(i+1)/n)**1.25;m=(a+b)/2;bu=4*(1-a)
        for lo,hi,col in((-1,-.25,'#ffe9a0'),(-.25,.35,'#e39a24'),(.35,1,'#7a3206')):
            o.append(([at(a,lo,0),at(m,lo,bu),at(b,lo,0),at(b,hi,0),at(m,hi,bu),at(a,hi,0)],col))
        o.append(([at(b,-1,3),at(b,1,3),at(max(0,b-.022),1,3),at(max(0,b-.022),-1,3)],'#2a0a02'))
    return sil,o
def crescent(cx,cy,r,a0,a1,w,n=16):
    o=[];i=[]
    for k in range(n+1):
        t=k/n;a=math.radians(a0+(a1-a0)*t);h=w*math.sin(math.pi*t)**.7;o.append((cx+math.cos(a)*(r+h),cy+math.sin(a)*(r+h)));i.append((cx+math.cos(a)*(r-h*.35),cy+math.sin(a)*(r-h*.35)))
    return o+i[::-1]
def oni():
    INK='#12020a';r=random.Random(8)
    sil,rings_=horn([(70,-104),(160,-116),(236,-150),(212,-246)],31)
    ear=[(134,-44),(166,-66),(232,-128),(214,-48),(190,14),(156,44),(132,30)]
    out=sym([(0,-124),(40,-136),(86,-124),(124,-96),(154,-64),(142,-32),(160,6),(140,40),(132,84),(100,134),(64,170),(30,190),(0,196)],'#a50f1b',f' stroke="{INK}" stroke-width="16" stroke-linejoin="round"')
    s=''
    s+=f'<g stroke="{INK}" stroke-width="13" stroke-linejoin="round">'+half((ear,'#8c0c18'),(sil,INK))+'</g>'
    s+=half(([(148,-36),(174,-52),(214,-98),(198,-42),(178,4),(154,22)],'#3a0410'),([(152,-30),(176,-42),(204,-80),(184,-40),(166,-14),(158,6)],'#d8222a'),*rings_)
    s+=out
    s+=sym([(0,-116),(38,-126),(80,-114),(64,-80),(26,-62),(8,-34),(0,-30)],'#d92420')
    s+=sym([(0,-116),(38,-126),(58,-120),(30,-96),(0,-84)],'#ff6a42')
    s+=half(([(88,-110),(120,-88),(146,-62),(134,-34),(112,-62),(70,-78)],'#7a0a16'),
      ([(20,24),(52,34),(96,24),(134,-16),(150,6),(134,36),(100,62),(60,60),(40,44)],'#e02c22'),
      ([(66,34),(98,24),(134,-12),(146,6),(128,28),(94,46)],'#ff7a4c'),
      ([(44,48),(62,66),(104,70),(130,46),(126,84),(110,112),(116,64),(84,82),(56,82)],'#5c0612'))
    # forehead furrows and gold crest
    s+=half(([(6,-56),(30,-76),(62,-88),(40,-70),(14,-46)],'#4a0410'),([(10,-78),(34,-94),(58,-102),(36,-86),(14,-68)],'#7a0a16'))
    s+=sym([(0,-176),(9,-132),(24,-146),(17,-104),(0,-62)],'#ffc52a',f' stroke="{INK}" stroke-width="9" paint-order="stroke"')+f'<path d="{ring([(0,-176),(0,-62),(-17,-104),(-24,-146),(-9,-132)])}" fill="#fff1b0"/>'+f'<path d="M0-122l8 14-8 22-8-22z" fill="#c30a1c" stroke="{INK}" stroke-width="4" paint-order="stroke"/>'
    # eyes
    s+=half(([(12,0),(38,-30),(84,-48),(140,-56),(118,-12),(82,16),(44,18)],INK))
    s+=half(([(6,-26),(22,-60),(60,-84),(102,-100),(140,-142),(134,-108),(176,-132),(148,-92),(178,-92),(132,-62),(88,-54),(50,-34),(24,-4)],INK),([(18,-32),(30,-56),(64,-76),(106,-92),(128,-112),(124,-92),(150,-104),(130,-80),(150,-80),(124,-70),(86,-64),(46,-44),(24,-20)],'#ffb01c'),([(26,-46),(34,-58),(66,-74),(104,-90),(76,-72),(44,-56)],'#fff0a0'))
    # nose
    s+=sym([(0,-34),(13,-22),(15,18),(34,36),(50,60),(38,78),(18,70),(0,80)],'#c81a1e',f' stroke="{INK}" stroke-width="5" paint-order="stroke"')
    s+=half(([(13,56),(32,48),(40,64),(22,68)],INK),([(9,-14),(15,18),(34,36),(48,58),(30,46),(12,34)],'#7a0a16'))+f'<path d="{ring([(-6,-24),(4,-24),(6,20),(12,50),(0,66),(-14,48),(-9,16)])}" fill="#ff7a4c"/>'
    # mouth
    s+=sym([(0,92),(20,82),(54,88),(92,86),(118,104),(128,136),(104,164),(56,178),(0,182)],INK)+sym([(0,132),(34,126),(66,140),(48,160),(0,166)],'#b3122a')+sym([(0,146),(20,136),(40,148),(24,160),(0,162)],'#ff5a5a')
    T='#fff4d6';s+=half(([(2,92),(17,85),(17,108),(10,117),(3,109)],T),([(19,86),(33,88),(33,108),(27,117),(20,109)],T),([(35,89),(48,91),(47,108),(41,115),(36,106)],T),([(50,91),(78,87),(74,116),(64,152),(54,118)],T),([(66,89),(78,87),(74,116),(64,152),(68,116)],'#d2a060'),([(80,86),(95,81),(90,108),(83,112)],T),([(97,79),(110,68),(106,92),(99,98)],T),
      ([(8,172),(14,146),(24,168)],T),([(28,168),(38,142),(48,162)],T),([(72,162),(80,134),(106,112),(140,34),(132,102),(110,142)],INK),([(80,152),(86,136),(110,116),(134,60),(126,100),(106,134)],T),([(94,143),(110,126),(126,82),(126,100),(106,134)],'#d2a060'))
    # one side falls into shadow
    s+=f'<path d="{ring([(0,-124),(40,-136),(86,-124),(124,-96),(154,-64),(142,-32),(160,6),(140,40),(132,84),(100,134),(64,170),(0,196),(18,120),(10,70),(16,30),(6,-20)])}" fill="#1a0014" opacity=".34"/>'
    s+='<g id="tleye">'+half(([(26,-1),(52,-19),(90,-34),(128,-42),(106,-14),(78,3),(46,8)],'#ff7a08'),([(36,-3),(58,-16),(92,-29),(118,-35),(98,-13),(74,-1),(50,4)],'#fff3a0'),([(78,-25),(87,-28),(87,-11),(80,-4),(75,-10)],'#a8000c'))+'</g>'
    return s
def broken():
    r=random.Random(3);g=unary_union(crack(-96,-118,1.35,7,30,5,r,.7)+crack(118,20,2.6,4,22,4,r,.6));return P(affinity.translate(g,2,2),'#ff9a6a',simp=0)+P(g,'#12020a',simp=0)
def waves():
    s=''
    for i,(rr,w) in enumerate(((88,9),(116,11),(146,13))):
        a=crescent(146,-26,rr,-40+i*2,44-i*2,w);s+=f'<g class="tlw" id="tlw{i}">'
        for sc in('','scale(-1 1)'):s+=f'<path d="{ring(a)}" fill="#0fb8ff" stroke="#03101c" stroke-width="12" paint-order="stroke"{f" transform={chr(34)}{sc}{chr(34)}" if sc else ""}/><path d="{ring(crescent(146,-26,rr+w*.25,-30+i*2,34-i*2,w*.4))}" fill="#e8feff"{f" transform={chr(34)}{sc}{chr(34)}" if sc else ""}/>'
        s+='</g>'
    return s
# ---------- pieces
SA,SB=(-70,560),(1090,300)   # the sword cut
IX,IY=398,452   # where EAR and SENSE collide
def solid(qs,vp,k,drop,o=(24,14,8),rim='#ff3a1c',side=None,out='#070104',lim=4,gap=4):
    s,al=extrude(qs,vp,k,drop,side);al=al.buffer(1)
    a=grow(al,o[0],lim*.6);b=grow(al,o[1],lim);c=grow(al,o[2],lim)
    return P(a,out,simp=1)+P(b,rim,simp=1)+P(c,out,simp=1)+s+P(grow(unary_union(qs),gap),out,simp=1),a
def tongue(x,y,a,w,h,lean):
    """one lick of fire: base centre, direction, width, height, sideways curl"""
    c,s_=math.cos(a),math.sin(a);f=lambda u,v:f'{round(x+c*v-s_*u)} {round(y+s_*v+c*u)}'
    return f'M{f(-w/2,0)}C{f(-w*.85,h*.32)} {f(lean*.1-w*.1,h*.5)} {f(lean,h)}C{f(lean*.75+w*.28,h*.68)} {f(w*.95,h*.36)} {f(w/2,0)}z'
def fire(pts,r,layers=(('#c4100c',1,1),('#ff5a12',.72,.74),('#ffc42a',.44,.5)),ink=True):
    """pts: (x,y,angle,width,height)"""
    L=[(p,r.uniform(-.55,.55)) for p in pts];o=[]
    for col,kw,kh in layers:o.append((''.join(tongue(p[0],p[1],p[2],p[3]*kw,p[4]*kh,p[4]*l*.5) for p,l in L),col))
    s=f'<path d="{o[0][0]}" fill="none" stroke="#070104" stroke-width="20" stroke-linejoin="round"/>' if ink else ''
    return s+''.join(f'<path d="{q}" fill="{c}"/>' for q,c in o)
def bolt(x0,y0,x1,y1,r,w=6,j=.22,n=4,br=2):
    p=[(x0,y0),(x1,y1)]
    for _ in range(n-1):
        q=[p[0]]
        for a,b in zip(p,p[1:]):L=math.dist(a,b);t=r.uniform(.35,.65);k=r.uniform(-j,j)*L;q+=[(a[0]+(b[0]-a[0])*t-(b[1]-a[1])/L*k,a[1]+(b[1]-a[1])*t+(b[0]-a[0])/L*k),b]
        p=q
    u=[];v=[];n=len(p)-1
    for i,(x,y) in enumerate(p):
        a=p[max(0,i-1)];b=p[min(n,i+1)];L=math.dist(a,b) or 1;k=w*(math.sin(math.pi*min(1,(i+.6)/n*.92))**.6)*.5;nx,ny=-(b[1]-a[1])/L*k,(b[0]-a[0])/L*k;u.append((x+nx,y+ny));v.append((x-nx,y-ny))
    g=[Polygon(u+v[::-1]).buffer(0)]
    for _ in range(br):
        i=r.randrange(1,n);x,y=p[i];a=math.atan2(y1-y0,x1-x0)+r.choice((-1,1))*r.uniform(.5,1.1);l=math.dist((x0,y0),(x1,y1))*r.uniform(.15,.3);g+=bolt(x,y,x+math.cos(a)*l,y+math.sin(a)*l,r,w*.6,j,3,0)
    return g
def zap(gs):g=unary_union(gs);return P(grow(g,7,2),'#052a5a',' opacity=".75"')+P(grow(g,3,2),'#18b4ff')+P(g,'#f2ffff',simp=0)
def star(x,y,R_,r_,a=0):
    return Polygon([(x+math.cos(a+i*math.pi/4)*(R_ if i%4==0 else R_*.62 if i%2==0 else r_),y+math.sin(a+i*math.pi/4)*(R_ if i%4==0 else R_*.62 if i%2==0 else r_)) for i in range(8)])
def burst(seed=21,k0=1,n=46,cx=500,cy=455):
    r=random.Random(seed);o=[]
    for i in range(n):
        a=2*math.pi*(i+r.uniform(-.25,.25))/n;k=(1+r.random()**2*.5) if i%2 else r.uniform(.66,.76);sx=600+150*(abs(math.cos(a))**3);o.append((cx+max(-790,min(790,math.cos(a)*sx*k*.92*k0)),cy+math.sin(a)*430*min(k,1.12)*k0))
    return Polygon(o).buffer(0)
def smoke(ps,cx,cy):
    """cel-shaded billows: ink, a rim lit by the fire, the dark body, a cool top light"""
    s='';c=lambda x,y,r,f:f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{f}"/>'
    s+=''.join(c(x,y,r+10,'#050108') for x,y,r in ps)
    for x,y,r in sorted(ps,key=lambda p:-math.hypot(p[0]-cx,p[1]-cy)):
        l=math.hypot(cx-x,cy-y) or 1;u,v=(cx-x)/l,(cy-y)/l
        s+=c(x,y,r+3,'#0a0310')+c(x,y,r,'#ff4a12')+c(x-u*r*.12,y-v*r*.12,r*.9,'#7a1038')+c(x-u*r*.22,y-v*r*.22,r*.79,'#2c0f3c')+c(x-u*r*.34-r*.08,y-v*r*.34-r*.14,r*.5,'#4a2266')
    return s
class Heap:
    """shards sorted into one path per colour"""
    def __init__(s):s.ink=[];s.f={}
    def add(s,x,y,sz,a,r,cols,fat=.34):
        p=[(1,0),(r.uniform(.1,.35),-fat*r.uniform(.7,1.3)),(-r.uniform(.35,.6),-fat*r.uniform(.2,.9)),(-r.uniform(.5,.8),fat*r.uniform(-.1,.3)),(-r.uniform(.1,.3),fat*r.uniform(.7,1.3)),(r.uniform(.3,.5),fat*r.uniform(.3,.6))]
        c,z=math.cos(a),math.sin(a);p=[(x+(u*c-v*z)*sz,y+(u*z+v*c)*sz) for u,v in p];m=(x+sz*.05*c,y+sz*.05*z);q=Polygon(p).buffer(0);t=affinity.translate(q,sz*.05,sz*.11);s.ink.append(grow(q.union(t),5,3));s.put(cols[0],t)
        for i in range(6):
            w=Polygon([p[i],p[(i+1)%6],m]).buffer(.3);e=((p[i][0]+p[(i+1)%6][0])/2-m[0],(p[i][1]+p[(i+1)%6][1])/2-m[1]);l=math.hypot(*e) or 1;s.put(cols[1+max(0,min(len(cols)-2,int(((e[0]*LX+e[1]*LY)/l+1)/2*(len(cols)-1))))],w)
    def put(s,c,g):s.f.setdefault(c,[]).append(g)
    def svg(s):return P(unary_union(s.ink),'#050108',simp=.3)+''.join(f'<path d="{"".join(d(g,.2) for g in v)}" fill="{c}"/>' for c,v in s.f.items())
SH=[['#04163c','#0b4fae','#35c9ff','#e9ffff'],['#260048','#a00cc8','#ff3fc0','#ffd0f0'],['#401002','#d85a08','#ffd81c','#ffffd0'],['#2a0008','#8a0010','#ff3420','#ffc0a0'],['#0b1226','#3a4c74','#a9c6ea','#ffffff']]
def lens(x0,y0,x1,y1,w,n=6):
    L=math.dist((x0,y0),(x1,y1));nx,ny=-(y1-y0)/L,(x1-x0)/L;c=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,w*math.sin(math.pi*i/n)**.6) for i in range(n+1)]
    return Polygon([(x+nx*h,y+ny*h) for x,y,h in c]+[(x-nx*h,y-ny*h) for x,y,h in c[::-1]])
def fracture(cx,cy,R_,seed,n=15):
    """a bullet-hole of broken glass: rays, chords and a few plates catching light"""
    r=random.Random(seed);A=[2*math.pi*(i+r.uniform(-.3,.3))/n for i in range(n)];rad=[.09,.24,.46,.74];g=[];pl=[]
    pts=[[(cx+math.cos(a)*R_*q*r.uniform(.8,1.2),cy+math.sin(a)*R_*q*r.uniform(.8,1.2)) for q in rad] for a in A]
    for i,a in enumerate(A):
        e=(cx+math.cos(a+r.uniform(-.06,.06))*R_*r.uniform(.9,1.35),cy+math.sin(a)*R_*r.uniform(.9,1.35));c=[(cx,cy)]+pts[i]+[e]
        for j,(p,q) in enumerate(zip(c,c[1:])):g.append(Polygon([(p[0]-1.6+j*.2,p[1]+1),(p[0]+1.6-j*.2,p[1]-1),(q[0]+.7,q[1]-.7),(q[0]-.7,q[1]+.7)]).buffer(.3))
        for j in range(4):
            if r.random()<(.95,.85,.6,.35)[j]:
                p,q=pts[i][j],pts[(i+1)%n][j];g.append(LineString([p,q]).buffer(.9))
                if j and r.random()<.42:pl.append(Polygon([p,q,pts[(i+1)%n][j-1],pts[i][j-1]]).buffer(-2))
    return P(unary_union(g),'#f4ffff',' opacity=".85"',simp=.2)
def katana():
    r=random.Random(2);f=lambda x:-62*math.sin(math.pi*min(1,x/760)*.5+.0)*0+(x-380)**2/9000
    n=24;top=[(x,f(x)-17+ (0 if x>60 else 0)) for x in [60+i*30 for i in range(n)]];bot=[(x,f(x)+19) for x in [18+i*32 for i in range(n)]]
    bl=Polygon([(-14,f(-14)-4)]+top+[(760,f(750)-17),(760,f(750)+19)]+bot[::-1]);ha=Polygon([(-14,f(-14)-4)]+[(x,f(x)+(4+7*math.sin(x*.11)*math.sin(x*.023))) for x in range(20,760,9)]+[(760,f(750)+19)]+bot[::-1])
    y=f(760);tk=Polygon([(778,y-19),(1090,y+44),(1086,y+84),(774,y+19)]);ds=[Polygon([(800+i*48,y-14+i*9.7+k),(820+i*48,y+3+i*9.7+k),(800+i*48,y+20+i*9.7+k),(780+i*48,y+3+i*9.7+k)]) for i in range(6) for k in(0,)]
    ts=Polygon([(756,y-46),(780,y-44),(778,y+48),(752,y+46)]);cap=Polygon([(1082,y+40),(1112,y+46),(1108,y+90),(1078,y+86)])
    a=unary_union([bl,tk,ts,cap])
    return a,P(grow(a,13,3),'#070104')+P(bl,'#5f7aa6')+P(ha.intersection(bl),'#eef6ff')+P(tk,'#7d0a16')+''.join(P(q,'#f2d9a0') for q in ds)+P(ts,'#ffc52a')+P(cap,'#ffc52a')
def brush(x0,x1,y,h,r,n=13,lean=0):
    o=[]
    for j in range(n):
        v=(j+.5)/n*2-1;a=x0+r.uniform(0,70)+abs(v)*26;b=x1-r.uniform(0,110)-abs(v)*40;yy=y+v*h/2;t=h/n*.72;o.append(Polygon([(a,yy),(a+40,yy-t),((a+b)/2,yy-t-lean),(b-50,yy-t),(b,yy+r.uniform(-3,3)),(b-60,yy+t),((a+b)/2,yy+t-lean),(a+30,yy+t)]))
    return unary_union(o).buffer(.5)
def halves(qs):
    """part the letters along the sword cut and let the two sides slip"""
    ux,uy=SB[0]-SA[0],SB[1]-SA[1];L=math.hypot(ux,uy);ux/=L;uy/=L;g=3;f=1500;s=5;A,B=(SA[0]-ux*f,SA[1]-uy*f),(SB[0]+ux*f,SB[1]+uy*f);o=[]
    for y,k,e in((-900,1,-g),(1900,-1,g)):
        h=Polygon([(A[0],A[1]+e),(B[0],B[1]+e),(B[0],y),(A[0],y)]);o.append([(affinity.translate(p,ux*s*k,uy*s*k),n) for n,q in enumerate(qs) for p in polys(q.intersection(h)) if p.area>30])
    return o
def html():
    S=[];CL={};r=random.Random(4);defs=''.join(grad(i,m[0]) for i,m in(('tlgI',ICE),('tlgV',NEON),('tlgA',ACID),('tlgG',GORE),('tlgL',LAVA),('tlgM',LAVA)))
    defs+=grad('tlgT',[(0,'#ffffe0'),(.45,'#ffe81c'),(.55,'#ff9a0a'),(1,'#ffe95a')])+grad('tlgK',[(0,'#ff5a34'),(.5,'#f0120e'),(1,'#7a0210')])
    defs+='<pattern id="tlH" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><circle cx="11" cy="11" r="6.500" fill="#12020a"/></pattern>'
    # smoke, streaks, blast
    z=random.Random(77);pf=[]
    for i in range(30):
        a=2*math.pi*i/30+z.uniform(-.08,.08);c,v=math.cos(a),math.sin(a);R1=z.uniform(66,118);pf.append((500+c*(560+90*abs(c))*z.uniform(.9,1.08),440+v*z.uniform(300,372),R1))
    S.append(layer('tlSm',(-300,-60,1300,930),smoke(pf,500,460)))
    st=[]
    for i in range(54):
        a=z.uniform(0,2*math.pi);c,v=math.cos(a),math.sin(a);r0=z.uniform(330,460);r1=r0+z.uniform(120,380);st.append((lens(IX+80+c*r0*1.1,IY+v*r0*.9,500+c*min(r1*1.25,790),IY+v*min(r1,500)*.95,z.uniform(2.5,8)),z.choice('ABBC')))
    B=burst();bl=''
    for sd,k,c in((21,1,'#6d0416'),(5,.82,'#d8140c'),(9,.66,'#ff6a08'),(14,.5,'#ffd21c'),(33,.36,'#fffbd0')):bl+=P(burst(sd,k),c)
    S.append(layer('tlB0',bounds(grow(B,14)),P(grow(B,14,5),'#070104')+P(grow(B,5,5),'#ff8a14')+bl+P(burst(21,1).difference(burst(5,.78)),'url(#tlH)',' opacity=".6"')))
    S.append(layer('tlSp',(-260,-40,1260,930),''.join(P(unary_union([g for g,k in st if k==q]),c) for q,c in(('A','#050108'),('B','#fff2a0'),('C','#28e0ff')))))
    # crossed blades
    ka,kb=katana();defs+=f'<g id="tlkat">{kb}</g>'
    for i in(0,1):
        m=1-2*i;c,v=math.cos(math.radians(29))*1.42,math.sin(math.radians(29))*1.42;g=affinity.affine_transform(ka,[m*c,-m*v,v,c,-250 if m>0 else 1250,30]);S.append(layer(f'tlX{i}',bounds(grow(g,22)),f'<use href="#tlkat" transform="matrix({m*c:.4f} {v:.4f} {-m*v:.4f} {c:.4f} {-250 if m>0 else 1250} 30)"/>'))
    # shards behind the letters
    h=Heap()
    for i in range(46):
        a=2*math.pi*i/46+z.uniform(-.06,.06);q=z.uniform(.5,1.12);h.add(500+math.cos(a)*640*q,452+math.sin(a)*430*min(q,1.02),18+58*q*z.uniform(.5,1.2),a+z.uniform(-.5,.5),z,z.choice(SH))
    S.append(layer('tlD1',bounds(*h.ink),h.svg()))
    # oni
    ox,oy,k=500,238,.98;m=[]
    for i in range(19):
        a=math.radians(-196+i*(212/18));u=math.cos(a);v=math.sin(a);m.append((u*120,v*118-6,a,r.uniform(66,92),r.uniform(108,150)*(1.05-.3*abs(u))))
    T=f'<g transform="translate({ox} {oy}) scale({k})">%s</g>'
    S.append(layer('tlMa',(ox-330,oy-330,ox+330,oy+120),T%fire(m,r)))
    S.append(layer('tlO',(ox-290,oy-310,ox+290,oy+205),T%(oni()+broken())))
    S.append(layer('tlW',(ox-350,oy-220,ox+350,oy+180),T%waves()))
    S.append(layer('tlWp',(ox-350,oy-220,ox+350,oy+180),T%''.join(f'<path d="{ring(crescent(146,-26,q,-52,54,w))}" fill="#7fefff" transform="scale({k_} 1)"/>' for q,w in((104,8),(134,6),(160,4)) for k_ in(1,-1))))
    defs+='<radialGradient id="tlgY"><stop offset="0" stop-color="#fff6a0" stop-opacity=".95"/><stop offset=".3" stop-color="#ff9a10" stop-opacity=".7"/><stop offset="1" stop-color="#ff3a00" stop-opacity="0"/></radialGradient>'
    S.append(layer('tlY',(ox-190,oy-100,ox+190,oy+80),T%'<ellipse cx="-78" cy="-16" rx="98" ry="52" fill="url(#tlgY)"/><ellipse cx="78" cy="-16" rx="98" ry="52" fill="url(#tlgY)"/>'))
    # kanji
    for n,(ch,c) in enumerate(zip('最終決戦',[[(-14,6),(112,40),(120,250),(-4,240)],[(120,58),(248,88),(246,276),(126,268)],[(752,88),(880,58),(874,268),(754,276)],[(888,40),(1014,6),(1004,240),(880,250)]])):
        g=quad(glyph(ch,tol=6),20,20,980,960,c);a=grow(g,19,3);S.append(layer(f'tlk{n+1}',bounds(a),P(a,'#070104',simp=1)+P(grow(g,8,3),'#fff2dc',simp=1)+P(grow(g,4,3),'#070104',simp=1)+P(g,'url(#tlgK)',simp=1),'tlk'))
    # EAR meets SENSE
    S.append(layer('tlI',(IX-330,IY-330,IX+330,IY+330),P(star(IX,IY,330,70,-.35),'#ff7a08')+P(star(IX,IY,270,60,-.35),'#ffe23a')+P(star(IX,IY,210,48,-.35),'#fff')))
    NR,WP,BO='new-rocker','rubik-wet-paint','bowlby-one'
    ear=[('e',None,0,turn([(-2,262),(132,310),(150,586),(16,606)],-4)),('A',None,0,turn([(136,352),(246,348),(262,588),(136,596)],5,2,2)),('r',None,0,turn([(268,336),(370,396),(376,590),(254,578)],9,2,4))]
    sen=[('S',None,2,turn([(414,394),(516,374),(524,592),(406,600)],-8,-1,3)),('E',BO,0,turn([(532,400),(618,382),(626,584),(540,592)],5)),('N',None,0,turn([(634,346),(738,326),(748,584),(648,588)],-5,0,2)),('S','metal-mania',6,turn([(760,300),(866,270),(870,562),(766,582)],7,2)),('z',None,0,turn([(884,266),(996,232),(996,538),(900,564)],-4,4))]
    hot=lambda b:P(lens(SA[0]-60,SA[1]+12,SB[0]+60,SB[1]-12,8,10).intersection(b),'#ff4a10',simp=0)+P(lens(SA[0]-30,SA[1]+6,SB[0]+30,SB[1]-6,4.5,10).intersection(b),'#ffd23a',simp=0)+P(lens(*SA,*SB,2.4,10).intersection(b),'#fff',simp=0)
    for id,spec,M,rim,gid,vp,seed,clip,lo,hi in(('tlA',ear,ICE,'#f4ffff','tlgI',(760,1000),3,box(-300,0,392,900),'#0b4fae','#8ff0ff'),('tlS',sen,NEON,'#ffe81c','tlgV',(260,1000),8,box(392,0,1400,900),'#7a0cc0','#ffd0f6')):
        q,ax=cast(spec);q=chips(q,2,random.Random(seed),9);defs+=axes(gid,ax);U,D=halves(q)
        sb,ob=solid([g for g,_ in U+D],vp,.032,7,rim=rim,side=M[2],gap=6);fd,_=metal([g for g,_ in D],gid,M[1],6,[n for _,n in D],seed,8,.85,hi,lo);fu,_=metal([g for g,_ in U],gid,M[1],6,[n for _,n in U],seed+1,6,.85,hi,lo)
        CL[id]=[g for g,_ in U+D];bb=bounds(ob);S.append(f'<div id="{id}" class="tlw">'+layer(id+'1',bb,sb+hot(clip)+fd)+layer(id+'2',bb,fu)+'</div>')
    # FINAL, QUEST, 13
    fin=[('F',NR,7,corners(66,652,104,110,-8)),('I',None,0,corners(158,646,58,114,5)),('N',None,0,corners(262,650,112,112,-4)),('A',NR,7,corners(386,648,110,116,6)),('L',None,0,corners(506,646,112,112,-6))]
    que=[('Q',WP,0,corners(74,786,124,118,7)),('U',WP,0,corners(196,794,116,112,-5)),('E',WP,0,corners(309,784,102,126,4)),('S',WP,0,corners(420,792,110,118,-8)),('T',WP,0,corners(536,786,126,122,6))]
    one=[('1',None,0,corners(746,746,146,260,-7,.1))];tre=[('3',None,0,corners(916,738,160,268,6,.06))];ck=[]
    for id,spec,M,rim,gid,vp,kk,o,bw,seed,lo in(('tlF',fin,ACID,'#f0141c','tlgA',(500,1200),.028,(20,12,7),4.5,5,'#f07000'),('tlQ',que,GORE,'#fff2dc','tlgG',(500,1400),.024,(18,11,6),5,6,''),('tl13',one,LAVA,'#ffe27a','tlgL',(400,1300),.045,(26,16,9),9,2,'#d81800'),('tl13b',tre,LAVA,'#ffe27a','tlgM',(400,1300),.045,(26,16,9),9,3,'#d81800')):
        q,ax=cast(spec);defs+=axes(gid,ax);n13='13' in id;cr=random.Random(seed+(10 if id=='tl13' else 25))
        if n13:
            q=chips(q,3,random.Random(seed),12);ck=[]
            for a,b,n in cr.sample([e for e in edges(q[0]) if math.dist(e[0],e[1])>50],4 if id=='tl13' else 3):t=cr.uniform(.3,.7);ck+=crack(a[0]+(b[0]-a[0])*t+n[0]*6,a[1]+(b[1]-a[1])*t+n[1]*6,math.atan2(-n[1],-n[0]),5,25,6,cr)
        CL[id]=q;sb,ob=solid(q,vp,kk,6,o,rim,M[2]);f,I=metal(q,gid,M[1],bw,None,seed,0 if id=='tlQ' else 7,.7,'#fff6a0' if n13 else '#fff',lo,gloss=5 if id=='tlQ' else 0)
        if n13:A=q[0];c=unary_union(ck);f+=P(grow(c,3).intersection(A),'#2a0004',simp=0)+P(c.intersection(A),'#fff08a',simp=0)
        if id=='tl13':
            fl=[(640+i*36,700-abs(i-6)*3,math.radians(-90+(i-5.5)*7),r.uniform(66,92),r.uniform(130,190)) for i in range(12)];S.insert(-4,layer('tlN',(560,420,1160,740),fire(fl,r)));keep=(ob,sb+f)
        elif id=='tl13b':S.append(layer('tl13',bounds(keep[0],ob),keep[1]+sb+f))
        else:S.append(layer(id,bounds(ob),sb+f))
    # sparks thrown by the collision
    sk=[]
    for i in range(26):
        a=z.uniform(-3.0,-.15);u,v=math.cos(a),math.sin(a);q=z.uniform(46,150);l=z.uniform(26,90);sk.append(lens(IX+u*q,IY-62+v*q*.9,IX+u*(q+l),IY-62+v*(q+l)*.9,z.uniform(1.4,2.6),4))
    sx,sy=397,388;S.append(layer('tlSt',(240,250,560,560),P(star(sx,sy,92,9,.2),'#ff7a08')+P(star(sx,sy,74,8,.2),'#ffe23a')+P(star(sx,sy,56,8,.2),'#fff')+P(unary_union(sk),'#fff3a8',simp=.2)))
    # lightning
    z=random.Random(31);S.append(layer('tlz1',(270,-60,730,130),zap(bolt(296,8,497,104,z,8,.16)+bolt(704,8,503,104,z,8,.16)),'tlz'))
    S.append(layer('tlz3',(930,300,1080,720),zap(bolt(1030,330,1010,690,z,8,.2)),'tlz'))
    # tagline, one stroke of a loaded brush
    t=[affinity.rotate(affinity.skew(q,-10,0,origin=(300,900)),-1.5,origin=(330,900)) for q in text('耳で斬れ！',178,862,66,adv=1.04)]
    rb=affinity.rotate(brush(20,650,897,64,random.Random(9)),-1.5,origin=(330,900));S.append(layer('tlR',(0,840,670,950),P(grow(rb,7,3),'#070104')+P(rb,'#d80f1a')+P(rb.intersection(box(0,908,700,1000)),'#8f0512')+P(grow(unary_union(t),6),'#070104')+P(unary_union(t),'url(#tlgT)')))
    # seal
    sl=box(0,0,74,116);g=[affinity.affine_transform(glyph(c,tol=8),[.052,0,0,.052,11,6+i*52]) for i,c in enumerate('拾参')]
    S.append(layer('tlQs',(600,745,705,880),f'<g transform="translate(612 762) rotate(-7) scale(.9)">'+P(grow(sl,6),'#070104')+P(sl,'#fff2dc')+P(sl.buffer(-5,join_style='mitre'),'#c80d18')+P(unary_union(g),'#fff2dc')+'</g>'))
    # shards in front, clear of the letters' hearts, and cracked glass
    h=Heap()
    for x,y,q,a,c in((-40,232,64,3.5,0),(1032,470,58,.3,1),(1046,196,60,-.7,1),(610,610,46,.7,2),(1050,760,56,.5,2),(-52,690,58,2.9,0),(664,926,44,1.2,3),(-30,850,48,2.5,2),(270,34,40,-2.2,4),(742,40,36,-.9,1)):h.add(x,y,q,a,z,SH[c])
    S.append(layer('tlD2',bounds(*h.ink),h.svg()))
    S.append(layer('tlGl',(560,180,1400,1000),fracture(1000,600,270,5)))
    for n in(1,2):
        e=[star(z.uniform(-160,1160),z.uniform(320,960),z.uniform(4,10),1.6,z.uniform(0,.6)) for _ in range(22)];S.append(layer(f'tlem{n}',(-180,300,1180,980),P(unary_union(e),'#ffb52a' if n==1 else '#fff0a0',simp=0),'tlem'))
    # a glint that runs over the steel, cut to the letters
    for n,G_ in((1,CL['tlA']+CL['tlS']),(2,CL['tlF']+CL['tlQ']+CL['tl13']+CL['tl13b'])):
        g=unary_union(G_);x0,y0,x1,y1=[round(v) for v in g.bounds];defs+=f'<clipPath id="tlc{n}" clipPathUnits="objectBoundingBox"><path transform="scale({1/(x1-x0):.6f} {1/(y1-y0):.6f}) translate({-x0} {-y0})" d="{d(g,1.5)}"/></clipPath>'
        S.append(f'<div id="tlgl{n}" class="tlgl" style="left:{x0/W*100:.2f}%;top:{y0/H*100:.2f}%;width:{(x1-x0)/W*100:.2f}%;height:{(y1-y0)/H*100:.2f}%"><i></i></div>')
    S.append('<b id="tlCg"></b><b id="tlFl"></b>')
    return f'<div id="logo" role="img" aria-label="Ear Sense Final Quest 13"><svg width="0" height="0" aria-hidden="true"><defs>{defs}</defs></svg><div class="tls">'+''.join(S)+'</div></div>'
def title_html():return html()
def title_css():
    an=math.degrees(math.atan2(SB[1]-SA[1],SB[0]-SA[0]));L=math.dist(SA,SB)
    return '''#logo{--h:min(89vw,calc(70vh - 180px),400px);position:relative;flex:none;width:100vw;margin-inline:calc(50% - 50vw);height:var(--h);overflow-x:clip;overflow-y:visible;pointer-events:none}
#logo .tls{position:absolute;left:50%;top:0;height:100%;aspect-ratio:100/93;translate:-50% 0;animation:tljolt 1.7s linear backwards}
#logo .tls svg{position:absolute;overflow:visible}
#logo .tlw{position:absolute;inset:0}
'''+f'''#logo #tlCg,#logo #tlFl{{position:absolute;left:{(SA[0]-120)/W*100:.2f}%;top:{(SA[1]+120*math.tan(math.radians(-an)))/H*100:.2f}%;width:{(L+250)/W*100:.2f}%;height:5%;margin-top:-2.500%;transform-origin:0 50%;rotate:{an:.2f}deg}}
'''+'''#logo #tlCg{background:radial-gradient(50% 50%,#ffd23a,#ff5a1099 40%,#ff3a0000);opacity:.35;animation:tlglow 2.6s 1.7s ease-in-out infinite}
#logo #tlFl{height:9%;margin-top:-4.500%;background:linear-gradient(#fff0,#ffe98a 38%,#fff 46%,#fff 54%,#9ff4ff 62%,#fff0);clip-path:polygon(0 50%,30% 30%,70% 0,100% 50%,70% 100%,30% 70%);opacity:0;animation:tlcut .34s .84s linear backwards}
#logo .tlgl{position:absolute;overflow:hidden}
#logo .tlgl i{position:absolute;inset:-10% auto -10% 0;width:16%;background:linear-gradient(90deg,#fff0,#fffd 45%,#fff 55%,#fff0);transform:translateX(-260%) skewX(-24deg);animation:tlglint 5.6s 1.9s ease-in infinite}
#logo #tlgl1{clip-path:url(#tlc1)}#logo #tlgl2{clip-path:url(#tlc2)}#logo #tlgl2 i{animation-delay:2.5s}
#logo #tlSm{animation:tlboom .42s ease-out backwards}
#logo #tlB0{animation:tlboom .26s .02s cubic-bezier(.1,.9,.3,1.3) backwards}
#logo #tlSp{animation:tlboom .3s .62s cubic-bezier(.1,.9,.3,1) backwards}
#logo #tlX0{animation:tlx0 .2s .3s cubic-bezier(.1,.9,.3,1.1) backwards}#logo #tlX1{animation:tlx1 .2s .38s cubic-bezier(.1,.9,.3,1.1) backwards}
#logo #tlO{transform-origin:50% 70%;animation:tlrise .3s .06s cubic-bezier(.2,.9,.3,1.35) backwards}
#logo #tlMa{transform-origin:50% 78%;animation:tlrise .34s .08s cubic-bezier(.2,.9,.3,1.35) backwards,tlflame .95s 1.7s ease-in-out infinite alternate}
#logo #tlW{animation:tlpop .2s .5s backwards}
#logo #tlWp{opacity:0;animation:tlwave 2.4s 1.7s ease-out infinite}
#logo #tlY{opacity:.55;animation:tlpop .12s .3s backwards,tleyes 3.1s 1.7s ease-in-out infinite}
#logo .tlk{animation:tlslam .17s .12s cubic-bezier(.5,0,.9,.4) backwards}#logo #tlk2{animation-delay:.22s}#logo #tlk3{animation-delay:.32s}#logo #tlk4{animation-delay:.42s}
#logo #tlI{animation:tlhit .3s .64s ease-out backwards}
#logo #tlD1{transform-origin:43% 50%;animation:tlburst .42s .64s cubic-bezier(.08,.9,.3,1) backwards}
#logo #tlSt{transform-origin:49% 44%;animation:tlhit .3s .64s ease-out backwards}
#logo #tlA{transform-origin:40% 60%;animation:tlfromL .24s .5s linear backwards}
#logo #tlS{transform-origin:40% 60%;animation:tlfromR .24s .5s linear backwards}
#logo #tlA2,#logo #tlS2{animation:tlslip .1s .9s cubic-bezier(.2,.8,.3,1.6) backwards}
#logo #tlF{animation:tlslamL .16s 1s cubic-bezier(.5,0,.9,.5) backwards}
#logo #tlQ{animation:tlslamR .16s 1.12s cubic-bezier(.5,0,.9,.5) backwards}
#logo #tlN{transform-origin:50% 100%;animation:tlrise .2s 1.38s ease-out backwards}
#logo #tl13{animation:tldrop .16s 1.24s cubic-bezier(.6,0,1,.6) backwards,tlbreath 2.8s 1.8s ease-in-out infinite alternate}
#logo #tlGl{transform-origin:52% 51%;animation:tlburst .12s 1.4s ease-out backwards}
#logo #tlD2{transform-origin:62% 60%;animation:tlburst .28s 1.4s cubic-bezier(.08,.9,.3,1) backwards}
#logo #tlR{transform-origin:0 50%;animation:tlwipe .14s 1.36s ease-out backwards}
#logo #tlQs{animation:tlslam .12s 1.48s cubic-bezier(.5,0,.9,.4) backwards}
#logo #tlz1{animation:tlpop .1s .44s backwards,tlzap 4.3s .9s linear infinite}
#logo #tlz3{opacity:0;animation:tlzap 5.3s 2.3s linear infinite}
#logo .tlem{opacity:0;animation:tlember 3.4s 1.4s linear infinite}#logo #tlem2{animation:tlember 2.7s 2.6s linear infinite}
@keyframes tlboom{from{transform:scale(.05) rotate(-24deg);opacity:0}30%{opacity:1}}
@keyframes tlburst{from{transform:scale(.08);opacity:0}15%{opacity:1}70%{transform:scale(1.07)}}
@keyframes tlrise{from{transform:scale(.2);opacity:0}40%{opacity:1}}
@keyframes tlpop{from{opacity:0}}
@keyframes tlslam{from{transform:scale(3.4) rotate(-14deg);opacity:0}45%{opacity:1}85%{transform:scale(.9)}}
@keyframes tlslamL{from{transform:translateX(-70%) scale(2.6) rotate(-24deg);opacity:0}40%{opacity:1}85%{transform:scale(.93)}}
@keyframes tlslamR{from{transform:translateX(60%) scale(2.6) rotate(22deg);opacity:0}40%{opacity:1}85%{transform:scale(.93)}}
@keyframes tlfromL{from{transform:translateX(-140%) rotate(-16deg) scale(1.5);opacity:0;animation-timing-function:cubic-bezier(.5,0,1,.7)}58%{transform:translateX(3%) scale(.94,1.08) rotate(3deg)}20%{opacity:1}78%{transform:translateX(-2.500%) rotate(-1.500deg)}}
@keyframes tlfromR{from{transform:translateX(140%) rotate(16deg) scale(1.5);opacity:0;animation-timing-function:cubic-bezier(.5,0,1,.7)}58%{transform:translateX(-3%) scale(.94,1.08) rotate(-3deg)}20%{opacity:1}78%{transform:translateX(2.500%) rotate(1.500deg)}}
@keyframes tldrop{from{transform:translateY(-190%) scale(1.9) rotate(16deg);opacity:0}25%{opacity:1}88%{transform:translateY(3%) scale(1.06,.9)}}
@keyframes tlslip{from{transform:translate(-2.200%,1.900%)}}
@keyframes tlhit{from{transform:scale(.1) rotate(-50deg);opacity:0}25%{opacity:1}45%{transform:scale(1.7) rotate(6deg)}}
@keyframes tlcut{0%{transform:scaleX(0);opacity:1}30%{transform:scaleX(1);opacity:1}45%{transform:scale(1,1.6);opacity:1}100%{transform:scale(1,.1);opacity:0}}
@keyframes tlx0{from{transform:translate(-60%,-60%);opacity:0}20%{opacity:1}}@keyframes tlx1{from{transform:translate(60%,-60%);opacity:0}20%{opacity:1}}
@keyframes tlwipe{from{transform:scaleX(0)}}
@keyframes tljolt{0%,36%{transform:none}38%{transform:translate(-2.200%,1.400%) rotate(-1.300deg)}41%{transform:translate(1.800%,-1%) rotate(.9deg)}44%{transform:translate(-.8%,.5%)}47%,66%{transform:none}69%{transform:translate(1.200%,1%) rotate(.7deg)}72%{transform:none}76%{transform:translate(-1.200%,1%) rotate(-.7deg)}79%,82%{transform:none}84%{transform:translate(1%,3.200%) rotate(1.500deg)}87%{transform:translate(-1.600%,-1.800%) rotate(-1.100deg)}91%{transform:translate(1%,1%) rotate(.5deg)}95%{transform:translate(-.5%,-.4%)}}
@keyframes tlflame{from{transform:scale(1) skewX(1.500deg)}to{transform:scale(1.04,1.1) skewX(-2deg)}}
@keyframes tlwave{0%{transform:scale(.86);opacity:0}15%{opacity:1}70%,100%{transform:scale(1.5,1.24);opacity:0}}
@keyframes tleyes{0%,100%{opacity:.4}30%{opacity:1}52%{opacity:.6}70%{opacity:.95}}
@keyframes tlglow{0%,100%{opacity:.3}50%{opacity:.75}}
@keyframes tlglint{from{transform:translateX(-260%) skewX(-24deg)}15%,100%{transform:translateX(760%) skewX(-24deg)}}
@keyframes tlbreath{from{transform:scale(1) rotate(0deg)}to{transform:scale(1.025) rotate(-.6deg)}}
@keyframes tlzap{0%,4%{opacity:1}4.100%,12%{opacity:0}12.100%,15%{opacity:1}15.100%,100%{opacity:0}}
@keyframes tlember{0%{transform:translate(0,12%);opacity:0}20%{opacity:1}70%{opacity:.8}100%{transform:translate(3%,-42%);opacity:0}}
@media (prefers-reduced-motion:reduce){#logo,#logo *{animation:none!important}}
'''
# ---------- previews
BG='background:radial-gradient(90% 60% at 60% 30%,#5b1a2c 0,#2a0f22 40%,#0a0710 80%),#07050a'
def page(extra=''):
    return f'<!doctype html><meta name="viewport" content="width=device-width"><style>*{{box-sizing:border-box}}body{{margin:0;height:100vh;{BG};overflow:hidden;padding:10px 16px}}.b{{height:76px;margin:12px auto 0;max-width:560px;background:linear-gradient(100deg,#b30414,#ff2a1c);border:2px solid #ffd21f}}{title_css()}{extra}</style>{title_html()}<div class=b></div><div class=b></div><div class=b></div>'
def shots(jobs,scale=1,media=None):
    """jobs: (w,h,times in ms,file pattern)"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch()
        for w,h,ts,f in jobs:
            c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=scale,reduced_motion=media or 'no-preference');g=c.new_page();g.set_content(page())
            for i,t in enumerate(ts):
                g.evaluate('t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})',t);g.screenshot(path=f%i if '%' in f else f)
            c.close()
        b.close()
if __name__=='__main__':
    from PIL import Image
    import tempfile
    os.makedirs(os.path.join(HERE,'shots'),exist_ok=True);h=title_html();print(f'{len(h)/1024:.0f} KB markup, {len(title_css())/1024:.1f} KB css');T=tempfile.mkdtemp()+'/';F=[60,190,320,470,600,650,720,880,940,1090,1200,1320,1410,1700]
    shots([(390,760,[4000],T+'a.png'),(360,600,[4000],T+'b.png'),(1280,760,[4000],T+'c.png'),(390,760,F,T+'f%d.png')])
    im=lambda n:Image.open(T+n+'.png').convert('RGB');o=Image.new('RGB',(390+360+1280+20,770+2*400),'#333');o.paste(im('a'),(0,0));o.paste(im('b'),(400,0));o.paste(im('c'),(770,0))
    for i in range(len(F)):o.paste(im(f'f{i}').crop((0,0,390,540)).resize((284,393)),(i%7*293,770+i//7*400))
    o.save(os.path.join(HERE,'shots/title_final.png'))
