from shot import load,serve,TMP
from playwright.sync_api import sync_playwright
import sys
src=load(*sys.argv[1:2])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis']);g=b.new_page(viewport={'width':390,'height':700});errs=[]
    g.on('pageerror',lambda e:errs.append(str(e)))
    g.add_init_script("""const cs=AudioBufferSourceNode.prototype.start;window.ST=[];AudioBufferSourceNode.prototype.start=function(...a){const d=this.buffer.getChannelData(0);let m=0;for(const x of d)m=Math.max(m,Math.abs(x));ST.push([performance.now(),this.buffer.duration,m]);return cs.apply(this,a)}""")
    g.route('**/*',serve(src))
    g.goto('http://x.test/',wait_until='domcontentloaded')
    def chords():return [x for x in g.evaluate('ST') if 2.3<x[1]<5.5]
    g.wait_for_timeout(300);print('title waits:',g.is_visible('#press'),g.is_visible('#cmds'));g.click('#title');g.wait_for_timeout(400)
    for k,v in (('options','#options'),('practice','#setup'),('mode','#split')):
        g.click(f'#cmds [data-go={k}]');g.wait_for_timeout(600 if k!='mode' else 3000);print(k,'opens:',g.is_visible(v),end='  ')
        if k!='mode':g.click(f'{v} [data-go=title]');g.wait_for_timeout(450);print('back:',g.is_visible('#cmds'),end='  ')
    g.evaluate("document.querySelector('[data-book=chords]').click()");g.wait_for_timeout(700)
    print();g.evaluate('()=>{window.go0=performance.now()}');g.click('#fight');g.wait_for_function('X.q()');print('start to first chord ms',round(chords()[-1][0]-g.evaluate('go0')))
    # 40 right answers in a row, timing the gap to the next chord
    gaps=[]
    for n in range(36):
        g.wait_for_function('X.q()&&!X.done()')
        g.evaluate("""()=>{window.ans=performance.now();document.querySelector(`[data-o="${X.q().t.id}"]`).click()}""")
        c=len(chords());g.wait_for_function(f'ST.filter(x=>x[1]>2.3&&x[1]<5.5).length>{c}');gaps.append(round(chords()[-1][0]-g.evaluate('ans')))
    print('gap after RIGHT, ms: min',min(gaps),'max',max(gaps),'| on new flames:',[gaps[i] for i in range(4,36,5)])
    print('streak',g.evaluate('X.C().streak'),'saved',g.evaluate('JSON.parse(localStorage.chords1).lv'))
    # leave it: time out at 3 s
    g.wait_for_function('X.q()&&!X.done()');a=chords()[-1][0];g.evaluate("()=>{const i=setInterval(()=>{if(X.done()){window.dn=performance.now();clearInterval(i)}},4)}")
    g.wait_for_function('window.dn',timeout=9000);print('time allowed from the chord sounding, ms',round(g.evaluate('dn')-a-100),'(audio delay reported:',g.evaluate('1'),')')
    g.wait_for_selector('#result:not([hidden])');g.click('[data-r=again]')
    # tap to skip after a fail
    g.wait_for_function('X.q()&&!X.done()');g.evaluate("""()=>{const o=X.q().list.find(i=>i!==X.q().t.id);document.querySelector(`[data-o="${o}"]`).click()}""");t=g.inner_text('#verdict')
    g.wait_for_timeout(350);g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(50);print('verdict',t.split()[-1],'| skipped to next:',g.evaluate('!X.done()'))
    # leave mid-question, nothing keeps playing
    g.click('#back');c=len(chords());g.wait_for_timeout(4000);print('quiet after leaving:',len(chords())==c,g.is_visible('#menu'))
    g.go_back();g.wait_for_timeout(300);print('browser back ok:',g.evaluate('location.hash'),g.evaluate("['title','split','menu','setup','options'].filter(i=>!document.getElementById(i).hidden)"))
    print('loudest chord',max(x[2] for x in chords()),'loudest hit',max(x[2] for x in g.evaluate('ST') if not 2.3<x[1]<5.5),'errors',errs)
