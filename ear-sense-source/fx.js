/* ---------- effects, computed by the graphics chip so the sound is left alone ----------
   The fire is a small fluid simulation: heat rises, swirls, cools and burns out.
   Order of a frame: simulate air and heat, blur a glow, paint the storm now and then, compose the scene.
   The scenery is drawn once (arena.py). Whatever is pure green in it is heat: the scene shader gives it the flame colours. */
const FX={ease:1,hit:-9,kind:1,zoom:-9,play:-9,arp:0,vis:0,want:0,pow:0,col:[1,2,3].map(i=>rgb(F[1][i])),gem:ICE.map(rgb),dirty:true,box:null,boom:[0,0,0,0,0],by:null,ds:1.2,ct:0,jet:[0,0,1,0],fly:-9,cut:0,ln:[120,60,1],lt:-9,nl:0,eye:[0,0],look:null,seen:-9,bl:[],todo:[],lit:-9,lum:-9,shake:0};
function rang(){FX.play=now()+.1+(ctx.outputLatency||0)}
// One mood for the title and one for each chapter: a row of numbers the shaders mix, never a shader of its own.
// sky top, middle, horizon | cloud flat tone, cloud lit edge | rifts and bolts | face of the sun | land: tone, highlight | haze | heat: outer, middle, core | the dragon's fire
// then: how far the land is recoloured, haze, corona, rifts, lightning, glitch, blade glints, demon's size, its anger, floating rock, amount in the air
const MOOD=[
['030105 16020d 9e080d 3b050d d91a14 991aff 020103 4c0c1b ffffff c01020 a80014 ff2a26 ffb9a0 9be01a',0,.34,1,0,1,0,.25,1,0,0,1],
['01020c 05143e 1a5ed0 0b2c6e 6cc0ff b4ecff 01030c 2a62d8 e2f4ff 1c66d8 0a35d8 28a8ff e8faff ffe93b',.9,.42,1.1,.1,3.4,0,.3,1,.1,0,2.6],
['0e0100 460700 ff4204 520c02 ff6a10 ffb02e 340600 a82406 ffc890 ff4404 c81400 ff5a0c ffd86a ffe14a',.82,.75,1.3,0,.5,0,.2,1,.2,0,1.7],
['04000e 1c0546 7420da 2c0b5e bc70ff ff4df0 05000f 6c2cc4 f2dcff 5c1ab6 7a0ac8 e03cff ffe2ff 3df5ff',.9,.4,.8,.75,.7,0,.2,1,0,12,1],
['010400 0b2404 5aa80a 143509 b4f030 b03cff 040900 437f1e eeffb4 78d414 2a8a00 b4f51e fbffc4 c04dff',.9,.85,.8,.1,.5,0,.2,1,0,0,1.2],
['0a000c 340030 ff1a80 520840 ff5cb0 1ff0ff 0c0009 d41c70 ffe2f4 dc1474 0050c0 1ff0ff f0ffff ffe23c',.9,.45,1.2,.4,1,1,.4,1,.1,0,1.5],
['1c1204 62400e f4bc50 7c5418 ffe49a fff0c0 463010 c4942e fff2cc eeb850 b02a00 ff7a14 ffe9a0 ff3b2a',.92,1.05,.5,0,.3,0,.2,1,0,0,2],
['000000 120002 940009 240005 cc0a14 ff0a1a c8101a 840410 ff9c8c 96000a 9a0008 ff1a1e ffc4a0 ffd9c8',.45,.5,.7,.2,1.2,0,.3,1.17,.5,0,2.2],
['020c12 0c3442 6cd4dc 144250 d4fdff e8ffff 2c707e 318e9c f2ffff 98e6ee a00018 ff2a3c ffe0e0 eaffff',.95,.62,.5,0,.6,0,1.6,1,0,0,2],
['000000 060505 4a3208 141210 fff6dc ffffff 000000 5e5a56 ffffff c08a28 d08a00 ffd75a ffffff ffffff',.88,.42,2.3,.7,2.6,.3,.8,1.09,.35,10,1.7]
].map(r=>Float32Array.from([...r[0].split(' ').flatMap(h=>rgb('#'+h)),...r.slice(1)]));
// what the air carries: kind, how many in ten, wind, fall, size, colour. Kinds: 3 ash, 4 ember, 6 rain or dust, 7 soft glow, 8 blade
const AIRS=[
[[4,6,-90,-30,-130,-40,4,11,'#ffffff'],[3,4,-110,-40,24,70,6,15,'#120810']],
[[6,10,-300,-220,900,1300,30,56,'#b4dcff']],
[[4,7,-60,30,50,170,5,14,'#ffffff'],[3,3,-90,-20,40,110,7,18,'#1c0a06']],
[[7,5,-8,8,-60,-18,5,16,'#b070ff'],[8,5,-10,10,-70,-24,7,18,'#d9a8ff']],
[[7,9,-34,26,-26,20,7,30,'#8fe020'],[3,1,-60,-20,10,40,6,12,'#122008']],
[[8,8,-460,-220,130,320,9,22,'#ff4aa0'],[6,2,-900,-600,20,60,30,56,'#1ff0ff']],
[[6,8,-1000,-520,30,120,26,56,'#f0b458'],[7,2,-260,-140,-10,30,40,110,'#a86a20']],
[[6,9,-150,-90,800,1150,28,52,'#e01828'],[4,1,-60,-20,-90,-30,4,10,'#ffffff']],
[[7,6,-460,-200,60,190,4,11,'#eaffff'],[8,4,-620,-320,60,200,8,20,'#c8f8ff']],
[[4,3,-120,-30,-160,-60,5,13,'#ffffff'],[6,4,-300,-200,900,1200,28,52,'#ffe6a0'],[8,2,-420,-200,100,260,8,18,'#fff4d0'],[3,1,-110,-40,24,70,8,18,'#100c06']]];
const VS=`#version 300 es
in vec2 a;out vec2 u;void main(){u=a*.5+.5;gl_Position=vec4(a,0.,1.);}`;
const HASH=`#version 300 es
precision highp float;precision highp sampler2D;in vec2 u;out vec4 o;uniform vec2 R;uniform float T;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h2(vec2 p){return vec2(h1(p),h1(p+47.3));}
//no
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*no(p);p=p*2.03+vec2(17.,9.);a*=.5;}return s;}
vec3 hot(float e,vec3 a,vec3 b,vec3 c){return mix(a*smoothstep(0.,.4,e),mix(b,c,smoothstep(.72,1.,e)),smoothstep(.3,.75,e));}
vec3 hue(float x){return clamp(abs(mod(x*6.+vec3(0.,4.,2.),6.)-3.)-1.,0.,1.);}
`;
// smooth noise, exact or read from a small picture of random numbers, which costs a phone about a tenth as much
const NOISE='float no(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}',
  QUICK='uniform sampler2D NZ;float no(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return textureLod(NZ,(i+f+.5)/256.,0.).r;}';
const FINE=HASH.replace('//no',NOISE),HEAD=HASH.replace('//no',QUICK);
// air: carried along, lifted by heat, stirred, blown apart by a hit
const AIR=FINE+`uniform sampler2D V,D,C;uniform vec2 X;uniform float dt,P;uniform vec4 B[5];
void main(){vec2 v=texture(V,u).xy,w=texture(V,u-dt*v/R).xy*exp(-dt*.55);float t=texture(D,u).r;vec2 p=vec2(u.x*R.x,(1.-u.y)*R.y);
  float l=texture(C,u-vec2(X.x,0)).x,r=texture(C,u+vec2(X.x,0)).x,b=texture(C,u-vec2(0,X.y)).x,k=texture(C,u+vec2(0,X.y)).x,c=texture(C,u).x;
  vec2 g=vec2(abs(k)-abs(b),abs(r)-abs(l));g/=length(g)+.001;w+=dt*g*c*vec2(1.,-1.)*(9.+P*5.);
  w.y+=dt*t*(980.+P*620.);
  float e=.7,n1=no(p*.016+vec2(0.,T*1.7)),n2=no((p+vec2(0.,e))*.016+vec2(0.,T*1.7)),n3=no((p+vec2(e,0.))*.016+vec2(0.,T*1.7));
  w+=dt*vec2(n2-n1,n3-n1)/e*vec2(1.,-1.)*(30000.+P*22000.)*min(1.,t*2.+.05);
  for(int i=0;i<5;i++)if(B[i].w>0.){vec4 b=B[i];vec2 d=vec2(p.x-b.x,b.y-p.y);float q=length(d)+.01;w+=d/q*exp(-q*q/(b.z*b.z*1.6))*b.w*(.55+.9*no(vec2(atan(d.y,d.x)*3.,T)));}
  o=vec4(clamp(w,-1600.,1600.),0.,1.);}`;
const CURL=HEAD+`uniform sampler2D V;uniform vec2 X;void main(){o=vec4(.5*(texture(V,u+vec2(X.x,0)).y-texture(V,u-vec2(X.x,0)).y-texture(V,u+vec2(0,X.y)).x+texture(V,u-vec2(0,X.y)).x),0.,0.,1.);}`;
const DIV=HEAD+`uniform sampler2D V;uniform vec2 X;void main(){o=vec4(.5*(texture(V,u+vec2(X.x,0)).x-texture(V,u-vec2(X.x,0)).x+texture(V,u+vec2(0,X.y)).y-texture(V,u-vec2(0,X.y)).y),0.,0.,1.);}`;
const PRE=HEAD+`uniform sampler2D V,D;uniform vec2 X;void main(){o=vec4((texture(V,u+vec2(X.x,0)).x+texture(V,u-vec2(X.x,0)).x+texture(V,u+vec2(0,X.y)).x+texture(V,u-vec2(0,X.y)).x-texture(D,u).x)*.25,0.,0.,1.);}`;
const SUB=HEAD+`uniform sampler2D V,D;uniform vec2 X;void main(){o=vec4(texture(V,u).xy-.5*vec2(texture(D,u+vec2(X.x,0)).x-texture(D,u-vec2(X.x,0)).x,texture(D,u+vec2(0,X.y)).x-texture(D,u-vec2(0,X.y)).x),0.,1.);}`;
// heat and smoke: carried by the air, cooled unevenly, fed by the gauge, the floor and explosions
const HEAT=HEAD+`uniform sampler2D V,D;uniform float dt,P,E,Q;uniform vec4 B[5],S,I,J,K;
void main(){vec2 v=texture(V,u).xy,p=vec2(u.x*R.x,(1.-u.y)*R.y);vec4 a=texture(D,u-dt*v/R);
  float n=fb(vec2(p.x*.045,p.y*.03+T*2.6));float t=a.r,s=a.g;
  float c=dt*((1.25-P*.55)*(.15+n*1.75)+t*(.5-P*.22));s+=min(t,c)*.5;t=max(0.,t-c);s*=exp(-dt*1.9);
  // the gauge: every tongue starts from a flickering gap in the bar
  if(S.w>0.){float x=clamp((p.x-S.x)/(S.y-S.x),0.,1.),d=abs(p.y-S.z),in1=smoothstep(S.x-8.,S.x+10.,p.x)*smoothstep(S.y+8.,S.y-10.,p.x);
    float full=smoothstep(I.x+8.,I.x-8.,p.x),k=no(vec2(p.x*.055,T*2.3))*.6+no(vec2(p.x*.14+9.,T*4.7))*.4;
    float g=smoothstep(15.+P*4.,4.,d)*in1*smoothstep(mix(.5,.18,full)-P*.25,mix(.8,.6,full),k)*mix(.7+P*.35,1.15,full);
    vec2 q=p-vec2(I.x,I.y);g=max(g,smoothstep(I.z,I.z*.35,length(q*vec2(1.,1.25)))*(.7+.4*no(p*.08+T*5.)));
    t=max(t,g*S.w);}
  // the arena floor
  if(Q>0.){float x=(p.x-R.x*.5)/min(R.x*.5,420.),ed=pow(min(1.,abs(x)),1.5),d=abs(p.y-E-22.+no(vec2(p.x*.05,T*2.1))*26.);
    float k=no(vec2(p.x*.03,T*1.2))*.6+no(vec2(p.x*.08+5.,T*3.1))*.4;
    t=max(t,smoothstep(32.+P*12.,6.,d)*smoothstep(.5-ed*.3-P*.16,.74-P*.1,k)*(.8+.4*ed)*Q);}
  {vec2 q=p-vec2(p.x<(K.x+K.y)*.5?K.x:K.y,K.z);t=max(t,smoothstep(1.,.3,length(q*vec2(1.,1.5))/K.w+(no(p*.15+T*7.)-.5)*.9));} // the skulls
  if(J.w>0.){t=max(t,smoothstep(J.z,J.z*.3,length(p-J.xy)+(no(p*.2+T*6.)-.5)*J.z)*J.w);}
  for(int i=0;i<5;i++)if(B[i].w>0.){vec4 b=B[i];float d=length(p-b.xy);if(d<b.z*2.)t=max(t,smoothstep(b.z,b.z*.45,d+(fb(p*.05+T*3.)-.45)*b.z*1.5)*1.05);}
  o=vec4(min(t,1.5),min(s,1.),0.,1.);}`;
const BLUR=HEAD+`uniform sampler2D V;uniform vec2 X;void main(){vec4 s=texture(V,u)*.2;for(int i=1;i<5;i++){float w=.2-float(i)*.038;s+=(texture(V,u+X*float(i)*1.5)+texture(V,u-X*float(i)*1.5))*w;}o=vec4(s.rgb*.72,1.);}`;
// the storm, in the scene's own units (400 x 800, horizon at 430). Alpha says where cloud hangs in front of the demon
const SKY=HEAD+`uniform vec4 G,Z,DS;uniform float P,W,CT,RO;uniform vec3 A,B,V0,V1,V2,V3,V4,V5;
float zig(float y,float s){return (no(vec2(y*.021,s))-.5)*74.+(abs(fract(y*.043+h1(vec2(s,3.)))-.5)-.25)*26.+(abs(fract(y*.117+s)-.5)-.25)*11.;}
// a wound in the sky: ragged lips, white heat, something moving inside
vec3 rift(vec2 g,vec2 a,vec2 b,float op,float s,vec3 k){vec2 d=b-a;float l=length(d);d/=l;vec2 q=g-a;float x=dot(q,d)/l,y=dot(q,vec2(-d.y,d.x));if(x<-.3||x>1.3)return vec3(0.);
  float e=clamp(x,0.,1.),n=(no(vec2(e*7.,s))-.5)*34.+(abs(fract(e*8.3+s)-.5)-.25)*22.,w=op*pow(max(0.,4.*e*(1.-e)),.8)*(7.+9.*no(vec2(e*17.,s+T*.4)));
  float v=length(vec2(y-n,max(0.,abs(x-.5)-.5)*l))-w,i=fb(vec2(e*9.-T*.6,(y-n)*.09+s));
  return v<0.?mix(k*.35,vec3(1.,.92,1.),smoothstep(.36,.72,i))*(1.-.25*smoothstep(-w,0.,v))+k*smoothstep(-3.,0.,v):k*(exp(-v*.42)*1.2+exp(-v*.055)*.32*op);}
void main(){vec2 p=vec2(u.x*R.x,(1.-u.y)*R.y),g=(p-G.xy)/G.z;float y=g.y,fl=Z.w;
  vec3 tint=W>.5?hue(T*.05+g.x*.0012):B,deep=W>.5?hue(T*.05+.6)*.45:A,vio=W>.5?hue(T*.07+.35):V5;
  float pw=smoothstep(.1,1.,P)*.6;vec3 low=mix(V2,mix(deep,tint,.35),pw);
  vec3 c=mix(V0,mix(V1,deep*.16,pw*.8),smoothstep(-20.,200.,y));c=mix(c,low*.62,smoothstep(140.,400.,y));c=mix(c,low*1.2+.04,smoothstep(330.,440.,y));
  if(y>560.){o=vec4(min(c,1.),0.);return;}
  // the black sun and its burning crown
  vec2 m=g-vec2(200.,150.);float r=length(m),an=atan(m.y,m.x),wn=an*3.8197; // 24 noise cells around
  float tg=no(vec2(wn+99.,r*.03-T*.9))*.6+no(vec2(wn*2.+7.+r*.03,r*.055-T*1.7))*.4,ou=max(0.,r-90.);
  vec3 cr=tint;float co=exp(-ou*(.085-.03*P)*(1.7-tg*1.5)/(.6+DS.w*.4));
  c+=mix(cr*.9,vec3(1.,.93,.86),smoothstep(.62,1.,co))*co*1.25+cr*exp(-ou*.011)*(.2+P*.16)*DS.w;
  float rk=1.-abs(2.*fb(m*.026+vec2(3.,T*.03))-1.);vec3 dc=DS.rgb*(.5+.8*rk*rk)*(1.-.45*smoothstep(40.,90.,r))+cr*smoothstep(.93-P*.1,1.,rk)*(.25+P*.9)+mix(cr,vec3(1.,.9,.8),.5)*smoothstep(86.,91.,r)*.9;c=mix(c,dc,smoothstep(91.,89.6,r));
  // rifts
  float dm=mix(.4,1.,smoothstep(24.,100.,y));
  c+=rift(g,vec2(-24.,30.),vec2(118.,214.),.42+P*.95+RO*.6,3.,vio)*dm;if(P+RO>.3)c+=rift(g,vec2(424.,52.),vec2(262.,20.),P*1.3+RO,11.,vio)*dm;if(P+RO>.6)c+=rift(g,vec2(422.,196.),vec2(296.,330.),P*1.2+RO-.4,23.,vio);
  // torn cloud, dragged round the sun; flat tones with a hard burning edge, lit from inside when lightning runs through
  float cs=0.;for(int i=0;i<2;i++){float f=float(i),th=(1.7+f*.5)*exp(-r/(150.+f*90.))+CT*(.004+f*.003),s=sin(th),k=cos(th);vec2 q=mat2(k,-s,s,k)*m*vec2(.0092,.0135)*(1.+f*.35)+f*7.3+vec2(CT*(.012+f*.02),0.);
    vec2 wp=vec2(no(q*2.3+4.),no(q*2.3+19.));float d=fb(q*1.7+wp*1.5),d2=fb(q*1.7+wp*1.5-normalize(m)*.085);
    float cv=mix(.53,.6,f)-smoothstep(90.,0.,y)*.1-smoothstep(230.,430.,y)*(.12+f*.1)+smoothstep(150.,60.,r)*.14*(1.-f*.4);
    if(i==1){vec2 fc=(g-vec2(200.,270.))/vec2(150.,125.);cv+=.3*smoothstep(1.15,.75,length(fc));}
    float a=smoothstep(cv,cv+.012,d);if(a>0.){float e=d-cv,lt=smoothstep(.0,.012,d-d2+.004-e*.05),li=smoothstep(.045,.06,d-d2);
      vec3 dk=mix(V0*.6+V3*.13,deep*.07,pw)*(1.+f*.2),md=mix(V3,deep*.42,pw),hi=mix(V4,mix(deep,tint,.65),pw);
      float nr=exp(-ou*.012);vec3 k2=mix(dk,md,lt*(.45+.55*nr+smoothstep(200.,420.,y)*.5));k2=mix(k2,hi,li*(.25+nr*.75));k2=mix(k2,mix(hi,cr+.15,nr),smoothstep(.028,.006,e)*(.3+.7*nr));
      float s1=exp(-abs(g.x-mix(Z.x,Z.y,clamp(y/400.,0.,1.)))*.011);k2+=mix(V5*.6+.4,tint+.25,.3)*fl*s1*(smoothstep(.34,.0,e)*.75+lt*.3);
      c=mix(c,k2,a);if(i==1)cs=a;}}
  // the strike itself, forked
  if(fl>.02){float yy=clamp(y/410.,0.,1.),x0=mix(Z.x,Z.y,yy)+zig(y,Z.z)*sin(yy*3.1416),d=abs(g.x-x0)*.75,v=0.;if(y<412.)v=1.7/(d+.55)+exp(-d*.13)*.5;
    for(int i=0;i<4;i++){float f=float(i),ys=50.+f*78.+40.*h1(vec2(Z.z,f)),h=y-ys;if(h>0.&&h<120.){float yb=ys/410.,sd=(h1(vec2(f,Z.z))>.5?1.:-1.),xb=mix(Z.x,Z.y,yb)+zig(ys,Z.z)*sin(yb*3.1416)+sd*h*(.5+.6*h1(vec2(f+4.,Z.z)))+zig(h*1.7,Z.z+f+5.)*min(1.,h/40.)*.6,e=abs(g.x-xb)*.7;v+=(.8/(e+.6)+exp(-e*.2)*.2)*(1.-h/120.);}}
    c+=mix(V5*.35+.65,tint+.4,.25)*v*fl;c+=mix(V4,V5,.5)*fl*.35*smoothstep(430.,60.,y);}
  o=vec4(min(c,1.),cs);}`;
// a dead dragon circling the demon's head: a ribbon that follows its own path; plates, ribs and the fire between them are drawn along it
const PATH=`uniform float DS,FL;const float LEN=2.35,SEG=120.;
vec3 way(float s){if(FL>=0.){float q=s;return vec3(-210.+q*300.,560.-q*150.+sin(q*3.1+1.)*62.,2.7+.5*sin(q));}
  return vec3(200.-(212.+11.*cos(s*4.1))*cos(s),262.-134.*sin(s)+11.*sin(s*5.5-T*1.2),.9+.24*sin(s));}`;
const DRV=`#version 300 es
precision highp float;uniform vec2 R;uniform float T;uniform vec4 G;out vec3 q;out vec2 h;${PATH}
void main(){float hd=FL>=0.?FL*4.6:DS,k=FL>=0.?.62:1.;int id=gl_VertexID;vec2 p;
  if(id<242){float t=float(id/2)/SEG,s=hd-t*LEN*k,e=.012;vec3 a=way(s),b=way(s+e);vec2 d=normalize(b.xy-a.xy),n=vec2(d.y,-d.x);
    float w=15.5*pow(1.-t,.6)*mix(.72,1.,smoothstep(0.,.16,t))*(1.+.05*sin(t*40.-T*6.))*a.z,v=(id&1)==0?1.:-1.;p=a.xy+n*w*(v>0.?1.75:1.05)*v;q=vec3(t,v>0.?1.75:-1.05,t*LEN*k*228.);h=vec2(-1.);}
  else{int c=id-242;vec2 u=vec2(c==1||c==2||c==4?1.:0.,c==2||c==4||c==5?1.:0.);vec3 a=way(hd),b=way(hd+.03);vec2 d=normalize(b.xy-a.xy),n=vec2(d.y,-d.x);float z=.35*a.z;
    p=a.xy+d*(u.x*320.-138.)*z+n*(108.-u.y*220.)*z;q=vec3(0.);h=u;}
  vec2 x=(p*G.z+G.xy)/R;gl_Position=vec4(x.x*2.-1.,1.-x.y*2.,0.,1.);}`;
const DRF=HEAD.replace('in vec2 u;','in vec3 q;in vec2 h;')+`uniform sampler2D L4;uniform vec3 A,B,C;uniform float W;uniform vec2 X;
void main(){vec3 a=A,b=B,c=C;if(W>.5){float x=T*.3+q.x*1.4;a=hue(x)*.8;b=mix(hue(x+.07),vec3(1.),.2);c=mix(hue(x+.12),vec3(1.),.65);}
  float s,al,gl=0.;if(h.x>=0.){vec4 t=texture(L4,h);if(t.a<.02)discard;al=t.a;vec3 k=t.rgb/al;s=k.r;gl=k.g;}
  else{float n=q.y,e=fwidth(n)*1.2,tl=smoothstep(1.,.84,q.x);
    if(n>1.){float f=fract(q.z/13.),hh=.75*(1.-pow(f,.7))*smoothstep(0.,.07,f)*tl;al=smoothstep(hh+e,hh-e,n-1.);s=.1+.75*smoothstep(hh-.2,hh-.05,n-1.);}
    else if(n>-.08){float f=fract(q.z/13.+n*.32);al=1.;s=mix(.2,.62,smoothstep(.2,.95,n))*(.55+.5*f);s=mix(s,1.,step(.9,f)*step(.25,n));s*=smoothstep(0.,.1,f);gl=smoothstep(.13,.02,abs(f-.03))*.5*smoothstep(.9,.0,n);s*=1.-.8*smoothstep(.9,.98,n);}
    else{float f=fract(q.z/6.5-n*n*.55),rb=smoothstep(.0,.07,f)*smoothstep(.52+n*.24,.45+n*.24,f)*smoothstep(-1.02,-.94,n);float in1=smoothstep(-1.,-.1,n);
      al=max(rb,in1*.9);s=rb*(.32+.5*smoothstep(.1,.36,f));gl=(1.-rb)*in1*(.35+.35*sin(q.z*.05-T*5.));}}
  vec3 o3=mix(a*.05,a*.42,smoothstep(.08,.42,s));o3=mix(o3,mix(b,vec3(.8,.72,.64),.62)*.85,smoothstep(.46,.8,s)*.85);o3=mix(o3,mix(c,vec3(1.,.96,.9),.4),smoothstep(.86,1.,s)*.85);o3+=mix(b,c,gl*gl)*gl*1.7;
  o=vec4(o3*al,al);}`;
const SCENE=HEAD+`uniform sampler2D D,L0,L1,L2,L3,L5,L6,N;uniform vec4 G,K,EY,GR,GH,FG,BL[8];uniform vec3 WX,LB;uniform float LF,FB,LD;uniform int BN;uniform float W,P,GL,H,HK,Z,L,E,M,BO,FLY,SL;uniform vec3 A,B,C,Q,U;uniform vec4 S;uniform vec3 RK[3];
float hc(vec2 k){return texelFetch(NZ,ivec2(k)&255,0).r;}
vec4 over(vec4 a,vec4 b){return b+a*(1.-b.a);}
vec3 ry(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(c*v.x+s*v.z,v.y,c*v.z-s*v.x);}
// the drawn land in the mood's own two tones
vec3 gd(vec3 c){float l=dot(c,vec3(.62,.28,.1))*1.5;return mix(c,(GR.rgb*1.3+GH.rgb*l*.55)*l,GR.w);}
void pal(vec2 p,out vec3 a,out vec3 b,out vec3 c){a=A;b=B;c=C;if(W>.5){float x=T*.22+p.x*.0021+p.y*.0034;a=hue(x);b=mix(hue(x+.08),vec3(1.),.2);c=mix(hue(x+.14),vec3(1.),.6);}}
float ring(float r,float R0,float w){return smoothstep(w,w*.25,abs(r-R0));}
float seg(vec2 p,vec2 a,vec2 b,float w){vec2 d=b-a,q=p-a;return smoothstep(w,w*.25,length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)));}
// a turning seal: rings with thorns, a seven-pointed star, a band of invented runes
float seal(vec2 q,float t){float r=length(q);if(r>1.16)return 0.;float a=atan(q.y,q.x),s=ring(r,1.,.022)+ring(r,.8,.014)+ring(r,.2,.014);
  float k=(a+t*.45)/6.28319*26.,i=floor(k);vec2 c=vec2(fract(k),(r-.835)/.13);if(t>0.&&c.y>0.&&c.y<1.&&c.x>.16&&c.x<.84)s+=step(.46,h1(floor(vec2((c.x-.16)*4.4,c.y*5.))+i*7.+3.));
  if(r<.8){float f=mod(a+t*.3,.8976)-.4488;for(int j=-1;j<2;j++)s+=smoothstep(.02,.004,abs(r*cos(f+float(j)*.8976)-.178));}
  k=abs(fract((a-t*.6)/6.28319*14.)-.5);s+=step(1.,r)*step(k,(1.15-r)*1.6);return min(s,1.4);}
// one stroke of a blade: a crescent that opens along its length and fades
float slash(vec2 q,float an,float z,float t){if(t<0.||t>.5)return 0.;float c=cos(an),s=sin(an);q=vec2(c*q.x+s*q.y,c*q.y-s*q.x)/z;q.y+=.72;float r=length(q),a=atan(q.x,q.y);
  float w=.085*(1.-pow(abs(a)/.95,2.))*exp(-t*5.),op=smoothstep(a+.12,a-.02,mix(-1.,1.15,min(1.,t/.07)));if(w<=0.)return 0.;return (smoothstep(w,w*.35,abs(r-1.))*1.5+exp(-abs(r-1.)/w*.8)*.6)*op;}
float bolt(vec2 p,vec2 a,vec2 b,float s){vec2 d=b-a;float l=length(d);d/=l;vec2 q=p-a;float x=dot(q,d),y=dot(q,vec2(-d.y,d.x));if(x<-8.||x>l+8.)return 0.;
  float e=smoothstep(0.,.25,x/l)*smoothstep(1.,.75,x/l),w=((fb(vec2(x*.035,s))-.47)*74.+(no(vec2(x*.17,s+3.))-.5)*13.)*(.25+e);float k=abs(y-w);return (1.5/(k+.8)+exp(-k*.12)*.28);}
void main(){vec2 p=vec2(u.x*R.x,(1.-u.y)*R.y),kp=p-K.xy;float kr=length(kp),ka=atan(kp.y,kp.x);
  vec3 a,b,c;pal(p,a,b,c);vec3 glow=texture(N,u).rgb;float gl=glow.r;
  // camera: held by hand, thrown about by every blow
  float punch=exp(-H*9.)*.06,sh=exp(-H*6.)*(HK<0.?9.:6.),e;vec3 bo=vec3(0.);vec2 mid=vec2(200.,390.),g=(p-G.xy)/G.z-mid;
  float ro=.007*sin(T*.37)+.012*exp(-H*7.)*sin(H*40.);g=(g+vec2(g.y,-g.x)*ro)*(.965-punch)+mid;
  g+=vec2(sin(T*.71)+.5*sin(T*1.93),cos(T*.93)+.5*sin(T*2.31))*(.9+P*1.6)+vec2(sin(H*71.),cos(H*57.))*sh+vec2(sin(T*67.),cos(T*59.))*LB.z;
  // every blast bends the picture along its wave front and throws light
  for(int i=0;i<BN;i++){vec4 q=BL[i];vec2 v=p-q.xy;float r=length(v),z=abs(q.z),w=q.w*820.*(.5+z*.5)+8.,k=(r-w)/(16.+30.*z),f=exp(-k*k)*exp(-q.w*3.4)*step(0.,q.w);if(q.z>0.){g-=v/(r+1.)*f*15.*z;bo+=mix(b,c,.5)*f*.55;}else bo+=b*f*.12;}
  if(gl>.01)g+=(vec2(no(p*.05+vec2(0.,T*5.)),no(p*.05+vec2(9.,T*5.)))-.5)*min(gl,.8)*5.;
  if(WX.x>0.){float k=floor(p.y/13.+T*3.);g.x+=(h1(vec2(k,floor(T*7.)))-.5)*step(.955-.02*P,h1(vec2(k,floor(T*7.)+3.)))*46.*WX.x;}
  if(HK<0.&&H<.3){float k=floor(p.y/17.+floor(H*24.)*3.7);g.x+=(h1(vec2(k,floor(H*24.)))-.5)*step(.55,h1(vec2(k,7.)))*70.*(1.-H/.3);} // a tear in the picture
  float dx=sin(T*.21)*3.,lg=HK<0.?smoothstep(1.7,.9,H)*smoothstep(.05,.2,H):0.;vec2 su=((g*G.z+G.xy)/R);
  // ruins on fire; on a wide window the outer strip of the land repeats
  float fx=g.x<0.?88.-abs(mod(-g.x,176.)-88.):g.x>400.?312.+abs(mod(g.x-400.,176.)-88.):g.x,far=1.-.78*smoothstep(10.,190.,abs(g.x-200.)-200.);
  vec2 gn=vec2(fx-dx*.4,g.y);float sc=clamp((gn.x-206.)/50.,0.,1.)*step(gn.y,266.)*step(236.,gn.y)*step(gn.x,262.),ba=smoothstep(314.,334.,gn.x)*smoothstep(377.,364.,gn.x)*smoothstep(306.,350.,gn.y)*step(gn.y,428.);
  gn.y+=(sin(gn.x*.17-T*11.)*3.6+sin(gn.x*.07-T*7.)*2.6)*sc+sin(gn.x*.09+gn.y*.03+T*6.)*5.*ba;gn.x+=sin(gn.y*.055-T*7.)*6.*ba;
  vec4 f2=textureLod(L2,gn/vec2(400.,800.),LD);vec3 col=vec3(0.),eh=vec3(0.);
  float fgn=.55+.75*no(vec2(g.x*.011+T*(.15+WX.z),g.y*.028-T*.2)),fgc=FG.w*fgn;vec3 fgk=mix(FG.rgb,mix(a,b,.3),P*.5);
  if(f2.a<.996){ // everything behind the near ground
  vec4 s0=texture(L0,vec2(su.x,1.-su.y));col=s0.rgb;
  // the demon: it breathes, throws its head back when struck, laughs when you miss
  float jw=.035+.03*sin(T*1.1)+GL*.07+P*.05+lg*(.16+.12*sin(H*21.))+(HK>0.?exp(-H*4.)*.2:0.);
  vec2 d=(g-vec2(200.,262.))/EY.w*(1.-.008*sin(T*1.1)-P*.02+(HK>0.?exp(-H*6.)*.05:0.))+vec2(dx*-.4,262.-sin(T*.83)*2.+lg*5.*sin(H*21.+1.));
  d.y-=(d.y>334.?min(d.y-334.,70.):0.)*jw/(1.+jw);
  vec4 on=textureLod(L6,vec2((d.x+260.)/520.,(d.y-4.)/480.),LD);e=max(0.,on.g-max(on.r,on.b));on.g-=e;float il=dot(on.rgb,vec3(.5,.3,.2));
  on.rgb=mix(gd(on.rgb),(a*.55+b*.5)*il*1.75,smoothstep(.1,1.,P)*.5)*(.95+LF*1.1+P*.25)+on.a*mix(FG.rgb,a,P*.5)*smoothstep(150.,430.,d.y)*(.06+FG.w*.14);
  vec2 q0=vec2(abs(d.x),d.y),qe=vec2(q0.x-74.,q0.y-248.);float ey=step(q0.y,290.)*step(160.,q0.y),fl=min(1.6,EY.z);
  vec3 he=hot(e*(ey>.5?.62+.3*fl+.12*sin(T*7.+d.x*.2):.8+.2*sin(T*5.+d.x*.08)+jw),a,b,c);
  if(ey>.5&&e>.2){vec2 k=vec2(d.x-sign(d.x)*74.,qe.y)-EY.xy;float ir=length(k*vec2(1.,.8));he=mix(he,c,smoothstep(11.,8.,ir)*.8);he*=1.-.97*smoothstep(1.,.75,length(k*vec2(.42,.095)));}
  on.rgb+=he*smoothstep(.04,.4,e)*on.a;float od=on.a*(1.-s0.a*.94);col=col*(1.-od)+on.rgb*(od/max(on.a,.001));
  vec2 qs=vec2(qe.x*.9+qe.y*.4,qe.y*.9-qe.x*-.42);eh=mix(a,b,.35)*(exp(-dot(qs,qs*vec2(.0011,.011)))*(.42+fl*.8)+exp(-abs(qs.y)*.3-abs(qs.x)*.016)*fl*.7);
  vec4 dr=texture(L3,vec2(su.x,1.-su.y));col=col*(1.-dr.a)+dr.rgb*(.95+P*.35+GL*.3);eh*=1.-dr.a*.6;
  // far off, the land blows up behind the ruins: a ball of flat tones that curls and goes out
  for(int i=0;i<BN;i++){vec4 q=BL[i];if(q.z<0.&&q.w>0.&&q.w<1.4){float z=-q.z*G.z*74.*(1.-exp(-q.w*9.))*(1.+q.w*.3);vec2 v=(p-q.xy+vec2(0.,q.w*26.))/z;float r=length(v);if(r<1.5){float n=fb(v*2.3+vec2(q.x,-q.w*1.6)),k=r+(n-.5)*.95,h=1.05-q.w/1.2-r*.5+(n-.5)*.9,al=smoothstep(1.,.97,k)*smoothstep(1.35,.9,q.w);
      vec3 f=mix(vec3(.04,.025,.04),a*.7,step(.2,h));f=mix(f,b,step(.47,h));f=mix(f,mix(c,vec3(1.),.4),step(.76,h));col=mix(col,f,al);}bo+=mix(a,b,.6)*exp(-r*r*.9)*exp(-q.w*3.6)*.55*min(1.,q.w*20.);}}
  col+=fgk*exp(-abs(g.y-428.)*.021)*fgc*(1.+P*.5+GL*.4+LF*.8); // smoke lit by the burning land
  vec2 fu=vec2(fx+dx*.5,g.y);fu.x+=(no(vec2(fu.x*.12,g.y*.07+T*3.))-.5)*5.*smoothstep(432.,330.,g.y);
  vec4 f1=textureLod(L1,fu/vec2(400.,800.),LD);e=max(0.,f1.g-max(f1.r,f1.b));f1.g-=e;if(e>.01)f1.rgb+=hot(e*(.85+.35*no(vec2(fx*.1,T*6.))),a,b,c);f1.rgb*=far;
  f1.rgb+=(gd(f1.rgb)-f1.rgb)*(1.-min(1.,e*3.));col=col*(1.-f1.a)+f1.rgb*(1.+a*gl*1.2+LF*.6);eh*=1.-f1.a*.8;
  col+=mix(a,b,.6)*exp(-dot(g-vec2(202.,262.),(g-vec2(202.,262.))*vec2(1.,.55))*.0021)*(.34+GL*.25+fl*.2); // light behind the swordsman
  }else for(int i=0;i<BN;i++){vec4 q=BL[i];if(q.z<0.&&q.w>0.&&q.w<1.4){vec2 v=(p-q.xy+vec2(0.,q.w*26.))/(-q.z*G.z*74.*(1.-exp(-q.w*9.))*(1.+q.w*.3));float r2=dot(v,v);if(r2<9.)bo+=mix(a,b,.6)*exp(-r2*.9)*exp(-q.w*3.6)*.55*min(1.,q.w*20.);}}
  // the near ground; the scarf and the war banner whip about
  e=max(0.,f2.g-max(f2.r,f2.b));f2.g-=e;f2.rgb=gd(f2.rgb);{float gs=dot(g,vec2(.8,.6))-mod(T*300.,2400.)+500.;f2.rgb*=1.+WX.y*5.*exp(-gs*gs*.0012);}float bst=exp(-H*3.4),cl=exp(-abs(length((g-vec2(200.,541.))*vec2(1.,2.))-(H<2.?H*620.:mod(T*70.,520.)))*.02);
  if(g.y>432.){ // black glass: the ground mirrors the storm
    float my=432.-(g.y-432.)*.75,rp=(no(vec2(g.x*.09,g.y*.5-T*.8))-.5)*7.*(g.y-432.)/140.;vec2 mu=(vec2(g.x+rp*3.,my+rp)*G.z+G.xy)/R;
    vec3 rf=texture(L0,vec2(mu.x,1.-clamp(mu.y,0.,1.))).rgb;f2.rgb+=rf*f2.a*.3*smoothstep(760.,436.,g.y);
    float w=.08+P*.5+GL*.2+bst*.22+cl*(.06+P*.12);e=e>.93?.78+P*.4+GL*.2:(.8+P*.4)*smoothstep(.93-w,1.02-w*.55,e)*(.7+.3*cl)+e*(.1+P*.22+GL*.25+cl*.12);}
  f2.rgb*=far;e*=.35+.65*far;col=col*(1.-f2.a)+f2.rgb*(1.+b*gl*2.2+LF*.8)+f2.a*a*gl*.1;if(e>.01)col+=hot(e*(.88+.2*no(vec2(fx*.05,g.y*.05+T*2.))),a,b,c)*(1.+GL*.5)*f2.a;eh*=1.-f2.a;
  col+=fgk*fgc*fgc*.16*smoothstep(180.,520.,g.y); // haze in front too
  if(FLY>.5){vec4 d5=texture(L5,u);col=col*(1.-d5.a)+d5.rgb*1.15;}
  // burning rock falls once the fire is high
  if(P>.35)for(int i=0;i<3;i++){float t=RK[i].z;const vec2 d=vec2(-.38723,.92198);vec2 q=p-RK[i].xy;float ac=abs(dot(q,vec2(-d.y,d.x)));if(ac>12.)continue;float al=-dot(q,d);
    col+=(mix(b,c,.5)*step(0.,al)*exp(-al*.014)*smoothstep(5.,.2,ac*(1.+al*.01))+c*smoothstep(8.,2.,length(q)))*smoothstep(1.,.6,t)*(P-.15)*1.4*(1.-f2.a);}
  float dead=HK<0.?exp(-max(H-.5,0.)*2.2)*smoothstep(0.,.05,H):0.;col=mix(col,vec3(dot(col,vec3(.5,.4,.2)))*vec3(.62,.6,.72),dead*.8);
  col=min(col,1.);col=mix(col,col*col*(3.-2.*col),.45)+eh*(HK<0.&&H<2.?1.+lg:1.);{vec2 v=(p-LB.xy)/(R.y*.42);float k=FB*exp(-dot(v,v));col+=(col*2.6+.1)*mix(b,c,.4)*k;}col*=mix(.62,1.-P*.22,M);
  // impact frame: two beats of harsh ink when a new flame lights
  if(Z<.09){float v=dot(col,vec3(.4,.5,.2));v=smoothstep(.16,.2,v);if(Z>.045)v=1.-v;col=mix(vec3(v),mix(a,c,v),.25);}
  vec4 o4=vec4(col,1.);vec3 ad=vec3(0.);
  float burst=exp(-H*3.4),ry0=HK>0.?P*.2+burst*.75:burst,ray=ry0<.004?0.:pow(.5+.5*sin(ka*13.+T*.6+sin(ka*5.)*.8),5.)*smoothstep(R.x*1.1,30.,kr)*smoothstep(10.,80.,kr);
  vec3 rc=W>.5?hue(ka*.32+T*.2):b;ad+=(HK>0.?rc*(P*.2+burst*.75):vec3(.1,.12,.4)*burst)*ray;
  if(H<2.){float rr=abs(kr-30.-H*1050.);ad+=(HK>0.?mix(rc,vec3(1.),.5):vec3(.3,.4,.9))*exp(-rr*rr/(50.+H*4200.))*exp(-H*5.);}
  if(K.w>.01&&L>0.&&L<3.){float s=0.;for(int i=0;i<3;i++){float t=L-float(i)*.16;if(t>0.){float d=kr-K.z*.9-t*210.;s+=exp(-d*d/(22.+t*110.))*exp(-t*3.4);}}ad+=mix(Q,vec3(1.),.35)*s*.8*K.w;}
  // the seal under the crystal, and a second one standing behind it at the higher flames
  if(M>.5){float up=K.w*.75+.25;vec2 q=(p-vec2(K.x,K.y+K.z*1.62))/(K.z*vec2(1.62,.43)*(.92+.08*GL));ad+=mix(Q,vec3(1.),.25)*seal(q,T*(1.+P*2.))*(.42+GL*.75+burst*.8)*up;ad+=Q*exp(-dot(q,q)*1.5)*(.1+GL*.25)*up;
    if(P>.3)ad+=mix(Q,vec3(1.),.2)*seal(kp/(K.z*1.72),-T*.8)*(.16+GL*.4+burst*.5)*(.4+P*.6);}
  col=o4.rgb+ad+bo;
  // fire: hot gas gives light, thick parts hide what is behind
  vec4 h=texture(D,u);float t=max(0.,h.r-.02);if(t+h.g>.002){float n1=0.,n2=0.;if(t>0.){n1=fb(vec2(p.x*.07,p.y*.034+T*3.2))-.5;n2=fb(vec2(p.x*.17+4.,p.y*.07+T*5.5))-.5;}
  t*=1.+n1*.9*(1.-.3*t)+n2*.6*t;t=max(0.,t)*1.32;t=t/(1.+t*t*.2);
  float sm=h.g*(1.-smoothstep(0.,.3,t));col=mix(col,mix(vec3(.05,.035,.06),a*.2,.3),clamp(sm*1.5,0.,.62));
  col*=1.-clamp(t*1.5,0.,.86);
  vec3 fi=a*pow(t,1.15)*1.3+b*pow(t,2.1)*1.3+c*pow(t,4.6)*1.1;fi=fi/(1.+max(max(fi.r,fi.g),fi.b)*.1);col+=fi;}
  col+=a*gl*.55+b*gl*gl*.3;
  // sparks riding the heat
  if(M>0.)for(int i=0;i<3;i++){float f=float(i);vec2 q=p/(44.+22.*f);q.y+=T*(1.+.7*f);q.x+=sin(T*.9+f*2.+q.y*.9)*.3;vec2 k=floor(q);if(hc(k+3.)<.82-P*.4)continue;float r=hc(k+f*31.);
    vec2 d=fract(q)-.5-(vec2(r,hc(k+9.))-.5)*.7;float e=smoothstep(.05,.0,length(d*vec2(1.5,.75)));col+=mix(b,c,r)*e*(.5+.5*sin(T*9.+r*40.))*(.35+P+gl*2.)*M;}
  if(SL>0.&&H<.6){vec2 q=kp+vec2(0.,K.z*.5);float z=min(R.x,560.)*.9,s=slash(q,-.55,z,H);{vec2 k=vec2(.852*q.x-.523*q.y,.852*q.y+.523*q.x);float w=30.*(1.-H/.6)*(.4+fb(vec2(k.x*.012+3.,k.y*.16)));col*=1.-.92*smoothstep(w,w-5.,abs(k.y+34.+k.x*k.x*.0011))*smoothstep(.38,.5,fb(vec2(k.x*.01,k.y*.3))+.25);} // brushed ink first, then steel
    if(SL>1.)s+=slash(q,2.35,z*1.05,H-.07);if(SL>2.)s+=slash(q,1.2,z*1.2,H-.13);col+=mix(c,vec3(1.),.55)*s+b*s*.6;}
  // lightning at the higher flames
  if(BO>0.){float k=floor(T*2.6),on=exp(-fract(T*2.6)*2.6)*step(.3-BO*.12,h1(vec2(k,2.)));if(on>.02){float s=k*7.31+floor(fract(T*2.6)*4.)*.013;vec2 e1=vec2(mix(S.x,S.y,h1(vec2(k,4.))),S.z+8.);
      float v=bolt(p,e1,K.xy+vec2((h1(vec2(k,5.))-.5)*K.z,-K.z*(1.-K.w*.2)),s);
      if(BO>1.)v+=bolt(p,vec2(h1(vec2(k,6.))>.5?-10.:R.x+10.,E-R.y*.3*h1(vec2(k,8.))),K.xy+vec2(0.,K.z*.6),s+50.);
      col+=mix(b,vec3(1.),.45)*v*on*1.15;}}
  if(Z<.6){float q0=floor((ka+3.1416)*26.),r0=mix(.4,.8,h1(vec2(q0,floor(T*18.)))),w=abs(fract((ka+3.1416)*26.)-.5);vec2 q=kp/vec2(R.x*.62,R.y*.55);float r=length(q);
    float l=step(.35,h1(vec2(q0,7.)))*smoothstep(r0,r0+.5,r)*smoothstep(.42,.1,w)*(1.-Z/.6);col=mix(col,mix(vec3(1.),c,.35),l);}
  // the crystal: a cut gem traced exactly, facet by facet
  if(K.w>.01){float z=K.z*(.55+.45*K.w);vec2 q=kp/z;q.y=-q.y-sin(T*1.6)*.05;
    col+=Q*exp(-dot(q,q)*1.25)*(.22+GL*.8)*K.w;vec2 fl=(p-vec2(K.x,K.y+K.z*1.62))/vec2(K.z*.95,K.z*.16);col+=Q*exp(-dot(fl,fl))*(.4+GL*.7)*K.w;
    if(abs(q.x)<.75&&abs(q.y)<1.4){float an=T*.85;vec3 ro=ry(vec3(0.,.55,-5.),an),rd=ry(normalize(vec3(q.x,q.y-.539,5.)),an);
      float tn=-1e3,t2=-1e3,tf=1e3;vec3 nn=vec3(0.),nf=vec3(0.);
      for(int i=0;i<6;i++){float ai=float(i)*1.0472;vec3 cc=vec3(cos(ai),0.,sin(ai));for(int j=0;j<3;j++){vec3 n=cc;float d=.52;if(j>0){float s=j==1?1.:-1.;n=normalize(vec3(cc.x*.95,s*.5,cc.z*.95));d=abs(n.y)*1.27;}
          float dn=dot(n,rd),tt=(d-dot(n,ro))/dn;if(dn<0.){if(tt>tn){t2=tn;tn=tt;nn=n;}else t2=max(t2,tt);}else if(tt<tf){tf=tt;nf=n;}}}
      if(tn<tf){vec3 wn=ry(nn,-an),wf=ry(nf,-an),wd=ry(rd,-an),l=normalize(vec3(-.5,.75,-.6)),r=reflect(wd,wn),r2=refract(wd,wn,.75);
        float fr=pow(1.-abs(dot(wd,wn)),2.),sp=pow(max(dot(r,l),0.),18.),fa=abs(fract(dot(nf,vec3(1.7,2.3,.9))+T*.12)-.5)*2.;
        vec2 bu=clamp((p+r2.xy*vec2(1.,-1.)*K.z*1.1)/R,0.,1.);vec3 bg=texture(L0,vec2(bu.x,1.-bu.y)).rgb; // the sky bends through it
        vec3 k=U*(.3+.5*max(dot(wn,l),0.))+bg*.4*Q+Q*fa*.5+mix(Q,vec3(1.),.7)*(fr*.7+pow(max(dot(wf,-l),0.),3.)*.8)+vec3(1.)*sp*1.1;
        k+=vec3(1.)*smoothstep(.055,.0,tn-t2)*.6;k*=.72+GL*.75;k+=b*gl*.5;float e=smoothstep(0.,.05,tf-tn);col=mix(col,k,.96*e*K.w);}}}
  // vignette and a touch of film grain
  col*=mix(1.,smoothstep(20.,112.,p.y)*.5+.5,M);vec2 vg=u-.5;col*=1.-dot(vg,vg)*.85;col+=(h1(p+fract(T))-.5)*.02;
  o=vec4(col,1.);}`;
// sparks, coins, crystal shards, ash, embers and floating rock: the chip moves them, the page only launches them
const PV=`attribute vec4 a;attribute vec4 b;attribute vec4 c;uniform vec2 R;uniform float T,D;varying vec3 vc;varying vec4 vi;
void main(){float t=T-b.x,k=b.w;vec2 p,v;float f=1.;
  if(k>4.5&&k<5.5){float y=fract(a.y+a.w*T);p=vec2(a.x*R.x+sin(T*.6+c.w*20.)*7.,R.y*(.8-y*.6));v=vec2(1.,0.);f=sin(y*3.14);}
  else if(k>2.5){p=vec2(mod(a.x+a.z*(T+1.6*sin(T*.45))+sin(T*1.7+c.w*9.)*20.,R.x+60.)-30.,mod(a.y+a.w*T,R.y+60.)-30.);v=vec2(a.z,a.w);}
  else{float g=k<.5?420.:k<1.5?1250.:900.,q=k<.5?3.4:k<1.5?.7:1.6;float e=exp(-q*t);p=a.xy+a.zw*(1.-e)/q+vec2(0.,.5*g*t*t);v=a.zw*e+vec2(0.,g*t);f=1.-t/b.y;}
  vi=vec4(normalize(v+vec2(.001,0.)),k,T*(4.+6.*fract(c.w*7.))+c.w*40.);vc=c.rgb*(k<.5?min(1.,f*1.6):1.);
  float s=b.z*(k<.5?1.:min(1.,f*4.));if(t<0.||f<0.)s=0.;
  gl_Position=s<=0.?vec4(3.,3.,0.,1.):vec4(p.x/R.x*2.-1.,1.-p.y/R.y*2.,0.,1.);gl_PointSize=s*D;}`;
const PF=`precision mediump float;varying vec3 vc;varying vec4 vi;uniform vec3 F;
void main(){vec2 p=gl_PointCoord*2.-1.;
  if(vi.z<.5){vec2 q=vec2(dot(p,vi.xy),dot(p,vec2(-vi.y,vi.x))*7.);float e=max(0.,1.-length(q));gl_FragColor=vec4(mix(vc,vec3(1.),e*.7)*e*e*1.7,0.);}
  else if(vi.z<1.5){float s=cos(vi.w),w=max(.12,abs(s));vec2 q=vec2(p.x/w,p.y);float r=length(q);if(r>.92)discard;
    vec3 g=mix(vec3(.55,.28,.02),vec3(1.,.86,.3),smoothstep(-.9,.7,-p.y+p.x*.5*sign(s)));g=mix(g,vec3(1.,.97,.75),smoothstep(.16,.0,abs(r-.66))*.7);
    float sq=max(abs(q.x),abs(q.y));if(sq<.24)g=vec3(.25,.1,.02);if(r>.8)g*=.35;gl_FragColor=vec4(g,1.);}
  else if(vi.z<2.2){float c=cos(vi.w),s=sin(vi.w);vec2 q=mat2(c,-s,s,c)*p;float d=max(-q.y-.45,abs(q.x)*1.9+q.y*.75-.45);if(d>0.)discard;
    vec3 g=mix(vc,vec3(1.),q.x>0.?.65:.1);float m=.9;gl_FragColor=vec4(g*m,m);}
  else if(vi.z>5.5){
    if(vi.z<6.5){vec2 q=vec2(dot(p,vi.xy),dot(p,vec2(-vi.y,vi.x)));float e=smoothstep(.034,.0,abs(q.y))*smoothstep(1.,.2,abs(q.x));gl_FragColor=vec4(vc*e*.62,0.);} // rain, driven dust
    else if(vi.z<7.5){float e=max(0.,1.-length(p));gl_FragColor=vec4(vc*(e*e*.55+smoothstep(.75,.95,e)*.6),0.);} // spores, snow
    else{float c=cos(vi.w*.4),s=sin(vi.w*.4);vec2 q=mat2(c,-s,s,c)*p;float w=.34*abs(cos(vi.w*.27))+.05,d=abs(q.x)/w+abs(q.y+.15*q.x);if(d>1.)discard;gl_FragColor=vec4(mix(vc*.45,mix(vc,vec3(1.),.6),step(0.,q.x)+smoothstep(.93,1.,cos(vi.w*.27))),1.);}} // blades of ice, blossom, glass
  else if(vi.z>2.5&&vi.z<3.5){float c=cos(vi.w*.35),s=sin(vi.w*.35);vec2 q=mat2(c,-s,s,c)*p;q.x/=.35+.5*abs(cos(vi.w*.5));float r=max(abs(q.x)*.9+q.y*.5,max(-q.y+q.x*.3,q.y*.8-q.x*.5));if(r>.62)discard;
    gl_FragColor=vec4(mix(vc,F,smoothstep(.45,.62,r)*step(.0,q.x)*.7),1.)*.92;} // ash, still burning along one edge
  else if(vi.z>3.5&&vi.z<4.5){vec2 q=vec2(dot(p,vi.xy),dot(p,vec2(-vi.y,vi.x))*2.4);float e=max(0.,1.-length(q));gl_FragColor=vec4(mix(F,vec3(1.),e*.8)*e*e*(1.6+.7*sin(vi.w*2.)),0.);}
  else{float d=-1.,h=0.,w=vi.w*(vi.z<2.5?.5:.03);vec3 n;for(int i=0;i<7;i++){float f=float(i),t=f*.8976+w+sin(f*5.1+vc.x*40.)*.35,x=p.x*cos(t)+p.y*sin(t)-.66-.2*sin(f*2.3+vc.x*90.);if(x>d){h=d;d=x;n=vec3(cos(t),sin(t),f);}else h=max(h,x);}
    if(d>0.)discard;float fc=dot(p,vec2(.3,-.95)),up=smoothstep(-.1,.0,fc-.12-.3*sin(p.x*5.+vc.x*50.)),rm=smoothstep(-.16,-.06,d)*step(.2,-n.y),un=smoothstep(-.3,-.02,d)*smoothstep(.1,.8,n.y);
    vec3 g=mix(vec3(.03,.012,.03),vec3(.17,.06,.09),up);g=mix(g,vec3(.6,.2,.2),rm*.8);g+=F*un;float ck=abs(p.x*.7+p.y*.5+.07*sin(p.y*9.+vc.x*30.)-.1);g+=F*smoothstep(.045,.0,ck)*smoothstep(.2,-.3,p.y-.4*p.x-.2)*step(d,-.1);gl_FragColor=vec4(g,1.);}
}`;
function kit(cv,type,opt){
  const g=cv.getContext(type,{premultipliedAlpha:true,antialias:false,depth:false,powerPreference:'high-performance',...opt});if(!g)throw new Error('no '+type);
  const prog=(v,f)=>{const p=g.createProgram();for(const [t,s] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);g.attachShader(p,x)}
    g.bindAttribLocation(p,0,'a');g.linkProgram(p);return{p,u:null}};
  const fin=r=>{const p=r.p;if(!g.getProgramParameter(p,g.LINK_STATUS))throw new Error((g.getProgramInfoLog(p)||'')+(g.getShaderInfoLog(g.getAttachedShaders(p)[1])||'shader'));
    const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const a=g.getActiveUniform(p,i);u[a.name.replace('[0]','')]=g.getUniformLocation(p,a.name)}if(u.NZ){g.useProgram(p);g.uniform1i(u.NZ,12)}r.u=u};
  const par=g.getExtension('KHR_parallel_shader_compile'),ready=r=>!par||g.getProgramParameter(r.p,par.COMPLETION_STATUS_KHR);
  g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);return{g,prog,fin,ready,cv};
}
const MAXP=480,STR=12;
function points(k){
  const g=k.g,pr=k.prog(PV,PF),buf=g.createBuffer(),data=new Float32Array(MAXP*STR);g.bindBuffer(g.ARRAY_BUFFER,buf);g.bufferData(g.ARRAY_BUFFER,data,g.DYNAMIC_DRAW);let at3=null;
  return{pr,data,at:0,end:0,sync(){g.bindBuffer(g.ARRAY_BUFFER,buf);g.bufferSubData(g.ARRAY_BUFFER,0,data)},
    draw(w,h,d,t,n=MAXP,at=0,F=[1,.5,.2]){g.useProgram(pr.p);g.enable(g.BLEND);g.bindBuffer(g.ARRAY_BUFFER,buf);const ls=at3||(at3=['a','b','c'].map(n=>g.getAttribLocation(pr.p,n)));ls.forEach((l,i)=>{g.enableVertexAttribArray(l);g.vertexAttribPointer(l,4,g.FLOAT,false,STR*4,i*16)});
      g.uniform2f(pr.u.R,w,h);g.uniform1f(pr.u.T,t);g.uniform1f(pr.u.D,d);g.uniform3fv(pr.u.F,F);g.drawArrays(g.POINTS,at,n);ls.forEach(l=>l&&g.disableVertexAttribArray(l));g.disable(g.BLEND)}};
}
let back=null,front=null,petals=null,parts=null,quad=null,PR=null,TX=null,raf=0,skyN=0,simT=0,VW=innerWidth,VH=innerHeight;
// Six qualities: sharpness of the scene, steps of the air, how often the sky is painted, sharpness of the sparks, pictures a second in play.
// Every device starts with the best. The game steps down only when the device can't keep up, and remembers that until the next day
const LADDER=[[1.35,12,4,2,75],[1.35,12,4,2,60],[1.15,12,4,2,60],[.95,10,4,1.5,60],[.7,6,4,1.5,60],[.7,6,4,1.5,30]],DAY=Math.floor(Date.now()/864e5);
let scale=1,iters=12,skyE=4,ptS=2,fps=60,lad=0,refresh=17,lastF=0,lastD=0,seen=0,late=0,bad=0,lag=0,beat=0,gaps=[];
function quality(n,keep){lad=Math.max(0,Math.min(5,n));[scale,iters,skyE,ptS,fps]=LADDER[lad];scale=Math.min(scale,devicePixelRatio||1);seen=late=bad=lag=0;if(keep)try{localStorage.setItem('chords1fx',JSON.stringify([lad,DAY,2]))}catch(e){}}
{let n=0;try{const[l,d,v]=JSON.parse(localStorage.getItem('chords1fx'))||[];if(v===2&&l>n)n=d===DAY?l:l-1}catch(e){}quality(n)}
const T0=now(),clk=()=>now()-T0;
// a pair of images that take turns being read and written
function target(w,h,half,two){
  const g=back.g,one=()=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);
    g.texImage2D(g.TEXTURE_2D,0,half?g.RGBA16F:g.RGBA8,w,h,0,g.RGBA,half?g.HALF_FLOAT:g.UNSIGNED_BYTE,null);
    for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);
    const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);
    if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw new Error('no float targets');g.viewport(0,0,w,h);g.clearColor(0,0,0,1);g.clear(g.COLOR_BUFFER_BIT);return{t,f}};
  return{w,h,a:one(),b:two?one():null,swap(){const x=this.a;this.a=this.b;this.b=x},free(){for(const x of [this.a,this.b])if(x){g.deleteTexture(x.t);g.deleteFramebuffer(x.f)}}};
}
function targets(){
  const W=VW,H=VH;if(TX&&TX.W===W&&TX.H===H)return;if(TX)for(const k of ['V','D','C','I','P','N','M','S','G','F'])TX[k].free();
  const c=Math.max(3.4,Math.sqrt(W*H/26000)),w=Math.ceil(W/c),h=Math.ceil(H/c),s=Math.min(1,900/Math.max(W,H));
  TX={W,H,V:target(w,h,1,1),C:target(w,h,1),I:target(w,h,1),P:target(w,h,1,1),D:target(w*2,h*2,1,1),N:target(w>>1,h>>1,1),M:target(w>>1,h>>1,1),S:target(Math.round(W*s*.86),Math.round(H*s*.86),0),G:target(Math.round(W*s*1.1),Math.round(H*s*1.1),0),F:target(Math.round(W*s*.7),Math.round(H*s*.7),0)};skyN=0;
}
// run one shader into a target (or the screen) with named values and images
function pass(name,to,vals,tex){
  const g=back.g,{p,u}=PR[name];g.useProgram(p);g.bindFramebuffer(g.FRAMEBUFFER,to?to.f:null);
  g.bindBuffer(g.ARRAY_BUFFER,quad);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
  for(const k in vals)if(u[k]!==undefined){const v=vals[k];k==='RK'?g.uniform3fv(u[k],v):v.length?g['uniform'+Math.min(4,v.length)+'fv'](u[k],v):k==='BN'?g.uniform1i(u[k],v):g.uniform1f(u[k],v)}
  let i=0;for(const k in tex)if(u[k]!==undefined){g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,tex[k]);g.uniform1i(u[k],i++)}
  g.drawArrays(g.TRIANGLES,0,3);
}
// where the dragon's mouth is, in scene units (the same path as in its shader)
const maw=s=>[200-(212+11*Math.cos(s*4.1))*Math.cos(s),262-134*Math.sin(s)+11*Math.sin(s*5.5-(clk()%900)*1.2),.9+.24*Math.sin(s)];
function serpent(to,G,t,W,fl){
  const g=back.g,{p,u}=PR.DR,[A,B,C]=tier()&&FX.box.play?FX.col:[BONE,hu(13),mix3(hu(13),[1,1,1],.7)];g.useProgram(p);g.bindFramebuffer(g.FRAMEBUFFER,to.a.f);g.viewport(0,0,to.w,to.h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);
  g.enable(g.BLEND);g.disableVertexAttribArray(0);const f=(k,v)=>u[k]!==undefined&&(Array.isArray(v)?g['uniform'+v.length+'fv'](u[k],v):g.uniform1f(u[k],v));
  f('R',[FX.box.W,FX.box.H]);f('T',t);f('G',G);f('DS',FX.ds);f('FL',fl);f('A',A);f('B',B);f('C',C);f('W',W);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,layers[2]);g.uniform1i(u.L4,0);
  g.drawArrays(g.TRIANGLE_STRIP,0,242);g.drawArrays(g.TRIANGLES,242,6);g.disable(g.BLEND);
}
const BLOOD=['#a80014','#ff2a26','#ffb9a0'].map(rgb),BONE=rgb('#3b3444');
// the mood now showing: 14 colours, then the numbers; it slides to the next one in 0.6 s
let md=MOOD[0].slice(),mf=md,mt=0,mi=1,mk=1,ma=0,m0=0;const hu=i=>[md[i*3],md[i*3+1],md[i*3+2]],nu=i=>md[42+i];
function mood(n){
  const v=Math.max(0,Math.min(9,(FX.vibe|0)+1));if(v!==mt){mf=md.slice();mt=v;m0=n;mk=calm||!FX.seenMood?1:0;if(mk){md=MOOD[v].slice();air(v)}}
  FX.seenMood=1;
  if(mk<1){mk=Math.min(1,(n-m0)/.6);const e=mk*mk*(3-2*mk),t=MOOD[v];for(let i=0;i<md.length;i++)md[i]=mf[i]+(t[i]-mf[i])*e;if(mk>=.5&&ma!==v)air(v);skyN=skyN%skyE>1?0:skyN}
}
function air(v){ // refill the air with what this mood carries
  ma=v;const L=AIRS[v].flatMap(r=>Array(r[1]).fill(r));
  for(let i=0;i<200;i++){const r=L[i*7%10],c=rgb(r[8]);petals.data.set([rnd(0,1500),rnd(0,1500),rnd(r[2],r[3]),rnd(r[4],r[5]),0,1,rnd(r[6],r[7]),r[0],...c,Math.random()],i*STR)}petals.sync();
}
const layers=[null,null,null,null],BOX={oni:['-60 4 520 480',1040,960]};
function layer(i,id){ // the drawn scenery becomes an image the chip can light and bend
  if(id==='head')return image(i,$('dhead').innerHTML.trim());
  const s=$('arena').cloneNode(true);s.removeAttribute('id');const[v,w,h]=BOX[id]||[0,800,1600];if(v)s.setAttribute('viewBox',v);s.setAttribute('width',w);s.setAttribute('height',h);
  for(const n of [...s.children])if(n.tagName!=='defs'&&n.getAttribute('data-l')!==id)n.remove();
  image(i,new XMLSerializer().serializeToString(s).replace(/#f31/g,'#0f0')); // the glowing parts, in the colour the shader looks for
}
function image(i,xml){
  const g=back.g,t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));layers[i]=t;
  const im=new Image();im.onload=()=>{if(!back)return;g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    g.generateMipmap(g.TEXTURE_2D);for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);im.ready=1;layers.ok=(layers.ok||0)+1;wake()};
  im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(xml);
}
function start(b,f,P,A,B){
  if(b.g.isContextLost()||f.g.isContextLost())return flat();back=b;front=f;PR=P;petals=A;parts=B;const g=b.g;
  {const n=new Float32Array(65536).map(Math.random),t=g.createTexture();g.activeTexture(g.TEXTURE0+12);g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.R16F,256,256,0,g.RED,g.FLOAT,n);
    for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.REPEAT],[g.TEXTURE_WRAP_T,g.REPEAT]])g.texParameteri(g.TEXTURE_2D,k,v);g.activeTexture(g.TEXTURE0)}
  quad=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,quad);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
  targets();['far','near','head','oni'].forEach((n,i)=>setTimeout(()=>{if(back)layer(i,n)},i*40));
  air(0);
  for(let i=0;i<18;i++)petals.data.set([i%2?rnd(-.02,.2):rnd(.8,1.02),i/18,0,rnd(.016,.04),0,1,i<6?rnd(26,46):rnd(12,30),5,Math.random(),0,0,Math.random()],(200+i)*STR);
  petals.sync();for(const k of ['pointerdown','pointermove'])addEventListener(k,e=>{FX.look=[e.clientX,e.clientY];FX.seen=now()},{passive:true}); // it watches your hand
  wake();
}
function boot(){
  try{
    const b=kit($('gl'),'webgl2',{alpha:false}),g=b.g;if(!g.getExtension('EXT_color_buffer_float')&&!g.getExtension('EXT_color_buffer_half_float'))throw new Error('no float targets');
    const f=kit($('pt'),'webgl',{alpha:true});f.g.enable(f.g.BLEND);
    const P={};for(const [k,s] of Object.entries({AIR,CURL,DIV,PRE,SUB,HEAT,BLUR,SKY,SCENE}))P[k]=b.prog(VS,s);P.DR=b.prog(DRV,DRF);
    const A=points(b),B=points(f),all=[...Object.values(P).map(r=>[b,r]),[b,A.pr],[f,B.pr]];g.flush();f.g.flush();
    // the chip's compiler works on the side; look in now and then, and take over one program at a time
    const wait=()=>{try{const k=all.findIndex(([c,r])=>c.ready(r));if(k<0)return setTimeout(wait,25);const[c,r]=all.splice(k,1)[0];c.fin(r);if(all.length)return setTimeout(wait,0);start(b,f,P,A,B)}catch(e){FX.why=String(e);flat()}};wait();
    for(const c of ['gl','pt'])$(c).addEventListener('webglcontextlost',e=>{e.preventDefault();flat()});
  }catch(e){FX.why=String(e);flat()}
}
// with no graphics chip the drawn scene is simply turned to the mood's hue
const HUE=['','hue-rotate(222deg)','hue-rotate(18deg) saturate(1.2)','hue-rotate(278deg)','hue-rotate(108deg)','hue-rotate(-28deg) saturate(1.3)','hue-rotate(42deg)','brightness(.85) contrast(1.15)','hue-rotate(186deg) saturate(.8)','saturate(.25) contrast(1.2)'];
let vibe=-1;const paint=()=>{if(!back&&FX.off)$('arena').style.filter=HUE[vibe+1]||''};
Object.defineProperty(FX,'vibe',{get:()=>vibe,set(x){vibe=x;paint()}});
function flat(){back=front=null;FX.off=1;paint();document.documentElement.classList.remove('gl');document.documentElement.classList.add('nogl')} // no graphics support: the drawn scene stays, without the moving effects
function launch(n,make){
  if(!front||calm)return;const t=clk();
  for(let i=0;i<n;i++){const p=make(i);// x y vx vy delay life size type r g b
    parts.data.set([p[0],p[1],p[2],p[3],t+p[4],p[5],p[6],p[7],p[8],p[9],p[10],Math.random()],parts.at*STR);parts.at=(parts.at+1)%MAXP;parts.end=Math.max(parts.end,t+p[4]+p[5])}
  parts.sync();$('pt').hidden=false;wake();
}
// An explosion anywhere on the screen, size 0.5 to 2: a fireball in the simulation, light on the land, a wave that bends the picture, sparks and rock.
// far=true puts it behind the ruins. Up to eight live at once; one light over the whole scene at most every 0.42 s, lightning included.
function blast(x,y,z=1,far){
  if(!back||calm)return;const n=now();FX.bl=FX.bl.filter(o=>n-o.t<1.4).slice(-7);
  FX.bl.push({t:n,x,y,z:far?-z:z,b:far?[0,0,1,0,0]:[x,y,16+17*z,.07,750+520*z]});wake();if(far)return;
  if(n-FX.lum>.42){FX.lit=FX.lum=n;FX.lx=[x,y,z]}
  const c=tier()?FX.col[1]:FX.heat||BLOOD[1];FX.shake=Math.min(9,FX.shake+3*z);
  launch(Math.round(12+12*z),()=>{const a=rnd(0,6.28),v=rnd(250,900)*(.6+z*.5);return[x,y,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.6),rnd(20,50),0,...c]});
  launch(Math.round(4+7*z),()=>{const a=rnd(-2.8,-.34),v=rnd(260,760)*(.6+z*.5);return[x+rnd(-20,20),y,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.8,1.4),rnd(10,26)*(.7+z*.4),2.3,Math.random(),0,0]});
}
const rnd=(a,b)=>a+Math.random()*(b-a);
function measure(){
  const G=$('game'),W=VW,H=VH,s=$('stage'),k=$('streak'),bar=$('bar'),n=$('num'),gx=G.offsetLeft;FX.dirty=false;const z=Math.max(H/800,Math.min(W/400,H/540));
  if(G.hidden||!bar)return FX.box={W,H,z,play:false,E:H-($('menu').hidden?86:152),K:[W/2,H*.4,60],S:[0,1,-99],I:[-99,-99,1],by:H/2-400*z};
  const kz=Math.min(92,s.offsetHeight*.31),ky=s.offsetTop+s.offsetHeight/2-kz*.12,bx=gx+k.offsetLeft+bar.offsetLeft,by=k.offsetTop+bar.offsetTop;
  FX.box={W,H,z,play:true,E:s.offsetTop+s.offsetHeight+4,K:[gx+s.offsetLeft+s.offsetWidth/2,ky,kz],by:Math.min(0,Math.max(H-800*z,ky-388*z)),
    S:[bx+6,bx+bar.offsetWidth-6,by+5],I:[gx+k.offsetLeft+n.offsetLeft,by-6,n.offsetHeight*.42]};
}
function simulate(dt,t){
  const b=FX.box,V=TX.V,D=TX.D,X=[1/V.w,1/V.h],R=[b.W,b.H],P=Math.min(1,FX.pow),g=back.g,ti=b.play?tier():0,bm=FX.boom;
  const B=[],Q=[];for(const m of [bm,...FX.bl.map(o=>o.b)]){const on=m[3]>0;if(B.length<20&&(on||m===bm)){B.push(m[0],m[1],on?m[2]:1,on?m[4]*dt*9:0);Q.push(m[0],m[1],on?m[2]:1,on?1:0)}if(on)m[3]-=dt}
  while(B.length<20){B.push(0,0,1,0);Q.push(0,0,1,0)}
  g.disable(g.BLEND);g.viewport(0,0,V.w,V.h);
  pass('CURL',TX.C.a,{X},{V:V.a.t});
  pass('AIR',V.b,{R,T:t,dt,P,X,B},{V:V.a.t,D:D.a.t,C:TX.C.a.t});V.swap();
  pass('DIV',TX.I.a,{X},{V:V.a.t});
  for(let i=0;i<iters;i++){pass('PRE',TX.P.b,{X},{V:TX.P.a.t,D:TX.I.a.t});TX.P.swap()}
  pass('SUB',V.b,{X},{V:V.a.t,D:TX.P.a.t});V.swap();
  g.viewport(0,0,D.w,D.h);
  pass('HEAT',D.b,{R,T:t,dt,P,E:b.E,Q:b.play?(ti?.8+P*.22:0):.72,B:Q,S:[...b.S,ti?1+P*.15:0],I:[...b.I,0],J:FX.jet,K:[b.W/2-146*b.z,b.W/2+146*b.z,b.by+434*b.z,(15+P*7)*b.z]},{V:V.a.t,D:D.a.t});D.swap();
}
// three burning rocks: each falls, goes out and starts again somewhere else
const rocks=(t,b)=>[0,1,2].flatMap(f=>{const k=t*(.5+.13*f)+f*.37,n=Math.floor(k),u=k-n,r=Math.sin(n*12.9898+f*78.233)*43758.5453;return[b.W*((r-Math.floor(r))*1.3-.1)-.38723*u*b.H*.75,-40+.92198*u*b.H*.75,u]});
function draw(){
  if(!back)return;targets();if(FX.dirty||!FX.box)measure();
  const t=clk()%900,n=now(),b=FX.box,g=back.g,ti=b.play?tier():0,R=[b.W,b.H],dt=Math.min(1/30,Math.max(1/120,calm?1/60:t-simT));simT=t;
  mood(n);FX.pow+=((ti?.1+ti*.13:0)-FX.pow)*(calm?1:.12);FX.vis+=(FX.want-FX.vis)*(calm?1:FX.want?.22:.5);FX.by=FX.by===null||calm?b.by:FX.by+(b.by-FX.by)*.14;
  const i=n-FX.play,GL=i<0?0:FX.arp?Math.max(0,1-(i%.45)*1.6)*(i<FX.arp?1:0):Math.exp(-i*1.3)*Math.min(1,i*30),P=Math.min(1,FX.pow),W=ti===7?1:0,[A,B,C]=ti?FX.col:[hu(10),hu(11),hu(12)];FX.heat=hu(11);
  if(ti!==FX.ot||FX.hit!==FX.oh)storm(n,ti);
  while(FX.todo.length&&FX.todo[0][0]<n){const o=FX.todo.shift();if(b.play)blast(...o.slice(1))}
  if(b.play&&ti>5&&!calm&&n>(FX.nb||0)){FX.nb=n+rnd(.45,1.1)*(ti>6?.8:1.2);const far=Math.random()<.62;blast(rnd(.04,.96)*b.W,far?b.by+rnd(270,360)*b.z:b.by+(Math.random()<.5?rnd(250,330):rnd(560,640))*b.z,far?rnd(.7,1.3):rnd(.6,1),far)}
  FX.shake*=Math.exp(-dt*6);
  if(calm)for(let j=0;j<(FX.still?6:40);j++)simulate(1/60,t+j/60);else simulate(dt,t);FX.still=1;
  const N=TX.N,G=[b.W/2-200*b.z,FX.by,b.z,0];
  FX.ds+=dt*(.3+P*.42);FX.ct+=dt*(6+P*22);
  // lightning: never twice within 1.2 s, nor on top of a blast; each flash is one soft swell
  if(calm)FX.lt=n-.12;else if(FX.easy)FX.nl=n+1.5;else if(n>FX.nl&&n-FX.lum>.42||n-FX.zoom<.1&&n-FX.lt>1.2&&(n-FX.lum>.42||FX.lum===FX.zoom)){FX.lum=n;FX.ln=Math.random()<.5?[rnd(20,130),rnd(10,110),rnd(0,90)]:[rnd(270,380),rnd(290,390),rnd(0,90)];FX.lt=n;FX.nl=n+1.2+rnd(.8,5.5)*(1.15-P*.8)/nu(4);skyN=0}
  const la=n-FX.lt,LF=la<.9?Math.min(1,la*16)*Math.exp(-la*4.5)*(b.play?1:.8):0;
  const hk=n-FX.hit,rage=calm?.2:Math.min(1.6,(hk<2?Math.exp(-hk*(FX.kind<0?1.3:3))*1.5:0)+GL*.35+P*.3+LF*.3+nu(8)),lk=FX.look&&n-FX.seen<5?[(FX.look[0]-b.W/2)/b.z/200,(FX.look[1]-FX.by)/b.z/260-.95]:[Math.sin(t*.43)*.9,Math.sin(t*.31)*.5+.3];
  for(const j of [0,1])FX.eye[j]+=(Math.max(-1,Math.min(1,lk[j]))*[17,4][j]-FX.eye[j])*(calm?1:.1);
  const fly=(n-FX.fly)/1.25,ff=fly>=0&&fly<1&&!calm;
  {const sn=Math.sin(FX.ds),m=maw(FX.ds),m2=maw(FX.ds+.05),l=Math.hypot(m2[0]-m[0],m2[1]-m[1]),px=x=>x*G[2]; // it breathes fire when it crosses the moon
    FX.jet=ti&&sn>.45&&Math.sin(t*2.1)>-.2?[px(m[0]+(m2[0]-m[0])/l*50*m[2])+G[0],px(m[1]+(m2[1]-m[1])/l*50*m[2]+3)+G[1],7+P*7,.95]:[0,0,1,0]}
  serpent(TX.G,G,t,W,-1);if(ff)serpent(TX.F,G,t,W,fly);
  g.viewport(0,0,N.w,N.h);pass('BLUR',TX.M.a,{X:[1/N.w,0]},{V:TX.D.a.t});pass('BLUR',N.a,{X:[0,1/N.h]},{V:TX.M.a.t});
  if(skyN++%skyE===0){g.viewport(0,0,TX.S.w,TX.S.h);pass('SKY',TX.S.a,{R,T:t,G,P,W,A,B,CT:FX.ct%4000,Z:[...FX.ln,LF],V0:hu(0),V1:hu(1),V2:hu(2),V3:hu(3),V4:hu(4),V5:hu(5),DS:[...hu(6),nu(2)],RO:nu(3)},{})}
  const bl=[];let bn=0;for(const o of FX.bl)if(n-o.t<1.4&&bn<8){bl.push(o.x,o.y,o.z,n-o.t);bn++}while(bl.length<32)bl.push(0,0,0,9);
  const la2=n-FX.lit,FB=la2<1?Math.min(1,la2*22)*Math.exp(-la2*6)*Math.min(1.3,.5+FX.lx[2]*.45):0;
  const w=Math.round(b.W*scale),h=Math.round(b.H*scale);if(back.cv.width!==w||back.cv.height!==h){back.cv.width=w;back.cv.height=h}
  g.viewport(0,0,w,h);
  pass('SCENE',null,{R,T:t,G,LD:Math.max(0,Math.log2(2/(b.z*scale))),RK:rocks(t,b),K:[...b.K,b.play?FX.vis:0],W,P,GL,H:calm?9:Math.min(9,(n-FX.hit)/FX.ease),HK:FX.kind,Z:calm?9:Math.min(9,n-FX.zoom),L:calm?9:i,E:b.E,M:b.play?1:0,BO:calm?0:ti>=6?2:ti>=4?1:0,FLY:ff?1:0,SL:calm?0:FX.cut,A,B,C,U:FX.gem[0],Q:FX.gem[1],S:[...b.S,0],LF,EY:[...FX.eye,rage,nu(7)],GR:[...hu(7),nu(0)],GH:[...hu(8),0],FG:[...hu(9),nu(1)],WX:[calm?0:nu(5),nu(6),ma===6?1.1:ma===8?.6:0],BL:bl,BN:bn,FB,LB:[...(FX.lx||[0,0]).slice(0,2),calm?0:FX.shake]},{D:TX.D.a.t,L0:TX.S.a.t,L1:layers[0],L2:layers[1],L3:TX.G.a.t,L5:TX.F.a.t,L6:layers[3],N:N.a.t});
  const em=W?B:mix3(B,C,.15);const rk=Math.max(nu(9),b.play&&ti>1?ti*3-2:0);if(rk>=1)petals.draw(b.W,b.H,scale,t,Math.min(18,rk|0),200,em);
  petals.draw(b.W,b.H,scale,t,Math.min(200,Math.round((b.play?34+P*60:34)*nu(10)*Math.abs(mk*2-1)*Math.min(2,Math.sqrt(b.W/390)))),0,em);
  if(!FX.up&&layers.ok===4){FX.up=1;document.documentElement.classList.add('gl')}
  if(!$('pt').hidden){
    const c=clk();if(c>parts.end)$('pt').hidden=true;
    else{const d=Math.min(ptS,devicePixelRatio||1),k=front.g,pw=Math.round(b.W*d),ph=Math.round(b.H*d);if(front.cv.width!==pw||front.cv.height!==ph){front.cv.width=pw;front.cv.height=ph}
      k.viewport(0,0,pw,ph);k.clearColor(0,0,0,0);k.clear(k.COLOR_BUFFER_BIT);parts.draw(b.W,b.H,d,c)}
  }
}
// from 15 a right answer sets the land off behind the ruins; the app adds the close ones with blast()
function storm(n,ti){
  if(FX.oh!==undefined&&FX.hit!==FX.oh&&FX.kind>0&&FX.box.play&&ti>2){const b=FX.box,at=(d,x,y,z,f)=>FX.todo.push([n+d,b.W/2+(x-200)*b.z,b.by+y*b.z,z,f]),s=Math.random()<.5?-1:1;
    at(rnd(.02,.1),200+s*rnd(110,175),rnd(290,345),rnd(1,1.4)+ti*.06,1);if(ti>3)at(rnd(.18,.3),200-s*rnd(105,180),rnd(280,345),rnd(1.1,1.6),1);
    if(ti>4)at(rnd(.35,.7),200+rnd(-180,180),rnd(280,350),1.7,1);if(ti>5)at(rnd(.8,1.1),200+rnd(-180,180),rnd(270,340),1.9,1);FX.todo.sort((a,b)=>a[0]-b[0])}
  FX.oh=FX.hit;FX.ot=ti;
}
const mix3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
function loop(time){
  if(document.hidden||!back){raf=0;return}
  raf=requestAnimationFrame(loop); // booked first: a blast inside draw() calls wake(), which would otherwise start a second loop that never ends
  const play=!$('game').hidden,d=time-lastF,want=1000/(beast||!play&&$('pt').hidden?30:fps);lastF=time;
  if(d<250&&gaps.push(d)>39){refresh=Math.max(4,Math.min(17,gaps.sort((a,b)=>a-b)[8]));gaps=[]} // how often this screen shows a picture: 60, 90, 120 times a second
  const every=Math.max(1,Math.round(want/refresh));
  if(!FX.veil&&++beat>=every){ // menus and everything behind the dragon move at half speed
    beat=0;const gap=time-lastD,far=want*24*1.9;lastD=time;draw();
    // ease off on slower phones: when a third of the pictures come late for two seconds or more. One hitch is not a reason, nor is loading. Two steps at once when it takes twice as long as it should
    if(time<9000||beast)seen=late=bad=lag=0;else{lag+=Math.min(gap,250);if(gap>Math.max(want*1.18,every*refresh*1.25))late++;if(++seen>23){bad=late>8?bad+1:0;if(bad>2&&lad<5)quality(lad+(lag<far&&(lad||Math.round(1000/60/refresh)>every)?1:2),true);seen=late=lag=0}}
  }
}
addEventListener('resize',()=>{VW=innerWidth;VH=innerHeight});
function wake(){FX.dirty=true;if(!back)return;if(calm){requestAnimationFrame(draw);return}if(!raf)raf=requestAnimationFrame(loop)}
