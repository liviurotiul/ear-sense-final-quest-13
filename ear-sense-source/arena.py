"""The drawn scenery: a demon as big as the sky, ruins, a cursed gate, a battlefield. 400 x 800 units, horizon at 430.
Anything painted in KEY glows: the scene shader reads its green as heat and gives it the flame colours; with no
graphics chip it stays the red it is written in here."""
import random,math
KEY='#f31'
INK='#050206'
_d=[1]
f1=lambda v:'%d'%round(v) if not _d[0] else ('%.1f'%v).rstrip('0').rstrip('.').replace('-0.','-.').lstrip('0') if abs(v)>=.05 and not (0<abs(v)<1) else ('%.1f'%v).replace('0.','.') if abs(v)>=.05 else '0'
def P(pts):return ' '.join(f1(x)+' '+f1(y) for x,y in pts)
def poly(pts): # straight edges, written as steps to keep the file small
    o='M'+P(pts[:1])+'l';d=_d[0];x,y=[round(v,d) for v in pts[0]]
    for a,b in pts[1:]:
        u,v=round(a-x,d),round(b-y,d);x+=u;y+=v;p,q=f1(u),f1(v);o+=('' if o[-1]=='l' or p[0]=='-' else ' ')+p+('' if q[0]=='-' else ' ')+q
    return o+'z'
def cr(ps,t):
    n=len(ps)-1;s=min(n-1,int(t*n));u=t*n-s;p=[ps[max(0,min(n,s+k))] for k in(-1,0,1,2)]
    return tuple(.5*(2*p[1][k]+(p[2][k]-p[0][k])*u+(2*p[0][k]-5*p[1][k]+4*p[2][k]-p[3][k])*u*u+(3*p[1][k]-p[0][k]-3*p[2][k]+p[3][k])*u**3) for k in(0,1))
def curve(ps,n):return [cr(ps,i/n) for i in range(n+1)]
def smooth(ps):
    """closed path through points, as cubic curves"""
    n=len(ps);o='M'+P([ps[0]])
    for i in range(n):
        a,b,c,d=ps[i-1],ps[i],ps[(i+1)%n],ps[(i+2)%n];o+='C'+P([(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6),(c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6),c])
    return o+'z'
def taper(ps,w0,w1=0,n=10,off=0,k=1):
    """a stroke through points that narrows from w0 to w1; off slides it sideways in half widths"""
    c=curve(ps,n);L=[];R=[]
    for i,(x,y) in enumerate(c):
        a=c[max(0,i-1)];b=c[min(n,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;w=(w0+(w1-w0)*(i/n)**k)/2;nx,ny=-dy/l,dx/l
        x+=nx*w*off;y+=ny*w*off;L.append((x+nx*w,y+ny*w));R.append((x-nx*w,y-ny*w))
    return poly(L+R[::-1])
def path(d,fill,x=''):return f'<path fill="{fill}" d="{d}"{" "+x if x else ""}/>'
def line(d,c,w,x=''):return f'<path fill="none" stroke="{c}" stroke-width="{w}" d="{d}"{" "+x if x else ""}/>'
_n=[0]
def rough(fn): # whole units only: for ground, stone and dead wood
    def g(*a,**k):
        _d[0]=0;o=fn(*a,**k);_d[0]=1;return o
    return g
_u={}
def once(k,x): # a drawing used several times is written once
    if k in _u:return f'<use href="#{k}"/>'
    _u[k]=1;return f'<g id="{k}">{x}</g>'
def both(s): # a drawing and its mirror image
    _n[0]+=1;return f'<g id="o{_n[0]}">{s}</g><use href="#o{_n[0]}" transform="scale(-1 1)"/>'

# ---------- the demon: x from the middle of the face, y in scene units ----------
D1,D2,D3,D4,D5='#0b0309','#1a0711','#350a18','#6b1022','#ff4a36' # flat tones, dark to rim light
B1,B2,B3='#1c1418','#66564f','#cfbf9f' # bone
def horn(ps,w,cut=1.,n=18,rings=11):
    c=curve(ps,40);k=int(40*cut);q=[c[i] for i in range(0,k+1,max(1,k//8))];w1=w*(1-cut)
    o=path(taper(q,w+5,w1+(4 if cut<1 else 0),n),INK)+path(taper(q,w,w1,n),B1)+path(taper(q,w*.5,w1*.5,n,.9),B2)+path(taper(q,w*.13,w1*.13,n,6.4),B3)+path(taper(q,w*.07,w1*.07,n,-13),D5)
    for i in range(rings):
        t=(.12+i/rings*.8)*cut;j=int(t*40);x,y=c[j];a,b=c[max(0,j-1)],c[min(40,j+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);v=w*(1-t)/2+.6;nx,ny=-dy/l*v,dx/l*v;tx,ty=dx/l*v*.8,dy/l*v*.8
        o+=line('M'+P([(x-nx,y-ny)])+'Q'+P([(x+tx,y+ty),(x+nx,y+ny)]),INK,f1(1.1+2*(1-t)))
    return o,c[k]
def crack(x,y,a,l,r,n=5,w=2.6,c=KEY,ink=2.4,sq=1.):
    """a jagged split; sq flattens it onto the ground"""
    ps=[(x,y)]
    for i in range(n):
        a2=a+r.uniform(-.75,.75);x+=math.cos(a2)*l/n;y+=math.sin(a2)*l/n*sq;ps.append((x,y))
    e=[];f=[];m=len(ps)
    for i,(p,q) in enumerate(ps):
        v=w*(1-i/(m-1))/2;s=math.sin(a);k=math.cos(a);e.append((p-s*v,q+k*v));f.append((p+s*v,q-k*v))
    d=poly(e+f[::-1]);return path(d,c,f'stroke="{INK}" stroke-width="{ink}" paint-order="stroke"'),ps
def demon():
    r=random.Random(5);o=[]
    # a mane like black fire
    m=''
    for i in range(17):
        a=-1.25+i*.145+r.uniform(-.05,.05);x0,y0=94+18*math.cos(a),262+92*math.sin(a);l=r.uniform(66,112)*(1.25 if i%3==0 else .8);b=a-.35;c=a-.95
        p1=(x0+math.cos(b)*l*.45,y0+math.sin(b)*l*.45);p2=(p1[0]+math.cos(c)*l*.5,p1[1]+math.sin(c)*l*.5)
        ps=[(x0-30*math.cos(a),y0-30*math.sin(a)),(x0,y0),p1,p2];w=r.uniform(28,40)
        m+=path(taper(ps,w,0,9,0,1.2),D1,f'stroke="{D3}" stroke-width="1.2"')+path(taper(ps,w*.16,0,9,-4.6,1.2),D4 if i%3 else D5)
    o.append(both(m))
    hp=[(50,208),(90,186),(136,170),(168,128),(164,74),(134,30),(112,20)]
    h,_=horn(hp,52);o.append(h)
    q=[(-x,y) for x,y in hp];h,e=horn(q,52,.6,rings=7);o.append(h)
    x,y=e;o.append(path(poly([(x-16,y+8),(x-13,y-9),(x-6,y-2),(x,y-17),(x+5,y-4),(x+14,y-10),(x+13,y+8)]),INK)+path(poly([(x-10,y+7),(x-6,y+1),(x,y-9),(x+5,y+1),(x+9,y+6)]),KEY))
    o.append(crack(x+2,y+8,1.5,44,r,5,3.4)[0])
    # the head
    o.append(both(path('M0 156C20 156 42 166 60 182L98 188L144 160C144 184 139 198 130 210C136 232 134 252 128 268L150 292L125 300C128 324 122 346 112 366L128 400L98 404L84 426L52 440L40 462L22 448L0 470z',INK)
      +path('M0 160C20 160 40 170 58 186L98 193L138 168C137 188 131 200 124 210C131 232 129 252 122 268L139 289L119 297C122 322 116 344 106 364L118 394L94 398L78 420L48 434L38 452L22 440L0 456z',D2)
      +path('M0 160C20 160 40 170 58 186L66 188C50 192 34 204 24 222L10 230L0 214z',D3)+path('M0 161C12 161 24 165 34 171C24 176 16 188 12 204L0 208z',D4)
      +''.join(path(taper(p,w,.2,7),INK) for p,w in [([(6,226),(16,206),(36,196),(60,194)],3.4),([(10,234),(24,216),(46,206),(84,202)],4),([(4,212),(10,192),(24,180),(42,176)],2.6),([(60,190),(84,196),(108,190),(132,176)],2.4)])
      # cheekbone and jaw planes, with inked shadow lines
      +path('M121 236C126 262 120 282 100 294C82 304 60 298 44 288C66 288 86 282 100 266C110 256 117 246 121 236z',D3)+path('M121 240C125 262 119 280 99 291C88 297 74 297 62 293C80 292 97 283 107 269C114 260 119 250 121 240z',D4)
      +path('M118 300C120 322 114 344 104 362L98 384C100 360 104 332 106 306z',D3)
      +''.join(path(taper([(x,y),(x+7,y+9),(x+9,y+20)],2.2,.2,5),INK) for x,y in [(70,293),(80,293),(90,290),(100,285),(109,277)])))
    # nose and snarl
    o.append(both(path('M0 246L10 254C13 278 22 290 34 297C44 304 42 322 30 324C21 325 15 319 9 325L0 330z',D3,f'stroke="{INK}" stroke-width="2.4"')+path('M0 250L6 257L9 288L4 304L0 306z',D4)+path('M0 252L2.6 259L3 282L0 290z',D5)
      +path('M31 298C39 302 39 315 31 319C35 311 33 304 26 300z',D5)+path('M10 314C15 305 27 305 30 314C24 321 17 321 10 314z',INK)
      +''.join(path(taper(p,w,.2,8),c) for p,w,c in [([(40,300),(58,306),(82,308),(108,300)],4.4,INK),([(40,310),(58,318),(84,320),(112,310)],3.8,INK),([(16,262),(24,280),(38,290),(48,292)],3.4,INK),([(42,305),(60,311),(84,313),(106,305)],1.6,D4),([(4,262),(12,268),(20,266),(28,268)],2.4,INK),([(5,274),(14,281),(22,280),(30,284)],2.2,INK)])))
    # brow over the eye
    o.append(both(path('M16 274C34 246 76 230 124 214C124 246 106 272 72 283C48 290 26 288 16 274z',INK)
      +path('M34 268L74 247L115 226C108 246 94 260 72 267C56 272 42 272 34 268z',KEY,'data-k="eye"')
      +path('M4 256C12 240 22 230 36 224C64 210 98 200 146 160C144 190 130 216 112 227C86 241 52 250 30 268C18 273 8 268 4 256z',INK)
      +path('M8 254C14 242 24 234 38 228C66 215 102 205 141 170C138 194 125 212 109 222C83 236 50 245 27 261C18 265 11 262 8 254z',D3)
      +path('M12 248C18 240 28 233 40 228C66 216 102 205 141 170C139 184 134 193 127 200C100 215 68 221 42 235C30 241 20 251 14 256z',D4)
      +path(taper([(13,248),(40,229),(80,212),(114,195),(141,170)],3.6,.8,12),D5)
      +''.join(path(taper(p,2.4,.2,5),INK) for p in [[(36,229),(40,238),(36,248)],[(58,220),(64,230),(62,240)],[(84,210),(92,220),(92,230)],[(108,199),(116,206),(118,214)]])
      +path(taper([(24,282),(46,291),(74,289),(100,272)],2.6,.4,8),D4)
      +path(taper([(114,250),(120,264),(115,284),(97,299)],3.4,.2,8),D5)))
    # the mouth: the gate stands in front of it
    tooth=lambda x,y,w,h,c=0:path(poly([(x-w/2,y),(x-w*.1+c*.5,y+h*.62),(x+c,y+h),(x+w*.34+c*.4,y+h*.55),(x+w/2,y)]),B3,f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"')+path(poly([(x+w*.04,y),(x+c,y+h),(x+w*.34+c*.4,y+h*.55),(x+w/2,y)]),B2)
    o.append(both(path('M0 336C22 326 40 322 54 328C80 336 104 326 126 298C128 344 112 396 76 420C48 436 22 440 0 440z',INK)
      +path('M0 344C22 334 40 330 54 336C80 344 100 338 119 316C117 350 103 390 70 410C46 424 22 428 0 428z','url(#maw)')
      +path(taper([(0,338),(30,326),(56,330),(90,328),(124,298)],5,1,12),D4)+path(taper([(0,336),(30,324),(56,328),(90,326),(124,296)],1.8,.5,12),D5)
      +tooth(9,339,15,18)+tooth(25,335,15,20)+tooth(40,333,14,20)+tooth(59,333,24,58,-4)+tooth(78,336,15,26)+tooth(92,333,13,22)+tooth(104,326,11,18)
      +path('M70 410C84 402 96 388 104 372L112 378C104 398 90 414 74 422z',D3)))
    tk=[(86,404),(106,386),(120,356),(118,316)]
    o.append(both(path(taper(tk,28,2,10),INK)+path(taper(tk,22,0,10),B2)+path(taper(tk,11,0,10,.9),B3)))
    # small horns, the third eye, scars
    o.append(both(''.join(path(taper(p,w+4,1,9),INK)+path(taper(p,w,0,9),B1)+path(taper(p,w*.4,0,9,1.2),B2)+path(taper(p,w*.12,0,9,6.4),B3) for p,w in [([(24,178),(34,160),(36,136),(26,108)],17)])))
    o.append(path('M0 172L8 196L0 228L-8 196z',INK)+path('M0 180L4 197L0 218L-4 197z',KEY,'data-k="eye"'))
    sc=[(-110,184),(-88,212),(-80,244),(-62,276),(-58,306),(-44,330)];z=[(x+(-3 if i%2 else 3),y) for i,(x,y) in enumerate(sc)]
    o.append(path(taper(z,8,1,14),INK)+path(taper(z,3.6,.4,14),KEY)+crack(34,186,2.4,30,r,4,2.2)[0]+crack(116,322,.9+1,34,r,4,2.4)[0])
    return f'<g transform="translate(200 0)">{"".join(o)}</g>'
# ---------- ruins ----------
def flame(x,y,w,h,r,op=.9):
    o=''
    for i in range(3):
        k=(i-1)*w*.32+r.uniform(-1,1);l=h*(1 if i==1 else r.uniform(.5,.8));s=r.uniform(-.25,.25)*h
        o+=path(taper([(x+k,y+2),(x+k*1.3+s*.5,y-l*.35),(x+k*.6-s*.5,y-l*.7),(x+k+s*.4,y-l)],w*(.75 if i==1 else .5),0,7,0,1.1),KEY)
    return f'<g opacity="{op}">{o}</g>'
@rough
def ruin(x,y,k,seed,n,f=1,c=('#07030a','#15070f','#5a1020')):
    """a pagoda after the war: storeys slipped, eaves torn off, burning inside"""
    T=lambda q:f'<g transform="translate({x} {y}) scale({k*f} {k})">{q}</g>';i=f'ru{seed}'
    if i in _u:return T(once(i,''))
    r=random.Random(seed);o=[];yy=0;z=1.1
    for i in range(n):
        a=r.uniform(-4,4)*(1+i*.45);dx=r.uniform(-3,3)*i;w=52*z;h=26*z;L=-w*r.choice([1,1,.62]);R=w*r.choice([1,1,.55]);t=h*.34
        wall=poly([(-25*z,2),(25*z,2),(23*z,-h),(-23*z,-h)])
        win=''.join(path(poly([(q*z,-3*z),((q+8)*z,-4*z),((q+7)*z,-14*z),((q+3)*z,-17*z),((q+.6)*z,-13*z)]),KEY,'opacity=".85"') for q in(-18,-4,9) if r.random()<.8)
        top=[(L,-h-t*.2),(L*.99-3 if L<-w*.9 else L+5,-h-t*1.1),(L*.7,-h-t*.9),(-20*z,-h-t*2),(20*z,-h-t*2),(R*.7,-h-t*.9),(R*.99+3 if R>w*.9 else R-6,-h-t*1.1),(R,-h-t*.2),(R*.5,-h+3),(L*.4,-h+4)]
        edge='M'+P([top[1],top[2],top[3],top[4],top[5],top[6]]).replace(' ',' ')
        o.append(f'<g transform="translate({f1(dx)} {f1(yy)}) rotate({f1(a)})">'+path(wall,c[0])+win+path(poly(top),c[1])+line(edge,c[2],1.6)+'</g>');yy-=h+t*1.1;z*=.86
    o.append(flame(dx,yy+8,24*z+10,60*z+22,r))
    return T(once(i,''.join(o)))
@rough
def tree(x,y,s,seed,fl=1,rim='#7a1626'):
    """a dead tree: every limb a claw"""
    r=random.Random(seed);o=['',''];
    def limb(x,y,a,l,w,d):
        ps=[(x,y)];b=a;m=4
        for i in range(m):b+=r.uniform(-.42,.42);x+=math.cos(b)*l/m;y+=math.sin(b)*l/m;ps.append((x,y))
        o[0]+=taper(ps,w,w*.36 if d else 0,7);o[1]+=taper(ps,w*.2,0,7,3)
        if d:
            for i in range(3 if d>1 else 2):
                j=r.choice([2,3,4]);limb(*ps[j],b+r.choice([-1,1])*r.uniform(.35,1.15)-.12,l*r.uniform(.5,.78),w*.44,d-1)
    limb(0,0,-1.25,150,30,3)
    return f'<g transform="translate({x} {y}) scale({s*fl} {s})">{path(o[0],"#040106")}{path(o[1],rim)}</g>'
def sword(x,y,s,a,rag=0,broken=0):
    """a blade left standing in the ground"""
    k='sb' if broken else 'sr' if rag else 'sw'
    if k in _u:o=once(k,'')
    elif broken:o=once(k,path('M-3 4L-2.600-22L0-34L3-26L3.400 4z','#3c3a46',f'stroke="{INK}" stroke-width="1.6"')+path('M-3 4L-2.600-22L-.6-30L-.4 4z','#d6d2cc'))
    else:
        o=path('M2-64C12-66 16-58 26-61L36-56L27-55L33-49C22-50 14-56 2-60z','#8f1524',f'stroke="{INK}" stroke-width="1"')+sword(0,0,1,0).split('<path fill="%s" d="M'%INK)[0] if rag else path('M-3 4L-2.600-58H3L3.400 4z','#3c3a46',f'stroke="{INK}" stroke-width="1.6"')+path('M-3 4L-2.600-58H-.6L-.4 4z','#d6d2cc')+f'<g stroke="{INK}" stroke-width="1.4"><path fill="#8a6a3c" d="M-9-59H9L7-63H-7zM-3-91h6v3h-6z"/><path fill="#12060c" d="M-2.700-63L-2.200-88H2.600L2.700-63z"/></g>'+line('M-2.400-67l4.800 5M-2.400-73l4.800 5M-2.400-79l4.800 5M-2.300-85l4.800 5','#a01c2c',1.3)
        o=once(k,o)
    return f'<g transform="translate({x} {y}) rotate({a}) scale({s})">{o}</g><path fill="{INK}" d="M{f1(x-9*s)} {f1(y+3*s)}l{f1(5*s)}-{f1(6*s)} {f1(4*s)} {f1(3*s)} {f1(5*s)}-{f1(4*s)} {f1(6*s)} {f1(7*s)}z"/>'
def banner(x,y,s,fl,seed):
    r=random.Random(seed);c=[(6,-232),(58,-226)]
    R=[(58-r.uniform(0,3),-226+i*17) for i in range(9)];b=[]
    for i in range(7):b+=[(56-i*7.4,-70+r.uniform(-22,34)),(52-i*7.4,-104+r.uniform(-14,14))]
    cl=c+R+b+[(6,-100)]
    o=path(poly([(-2,10),(-1.6,-250),(2,-250),(3,10)]),'#0a0408')+line('M-.8 8V-248','#6b1022',1)+path('M0-268L5-250L0-244L-5-250z','#8d7a5c',f'stroke="{INK}" stroke-width="1.4"')+path('M-3-236L62-231V-226L-3-231z','#0a0408')
    o+=path(poly(cl),'#4a0a16',f'stroke="{INK}" stroke-width="2" stroke-linejoin="round"')+path(poly([(6,-232),(20,-231),(17,-190),(21,-150),(16,-118),(6,-100)]),'#7d1424')+path(poly([(58,-226),(57,-110),(48,-122),(50,-170),(46,-226)]),'#26060d')
    # three claw marks torn through a pale disc
    o+='<circle cx="33" cy="-182" r="17" fill="#cbb796"/>'+''.join(path(taper([(24+i*8,-202),(29+i*6.4,-184),(21+i*7,-160)],5,.4,6),'#1a0509') for i in range(3))
    o+=path(poly([(40,-140),(46,-128),(41,-116),(36,-130)]),'#0a0205')+path(poly([(18,-140),(22,-133),(19,-124)]),'#0a0205')
    return f'<g transform="translate({x} {y}) rotate({-3*fl}) scale({s*fl} {s})">{o}</g>'
def lantern(x): # a horned skull on a stone, burning
    f=1 if x<200 else -1
    return f'<g transform="translate({x} 0) scale({f} 1)">'+once('lt',f'''<path fill="#060308" d="M-13 486h26l3 26h8l3 14h-54l3-14h8z"/><path fill="#1b0c14" d="M-10 489h9l-2 24h-9zM-21 515h20v9h-24z"/><path stroke="#7a1626" stroke-width="1.200" fill="none" d="M13 487l3 25M-24 514h48"/>
<path fill="{INK}" d="M-27 452C-40 446-46 432-42 416C-36 430-28 438-18 438H18C28 438 36 430 42 416C46 432 40 446 27 452C30 466 26 476 18 480L15 494H-15L-18 480C-26 476-30 466-27 452z"/>
<path fill="#5d4c46" d="M-24 451C-34 446-40 436-40 424C-34 434-26 441-16 441H16C26 441 34 434 40 424C40 436 34 446 24 451C27 464 23 473 16 478L13 491H-13L-16 478C-23 473-27 464-24 451z"/><path fill="#cdbd9c" d="M-24 451C-34 446-40 436-40 424C-36 436-26 445-14 445L4 446C-6 452-8 460-10 470L-8 490H-13L-16 478C-23 473-27 464-24 451z"/>
<path fill="{INK}" d="M-20 458L-4 464C-5 472-14 474-19 468zM20 458L4 464C5 472 14 474 19 468zM0 469l3.500 8h-7z"/><path fill="{KEY}" d="M-17 461L-6 465C-8 470-14 471-17 467zM17 461L6 465C8 470 14 471 17 467z"/><path fill="{KEY}" d="M-11 481h22l-2 8h-18z"/><path stroke="{INK}" stroke-width="2.200" d="M-7 479v12M-2.500 479v12M2.500 479v12M7 479v12M-12 485h24"/>
<path fill="none" stroke="{INK}" stroke-width="1.400" d="M-2 441l3 6-4 5 3 6M-16 446l5 4"/>''')+'</g>'
def seal(x,y,s=1,a=0,seed=1): # a paper charm, its ink running
    r=random.Random(seed);m='M0 5v32M-6 9h12M-5 15l10-2M-6 21q6-4 12 0M-5 27h10M-4 33l9 2'
    return f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><path fill="#d9c9a6" stroke="{INK}" stroke-width="1.200" d="M-9 0L9-1L10 {f1(38+r.uniform(0,6))}L5 {f1(42+r.uniform(0,5))}L1 {f1(38+r.uniform(0,5))}L-4 {f1(43+r.uniform(0,5))}L-10 {f1(37+r.uniform(0,5))}z"/><path fill="#8d7a5c" d="M5-1h4l1 38-4 4z"/>{line(m,"#a3101f",2,)}</g>'
def chain(ps,w=5,n=0):
    """links drawn as two dashed lines, face on and edge on by turns"""
    _d[0]=0;c=curve(ps,9);d='M'+P(c[:1])+'L'+P(c[1:]);_d[0]=1;a=f1(w*1.5);g=f1(w*1.1);_n[0]+=1;i=f'o{_n[0]}';q=f'<use href="#{i}" stroke-dasharray="{a} {g}" ';o=f'<use href="#{i}" '
    return f'<g stroke-linecap="round"><path id="{i}" fill="none" d="{d}"/>{o}stroke="{INK}" stroke-width="{w+2.6}"/>{o}stroke="#4d4248" stroke-width="{f1(w*.44)}"/>{q}stroke="#8f8078" stroke-width="{w}"/>{q}stroke="{INK}" stroke-width="{f1(w*.36)}"/>{q}stroke="#cbbba6" stroke-width=".8" transform="translate(-1 -{f1(w*.36)})"/></g>'
HERO=f'''<g><path fill="#a01526" stroke="{INK}" stroke-width="1.500" d="M-8-62C8-70 18-58 34-65C48-71 58-60 78-68L70-60L88-58C72-52 62-58 50-55L62-46C46-46 38-56 24-54C12-52 2-54-8-56z"/><path fill="#ff4a36" d="M-8-62C8-70 18-58 34-65C48-71 58-60 78-68C60-57 48-66 36-61C20-54 8-64-8-59z"/>
<path fill="{INK}" d="M-14-60L4-62L14-44L30-34L46-26L40-24L52-12L38-16L40-4L28-14L24-22L20-20L30-6L40 0L38 3H22L10-14L2-26L-14-18L-22-2L-20 3H-40L-38-1L-32-4L-28-26L-10-38z"/>
<path fill="{INK}" d="M-26-66C-28-76-20-82-12-81L-2-90L-3-82L12-86L4-78L18-76L6-71L12-66L0-66L-4-58H-20z"/><path fill="{INK}" d="M-18-58L-32-50L-30-42L-16-44L-8-48L4-44L10-50L2-56z"/>
<path fill="#e8e2dc" stroke="{INK}" stroke-width="1.600" d="M-30-46L-34-43L-96-26L-108-18L-94-21L-32-39z"/><path fill="{KEY}" d="M-34-41L-94-24L-104-19L-94-21.500L-33-38.500z"/><path fill="#c79a4a" d="M-35-48l4-1 2 11-4 1z"/><path fill="{INK}" d="M-31-45L-12-51L-11-46L-30-40z"/>
<path fill="{KEY}" d="M-23-71L-13-69L-14-66.500L-21-68z"/><path fill="none" stroke="#ff4a36" stroke-width="1.600" d="M-12-81L-2-90M4-78L18-76M14-44L30-34L46-26M40-24L52-12M2-26L10-14L22 3M-28-26L-32-4L-38-1M6-60L13-46"/></g>'''
# ---------- the ground ----------
@rough
def floor():
    r=random.Random(8);F={};E={};G={};ys=[430,446,466,494,532,584,656,752,880];X=lambda u,y:200+u*(44+.5*(y-432));put=lambda D,k,d:D.__setitem__(k,D.get(k,'')+d)
    for i in range(len(ys)-1):
        a,b=ys[i],ys[i+1];u=-1-(i%2)*.34
        while u<1:
            v=min(1,u+r.uniform(.5,.78));v=1 if 1-v<.2 else v;p=[(X(max(-1,u),a),a),(X(v,a),a),(X(v,b),b),(X(max(-1,u),b),b)]
            j=(b-a)*.07;q=[(x+r.uniform(-j,j),y+r.uniform(-j,j)*.6) for x,y in p];put(F,r.choice(['#150a14','#1d0d18','#10070f','#241019']),poly(q))
            if r.random()<.8:put(E,(r.choice(['#4c1622','#6e1c2a','#3a121d']),1 if i<5 else 2),'M'+P([q[0]])+'L'+P([q[1]]))
            u=v
    for i in range(34): # broken ground on both sides
        y=436+300*(i/34)**1.5;s=r.choice([-1,1]);x=200+s*(52+.52*(y-432)+r.uniform(4,150)*(1+(y-432)/300));w=(5+(y-430)*.12)*r.uniform(.6,1.5);h=w*r.uniform(.28,.6)
        put(G,'#0a0409',poly([(x-w,y),(x-w*.7,y-h*.8),(x-w*.1,y-h),(x+w*.6,y-h*.7),(x+w,y)]));put(G,r.choice(['#3a111b','#2a0e17','#541825']),poly([(x-w*.7,y-h*.8),(x-w*.1,y-h),(x+w*.6,y-h*.7),(x+w*.1,y-h*.45)]))
    return f'<g stroke="{INK}" stroke-width="1.6">'+''.join(path(d,k) for k,d in F.items())+'</g>'+''.join(line(d,c,w) for (c,w),d in E.items())+''.join(path(d,k) for k,d in G.items())
def fissures():
    """painted as a soft ridge of heat: the shader opens them wider by lowering the waterline"""
    r=random.Random(21);a='';b='';c=(200,541)
    for i,t in enumerate([-2.8,-2.25,-.95,-.45,-.05,.42,1.0,1.75,2.3,2.8]):
        l=r.uniform(230,350);x=c[0]+math.cos(t)*54;y=c[1]+math.sin(t)*17;ps=[(x,y)];n=11
        for k in range(n):g=t+(1 if k%2 else -1)*r.uniform(.15,1.05);x+=math.cos(g)*l/n;y+=math.sin(g)*l/n*.62*(1+max(0,y-541)/300);y=max(437,y);ps.append((x,y))
        a+='M'+P(ps[:7]);b+='M'+P(ps[6:])
        for k in(2,4,5,8):
            x,y=ps[k];g=t+r.choice([-1,1])*r.uniform(.5,1.2);q=[(x,y)]
            for j in range(r.choice([2,3,4])):h=g+(1 if j%2 else -1)*r.uniform(.1,.8);x+=math.cos(h)*l/14;y+=math.sin(h)*l/14*.6;y=max(437,y);q.append((x,y))
            b+='M'+P(q)
    u=lambda q,w:f'<use href="#{q}" stroke-width="{w}"/>'
    return f'<defs><path id="fa" d="{a}"/><path id="fb" d="{b}"/></defs><g fill="none" stroke-linecap="round"><g stroke="{INK}">{u("fa",7)}{u("fb",4)}</g><g stroke="{KEY}"><g filter="url(#soft)">{u("fa",7)}{u("fb",3.6)}</g>{u("fa",1.3)}{u("fb",.7)}</g></g>'
def gate():
    r=random.Random(3);o=[]
    o.append('<path fill="url(#post)" d="M111 306L131 308L128 494H98z"/><path fill="url(#post)" d="M269 308L289 306L302 494H272z"/><path fill="#060308" d="M90 478l38-4 8 22H84zM270 474l40 4 6 18h-52z"/><path fill="none" stroke="#7a1626" stroke-width="1.500" d="M90 478l38-4M270 474l40 4"/>')
    # scorch and splits
    o.append(path('M111 306L131 308L130 352L124 336L121 362L116 338L112 356zM269 308L289 306L293 366L286 342L281 372L276 346L270 358z','#08030a','opacity=".8"'))
    for x,y,a,l in [(118,404,1.5,70),(284,372,1.7,86),(112,452,-1.2,30),(290,440,1.2,34)]:o.append(crack(x,y,a,l,r,6,2.6)[0])
    # the lower beam, snapped at its right end
    o.append(f'<path fill="url(#beam)" stroke="{INK}" stroke-width="1.500" d="M80 348H292L300 356L309 351L305 360L316 363L300 367H80z"/><path fill="#8d6a34" d="M78 346h8v23h-8z"/>')
    o.append(f'<path fill="url(#beam)" stroke="{INK}" stroke-width="1.500" d="M188 316h24v33h-24z"/><path fill="#0a0408" stroke="#8d6a34" stroke-width="2" d="M190 318h20v29h-20z"/><path fill="{KEY}" d="M194 322l5 5-3 5 5 10-1-9 4-6-3-5zM203 340l4 3-7 1z"/>')
    # the roof: tips like horns, the left one torn away
    o.append(f'<path fill="url(#beam)" stroke="{INK}" stroke-width="1.500" d="M70 306Q200 322 332 304L328 319Q200 335 80 321z"/>')
    o.append(f'<path fill="{INK}" d="M58 292L48 286L55 281L46 274L62 279Q200 303 338 278Q352 272 360 256Q362 282 344 300Q200 324 62 303L66 297z"/><path fill="#1c0b14" d="M64 284Q200 308 340 283Q350 279 356 268Q354 284 342 295Q200 317 66 298z"/><path fill="#ff4a36" d="M62 279Q200 303 338 278Q352 272 360 256Q355 275 339 281Q200 307 63 282z"/>')
    o.append(''.join(f'<path fill="{INK}" d="M{x} {f1(y)}l5 9-9 1z"/>' for x,y in [(96,300),(150,307),(176,309),(236,308),(262,306),(318,298)]))
    o.append(crack(232,296,1.7,24,r,4,2.2)[0]+crack(100,290,1.2,22,r,4,2.2)[0]+crack(150,350,1.4,18,r,3,2)[0])
    # chains that bind the way through, and paper charms
    for p in [[(121,326),(150,352),(200,392)],[(279,326),(250,352),(200,392)],[(114,470),(150,424),(200,392)],[(286,470),(250,424),(200,392)]]:o.append(chain(p,6))
    o.append(chain([(82,366),(70,420),(38,462),(20,470)],5)+chain([(330,304),(338,340),(333,384)],5)+f'<path fill="#6e6268" stroke="{INK}" stroke-width="1.500" d="M328 384h10l3 12-6 9-3-8-5 5-2-8z"/>')
    o.append(chain([(104,372),(118,380),(132,374)],5)+chain([(100,384),(116,393),(131,386)],5)+chain([(270,420),(284,430),(298,424)],5))
    o.append(seal(200,370,1,-4,1)+seal(162,350,.72,8,2)+seal(240,352,.72,-9,3)+seal(120,400,.7,5,4)+seal(287,390,.7,-6,5)+seal(94,318,.62,10,6)+seal(310,316,.62,-8,7))
    return ''.join(o)
def arena():
    _n[0]=0;_u.clear();r=random.Random(12);far=''
    x=-10
    pk=[(-10,440)]
    while x<410:pk.append((x,398+r.uniform(-20,14)-26*(abs(x-200)/200)**2));x+=r.uniform(9,24)
    pk.append((410,440));rd='M'+P(pk[1:2])+'L'+P(pk[2:-1])
    far+=path(poly(pk),'#0d0510')+line(rd,'#7a1626',1.2)
    spikes=''.join(taper([(x,440),(x+r.uniform(-3,3),415),(x+r.uniform(-9,9),440-h)],r.uniform(4,9),0,4) for x,h in [(r.uniform(-5,405),r.uniform(24,62)) for _ in range(24)])
    far+=ruin(44,432,.62,4,4)+ruin(360,434,.62,9,3)+ruin(100,434,.4,9,3,-1)+ruin(306,434,.34,4,4,-1)+path(spikes,'#050206')+flame(136,436,14,30,r,.7)+flame(272,436,16,34,r,.7)+flame(12,430,18,46,r,.8)+flame(392,432,18,40,r,.8)
    o=f'''<svg id="arena" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 800" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#050208"/><stop offset=".5" stop-color="#2a0714"/><stop offset="1" stop-color="#a3141c"/></linearGradient>
<radialGradient id="moon"><stop offset=".62" stop-color="#ffd9b0"/><stop offset=".7" stop-color="#ff3a1c"/><stop offset="1" stop-color="#7a0010" stop-opacity="0"/></radialGradient>
<radialGradient id="maw" gradientUnits="userSpaceOnUse" cx="0" cy="396" r="122"><stop stop-color="{KEY}"/><stop offset=".6" stop-color="#8a1006"/><stop offset="1" stop-color="#160205"/></radialGradient>
<linearGradient id="flr" x2="0" y2="1"><stop stop-color="#1c0912"/><stop offset=".3" stop-color="#0d050b"/><stop offset="1" stop-color="#050206"/></linearGradient>
<linearGradient id="post" x2="1"><stop stop-color="#1a040a"/><stop offset=".16" stop-color="#b8242a"/><stop offset=".34" stop-color="#6d101a"/><stop offset=".75" stop-color="#2c0610"/><stop offset=".92" stop-color="#0d0207"/><stop offset="1" stop-color="#8a1a26"/></linearGradient>
<linearGradient id="beam" x2="0" y2="1"><stop stop-color="#c22a2c"/><stop offset=".3" stop-color="#74121c"/><stop offset="1" stop-color="#1f040b"/></linearGradient><filter id="soft"><feGaussianBlur stdDeviation="2.600"/></filter></defs>
<g data-l="sky"><path fill="url(#sky)" d="M0 0h400v440H0z"/><circle cx="200" cy="150" r="150" fill="url(#moon)"/><circle cx="200" cy="150" r="92" fill="#050206"/></g>
<g data-l="oni">{demon()}</g>
<g data-l="far">{far}</g>
<g data-l="near"><path fill="url(#flr)" d="M0 430h400v370H0z"/>{floor()}{fissures()}{tree(0,486,1.04,14)}{banner(379,478,.98,-1,2)}
{sword(84,470,.5,-9)}{sword(322,462,.46,12)}{sword(30,520,.62,8,1)}{sword(372,524,.66,-14)}{sword(82,552,.8,-16)}{sword(332,560,.8,10,1)}{lantern(54)}{lantern(346)}{gate()}{sword(16,600,1.05,14)}{sword(384,612,1.1,-9,1)}{sword(118,590,.8,20,0,1)}{sword(292,606,.86,-22,0,1)}
<g transform="translate(200 295) scale(.62)">{HERO}</g></g></svg>'''
    return o
if __name__=='__main__':
    open('/tmp/arena.svg','w').write(arena())
