"""Checks for the three pages of each mode and for practice, which has no clock: tabs, what practice asks in each mode, comparing afterwards, questions left behind, the three drones.
python practice.py [part ...]   parts: ways mix quiet tabs chords drone keys moves odd away changed saves hums taste layout long"""
import sys
from shot import levels,load,serve,TMP
from drone_spy import SPY,HIDE
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8');PART=sys.argv[1:];on=lambda n:not PART or n in PART
def ck(n,ok,x=''):print('ok  ' if ok else 'FAIL',n,x,flush=True)
src=load().replace('window.X={','window.X={fxs,VB,hum:()=>hum,asked:()=>humAsked,humK:()=>humK,humOk,next,drop:()=>{q=null;held.moves=held.drone=null;clearTimeout(autoT)},key:()=>key,held:()=>held,choir,hz,cur:()=>cur,shown:()=>shown,wait:()=>waiting,tune:()=>tune,HUMS,cache,',1)
RIGHT="()=>{const q=X.q();if(q.seq)for(const n of q.seq)document.querySelector(`#opts [data-o=\"^${n}\"]`).click();else document.querySelector(`[data-o=\"${q.t.id}\"]`).click()}"
WRONG="()=>{const q=X.q(),O=[...document.querySelectorAll('#opts [data-o]')];if(q.seq){const m=O.map(b=>b.dataset.o.slice(1)).find(x=>x!==q.seq[0]&&x!==q.seq[1]);[m,...q.seq.slice(1)].forEach(n=>document.querySelector(`#opts [data-o=\"^${n}\"]`).click())}else O.find(b=>b.dataset.o!==q.t.id).click()}"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis','--autoplay-policy=no-user-gesture-required']);E=[]
    def page(w=390,h=760,save=None,url='http://x.test/',late=False):
        g=b.new_context(viewport={'width':w,'height':h}).new_page();g.on('pageerror',lambda e:E.append(str(e)));g.add_init_script(SPY)
        if save:g.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('chords1',%r)}"%save)
        g.route('**/*',serve(src,late));g.goto(url,wait_until='domcontentloaded');g.wait_for_timeout(500);g.click('#title',position={'x':20,'y':20}) if g.is_visible('#title') else 0;g.wait_for_timeout(300);return g
    def to(g,k,tab='practice'):
        if tab=='own':g.evaluate("X.go('options')")
        else:g.evaluate("([k,v])=>{X.go(v);document.querySelector(`[data-book=${k}]`).click()}",[k,'drills' if tab=='practice' else 'mode'])
        g.wait_for_timeout(700)
    asks=lambda g:g.wait_for_function('X.q()&&!X.done()&&X.q().sure===undefined',timeout=15000)
    def go(g):g.click('#start');g.wait_for_timeout(250);g.click('#hear') if g.inner_text('#hear')=='Play' and g.is_visible('#hear') else 0;asks(g)
    def nxt(g):g.click('#hear');asks(g)
    def right(g):g.evaluate(RIGHT);g.wait_for_function('X.done()',timeout=3000)
    def wrong(g):g.evaluate(WRONG);g.wait_for_function('X.done()',timeout=3000)
    where=lambda g:g.evaluate("location.hash+' '+['title','split','menu','setup','options','game'].filter(i=>!document.getElementById(i).hidden)")
    if on('tabs'): # the three ways in, where each leads, and the shortcuts between a level and its practice
        g=page();ck('the title has three ways in',g.evaluate("[...document.querySelectorAll('#cmds button')].map(e=>e.dataset.go)+''")=='mode,drills,options');n0=g.evaluate('history.length')
        for k,n,c in(('chords','Chords','4 chords picked'),('drone','Drone','5 notes picked'),('moves','Progressions','3 numbers picked')):
            g.click('#cmds [data-go=drills]');g.wait_for_timeout(700);ck(k+': Practice asks for a mode, without the dragon',where(g)=='#drills split' and g.inner_text('#side')=='Practice' and g.evaluate("k=>document.querySelector(`[data-book=${k}]`).textContent.trim().split(/\\s+/).pop()",k).endswith(n) and 'won' not in g.inner_text('#split') and 'picked' not in g.inner_text('#split') and g.evaluate("!document.querySelector('#dragon')"),where(g))
            g.evaluate("k=>document.querySelector(`[data-book=${k}]`).click()",k);g.wait_for_timeout(700);ck('  and opens its page',where(g)=='#practice setup' and g.inner_text('#bname')==n and g.inner_text('#tally')=='Practice',where(g))
            ck('  only its own settings show',g.evaluate("k=>[...document.querySelectorAll('.p-chords,.p-drone,.p-moves')].every(e=>e.classList.contains('p-'+k)?1:!e.offsetWidth)",k))
            g.click('#start');g.wait_for_timeout(300);w=where(g);g.click('#back');g.wait_for_timeout(500);ck('  start and back',w=='#play game' and where(g)=='#practice setup',where(g));g.click('#top .bk');g.wait_for_timeout(500);ck('  the arrow goes to the choice',where(g)=='#drills split',where(g));g.click('#split .bk');g.wait_for_timeout(500);ck('  then the title',where(g).endswith(' title'),where(g))
        ck('history does not grow',g.evaluate('history.length')<=n0+3,g.evaluate('history.length'));levels(g,'drone');ck('Play leads to the levels',where(g)=='#levels menu')
        for h,x in(('practice','#drills split'),('levels','#mode split')):g=page(save='{"book":"drone"}',url='http://x.test/#'+h);a=where(g);g.click('#top .bk');g.wait_for_timeout(600);ck(f'opens straight on {h}',a.startswith('#'+h) and where(g)==x,a)
        g=page(url='http://x.test/#own');ck('an old address leads to the title',g.evaluate("!document.querySelector('#title').hidden"))
        for w,h in((390,760),(844,390)):
            g=page(w,h,url='http://x.test/#levels',save='{"lv":{"a1":25,"a6":25,"a7":25,"a2":25,"a3":25,"a8":25,"a9":25,"a10":25}}');ck(f'{w}x{h}: the arrow stays in reach far down the list, the level in sight',g.evaluate("scrollY>100&&(()=>{const r=document.querySelector('#top').getBoundingClientRect(),c=document.querySelector('#roster [aria-pressed=true]').getBoundingClientRect(),d=document.querySelector('#menu .dock').getBoundingClientRect();return r.top===0&&c.top>=r.bottom-8&&c.bottom<=d.top+8})()"),g.evaluate("[scrollY,document.querySelector('#roster [aria-pressed=true]').getBoundingClientRect().top]"))
        # shortcuts
        SV='{"lv":{"a1":25,"a6":25,"a7":25,"a2":25,"a3":25,"n1":35,"n2":35,"n3":35,"n4":35,"n5":35,"n6":35,"n7":35,"r1":15,"r2":15,"r3":15,"r4":15}}'
        for id,want in(('a6',{'on':['maj','min'],'inv':True,'invs':[1]}),('a3',{'on':['maj','min','dim'],'inv':False}),('n8',{'pd':{'on':[0,2,3,5,7],'minor':True,'wide':False}}),('n4',{'pd':{'on':[0,2,4,7,9],'minor':False,'wide':False}}),('r4',{'pm':{'on':['I','IV','V','vi'],'band':True}}),('r5',{'pm':{'on':['I','ii','IV','V','vi'],'band':False}})):
            g=page(save=SV);k={'a':'chords','n':'drone','r':'moves'}[id[0]];levels(g,k);i=g.evaluate('i=>X.LV.findIndex(l=>l.id===i)',id);g.evaluate("i=>document.querySelector(`[data-l='${i}']`).click()",i);n=g.evaluate('history.length');g.click('#drill');g.wait_for_timeout(300);S=g.evaluate('JSON.parse(localStorage.chords1)');sub=lambda a,b:all(sub(a[x],y) if isinstance(y,dict) else a[x]==y for x,y in b.items())
            ck(f'{id}: Practise takes its sounds along',where(g)=='#practice setup' and sub(S,want),{x:S[x] for x in want});g.click('#top .bk');g.wait_for_timeout(500);ck('  and the arrow leads back to that level',where(g)=='#levels menu' and g.evaluate("X.LV[document.querySelector('#roster [aria-pressed=true]').dataset.l].id")==id)
            for _ in range(3):g.click('#drill');g.wait_for_timeout(350);g.click('#top .bk');g.wait_for_timeout(450)
            ck('  to and fro does not pile up',g.evaluate('history.length')<=n+1,(n,g.evaluate('history.length')));g.click('#top .bk');g.wait_for_timeout(500);ck('  then the choice',where(g)=='#mode split',where(g))
        g=page(save=SV);levels(g,'drone');g.evaluate('X.begin(X.LV.findIndex(l=>l.id==="n8"),true)');asks(g);g.evaluate('X.C().streak=21');g.evaluate(WRONG);g.wait_for_selector('#result:not([hidden])',timeout=9000);g.click('[data-r=drill]');g.wait_for_timeout(400);ck('from the medal card as well',where(g)=='#practice setup' and g.evaluate('X.S.pd.on+""+X.S.pd.minor')=='0,2,3,5,7true' and not g.evaluate('!!X.hum()'),where(g));go(g);ck('  and it plays',g.evaluate('X.q().minor')==True);g.click('#back');g.wait_for_timeout(500);g.click('#top .bk');g.wait_for_timeout(500);ck('  and back to the levels',where(g)=='#levels menu',where(g))
        g=page();levels(g,'drone');g.evaluate("document.querySelector('[data-l=\"80\"]').click()");ck('a locked level has no shortcut',not g.is_visible('#drill') and g.is_disabled('#fight'))
        g=page();to(g,'drone');ck('no way from practice to the levels',not g.evaluate("!!document.querySelector('#trial')") and 'Test' not in g.inner_text('#setup'))
    if on('ways'): # the four kinds of drone practice
        tap=lambda g,s:(g.click(f'#setup [data-s="{s}"]'),g.wait_for_timeout(120));notes="LOG.filter(l=>!l.loop&&l.len>1)";hums="(X.hum()?1:0)"
        g=page();to(g,'drone');ck('quiz is what it was',g.evaluate("X.S.pd.way")=='quiz' and g.inner_text('#start')=='Start, 5 notes' and not g.is_visible('#dcopy') and not g.is_visible('#dpairs') and not g.is_visible('#dwait'))
        tap(g,'dp:Clear');tap(g,'dv:free');ck('free play needs no notes picked',g.inner_text('#start')=='Start' and g.is_enabled('#start') and not g.is_visible('#dnotes'));tap(g,'dv:mix');ck('nor do mix-ups',g.inner_text('#start')=='Start, 2 or 6' and not g.is_visible('#dnotes'));tap(g,'dv:listen');ck('listening does',g.is_disabled('#start') and g.is_visible('#dwait'));tap(g,'dp:Five notes');tap(g,'dv:free')
        g.click('#start');g.wait_for_function("X.key()!==null&&!X.wait()",timeout=9000);ck('free play starts by itself: a key, the drone, all twelve notes',g.evaluate(hums)==1 and g.evaluate("document.querySelectorAll('#opts button:not([disabled])').length")==12 and g.inner_text('#lname').startswith('Free play, '),g.inner_text('#lname'));k=g.evaluate('X.key()');bad=[]
        for s in range(12):
            g.evaluate('LOG.length=0');g.click(f'[data-o="~{s}"]');g.wait_for_timeout(60);r=g.evaluate("[X.shown().notes[0],LOG.filter(l=>!l.loop&&l.len>4).length,document.querySelector('#msg b').textContent,[...document.querySelectorAll('#opts .sel')].map(b=>b.dataset.o)+'',X.q()]")
            if (r[0]-k)%12!=s or r[1]!=1 or r[3]!=f'~{s}' or r[4]:bad.append((s,r))
        ck('every button plays its note and names it',not bad,bad);g.wait_for_timeout(1500);ck('nothing is judged',g.inner_text('#verdict')=='' and g.evaluate('X.S.n')==0 and g.evaluate('Object.keys(X.S.miss).length')==0)
        g.evaluate('LOG.length=0');g.click('#home');g.wait_for_timeout(300);a=g.evaluate("[LOG.filter(l=>!l.loop).map(l=>+l.len.toFixed(1))+'',document.querySelector('#opts .now')?.dataset.o]");g.wait_for_timeout(600);c=g.evaluate("document.querySelector('#opts .now')?.dataset.o");g.wait_for_timeout(1900);ck('Take me home: 1 5 1, and the buttons light up with it',a==['2.8','~0'] and c=='~7' and g.evaluate("!document.querySelector('#opts .now')"),(a,c))
        g.click('#hear');g.wait_for_function("X.hum()&&!X.wait()",timeout=9000);ck('New key is a new one',g.evaluate('X.key()')!=k and g.evaluate("SRC.size?[...SRC].filter(s=>s.loop).length:1")<=2);g.evaluate(HIDE,True);g.wait_for_timeout(300);g.evaluate(HIDE,False);g.wait_for_timeout(400);ck('put away: silent, and Play goes on in that key',g.evaluate(hums)==0 and g.inner_text('#hear')=='Play');k=g.evaluate('X.key()')
        g.click('#back');g.wait_for_timeout(500);tap(g,'dr:c');g.click('#start');g.wait_for_function("X.hum()&&!X.wait()",timeout=9000);ck('always C: no New key',g.evaluate('X.key()')==0 and not g.is_visible('#hear') and g.is_visible('#home'));g.click('#back');g.wait_for_timeout(500);tap(g,'dr:random')
        # copy it
        tap(g,'dc:1');g.click('#start');K=[]
        for n in range(6):
            asks(g);K.append(g.evaluate('X.key()'))
            if n<2:
                g.evaluate('LOG.length=0');g.evaluate(WRONG);g.wait_for_timeout(250);ck('a wrong try only sounds',not g.evaluate('X.done()') and g.inner_text('#verdict')=='' and g.evaluate("LOG.filter(l=>!l.loop&&l.len>4).length")==1)
            x=g.evaluate('X.q().notes[0]');g.evaluate(RIGHT);r=g.evaluate('[X.done(),X.shown().notes[0]]')
            if n==0:ck('the right one is found, at the pitch that was played',r==[True,x] and g.inner_text('#verdict').strip()=='RIGHT',(r,x))
            g.wait_for_function('!X.done()',timeout=4000)
        ck('it goes on by itself, with a new key after five',len(set(K[:5]))==1 and K[5]!=K[0],K);ck('and is no test: score and mix-ups untouched',g.evaluate('X.S.n')==0 and g.evaluate('Object.keys(X.S.miss).length')==0);g.click('#back');g.wait_for_timeout(500)
        # listen
        tap(g,'dv:listen');tap(g,'dt:2');g.click('#start');asks(g);T=g.evaluate("async()=>{const t=performance.now(),c=X.q();while(!X.done())await new Promise(r=>setTimeout(r,8));const a=performance.now()-t,s=document.querySelector('#opts .good')?.dataset.o===c.t.id,m=document.querySelector('#msg b').textContent===c.label;while(X.q()===c)await new Promise(r=>setTimeout(r,8));return[a,performance.now()-t-a,s,m]}")
        ck('listen: note, 2 s, its number and the note again, then the next',1900<T[0]<2400 and 3200<T[1]<3800 and T[2] and T[3],T);g.click('#hear');g.wait_for_timeout(500);n=g.evaluate("X.q().t.id");g.wait_for_timeout(4200);ck('Pause holds it, in silence',g.evaluate("X.q().t.id")==n and g.evaluate(hums)==0 and g.inner_text('#hear')=='Play');g.click('#hear');g.wait_for_timeout(400);ck('and Play goes on in the key',g.evaluate(hums)==1 and g.evaluate('!X.done()'));ck('the notes are no buttons here',g.evaluate("document.querySelectorAll('#opts button:not([disabled])').length")==0)
        g.click('#back');g.wait_for_timeout(700);ck('leaving ends it',g.evaluate(hums)==0 and where(g)=='#practice setup');g.evaluate('LOG.length=0');g.wait_for_timeout(3000);ck('for good',g.evaluate('LOG.length')==0)
    if on('mix'): # pairs, the silent count of mistakes, and hearing the difference
        tap=lambda g,s:(g.click(f'#setup [data-s="{s}"]'),g.wait_for_timeout(120))
        g=page(save='{"miss":{"3-5":2,"0-11":7,"5-3":9,"1-12":4,"x":3,"2-4":1,"2-5":-3},"pd":{"on":[0,4,7],"way":"zz","wait":9,"pair":"8"}}');ck('a damaged save is put right',g.evaluate("JSON.stringify([X.S.miss,X.S.pd.way,X.S.pd.wait])")=='[{"3-5":2,"0-11":7,"2-4":1},"quiz",3]',g.evaluate("JSON.stringify([X.S.miss,X.S.pd.way,X.S.pd.wait])"))
        to(g,'drone');tap(g,'dv:mix');P=g.evaluate("[...document.querySelectorAll('#dpairs button')].map(b=>b.textContent)");ck('your own pairs come first, the worst one picked',P[:3]==['1 or 7','♭3 or 4','2 or 6'] and len(P)==6 and g.inner_text('#start')=='Start, 1 or 7',P);tap(g,'dx:3-5');g.click('#start');Q=[]
        for n in range(8):
            asks(g);Q.append(g.evaluate('X.q().t.id'));n==0 and ck('two answers',g.evaluate("[...document.querySelectorAll('#opts button')].map(b=>b.dataset.o)+''")=='~3,~5');right(g);g.click('#hear')
        ck('only those two are asked',set(Q)=={'~3','~5'},Q);ck('right answers wear the pair down',g.evaluate("X.S.miss['3-5']")is None and g.evaluate("X.S.miss['0-11']")==7,g.evaluate('X.S.miss'))
        asks(g);wrong(g);ck('the chosen pair stays on the list',g.evaluate('X.S.pd.pair')=='3-5');ck('a miss counts',g.evaluate("X.S.miss['3-5']")==1);g.click('#back');g.wait_for_timeout(400);tap(g,'dv:quiz');g.click('#start');asks(g);g.evaluate('LOG.length=0')
        r=g.evaluate("async()=>{const q=X.q(),b=[...document.querySelectorAll('#opts button')].find(b=>b.dataset.o!==q.t.id),y=b.dataset.o,z=ms=>new Promise(r=>setTimeout(r,ms)),L=[];b.click();await z(380);for(let i=0;i<50;i++){await z(100);const n=document.querySelector('#opts .now');const v=n?n.dataset.o===q.t.id?'R':n.dataset.o===y?'Y':'?':'-';if(L[L.length-1]!==v)L.push(v)}return[L.join(''),LOG.filter(l=>!l.loop&&l.len>3.5).length,document.querySelector('#msg').textContent]}")
        ck('after a miss: the right note, yours, the right one again',r[0].strip('-')=='RYR' and r[1]==1 and 'You picked' in r[2],r)
        g.click('#hear');asks(g);wrong(g);g.wait_for_timeout(700);g.click('#opts button');g.wait_for_timeout(100);g.evaluate('LOG.length=0');g.wait_for_timeout(1700);ck('comparing by hand calls it off',g.evaluate("!document.querySelector('#opts .now')") and g.evaluate("LOG.filter(l=>!l.loop).length")==0)
        g.evaluate('X.S.miss={};X.begin(X.LV.findIndex(l=>l.id==="n4"),true)');asks(g);wrong(g);ck('levels count as well, and show nothing of it',g.evaluate('Object.values(X.S.miss)+""')=='1' and 'picked' not in g.inner_text('#msg'));g.wait_for_timeout(700);ck('  and keep the plain walk home',g.evaluate("!document.querySelector('#opts .now')"))
    if on('quiet'): # practice is calm at any streak: one small sound for each answer, no shouts, nothing flying about; levels keep the whole show
        EV="()=>{window.EV=[];const o=(n,f)=>new MutationObserver(m=>m.forEach(x=>f(x))).observe(n,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});o(document.body,x=>{const c=x.target.className;if(/shake/.test(c))EV.push('shake');if(x.target.id==='flash'&&/go/.test(c))EV.push('flash');for(const e of x.addedNodes)if(['crack','cut','ghost','reach','spike','gloom','dragon'].includes(e.id))EV.push(e.id)})}"
        names="LOG.map(l=>Object.keys(X.fxs).find(k=>X.fxs[k]===l.buf)||Object.keys(X.VB).find(k=>X.VB[k]===l.buf)).filter(Boolean)"
        for k in('chords','drone','moves'):
            g=page();g.wait_for_function('X.VB.t6&&X.VB.nani',timeout=20000);to(g,k);go(g);g.evaluate(EV);bad=[]
            for st in(3,4,14,24,29,34,40):
                g.evaluate('v=>{X.C().streak=v;LOG.length=0;EV.length=0}',st);right(g);g.wait_for_timeout(1100);n=g.evaluate(names);e=g.evaluate('EV')
                if [x for x in n if x not in('hit','tap','stop')] or n.count('hit')!=1 or e:bad.append((st,n,e))
                g.click('#hear');g.wait_for_timeout(300);n=g.evaluate(names);e=g.evaluate('EV');g.wait_for_timeout(300)
                if not g.evaluate('!!X.q()'):g.wait_for_timeout(1700);n=g.evaluate(names);e=g.evaluate('EV');asks(g)
                if [x for x in n if x not in('hit','tap','stop')] or e:bad.append(('next',st,n,e))
            ck(k+': quiet at every streak, the key change too',not bad,bad);g.evaluate('X.C().streak=30;LOG.length=0;EV.length=0');wrong(g);g.wait_for_timeout(1000);n=g.evaluate(names);e=g.evaluate('EV');ck(k+': a lost run is no drama',n.count('no')>=1 and not [x for x in n if x not in('no','tap','stop')] and not e,(n,e));ck('  but it says so',g.inner_text('#verdict').split()==['FAIL'] and g.is_visible('#verdict'))
        g.evaluate('X.begin(4,true)');asks(g);g.evaluate('X.C().streak=34');g.evaluate(RIGHT);g.wait_for_timeout(200);n=g.evaluate("!!document.querySelector('#cut')");g.evaluate("X.go('levels');X.go('practice');X.begin(null)");ck('no banner of a level just left',n and g.evaluate("!document.querySelector('#cut')&&!document.querySelector('#ghost')&&document.querySelector('#verdict').style.getPropertyValue('--pw')==='1'"))
        g.evaluate('X.begin(4,true)');asks(g);g.evaluate('X.C().streak=24;LOG.length=0;EV.length=0');g.evaluate(RIGHT);g.wait_for_timeout(1000);n=g.evaluate(names);e=g.evaluate('EV');ck('a level afterwards has the whole show',len(n)>10 and 'cut' in e and 'shake' in e and 't5' in n or 'm2' in n,(n[:6],e))
    if on('chords'):
        g=page(save='{"on":["maj","min"],"timed":true,"streak":3}');to(g,'chords');ck('no switch for the clock any more','limit' not in g.inner_text('#setup'));go(g);a=g.evaluate('X.q().label');g.wait_for_timeout(4200);ck('no clock: the chord still waits after 4 s',not g.evaluate('X.done()') and g.evaluate("getComputedStyle(document.querySelector('#clock')).visibility")=='hidden')
        right(g);ck('streak goes on',g.evaluate('X.S.streak')==4);g.wait_for_timeout(1500);ck('practice waits for Next',g.evaluate('X.done()') and g.inner_text('#hear')=='Next')
    if on('drone'): # what is asked, and that there is all the time in the world
        g=page();to(g,'drone');g.click('[data-s="dp:Clear"]');ck('needs two notes',g.is_disabled('#start') and 'two' in g.inner_text('#start'));[g.click(f'[data-s="dn:{s}"]') for s in(0,3,7,10)];g.click('[data-s="dm:1"]');g.click('[data-s="dw:1"]');ck('four notes',g.inner_text('#start')=='Start, 4 notes');g.reload();g.wait_for_timeout(500);ck('and they are remembered',g.evaluate('JSON.stringify(X.S.pd)')=='{"on":[0,3,7,10],"minor":true,"wide":true,"root":"random","streak":0,"way":"quiz","copy":false,"wait":3,"pair":""}' and where(g)=='#practice setup',g.evaluate('JSON.stringify(X.S.pd)'))
        go(g);ck('named, with its key',g.inner_text('#lname').startswith('Quiz, ') and g.inner_text('#lname').endswith('minor'),g.inner_text('#lname'));g.wait_for_timeout(3600);ck('no clock',not g.evaluate('X.done()'));Q=[];M=set()
        for n in range(24):
            asks(g);Q.append(g.evaluate('[X.q().t.id,X.key(),X.q().notes[0]]'));M.add((Q[-1][2]-Q[-1][1])//12);right(g);g.wait_for_timeout(60);g.click('#hear');g.wait_for_timeout(60)
            if not g.evaluate('!!X.q()'):
                ck('the key change can be cut short',g.evaluate("getComputedStyle(document.querySelector('#hear')).visibility")=='hidden');g.wait_for_timeout(300);g.click('#stage',position={'x':8,'y':8})
        ck('only the chosen notes, never twice in a row',{q[0] for q in Q}=={'~0','~3','~7','~10'} and all(x[0]!=y[0] for x,y in zip(Q,Q[1:])),' '.join(q[0] for q in Q));K=[q[1] for q in Q];ck('a new key after every five',all((K[i]==K[i-1])==(i%5!=0) for i in range(1,24)),K);ck('two octaves',len(M)>1);ck('the streak is kept',g.evaluate('JSON.parse(localStorage.chords1).pd.streak')==24)
    if on('keys'): # a miss, comparing, always C
        g=page();to(g,'drone');g.click('[data-s="dr:c"]');go(g);k=g.evaluate('X.key()');ck('always C',k==0 and 'C major' in g.inner_text('#lname'));g.evaluate('LOG.length=0');wrong(g);g.wait_for_timeout(900);ck('after a miss the note walks home',g.evaluate("LOG.some(s=>!s.loop&&s.len>.85)"));a=g.evaluate('X.q().label')
        for s in(0,2,4,7,9):
            g.evaluate('s=>document.querySelector(`[data-o="~${s}"]`).click()',s);g.wait_for_timeout(40);m=g.evaluate('[X.shown().notes[0],X.q().notes[0],X.shown().label]');ck(f'compare {s}',(m[0]-k)%12==s and 48<=m[0]<=77 and abs(m[0]-m[1])<12 and g.inner_text('#msg').startswith(m[2]),m)
        g.evaluate('X.q().ok=false;LOG.length=0;window.T=performance.now()');g.click('#hear');g.wait_for_timeout(200);ck('Next after a miss: a pause first, and no buttons work',not g.evaluate('!X.done()') and g.evaluate("getComputedStyle(document.querySelector('#hear')).visibility")=='hidden');g.evaluate('document.querySelector("#opts button").click()');asks(g);r=g.evaluate('[performance.now()-T,LOG.filter(s=>!s.loop).length]');ck('  then the note, 0.9 s later',800<r[0]<1200 and r[1]==1,r);wrong(g);g.wait_for_timeout(500)
        ck('comparing changes no score',g.evaluate('X.S.n')==2);ck('one drone',g.evaluate("[...SRC].filter(s=>s.loop&&s.buffer.duration===12).length")==1);nxt(g);g.evaluate("X.C().streak=4");right(g);g.click('#hear');g.wait_for_timeout(500);g.click('#stage',position={'x':8,'y':8});asks(g);ck('C stays C after five',g.evaluate('X.key()')==0)
        g.click('#back');g.wait_for_timeout(700);ck('the drone ends on leaving',g.evaluate("[...SRC].filter(s=>s.loop&&s.buffer.duration===12).length")==0)
    if on('moves'):
        g=page();to(g,'moves');[g.click(f'[data-s="mn:{n}"]') for n in('IV','V')];ck('needs three numbers',g.is_disabled('#start') and 'three' in g.inner_text('#start'));[g.click(f'[data-s="mn:{n}"]') for n in('IV','V','vi')];g.click('[data-s="ml:5"]');g.click('[data-s="mr:c"]');go(g);ck('five chords in C, no clock shown',g.evaluate('X.q().seq.length')==5 and g.evaluate('X.q().names[0]')=='in C major' and g.evaluate("document.querySelector('#clock').className")=='off');ck('root position',g.evaluate("X.C().moves")=='block')
        S=set()
        for n in range(8):asks(g);S|=set(g.evaluate('X.q().seq'));right(g);g.wait_for_timeout(450);g.click('#hear');g.wait_for_timeout(60)
        ck('only the chosen numbers',S<={'I','IV','V','vi'} and len(S)==4,S);asks(g);wrong(g);g.evaluate('LOG.length=0');g.wait_for_timeout(2800);ck('a miss is played once more',g.evaluate("LOG.filter(s=>s.len>4).length")==1,g.evaluate("LOG.map(s=>s.len)"))
        g.evaluate('LOG.length=0');g.click('#slots button:nth-child(2)');ck('a slot plays its chord',g.evaluate("LOG.filter(s=>s.len>1.6&&s.len<1.8).length")==1 and g.inner_text('#msg').split()[1]==g.evaluate('X.q().seq[1]'),g.inner_text('#msg'));g.evaluate('LOG.length=0');g.click('#opts [data-o="^vi"]');ck('a number plays its chord',g.evaluate("LOG.length")==1 and g.inner_text('#msg').startswith('Am'),g.inner_text('#msg'));g.evaluate('LOG.length=0');ck('Replay is there',g.inner_text('#home')=='Replay');g.click('#home');ck('and plays all of it',g.evaluate("LOG.filter(s=>s.len>4).length")==1)
        n=g.evaluate('X.S.n');nxt(g);ck('nothing of it counts',g.evaluate('X.S.n')==n and g.inner_text('#home')=='Cadence');g.click('#home');ck('Cadence works',g.evaluate('X.q().homed'))
        g.click('#back');g.wait_for_timeout(500);g.click('[data-s="mn:V/3"]');ck('slash chords bring band style',g.is_disabled('[data-s="ms:0"]') and g.get_attribute('[data-s="ms:1"]','aria-pressed')=='true');g.click('#start');g.wait_for_timeout(250);ck('and the bass moves',g.evaluate('X.C().moves')=='slash')
    if on('odd'): # any three numbers must work, even those that seldom follow each other
        g=page();N=['I','ii','iii','IV','V','vi','vii°','V/3','I/3','I/5','IV/3','ii/3'];R=g.evaluate("""N=>{const o=[];X.S.book='moves';let n=0;for(let a=0;a<12;a++)for(let b=a+1;b<12;b++)for(let c=b+1;c<12;c++)for(const len of[3,5]){X.S.pm.on=[N[a],N[b],N[c]];X.S.pm.len=len;X.begin(null);X.next();const q=X.q();n++;if(q.seq.length!==len||q.seq.some((x,i)=>!X.S.pm.on.includes(x)||x===q.seq[i-1])||q.chords.some(v=>v.some(m=>!(m>=41&&m<=77))))o.push([X.S.pm.on,q.seq,q.chords]);X.drop()}return[n,o.slice(0,4)]}""",N);ck(f'{R[0]} settings',not R[1],R[1])
    if on('away'): # leaving costs nothing, and the same question waits, for each mode by itself
        g=page(save='{"on":["maj","min","dim"],"streak":4,"pd":{"streak":3},"pm":{"streak":2}}');A={}
        id="JSON.stringify([X.q().label,X.q().notes,X.q().seq||0,X.q().pc])"
        for k in('chords','drone','moves'):to(g,k);go(g);A[k]=g.evaluate(id);g.click('#back');g.wait_for_timeout(500)
        for r in(1,2):
            for k in('moves','chords','drone'):to(g,k);go(g);ck(f'{k}: the same one waits, time {r}',A[k]==g.evaluate(id),A[k][:60]);g.click('#back');g.wait_for_timeout(500)
        ck('and every streak is untouched',g.evaluate('[X.S.streak,X.S.pd.streak,X.S.pm.streak]')==[4,3,2]);to(g,'drone');go(g);g.evaluate(HIDE,True);g.wait_for_timeout(150);g.evaluate(HIDE,False);g.wait_for_timeout(150);g.click('#hear');asks(g);ck('after leaving the app as well',A['drone']==g.evaluate(id))
        g.click('#back');g.wait_for_timeout(500);g.click('#start');g.wait_for_timeout(200);g.click('#hear');g.wait_for_timeout(700);g.evaluate(HIDE,True);g.wait_for_timeout(2600);n=g.evaluate('!!X.q()');g.evaluate(HIDE,False);g.wait_for_timeout(200);ck('hidden in the middle of a cadence: it waits for Play',not n and g.inner_text('#hear')=='Play' and g.is_visible('#hear'));g.evaluate("X.begin(0,true)");asks(g);ck('a level is as strict as before',g.evaluate("document.querySelector('#clock').className")!='off')
        g.wait_for_timeout(3400);ck('its clock runs out',g.evaluate('X.done()'))
    if on('changed'): # settings changed while a question waits, and taps during the repeat after a miss
        g=page(save='{"pd":{"on":[0,2,4,7,9],"streak":7},"pm":{"on":["I","IV","V","vi"],"streak":2}}')
        for k in('drone','moves'):
            for _ in range(9):
                to(g,k);go(g);a=g.evaluate('[X.q().pc,X.q().t.id,X.q().seq||0]')
                if a[0]:break
                right(g);g.wait_for_timeout(80);g.evaluate('X.begin(null)')
            g.click('#back');g.wait_for_timeout(500);n=g.evaluate("k=>X.S[k==='drone'?'pd':'pm'].streak",k);g.click(f'[data-s="{k[0]}r:c"]');to(g,k,'own') if k=='drone' else 0;g.click('[data-s="n:do"]') if k=='drone' else 0;g.wait_for_timeout(100);to(g,k);go(g)
            ck(k+': always C at once, the same question, the streak kept',g.evaluate('[X.q().pc,X.q().t.id,X.q().seq||0]')==[0]+a[1:] and g.evaluate('X.C().streak')==n>0,(a,g.evaluate('[X.q().pc,X.q().t.id,X.q().seq||0]')))
            if k=='drone':ck('  and by its new name',g.evaluate('X.q().label') in('Do','Re','Mi','Sol','La'),g.evaluate('X.q().label'))
            if k=='drone':
                n=g.evaluate('X.C().streak');a=g.evaluate('X.q().t.id');g.click('#back');g.wait_for_timeout(500);g.click('[data-s="dm:1"]');go(g);ck('  minor from now on: the same note, the streak kept',g.evaluate('[X.q().t.id,X.C().streak,X.q().minor]')==[a,n,True] and 'minor' in g.inner_text('#lname'),g.evaluate('[X.q().t.id,X.C().streak]'))
            for st in(0,6):
                asks(g);g.evaluate('v=>{X.C().streak=v}',st);wrong(g);g.wait_for_timeout(120);g.evaluate('LOG.length=0');g.click('#keys' if k=='drone' else '#home');g.wait_for_timeout(2600);n=g.evaluate("LOG.filter(s=>!s.loop&&s.len>.85).length");ck(f'{k}: a tap calls the repeat off, streak {st}',n==1,n);nxt(g)
    if on('saves'):
        for s in('{"pd":null,"pm":[],"snd":4,"drone":"x"}','{"pd":{"on":["a",3,99],"root":7,"streak":-2},"pm":{"on":"I","len":9,"band":"yes"},"snd":{"drone":"kazoo"},"sound":"guitar"}','{"sound":"nope","pd":{"on":null}}'):
            g=page(save=s);a=g.evaluate('[X.S.pd,X.S.pm,X.S.snd,X.S.sound,X.S.drone]');ok=a[0]['streak']==0 and a[0]['root']=='random' and all(isinstance(x,int) and x<12 for x in a[0]['on']) and a[1]['on']==['I','IV','V'] and a[1]['len']==0 and a[1]['band'] is False and a[4]=='choir' and set(a[2].values())=={'guitar' if 'guitar' in s else 'piano'};to(g,'drone');to(g,'moves');go(g);ck('damaged save '+s[:40],ok,a)
        g=page(save='{"sound":"organ","timed":false,"on":["maj","min","7"],"lv":{"a1":25,"n1":22},"streak":6,"best":40,"n":90,"r":80}');a=g.evaluate('X.S');ck('an old save keeps everything',a['snd']=={'chords':'organ','drone':'organ','moves':'organ'} and a['on']==['maj','min','7'] and a['lv']=={'a1':25,'n1':22} and a['streak']==6 and a['best']==40,a['snd'])
        to(g,'drone','own');g.click('[data-s="s:drone.guitar"]');ck('each mode has its own instrument',g.evaluate('X.S.snd')=={'chords':'organ','drone':'guitar','moves':'organ'});to(g,'chords');ck('and gets it back',g.evaluate('X.S.sound')=='organ' and g.get_attribute('[data-s="s:chords.organ"]','aria-pressed')=='true');g.wait_for_timeout(800);ck('notes of the right kind are made',g.evaluate("Object.keys(X.cache).every(k=>/^organ\\d/.test(k))&&Object.keys(X.cache).length>5"));g.reload();g.wait_for_timeout(400);ck('also after a reload',g.evaluate("X.S.snd.drone+X.S.sound")=='guitarorgan')
    if on('hums'): # choosing a drone: it is heard, alone and then with a note, and it is the one that plays
        g=page(late=True);g.wait_for_function('X.tune()',timeout=20000);to(g,'drone','practice');loops="[...SRC].filter(s=>s.loop&&s.buffer.duration===12).length"
        for k in('deep','strings','choir'):
            g.click(f'#setup [data-s="h:{k}"]');g.wait_for_function('X.hum()&&X.hum().s',timeout=9000);ck(f'{k} is heard',g.evaluate('X.humK()')==k and g.evaluate(loops)<=2 and g.evaluate('X.S.drone')==k);g.wait_for_timeout(1300);ck('  with a note over it, the music low',g.evaluate("LOG.slice(-1)[0].len<5&&!LOG.slice(-1)[0].loop") and g.evaluate('X.tune().g.gain.value')<.05,g.evaluate('X.tune().g.gain.value'))
        for k in('deep','choir','deep','strings','deep'):g.click(f'#setup [data-s="h:{k}"]')
        g.wait_for_function('X.hum()&&X.hum().s&&X.humOk()',timeout=9000);g.wait_for_timeout(600);ck('quick taps end on the last',g.evaluate('X.humK()')=='deep' and g.evaluate(loops)==1,g.evaluate('['+loops+',X.humK()]'));g.wait_for_timeout(5000);ck('it ends by itself, and the music is back',g.evaluate(loops)==0 and g.evaluate('X.tune().g.gain.value')>.3)
        to(g,'drone','own');g.click('#options [data-s="h:strings"]');g.wait_for_timeout(30);g.evaluate("X.go('levels')");g.wait_for_timeout(2500);ck('leaving the page ends it, the music is back',g.evaluate(loops)==0 and g.evaluate('X.tune().g.gain.value')>.3);print('   ',g.evaluate('[X.humK(),X.S.drone,X.asked()]'));g.evaluate('X.begin(X.LV.findIndex(l=>l.id==="n1"),true)');asks(g);ck('levels use the chosen one',g.evaluate('X.humK()')=='strings' and g.evaluate(loops)==1,g.evaluate('['+loops+',X.humK(),X.hum(),X.S.drone]'));g.reload();g.wait_for_timeout(300);ck('and it is kept',g.evaluate('X.S.drone')=='strings')
    if on('taste'): # each recording: a root in octaves, no seam, and how far a note stands above it
        import numpy as np
        g=page();sr=12000;root=440*2**((38-69)/12);res={}
        for k in('choir','deep','strings'):
            o=np.array(g.evaluate("([k,s])=>Array.from(X.choir(s,k))",[k,sr]));L=o[:len(o)//2];S=abs(np.fft.rfft(L));f=np.fft.rfftfreq(len(L),1/sr);pk=sorted(f[np.argsort(-S)[:3 if k!='choir' else 6]]);d=np.abs(np.diff(L));ck(f'{k}: root, octaves'+(' and fifth' if k=='choir' else ' only'),all(min(abs(12*np.log2(x/root)-t) for t in((0,7,12,19,24,28,31) if k=='choir' else (0,12,24)))<.12 for x in pk),[round(12*np.log2(x/root),2) for x in pk]);ck('  no seam, full scale once',abs(L[0]-L[-1])<=d.max() and abs(abs(o).max()-1)<1e-6)
            band=lambda c:S[(f>c*.96)&(f<c*1.04)].max()*g.evaluate('k=>X.HUMS[k][1]',k);res[k]=sum(20*np.log10(band(root*2*2**(s/12)*h)+1e-9) for s in range(1,12) for h in(1,2,3))/33
        ck('the new ones leave more room for a note than the choir',res['deep']<res['choir']-10 and res['strings']<res['choir']-3,{k:round(v) for k,v in res.items()})
    if on('layout'):
        J="""()=>{const o=document.querySelector('#opts'),f=o.getBoundingClientRect(),bad=[];for(const e of o.children){const r=e.getBoundingClientRect();if(r.bottom>Math.min(innerHeight,f.bottom)+2||r.left<0||r.right>innerWidth||r.height<43||e.scrollWidth>e.clientWidth+1)bad.push(e.textContent+Math.round(r.height))}for(const s of['#hear','#slots']){const h=document.querySelector(s).getBoundingClientRect();if(h.height&&(h.top<0||h.bottom>innerHeight))bad.push(s)}return bad}"""
        W="""()=>[...document.querySelectorAll('#book button,#options button,#title button')].filter(e=>e.offsetWidth&&!e.closest('#roster')).filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.right>innerWidth+1||r.height<43||!e.classList.contains('sw')&&e.scrollWidth>e.clientWidth+2}).map(e=>e.textContent)"""
        for w,h in((390,760),(360,600),(844,390),(667,375),(1280,760)):
            g=page(w,h,save='{"label":"do"}')
            for k in('chords','drone','moves'):
                for t in('practice','own','levels'):to(g,k,t);r=g.evaluate(W);ck(f'{w}x{h} {k} {t}',not r and g.evaluate('document.documentElement.scrollWidth<=innerWidth'),r)
            for n in(2,5,8,10,11,12):
                g.evaluate("n=>{X.S.book='drone';X.S.pd.on=[...Array(n).keys()];X.begin(null);X.next()}",n);g.wait_for_timeout(60);r=g.evaluate(J);r and ck(f'{w}x{h} {n} notes',False,r);g.evaluate("X.drop();X.go('practice')")
                if n>2:g.evaluate("n=>{X.S.book='moves';X.S.pm.on=['I','ii','iii','IV','V','vi','vii°','V/3','I/3','I/5','IV/3','ii/3'].slice(0,n);X.S.pm.len=5;X.begin(null);X.next()}",n);g.wait_for_timeout(60);r=g.evaluate(J);r and ck(f'{w}x{h} {n} numbers',False,r);g.evaluate("X.drop();X.go('practice')")
            ck(f'{w}x{h} play screens checked',True)
    if on('long'): # nothing piles up in practice either
        g=page()
        for k in('drone','moves'):
            to(g,k);go(g);A=[]
            for n in range(24):
                asks(g)
                if n%5==2:g.wait_for_timeout(60);A.append(g.evaluate("[SRC.size,OUT.size,document.querySelectorAll('*').length]"))
                (wrong if n%7==6 else right)(g);g.wait_for_timeout(420);g.click('#hear');g.wait_for_timeout(280)
                if not g.evaluate('!!X.q()'):g.click('#stage',position={'x':8,'y':8})
            g.wait_for_timeout(5200);z=g.evaluate("[SRC.size,OUT.size,document.querySelectorAll('*').length]");ck(k+': all of it is gone afterwards',z[0]<=1 and z[1]<=3 and z[2]-A[0][2]<20 and max(a[1] for a in A)<=8,[A,z]);g.click('#back');g.wait_for_timeout(500)
    print('page errors',E);b.close()
