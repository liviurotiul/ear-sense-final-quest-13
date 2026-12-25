# Forge blade-cut lettering: facet a heavy italic (Kanit Black Italic, SIL OFL), pull its corners into points, warp the word.
import glob,math,random
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
def use(path):
    global F,GS,CM,UP
    F=TTFont(path);GS=F.getGlyphSet();CM=F.getBestCmap();UP=1000/F['head'].unitsPerEm
KANIT='fonts/kanit-latin-900-italic.woff2';use(KANIT)
def flat(ch):
    p=DecomposingRecordingPen(GS);GS[CM[ord(ch)]].draw(p);cs=[];c=[]
    for op,a in p.value:
        if op=='moveTo':c=[a[0]]
        elif op=='lineTo':c.append(a[0])
        elif op=='qCurveTo':
            pts=list(a);p0=c[-1]
            for i in range(len(pts)-1):
                q=pts[i];e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for t in(.25,.5,.75,1):c.append(((1-t)**2*p0[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=c[-1];q,r,e=a
            for t in(.2,.4,.6,.8,1):u=1-t;c.append(tuple(u**3*p0[k]+3*u*u*t*q[k]+3*u*t*t*r[k]+t**3*e[k] for k in(0,1)))
        elif op in('closePath','endPath'):
            if len(c)>1 and math.dist(c[0],c[-1])<1:c.pop()
            cs.append(c)
    return [[(x*UP,y*UP) for x,y in c] for c in cs],GS[CM[ord(ch)]].width*UP
def area(c):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))/2
def dp(p,tol):
    if len(p)<3:return p
    a,b=p[0],p[-1];L=math.dist(a,b) or 1e-9;m,k=0,0
    for i in range(1,len(p)-1):
        d=abs((b[0]-a[0])*(a[1]-p[i][1])-(a[0]-p[i][0])*(b[1]-a[1]))/L if L>1e-6 else math.dist(a,p[i])
        if d>m:m,k=d,i
    return dp(p[:k+1],tol)[:-1]+dp(p[k:],tol) if m>tol else [a,b]
def facet(c,tol):
    i=max(range(len(c)),key=lambda i:c[i][0]+c[i][1]);c=c[i:]+c[:i];j=max(range(len(c)),key=lambda j:math.dist(c[0],c[j]))
    return dp(c[:j+1],tol)[:-1]+dp(c[j:]+c[:1],tol)[:-1]
def blade(c,outer,push,rnd,x0,x1,first,last):
    s=1 if area(c)>0 else -1;o=[];ys=[p[1] for p in c];lo,hi=min(ys),max(ys)
    for i,p in enumerate(c):
        a,b=c[i-1],c[(i+1)%len(c)];u=(p[0]-a[0],p[1]-a[1]);v=(b[0]-p[0],b[1]-p[1]);lu,lv=math.hypot(*u),math.hypot(*v)
        cr=(u[0]*v[1]-u[1]*v[0])*s;tn=math.degrees(math.atan2(cr,u[0]*v[0]+u[1]*v[1]))
        sl=.18*(p[1]-350);L=p[0]-sl<x0+(x1-x0)*.16;R=p[0]-sl>x0+(x1-x0)*.84;ed=p[1]<lo+60 or p[1]>hi-60
        if outer and tn>58 and min(lu,lv)>60 and ed and (L or R):
            # run the longer edge on past the corner: a blade tip, mostly sideways
            w=push*rnd.uniform(.75,1.25)*min(1,tn/90)*(2.3 if (first and L) or (last and R) else 1)
            o.append((p[0]+(-w if L else w)*.8,p[1]+(1 if p[1]>330 else -1)*w*.36))
        else:o.append(p)
    return o
def word(t,seed=1,grow=.34,arc=0.05,tol=17,push=46,track=46,cut=None,font=None,lean=0,mode='rise'):
    use(font or KANIT);rnd=random.Random(seed);x=0;cs=[];own=[]
    for n,ch in enumerate(t):
        if ch==' ':x+=210;continue
        g,w=flat(ch);big=max(g,key=lambda c:abs(area(c)));sg=area(big)>0
        dy=rnd.uniform(-14,14);sc=1+rnd.uniform(-.03,.05)
        for c in g:
            f=blade(facet(c,tol if (area(c)>0)==sg else tol*.7),(area(c)>0)==sg,push,rnd,min(q[0]-.18*(q[1]-350) for q in big),max(q[0]-.18*(q[1]-350) for q in big),n==0,n==len(t)-1);cs.append([(x+px*sc,py*sc+dy) for px,py in f]);own.append(n)
        x+=w*sc+track
    W=x or 1;H=700;out=[]
    if cut:
        a,b,y=cut;cs.append([(W*a,y+30),(W*.5,y+2),(W*b,y-46),(W*b-150,y-150),(W*.55,y-74),(W*a+260,y-24)]);own.append(-1)
    for c in cs:
        d=[]
        for i,(px,py) in enumerate(c): # subdivide so the warp bends long edges
            qx,qy=c[(i+1)%len(c)];n=max(1,int(math.hypot(qx-px,qy-py)//170))
            d+=[(px+(qx-px)*j/n,py+(qy-py)*j/n) for j in range(n)]
        r=[]
        for px,py in d:
            u=px/W;v=(py-H*.42)
            k={'rise':1-grow*.45+grow*u,'ends':1-grow*.4+grow*(2*u-1)**2,'mid':1+grow*.4-grow*(2*u-1)**2,'flat':1}[mode]
            r.append((px,-(v*k+arc*W*(1-(2*u-1)**2)*1.0+lean*px)))
        out.append(r)
    xs=[p[0] for c in out for p in c];ys=[p[1] for c in out for p in c];x0,y0=min(xs),min(ys)
    path=[''.join('M'+'L'.join(f'{p[0]-x0:.0f} {p[1]-y0:.0f}' for p in c)+'z' for c,o in zip(out,own) if o==n) for n in dict.fromkeys(own)]
    return path,max(xs)-x0,max(ys)-y0
# ---- one word as a layered logo
def logo(id,t,face,rim='#fff',side=('#5a0a10','#1a0206'),pad=70,depth=54,rimw=46,**k):
    p,w,h=word(t,**k);W,H=w+2*pad,h+2*pad+depth;n=7
    lt=''.join(f'<path d="{q}"/>' for q in p) if face.startswith('g') else ''
    ex=''.join(f'<use href="#{id}p" y="{depth*i/n:.0f}"/>' for i in range(n,0,-1))
    return f'''<symbol id="{id}" viewBox="{-pad} {-pad} {W:.0f} {H:.0f}"><defs><path id="{id}p" d="{''.join(p)}"/><clipPath id="{id}c"><use href="#{id}p"/></clipPath></defs>
<g stroke-linejoin="miter" stroke-miterlimit="3"><g fill="#0a0208" stroke="#0a0208" stroke-width="{rimw+44}">{ex}<use href="#{id}p"/></g>
<g fill="{side[0]}" stroke="{side[0]}" stroke-width="{rimw}">{ex}</g><use href="#{id}p" fill="{rim}" stroke="{rim}" stroke-width="{rimw}"/><use href="#{id}p" fill="#0a0208" stroke="#0a0208" stroke-width="{rimw*.45:.0f}"/>
<g fill="url(#{face})" stroke="#0a0208" stroke-width="18" paint-order="stroke">{lt}</g><g clip-path="url(#{id}c)"><path d="M{-pad} {h*.06:.0f}H{W:.0f}V{h*.40:.0f}L{w*.8:.0f} {h*.47:.0f}L{w*.62:.0f} {h*.38:.0f}L{w*.4:.0f} {h*.5:.0f}L{w*.18:.0f} {h*.41:.0f}L{-pad} {h*.52:.0f}z" fill="#fff" opacity=".32"/></g></g></symbol>''',W/H
def grad(id,stops):return f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x2="0" y2="860">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
GR=[grad('gGold',[(.05,'#fffbe0'),(.34,'#ffd21f'),(.5,'#f07a06'),(.54,'#8a2a02'),(.66,'#ff9a14'),(.95,'#fff2a0')]),
 grad('gSteel',[(.05,'#ffffff'),(.36,'#a8c4e6'),(.5,'#46608c'),(.54,'#101a36'),(.7,'#7ea2d6'),(.95,'#f2f8ff')]),
 grad('gBad',[(.05,'#ffd2c4'),(.34,'#ff3a22'),(.5,'#a00a0a'),(.54,'#2c0206'),(.7,'#d61a1a'),(.95,'#ff9a80')])]
if __name__=='__main__':
    S=[];A={}
    for id,t,f,o in [('wC','CHORD','gSteel',dict(mode='rise',grow=.5,arc=0,seed=3)),('wG','GUESSING','gGold',dict(mode='rise',grow=.0,arc=0,seed=5,cut=(-.03,1.04,-50))),('wR','RIGHT','gGold',dict(mode='rise',grow=.5,seed=2,cut=(-.06,1.1,-50))),('wF','FAIL','gBad',dict(mode='ends',grow=.35,arc=0,seed=4)),('wY','READY','gSteel',dict(mode='mid',grow=.4,arc=0,seed=6)),('w0','0123456789','gGold',dict(mode='flat',arc=0,seed=7,track=30))]:
        s,a=logo(id,t,f,**o);S.append(s);A[id]=a
    h='<body style="margin:0;background:linear-gradient(120deg,#3a1a6a,#d86a8a)"><svg width=0 height=0 style="position:absolute">'+''.join(GR)+''.join(S)+'</svg>'+''.join(f'<svg style="width:{min(900,220*A[i]):.0f}px;height:{min(900,220*A[i])/A[i]:.0f}px;margin:6px"><use href="#{i}"/></svg>' for i in A)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1500,'height':900});g.set_content(h);g.screenshot(path='s.png')
    print(len(h),A)
