# the dragon's head, facing right: a horned skull in plates. Red is shade, green is glow
import random
from arena import taper,poly,crack
def g(r,gl=0):return f'rgb({r},{gl},0)'
K=g(6);r=random.Random(4)
def p(d,c,x=''):return f'<path fill="{c}" d="{d}"{" "+x if x else ""}/>'
def horn(ps,w,end=0,cr=6):
    o=p(taper(ps,w+9,end+(7 if end else 1),12),K)+p(taper(ps,w,end,12),g(62))+p(taper(ps,w*.5,end*.5,12,.95),g(150))+p(taper(ps,w*.18,end*.2,12,4.2),g(250))
    from arena import curve
    c=curve(ps,cr+2)
    for i in range(1,cr+1):
        (a,b),(x,y),(u,v)=c[i-1],c[i],c[i+1];dx,dy=u-a,v-b;l=(dx*dx+dy*dy)**.5;q=(w+(end-w)*i/(cr+2))/2+1;o+=f'<path stroke="{K}" stroke-width="3" fill="none" d="M{x+dy/l*q:.0f} {y-dx/l*q:.0f}Q{x+dx/l*q*.9:.0f} {y+dy/l*q*.9:.0f} {x-dy/l*q:.0f} {y+dx/l*q:.0f}"/>'
    return o
tooth=lambda x,y,w,u,v:p(poly([(x-w,y),(u,v),(x+w,y)]),g(255),f'stroke="{K}" stroke-width="3"')+p(poly([(x,y),(u,v),(x+w,y)]),g(150))
s=horn([(138,126),(104,146),(78,176),(44,198)],24)+horn([(126,112),(84,112),(48,130),(10,126)],26)
s+=horn([(122,96),(88,84),(58,82)],30,15,3)+p(poly([(64,70),(50,74),(58,80),(44,84),(56,90),(52,98),(66,96)]),g(30,235),f'stroke="{K}" stroke-width="5"')
s+=horn([(136,82),(98,50),(54,40),(4,12)],32,0,8)+horn([(166,68),(142,34),(108,14),(70,8)],24,0,7)
# open throat, then the lower jaw
s+=p('M176 122L232 106L298 104L294 156L240 164L196 146z',g(20,95),f'stroke="{K}" stroke-width="6"')+p('M186 124L226 112L262 112L236 138L208 142z',g(60,215))
s+=p('M168 118L206 142L242 158L276 160L304 144L300 168L284 182L292 200L262 186L222 178L188 166L142 186L156 160L136 146z',g(96),f'stroke="{K}" stroke-width="6" stroke-linejoin="round"')
s+=p('M206 142L242 158L276 160L304 144L300 156L278 168L240 166L204 152z',g(178))+p('M168 118L206 142L204 152L186 150L166 136z',g(140))+p('M188 166L142 186L156 160L172 156z',g(40))
s+=tooth(286,157,7,298,120)+tooth(266,160,6,272,136)+tooth(249,159,5,252,140)+tooth(233,154,5,233,136)+tooth(218,147,4,217,132)
# skull
s+=p('M112 104L126 76L156 60L184 40L186 64L216 70L242 66L268 30L270 72L300 84L312 106L296 114L262 106L232 110L206 122L186 130L160 138L128 160L124 134z',g(104),f'stroke="{K}" stroke-width="7" stroke-linejoin="round"')
s+=p('M126 78L156 62L183 44L185 66L216 72L243 68L267 36L268 74L298 86L306 98L264 88L226 84L200 78L168 80L140 92z',g(196))+p('M156 62L183 44L184 62L166 72zM243 68L267 36L266 60L254 72z',g(250))
s+=p('M206 122L232 110L262 106L296 114L300 104L262 98L228 100L200 110L178 118L150 122L128 160L160 138L186 130z',g(50))+p('M118 104L132 86L150 92L142 112L126 126z',g(150))
s+=tooth(292,112,7,288,146)+tooth(272,107,6,267,130)+tooth(254,106,5,249,124)+tooth(238,109,5,232,126)+tooth(222,115,4,217,129)
# the eye, far back under its brow; old wounds that glow
s+=p('M160 84L212 74L232 92L204 106L172 106z',K)+p('M172 97L214 82L219 90L200 99L180 102z',g(255,255))+p('M150 78L214 66L228 86L208 78L164 90z',g(225),f'stroke="{K}" stroke-width="4" stroke-linejoin="round"')
for a in [(240,86,.35,40),(140,100,2.2,34),(196,150,.5,46),(176,142,2.5,30)]:s+=crack(*a,r,5,5,g(120,235),3)[0].replace('#050206',K)
s+=p('M278 86L292 90L286 97L276 94z',K)
HEAD=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 220" width="640" height="440"><g>{s}</g></svg>'
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as q:
        b=q.chromium.launch();v=b.new_page(viewport={'width':900,'height':460});v.set_content('<body style="margin:0;background:#26a">'+HEAD+HEAD.replace('width="640" height="440"','width="110" height="76"'));v.screenshot(path='/tmp/s.png')
