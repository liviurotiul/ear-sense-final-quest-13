"""Screenshot helper. import: from shot import run; run(W,H,fn,out,cols=5,src=<project>/index.html)
fn(g,sh,good): g = playwright page; sh(ms=0) waits then takes a frame; good() answers the current question correctly.
window.X exposes game internals (see EXPOSE). X.freeze() stops the animation loop; X.run(n) steps the fire simulation n times and draws once.
Graphics run on a slow software renderer here: about 1-3 frames a second, so freeze and step rather than wait."""
from playwright.sync_api import sync_playwright
from PIL import Image
import base64,glob,os,tempfile,urllib.parse
TMP=tempfile.gettempdir()+'/'
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=ROOT+'/fonts/'
def ff(n,pat,st,w):
    f=glob.glob(B+pat)[0];return '@font-face{font-family:"%s";font-style:%s;font-weight:%s;src:url(data:font/woff2;base64,%s)}'%(n,st,w,base64.b64encode(open(f,'rb').read()).decode())
FONTS=ff('Kanit','kanit-latin-900-italic.woff2','italic',900)+ff('Barlow Semi Condensed','barlow-semi-condensed-latin-500-normal.woff2','normal',500)+ff('Barlow Semi Condensed','barlow-semi-condensed-latin-700-normal.woff2','normal',700)
EXPOSE='window.X={build,q:()=>q,C:()=>C,S,LV,FX,T,ids,view,go,begin,done:()=>done,setScale:v=>{scale=v;lad=9},draw,clear:()=>clearTimeout(autoT),streak,shader:()=>back?"ok":"NO GL "+FX.why,run:n=>{targets();if(!FX.box||FX.dirty)measure();FX.pow=tier()&&FX.box.play?.1+tier()*.13:0;for(let i=0;i<n;i++)simulate(1/60,clk()+i/60);FX.by=FX.box.by;skyN=0;draw()},freeze:()=>{loop=()=>{raf=0}}};'
def serve(html,late=True):
    """Answers for the fake site http://x.test: the page, and the song and dragon files (late=False leaves those out)"""
    def f(r):
        u=urllib.parse.urlparse(r.request.url);n=os.path.dirname(ROOT)+u.path
        if u.hostname!='x.test':return r.abort()
        if u.path.endswith('.js'):return r.fulfill(path=n,content_type='text/javascript') if late and os.path.exists(n) else r.abort()
        r.fulfill(body=html,content_type='text/html')
    return f
def levels(g,book='chords'):
    """From the title: Play, past the dragon, then the chosen half of the screen"""
    g.click('[data-go=mode]');g.wait_for_selector('#split:not([hidden])',timeout=6000);g.wait_for_selector('#dragon',state='detached',timeout=6000)
    g.evaluate("b=>document.querySelector(`[data-book=${b}]`).click()",book);g.wait_for_selector('#menu:not([hidden])',timeout=6000);g.wait_for_timeout(450)
def load(src=ROOT+'/index.html'):
    s=open(src,encoding='utf-8').read().replace('<style>','<style>'+FONTS,1);i=s.rindex('view();\n}');return s[:i]+EXPOSE+s[i:]
def run(W,H,fn,out,cols=5,src=ROOT+'/index.html',gl=True):
    html=load(src)
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] if gl else ['--disable-gpu','--disable-3d-apis']);g=b.new_page(viewport={'width':W,'height':H})
        g.on('pageerror',lambda e:print('PAGE ERROR',e));g.on('console',lambda m:print('CONSOLE',m.text[:300]) if m.type=='error' and 'net::' not in m.text else 0)
        g.route('**/*',serve(html))
        g.goto('http://x.test/',wait_until='domcontentloaded');g.wait_for_timeout(1500);gl and g.wait_for_function('X.shader()==="ok"&&X.FX.up',timeout=60000);g.evaluate('X.setScale(1)')
        L=[]
        def sh(ms=0):
            g.wait_for_timeout(ms);f=tempfile.mktemp(suffix='.png');g.screenshot(path=f);L.append(Image.open(f).convert('RGB').copy());os.remove(f)
        def good():
            g.wait_for_function('X.q()&&!X.done()',timeout=60000);t=g.evaluate('X.q().t.id');g.evaluate('t=>document.querySelector(`[data-o="${t}"]`).click()',t)
        fn(g,sh,good);b.close()
    n=len(L);o=Image.new('RGB',(cols*(W+10)-10,((n-1)//cols+1)*(H+10)-10),'gray')
    for k,im in enumerate(L):o.paste(im,(k%cols*(W+10),k//cols*(H+10)))
    o.save(out)
