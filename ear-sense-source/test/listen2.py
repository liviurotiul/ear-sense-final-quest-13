"""Record the game at different streaks and report level, crest and clipping of the mix (never above 1.0).
python listen2.py <html> [streaks, such as 0,4,24]"""
from shot import load,serve,TMP
from playwright.sync_api import sync_playwright
import numpy as np,sys,os,soundfile as sf
src=load(sys.argv[1])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis','--autoplay-policy=no-user-gesture-required']);g=b.new_page(viewport={'width':390,'height':760});errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)))
    g.add_init_script("""(()=>{const oc=AudioNode.prototype.connect;window.REC=[];
      AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode&&!this.__tap){const c=this.context;if(!c.__m){c.__m=c.createGain();c.__m.__tap=1;const s=c.createScriptProcessor(4096,1,1);s.__tap=1;s.onaudioprocess=e=>{REC.push([e.playbackTime,new Float32Array(e.inputBuffer.getChannelData(0))])};oc.call(c.__m,s);oc.call(s,c.destination);oc.call(c.__m,c.destination)}return oc.call(this,c.__m)}return oc.call(this,d,...a)}})()""")
    g.route('**/*',serve(src))
    g.goto('http://x.test/',wait_until='domcontentloaded');g.wait_for_timeout(400);g.click('#title');g.wait_for_timeout(5000);g.click('[data-go=levels]');g.wait_for_timeout(900);g.click('#fight')
    M=[]
    ct=lambda:g.evaluate('REC.length?REC[REC.length-1][0]:0')
    for n in ([int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else (0,1,4,7,9,13,17,19,22,24,27,29,32,34,36)):
        g.wait_for_function('X.q()&&!X.done()');g.evaluate(f'X.C().streak={n}');g.wait_for_timeout(900)
        g.evaluate("""()=>document.querySelector(`[data-o="${X.q().t.id}"]`).click()""");M.append((n+1,ct()));g.wait_for_timeout(820)
    g.wait_for_timeout(600);k=g.evaluate('REC.length');R=g.evaluate('REC.map(r=>r[0])');X=[]
    for i in range(0,k,60):X+=g.evaluate('k=>REC.slice(k,k+60).map(r=>Array.from(r[1]))',i)
x=np.array(X,dtype=np.float32);sr=round(4096/np.median(np.diff(R)));t0=R[0];y=np.zeros(int((R[-1]-t0)*sr)+8192,dtype=np.float32)
for t,bk in zip(R,x):i=int(round((t-t0)*sr));y[i:i+4096]=bk[:len(y)-i]
print('errors',errs,'overall peak',round(float(abs(y).max()),3),'title part peak',round(float(abs(y[:int((M[0][1]-t0-2)*sr)]).max()),3))
for n,t in M:
    s=y[int((t-t0)*sr):int((t-t0+.95)*sr)];print(f'streak {n:2}: peak {abs(s).max():.2f}  rms {20*np.log10(np.sqrt((s**2).mean())):.1f} dB  crest {abs(s).max()/np.sqrt((s**2).mean()):.1f}')
sf.write(TMP+f'game2_{os.getpid()}.wav',y,sr)
