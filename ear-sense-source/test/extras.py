"""Checks for the dragon, the announcer's manners, the song, questions left behind and saved progress.
python extras.py [part ...]   parts: voices hold holdfree dodge shouts quiet broken move play bite song offline loop pause. Needs the packed site in the folder above (pack.py)."""
import functools,http.server,json,os,sys,threading
from shot import load,serve,ROOT,TMP
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8');PART=sys.argv[1:];on=lambda n:not PART or n in PART
def ck(n,ok,x=''):print('ok  ' if ok else 'FAIL',n,x,flush=True)
SPY="""window.SAID=[];const cs=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){this.t0=a[0]||this.context.currentTime;SAID.push([performance.now(),this.buffer.duration,this.loop,a[0]-this.context.currentTime,this.buffer]);return cs.apply(this,a)}"""
HIDE="v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"
RIGHT="()=>document.querySelector(`[data-o=\"${X.q().t.id}\"]`).click()"
WRONG="()=>{const t=X.q().t.id;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click()}"
src=load().replace('window.X={','window.X={VB,fxs,held:()=>held,beast:()=>beast,tune:()=>tune,herd,')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis']);E=[]
    def page(late=False,w=390,h=760,save=None):
        g=b.new_context(viewport={'width':w,'height':h},accept_downloads=True).new_page();g.on('pageerror',lambda e:E.append(str(e)));g.add_init_script(SPY)
        if save:g.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('chords1',%r)}"%save)
        g.route('**/*',serve(src,late));g.goto('http://x.test/',wait_until='domcontentloaded');g.wait_for_timeout(1200)
        if late:g.wait_for_function('X.herd()',timeout=15000)
        g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(300);return g
    asks=lambda g:g.wait_for_function('X.q()&&!X.done()',timeout=9000)
    voices=lambda g:g.evaluate("SAID.map(s=>Object.keys(X.VB).find(k=>X.VB[k]===s[4])).filter(Boolean)")
    if on('voices'): # nobody speaks on ordinary answers; new flames and medals do, and are not cut
        g=page();g.wait_for_function('X.VB.t1&&X.VB.m0&&X.VB.nani');g.evaluate('X.begin(0,true)');asks(g);g.evaluate('SAID.length=0');L=[]
        for n in range(15):
            asks(g);k=len(voices(g));g.evaluate(RIGHT);g.wait_for_timeout(200);L.append(voices(g)[k:])
        ck('announcer only on a new flame',all((len(x)==1)==((i+1)%5==0) for i,x in enumerate(L)),[x[0] if x else '-' for x in L])
        asks(g);n=len(voices(g));g.evaluate(WRONG);g.wait_for_timeout(300);ck('a lost run is mourned',voices(g)[n:]==['nani'],voices(g)[n:])
    if on('hold'): # leaving in the middle of a question does not get rid of it
        g=page();g.evaluate('X.begin(4,true)');asks(g);g.evaluate(RIGHT);g.wait_for_timeout(300);asks(g);a=g.evaluate('X.q().label+X.q().k')
        g.evaluate(HIDE,True);g.wait_for_timeout(200);g.evaluate(HIDE,False);g.wait_for_timeout(200);ck('left once: told the chord waits',not g.evaluate('!!X.q()') and 'waiting' in g.inner_text('#msg'),g.inner_text('#msg'))
        g.screenshot(path=TMP+'hold.png');g.click('#hear');asks(g);ck('the same chord comes back',a==g.evaluate('X.q().label+X.q().k'),a);ck('streak kept',g.evaluate('X.C().streak')==1)
        g.evaluate(HIDE,True);g.wait_for_timeout(200);g.evaluate(HIDE,False);g.wait_for_timeout(200);ck('left twice: a miss',g.evaluate('X.C().streak')==0 and not g.evaluate('!!X.held().level'),g.inner_text('#msg'))
    if on('holdfree'):
        g=page(save='{"on":["maj","min","dim","aug"],"streak":7}');g.click('[data-go=practice]');g.wait_for_timeout(700);g.click('#start');g.wait_for_timeout(300)
        if not g.evaluate('!!X.q()'):g.click('#hear')
        asks(g);a=g.evaluate('X.q().label+X.q().k');g.click('#back');g.wait_for_timeout(500);g.click('#start');g.wait_for_timeout(300);g.click('#hear');asks(g);ck('practice: same chord after the back arrow',a==g.evaluate('X.q().label+X.q().k'),a);ck('practice streak kept',g.evaluate('X.S.streak')==7)
        g.click('#back');g.wait_for_timeout(500);ck('practice: twice is a miss',g.evaluate('X.S.streak')==0);g.evaluate('X.begin(2,true)');asks(g);ck('a level starts clean',not g.evaluate('!!X.held().level'))
    if on('dodge'): # other ways round a hard chord in practice
        def ask(g):
            g.wait_for_timeout(250)
            if not g.evaluate('!!X.q()'):g.click('#hear')
            asks(g);return g.evaluate('X.q().label+X.q().k')
        g=page(save='{"on":["maj","min","dim","aug"],"streak":7,"timed":false}');g.evaluate('X.begin(null)');a=ask(g);g.evaluate(HIDE,True);g.wait_for_timeout(150);g.evaluate(HIDE,False);ck('without the clock: same chord',ask(g)==a);g.evaluate(HIDE,True);g.wait_for_timeout(150);g.evaluate(HIDE,False);ck('and leaving is never a miss there',ask(g)==a and g.evaluate('X.S.streak')==7)
        g.reload();g.wait_for_timeout(900);g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(300);g.evaluate('X.begin(null)');ck('after a reload: same chord',ask(g)==a,a)
        g.evaluate("()=>{X.go('practice');X.begin(0,true)}");asks(g);g.evaluate(RIGHT);g.wait_for_timeout(200);g.evaluate("()=>{X.go('levels');X.begin(null)}");ck('after a level in between: same chord',ask(g)==a and g.evaluate('X.S.streak')==7)
        g.evaluate(RIGHT);g.wait_for_timeout(200);ck('answered: nothing is kept',g.evaluate("localStorage.chords1q===undefined"))
        g=page(save='{"on":["maj","min"],"streak":9,"inv":true,"invs":[1]}');g.evaluate('X.begin(null)')
        for n in range(40):
            ask(g)
            if g.evaluate('X.q().k'):break
            g.evaluate(RIGHT);g.wait_for_timeout(450);g.click('#hear')
        g.evaluate("()=>{X.go('practice');X.S.inv=false;X.begin(null)}");ask(g);n=g.evaluate('[X.q().k,X.S.streak]');g.evaluate(RIGHT);g.wait_for_timeout(200);ck('chord ruled out by the settings: the run ends, the next one can be answered',n==[0,0] and g.evaluate('X.S.streak')==1,n)
        for bad in('x','[1,2]','["maj",9,0]','["s2",1,0]','["maj",0,99]','{}'):
            g.evaluate("b=>localStorage.setItem('chords1q',b)",bad);g.reload();g.wait_for_timeout(300);ck('damaged leftover '+bad,g.evaluate('!X.held().free'))
    if on('shouts'): # words are never cut by the next line
        CUT="()=>{window.CUT=[];const st=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.stop=function(t){CUT.push([this.buffer,(this.context.currentTime-(this.t0??1e9))]);return st.apply(this,arguments)}}"
        g=page();g.wait_for_function('X.VB.title&&X.VB.play1');g.evaluate(CUT);g.evaluate('SAID.length=0');g.wait_for_timeout(300);cuts=lambda:g.evaluate("CUT.map(c=>[Object.keys(X.VB).find(k=>X.VB[k]===c[0]),c[1]]).filter(c=>c[0]&&c[1]<DRY[c[0]]-.02)")
        g.click('[data-go=levels]');g.wait_for_selector('#menu:not([hidden])');g.click('[data-l="0"]');g.wait_for_timeout(200);ck('the title call finishes over Play',cuts()==[],cuts())
        g.wait_for_timeout(3600);g.click('[data-l="0"]');g.wait_for_timeout(400);k=len(voices(g));g.click('#fight');asks(g);ck('picking, starting: nobody interrupted',cuts()==[],[voices(g),cuts()]);
        g.evaluate('X.C().streak=17');g.evaluate(WRONG);g.wait_for_selector('#result:not([hidden])',timeout=5000);g.wait_for_timeout(1700);k=len(voices(g));g.click('[data-r=again]');asks(g);ck('Again: win line finishes or READY is called',cuts()==[] or voices(g)[k:]==['ready'],[voices(g),cuts()])
    if on('quiet'): # the dragon's sounds stop with it; Enter twice skips; song starts softly
        LIVE="()=>SAID.filter(s=>[X.fxs.chomp,X.fxs.roar,X.fxs.boom2].includes(s[4])).length"
        g=page(True);g.wait_for_timeout(1500);g.evaluate("()=>{window.STOP=[];const st=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.stop=function(t){STOP.push(this.buffer);return st.apply(this,arguments)}}")
        g.focus('[data-go=levels]');n=len(voices(g));g.keyboard.press('Enter');g.wait_for_timeout(300);g.keyboard.press('Enter');g.wait_for_timeout(500);ck('Enter again skips ahead',g.is_visible('#menu'));ck('pending roar and bite are called off',g.evaluate("STOP.includes(X.fxs.chomp)&&STOP.includes(X.fxs.roar)"));ck('one shout at most',len(voices(g))-n<=1)
        ck('title explosion and jackpot are heard',g.evaluate("SAID.some(s=>s[4]===X.fxs.boom2)&&SAID.some(s=>s[4]===X.fxs.jack)"))
    if on('broken'): # no picture decoder: the game goes on without a dragon
        g=b.new_context(viewport={'width':390,'height':760}).new_page();g.on('pageerror',lambda e:E.append(str(e)));g.add_init_script('delete window.createImageBitmap');g.route('**/*',serve(src));g.goto('http://x.test/');g.wait_for_function('X.herd()');g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(300);g.click('[data-go=levels]');g.wait_for_timeout(700);ck('Play works without a decoder',g.is_visible('#menu'));g.evaluate('X.begin(0,true)');asks(g);g.evaluate(WRONG);g.wait_for_timeout(2400);ck('and so does a miss',g.evaluate('!X.done()'))
    if on('move'): # progress to a file and back
        g=page(save='{"lv":{"a1":25,"a6":16},"best":27,"n":50,"r":40}');g.click('[data-go=options]');g.wait_for_timeout(700)
        with g.expect_download() as d:g.click('#export')
        f=TMP+f'prog{os.getpid()}.json';d.value.save_as(f);ck('file name',d.value.suggested_filename=='ear-sense-progress.json');ck('file has the medals',json.load(open(f))['save']['lv']=={'a1':25,'a6':16})
        g=page(save='{"lv":{"a1":15,"a6":20},"best":21}');g.click('[data-go=options]');g.wait_for_timeout(700);g.set_input_files('#file',f);g.wait_for_timeout(300);s=g.evaluate('JSON.parse(localStorage.chords1)')
        ck('loading keeps the better of both',s['lv']=={'a1':25,'a6':20} and s['best']==27 and s['n']==50,g.inner_text('#moved'))
        for bad in('nonsense','{"save":{"lv":{"a1":"9","zz":5,"a7":-3,"a2":1e9}}}','null','{"lv":[1]}'):
            open(f,'w').write(bad);g.set_input_files('#file',f);g.wait_for_timeout(200);ck('bad file does no harm',g.evaluate('JSON.parse(localStorage.chords1).lv')=={'a1':25,'a6':20},g.inner_text('#moved'))
        os.remove(f);g.locator('#export').scroll_into_view_if_needed();g.screenshot(path=TMP+'move.png')
    if on('play'): # Play: the list appears behind closed jaws; a tap hurries it
        for w,h in((390,760),(844,390)):
            g=page(True,w,h);g.wait_for_timeout(800);g.evaluate("()=>{window.P=[];const t0=performance.now(),i=setInterval(()=>{P.push([performance.now()-t0,!!document.querySelector('#dragon'),X.FX.veil===true,!document.querySelector('#menu').hidden])},8);setTimeout(()=>clearInterval(i),5000);document.querySelector('[data-go=levels]').click()}")
            g.wait_for_timeout(3800);P=g.evaluate('P');sw=next(x for x in P if x[3]);end=[x for x in P if x[1]][-1]
            ck(f'{w}x{h} the list opens while the jaws are shut',sw[2],f'after {sw[0]:.0f} ms, dragon gone after {end[0]:.0f} ms');ck('dragon cleaned up',g.evaluate("!document.querySelector('#dragon')&&!X.beast()&&!X.FX.veil"))
        g=page(True);g.wait_for_timeout(800);g.click('[data-go=levels]');g.wait_for_timeout(300);g.mouse.click(200,300);g.wait_for_timeout(260);ck('a tap skips ahead',g.is_visible('#menu'));g.wait_for_timeout(900);ck('and it ends',g.evaluate("!document.querySelector('#dragon')"))
        g=page(True);g.wait_for_timeout(800);g.click('[data-go=levels]');g.wait_for_timeout(200);g.evaluate(HIDE,True);g.wait_for_timeout(200);ck('leaving the app mid-dragon still opens the list',g.is_visible('#menu') and g.evaluate("!document.querySelector('#dragon')"))
        g=page(False);g.click('[data-go=levels]');g.wait_for_timeout(700);ck('works without the dragon file',g.is_visible('#menu'))
    if on('bite'):
        g=page(True);g.wait_for_timeout(500);g.evaluate('X.begin(0,true)');asks(g)
        T="()=>{window.B0=performance.now();window.BN=0;const c=X.q();const i=setInterval(()=>{if(document.querySelector('#dragon'))BN=performance.now()-B0;if(X.q()!==c){window.B1=performance.now()-B0;clearInterval(i)}},8)}"
        g.evaluate(T);g.evaluate(WRONG);g.wait_for_timeout(500);ck('first miss in a level: the dragon comes',g.evaluate("!!document.querySelector('#dragon')"));ck('taps go through it',g.evaluate("getComputedStyle(document.querySelector('#dragon')).pointerEvents")=='none')
        g.wait_for_function('window.B1',timeout=9000);ck('answer stays readable afterwards',g.evaluate('B1-BN')>900,f"dragon until {g.evaluate('BN'):.0f}, next chord {g.evaluate('B1'):.0f} ms")
        asks(g);g.evaluate(WRONG);g.wait_for_timeout(600);ck('second small miss: no dragon',g.evaluate("!document.querySelector('#dragon')"));g.wait_for_timeout(1500);asks(g);g.evaluate('X.C().streak=8');g.evaluate(WRONG);g.wait_for_timeout(700);ck('a run of 5 or more lost: dragon',g.evaluate("!!document.querySelector('#dragon')"))
        g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(150);ck('a tap skips to the next chord',g.evaluate("!X.done()&&!document.querySelector('#dragon')"))
        g.evaluate('X.C().streak=17');g.evaluate(WRONG);g.wait_for_function("!document.querySelector('#result').hidden",timeout=4000);ck('the medal card arrives behind the jaws',g.evaluate('X.FX.veil===true'));g.wait_for_timeout(900);g.click('[data-r=again]');asks(g);ck('and works',True)
        asks(g);g.evaluate(WRONG);g.wait_for_timeout(500);g.click('#back');g.wait_for_timeout(400);ck('leaving stops it',g.evaluate("!document.querySelector('#dragon')") and g.is_visible('#menu'))
    if on('song'):
        g=page(True);g.wait_for_function('X.tune()',timeout=20000);L=g.evaluate("(()=>{const s=X.tune().s;return[s.loop,s.loopStart,s.loopEnd,s.buffer.duration]})()");ck('song loops inside the file',L[0] and 0<L[1]<L[2]<L[3],L)
        g.click('[data-go=options]');g.wait_for_timeout(500);g.click('[data-s=drums]');g.wait_for_timeout(100);ck('switch turns it off',not g.evaluate('!!X.tune()'));g.click('[data-s=drums]');g.wait_for_timeout(100);ck('and on',g.evaluate('!!X.tune()'));g.evaluate('X.begin(0,true)');g.wait_for_timeout(200);ck('silent while playing',not g.evaluate('!!X.tune()'))
    if on('offline'): # the real packed site: installs, opens without a network, takes a new release at the next launch
        site=os.path.dirname(ROOT);sw={'v':None}
        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(s,*a):pass
            def do_GET(s):
                if sw['v'] and s.path.startswith('/sw.js'):
                    d=open(site+'/sw.js','rb').read().replace(b'chord-guessing-',b'chord-guessing-new',1);s.send_response(200);s.send_header('Content-Type','text/javascript');s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d);return
                super().do_GET()
        v=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=site));threading.Thread(target=v.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{v.server_port}/'
        c=b.new_context(viewport={'width':390,'height':760});g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.goto(u);g.wait_for_function("navigator.serviceWorker.controller",timeout=20000)
        n=g.evaluate("caches.keys().then(k=>caches.open(k[0])).then(c=>c.keys()).then(k=>k.map(r=>new URL(r.url).pathname))");ck('everything is saved',len(n)==8,n)
        m=g.evaluate("fetch('manifest.webmanifest').then(r=>r.json())");ck('manifest fullscreen',m['display']=='fullscreen' and all(g.evaluate("s=>fetch(s).then(r=>r.ok)",i['src']) for i in m['icons']))
        c.set_offline(True);g.reload();g.wait_for_timeout(1500);ck('opens offline, dragon and song included',g.is_visible('#title') and g.evaluate('!!window.DRAGON_TALL&&!!window.SONG'));c.set_offline(False)
        sw['v']=1;g.reload();g.wait_for_function("caches.keys().then(k=>k.length===1&&k[0].includes('-new'))",timeout=20000);ck('a new release replaces the old',True)
    if on('loop'): # explosions must not start extra drawing loops: that made the game crawl after a long run, until a reload
        b2=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b2.new_page(viewport={'width':200,'height':360});g.on('pageerror',lambda e:E.append(str(e)))
        g.add_init_script("{const r=requestAnimationFrame.bind(window);window.LOOPS=[];let n=0,at=0;window.requestAnimationFrame=f=>r(t=>{if(f.name==='loop'){if(t===at)n++;else{if(at)LOOPS.push(n);n=1;at=t}}f(t)})}")
        g.route('**/*',serve(src,False));g.goto('http://x.test/');g.wait_for_function("X.shader()==='ok'&&X.FX.up",timeout=60000);g.click('#title',position={'x':20,'y':20});g.evaluate('X.setScale(.3)');g.evaluate('X.begin(0,true)');asks(g)
        n=0
        for k in range(6):g.evaluate("()=>{X.C().streak=32;for(let i=0;i<3;i++)X.FX.todo.unshift([0,100,200,1,i%2])}");g.wait_for_function("!X.FX.todo.some(o=>o[0]===0)",timeout=20000);n+=3
        g.evaluate('LOOPS.length=0');g.wait_for_function('LOOPS.length>6',timeout=30000);L=g.evaluate('LOOPS');ck(f'one drawing loop after {n} explosions',max(L)==1,L[:8]);b2.close()
    if on('pause'): # every fifth right answer waits a little longer, the higher the longer, and the word echoes
        g=page();g.wait_for_function('X.VB.t6&&X.VB.m1');g.evaluate('X.begin(0,true)');asks(g);W=[]
        for st in(3,4,9,14,19,24,29,34):
            asks(g);g.evaluate(f'X.C().streak={st}');W.append(round(g.evaluate("async()=>{const c=X.q(),t=performance.now();document.querySelector(`[data-o=\"${c.t.id}\"]`).click();while(X.q()===c)await new Promise(r=>setTimeout(r,8));return performance.now()-t}")))
        ck('pauses at 4, 5, 10, 15, 20, 25, 30, 35',all(abs(a-b)<140 for a,b in zip(W,(860,1510,1910,1910,2510,2510,3110,3110))),W);ck('nothing of the show is left on the next chord',g.evaluate("document.querySelector('#verdict').className===''&&!document.querySelector('#cut')&&!document.querySelector('#ghost')"))
        ck('the echo outlasts the word by over a second',g.evaluate("['t1','t2','t3','t4','t5','t6','t7','m0','m1','m2'].every(k=>X.VB[k].duration-DRY[k]>1)"))
        asks(g);g.evaluate('X.C().streak=29');g.evaluate(RIGHT);g.wait_for_timeout(500);g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(100);ck('a tap still skips the pause',not g.evaluate('X.done()'));ck('a skipped pause leaves the clock free',g.evaluate("!document.querySelector('#cut')&&!document.querySelector('#ghost')"))
        g=page(save='{"on":["maj","min"],"streak":29,"timed":false}');g.wait_for_function('X.VB.t6');g.evaluate('X.begin(null)');g.wait_for_timeout(300)
        if not g.evaluate('!!X.q()'):g.click('#hear')
        asks(g);g.evaluate(RIGHT);g.wait_for_timeout(450);g.click('#keys');g.evaluate('SAID.length=0');g.wait_for_timeout(2300);ck('practice: comparing chords stops the explosions',g.evaluate("SAID.filter(s=>[X.fxs.boom,X.fxs.boom2,X.fxs.kyuin].includes(s[4])).length")==0)
    print('page errors',E);b.close()
