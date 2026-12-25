from shot import load,serve,TMP
from playwright.sync_api import sync_playwright
import sys
src=load(*sys.argv[1:2])
import numpy as np,soundfile as sf,json
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis','--autoplay-policy=no-user-gesture-required']);g=b.new_page(viewport={'width':390,'height':760});errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)))
    g.add_init_script("""(()=>{const oc=AudioNode.prototype.connect;window.REC=[];window.EV=[];
      AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode&&!this.__tap){const c=this.context;if(!c.__m){c.__m=c.createGain();c.__m.__tap=1;const s=c.createScriptProcessor(4096,1,1);s.__tap=1;s.onaudioprocess=e=>{REC.push([e.playbackTime,new Float32Array(e.inputBuffer.getChannelData(0))])};oc.call(c.__m,s);oc.call(s,c.destination);oc.call(c.__m,c.destination)}return oc.call(this,c.__m)}return oc.call(this,d,...a)};
      const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(t,...a){EV.push([t||this.context.currentTime,this.buffer.duration]);return st.call(this,t,...a)}})()""")
    g.route('**/*',serve(src))
    g.goto('http://x.test/',wait_until='domcontentloaded');g.wait_for_timeout(300)
    g.click('#title');g.wait_for_timeout(5200);g.click('[data-go=levels]');g.wait_for_timeout(900)
    g.evaluate('X.S.lv.a1=15;X.view()');g.click('[data-l="1"]');g.wait_for_timeout(1500);g.click('[data-l="0"]');g.wait_for_timeout(1300);g.click('#fight')
    marks=[]
    for n in range(17):
        g.wait_for_function('X.q()&&!X.done()');g.wait_for_timeout(1150)
        g.evaluate("""()=>document.querySelector(`[data-o="${X.q().t.id}"]`).click()""");marks.append(g.evaluate('X.C().streak'))
    g.wait_for_function('X.q()&&!X.done()');g.wait_for_timeout(600);g.evaluate("""()=>{const o=X.q().list.find(i=>i!==X.q().t.id);document.querySelector(`[data-o="${o}"]`).click()}""");g.wait_for_timeout(4200)
    ev=g.evaluate('EV');n=g.evaluate('REC.length');sr=44100
    R=g.evaluate('REC.map(r=>r[0])');X=[];
    for k in range(0,n,60):X+=g.evaluate('k=>REC.slice(k,k+60).map(r=>Array.from(r[1]))',k)
    print('streak seen',marks[-1],'errors',errs)
x=np.array(X,dtype=np.float32);t0=R[0];d=np.diff(R);print('blocks',len(R),'dropped',int((d>4096/44100*1.5).sum()))
rate=4096/np.median(d);print('rate',round(rate));y=np.zeros(int((R[-1]-t0)*rate)+8192,dtype=np.float32)
for t,blk in zip(R,x):i=int(round((t-t0)*rate));y[i:i+4096]=blk[:len(y)-i]
sf.write(TMP+'game.wav',y,int(round(rate)));print('length',round(len(y)/rate,1),'s peak',round(float(abs(y).max()),3),'samples over .98:',int((abs(y)>.98).sum()))
json.dump([[a-t0,b] for a,b in ev],open(TMP+'ev.json','w'))
