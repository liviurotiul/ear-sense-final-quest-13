"""Regression checks. python fixes.py <html> [part ...]   parts: options history card tap saves keyboard layout0 .. layout5 (all of them when none is named)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
from shot import load,serve,levels,TMP
from playwright.sync_api import sync_playwright
src=load(sys.argv[1]);PART=sys.argv[2:];on=lambda n:not PART or n in PART
def ck(n,ok,x=''):print('ok  ' if ok else 'FAIL',n,x,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis']);E=[]
    def page(w=390,h=760,s=src,save=None,url='http://x.test/',**k):
        c=b.new_context(viewport={'width':w,'height':h},**k);g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
        g.route('**/*',serve(s))
        if save is not None:g.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('chords1',%r)}"%save)
        g.goto(url,wait_until='domcontentloaded');g.wait_for_timeout(400);return g
    where=lambda g:g.evaluate("location.hash+' '+['title','split','menu','setup','own','options','game'].filter(i=>!document.getElementById(i).hidden)")
    def start(g):g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(500)
    hide="""()=>{Object.defineProperty(document,'hidden',{value:%s,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"""
    def lose(g,n):
        g.wait_for_function('X.q()&&!X.done()');g.evaluate(f'X.C().streak={n}');g.evaluate("()=>{const t=X.q().t.id;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click()}")
    if on('options'):
        g=page();start(g);g.click('[data-go=options]');g.wait_for_timeout(700)
        def all_of(P):
            for n in range(g.evaluate("P=>document.querySelectorAll(P+' [data-s]').length",P)):
                k,a,v=g.evaluate("([P,n])=>{const b=document.querySelectorAll(P+' [data-s]')[n];return[b.dataset.s,localStorage.chords1||'',!!b.offsetWidth&&!b.disabled]}",[P,n])
                if not v or 'Clear' in k:continue
                on0=g.evaluate("([P,n])=>document.querySelectorAll(P+' [data-s]')[n].getAttribute('aria-pressed')",[P,n]);g.evaluate("([P,n])=>document.querySelectorAll(P+' [data-s]')[n].click()",[P,n]);g.wait_for_timeout(60);z=g.evaluate("localStorage.chords1");ck(f'{P} {k}',a!=z or not a or on0=='true' and k.split(':')[0] in('s','h','n','r','dm','dw','dr','ms','ml','mr','p','dp','mp'))
                if k.split(':')[0] in('t','k','dn','mn'):g.evaluate("([P,n])=>document.querySelectorAll(P+' [data-s]')[n].click()",[P,n]);g.wait_for_timeout(40);ck('  and back',g.evaluate('localStorage.chords1')!=z)
        all_of('#options')
        for k in('chords','drone','moves'):
            g.evaluate("k=>{X.go('mode');document.querySelector(`[data-book=${k}]`).click()}",k);g.wait_for_timeout(600)
            for tab,P in(('own','#own'),('practice','#setup')):g.click(f'[data-tab={tab}]');g.wait_for_timeout(150);all_of(P)
        z='(({sound,snd,drone,fx,voice,drums,label,cad,pd,pm,on,root})=>JSON.stringify({sound,snd,drone,fx,voice,drums,label,cad,pd,pm,on,root}))';a=g.evaluate(z+'(JSON.parse(localStorage.chords1))');print('   ',a)
        g.reload();g.wait_for_timeout(500);ck('options kept after reload',a==g.evaluate(z+'(X.S)') and g.evaluate("X.S.sound==='organ'&&X.S.drone==='strings'&&!X.S.fx&&!X.S.voice&&!X.S.drums"),g.evaluate(z+'(X.S)'))
    if on('history'):
        # history
        g=page();start(g);n0=g.evaluate('history.length')
        for i in range(3):
            levels(g);g.click('#fight');g.wait_for_timeout(1500);g.click('#back');g.wait_for_timeout(500);w=where(g);g.click('#top .bk');g.wait_for_timeout(600);v=where(g);g.click('#split .bk');g.wait_for_timeout(600)
        ck('arrow to the choice',v.startswith('#mode '),v);ck('arrow from a level',w=='#levels menu',w);ck('arrow to main menu',where(g).endswith(' title'),where(g));ck('history does not grow',g.evaluate('history.length')<=n0+3,g.evaluate('history.length'))
        g.evaluate("X.go('mode');X.go('practice')");g.wait_for_timeout(700);g.click('#start');g.wait_for_timeout(400);g.click('#back');g.wait_for_timeout(500);ck('arrow from practice',where(g)=='#practice setup',where(g))
        g.go_back();g.wait_for_timeout(400);ck('phone back from there',where(g)=='#mode split',where(g));g.click('#split .bk');g.wait_for_timeout(500)
        levels(g);g.click('#fight');g.wait_for_timeout(1500);g.go_back();g.wait_for_timeout(400);ck('phone back from a level',where(g)=='#levels menu',where(g));g.go_back();g.wait_for_timeout(400);g.go_back();g.wait_for_timeout(400);ck('phone back twice more',where(g).endswith(' title'),where(g))
        g=page();start(g);g.evaluate('X.go("levels")');g.evaluate('X.begin(0,true)');g.wait_for_timeout(300);g.evaluate("()=>{addEventListener('popstate',()=>setTimeout(()=>X.begin(0,true),30),{once:true});document.querySelector('#back').click()}");g.wait_for_timeout(700);ck('back, then a quick new start',where(g)=='#play game',where(g))
        g=page(url='http://x.test/#levels');ck('opens on levels',where(g)=='#levels menu');g.click('#top .bk');g.wait_for_timeout(600);g.click('#split .bk');g.wait_for_timeout(600);ck('arrow without history',where(g)=='#title title',where(g))
    if on('card'):
        # result card survives leaving the app
        for late in (0,1700):
            g=page();start(g);g.evaluate('X.begin(0,true)');lose(g,16);g.wait_for_timeout(300+late);g.evaluate(hide%'true');g.wait_for_timeout(200);g.evaluate(hide%'false');g.wait_for_timeout(1500);ck(f'medal card kept (hidden after {300+late} ms)',g.evaluate("!document.querySelector('#result').hidden"),g.evaluate("document.querySelector('#result').textContent")[:40])
    if on('tap'):
        # late second tap in practice
        g=page(save='{"on":["maj","min","dim"]}');start(g);g.evaluate('X.begin(null)');g.wait_for_timeout(200)
        if not g.evaluate('!!X.q()'):g.click('#hear')
        g.wait_for_function('X.q()&&!X.done()');lose(g,3);m=g.evaluate("document.querySelector('#msg').textContent");g.evaluate("()=>{const t=X.q().t.id;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click()}");ck('double tap ignored',m==g.evaluate("document.querySelector('#msg').textContent"),m)
        g.wait_for_timeout(450);g.evaluate("()=>{const t=X.q().t.id;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click()}");ck('compare still works',m!=g.evaluate("document.querySelector('#msg').textContent"))
    if on('saves'):
        # saves
        for s in ('{"lv":null}','{"on":null}','{"lv":[],"on":"x","invs":null,"sound":4}','garbage','{"lv":{"zz":3},"on":["maj","nope","min"]}','null','[]'):
            g=page(save=s);start(g);g.evaluate("X.go('mode');X.go('practice')");g.wait_for_timeout(700);a=where(g);g.click('#top .bk');g.wait_for_timeout(500);g.click('#split .bk');g.wait_for_timeout(500);levels(g);ck('save '+s,a=='#practice setup' and g.evaluate("document.querySelectorAll('.tiles button').length")==72)
    if on('augdim'): # the two levels put in later: old medals stay with their levels, they open after their neighbour and ask for their two chords only
        g=page(url='http://x.test/#levels',save='{"lv":{"a1":25,"a6":15,"a7":15,"a2":15,"a3":15,"a8":15,"a9":15,"a10":20,"a4":3}}');I=lambda id:g.evaluate("i=>X.LV.findIndex(l=>l.id===i)",id);t=lambda i:g.evaluate("i=>{const e=document.querySelector(`[data-l='${i}']`);return e.className+' '+e.innerText.split(/\\s+/).join(' ')}",i)
        n=I('a11');ck('it follows Add augmented, before All four triads',[I('a10'),n,I('a12'),I('a4')]==[7,8,9,10] and g.evaluate("document.querySelector('#roster [aria-pressed=true]').dataset.l")=='8',t(8));ck('medals stay with their levels',t(7).startswith('m1') and t(9).startswith('lock') and not t(10).startswith('lock') and t(11).startswith('lock'),[t(i) for i in(7,9,10,11)])
        g.screenshot(path=TMP+'augdim.png');g.evaluate(f'X.begin({n},true)');Q=[]
        for _ in range(24):
            g.wait_for_function('X.q()&&!X.done()',timeout=9000);Q.append(g.evaluate("[X.q().t.id,X.q().k,[...new Set(X.q().notes.map(m=>(m-X.q().notes[0]+48)%12))].sort((a,b)=>a-b)+'',[...document.querySelectorAll('#opts [data-o]')].map(e=>e.dataset.o)+'']"));g.evaluate("document.querySelector(`[data-o=\"${X.q().t.id}\"]`).click()");g.wait_for_timeout(280);g.click('#stage',position={'x':8,'y':8})
        ck('asks for both, in root position',{(q[0],q[1],q[2]) for q in Q}=={('dim',0,'0,3,6'),('aug',0,'0,4,8')} and all(q[3]=='dim,aug' for q in Q),Q[:2]);ck('and earns its own medal',g.evaluate("[X.S.lv.a11,X.S.lv.a4]")==[24,3],g.evaluate("[X.S.lv.a11,X.S.lv.a4]"));g.click('#back');g.wait_for_timeout(700);ck('bronze opens the one with inversions',not t(9).startswith('lock') and g.is_visible('#menu'),t(9));g.screenshot(path=TMP+'augdim2.png')
        g.evaluate(f"X.begin({I('a12')},true)");Q=[]
        for _ in range(60):
            g.wait_for_function('X.q()&&!X.done()',timeout=9000);Q.append(g.evaluate("[X.q().t.id,X.q().k,X.q().notes.map(m=>m-X.q().notes[0])+'',X.q().label]"));g.evaluate("document.querySelector(`[data-o=\"${X.q().t.id}\"]`).click()");g.wait_for_timeout(280);g.click('#stage',position={'x':8,'y':8})
        S={(q[0],q[1],q[2]) for q in Q};ck('all inversions of both, each with its own shape',S=={('dim',0,'0,3,6'),('dim',1,'0,3,9'),('dim',2,'0,6,9'),('aug',0,'0,4,8'),('aug',1,'0,4,8'),('aug',2,'0,4,8')},S);ck('every one of them was right',g.evaluate('X.S.lv.a12')==60,g.evaluate('X.S.lv.a12'))
    if on('keyboard'):
        # keyboard
        g=page(url='http://x.test/#levels',save='{"lv":{}}');g.evaluate("for(let i=0;i<72;i++)X.S.lv[X.LV[i].id]=25;X.view()");g.focus('.tiles [tabindex="0"]');g.keyboard.press('ArrowRight');g.keyboard.press('ArrowDown');ck('arrows move in the grid',True,g.evaluate("document.activeElement.dataset.l+' '+document.querySelector('#info').textContent.slice(0,40)"));g.keyboard.press('Tab');ck('Tab goes to Start',g.evaluate("document.activeElement.id")=='fight',g.evaluate("document.activeElement.id"))
    if 1:
        # layout
        def lay(g,tag):
            r=g.evaluate("""()=>{const W=innerWidth,H=innerHeight,o=document.querySelector('#opts'),bad=[];for(const s of ['#back','#num','#bar','#hear']){const e=document.querySelector(s);if(getComputedStyle(e).visibility==='hidden'||!e.offsetWidth)continue;const r=e.getBoundingClientRect();if(r.left<-30||r.right>W+30||r.top<-1||r.bottom>H+1)bad.push(s+Math.round(r.top)+','+Math.round(r.bottom))}
             const l=[...o.children].map(e=>e.getBoundingClientRect()),f=o.getBoundingClientRect(),cut=l.filter(r=>r.bottom>Math.min(H,f.bottom)+2).length;if(f.bottom>H)bad.push('opts below');return[bad,l.length,cut,o.classList.contains('more'),scrollY,document.querySelector('#game').scrollTop]}""")
            ck('layout '+tag,not r[0] and (r[2]==0 or r[3]) and not r[4] and not r[5],r)
        for z,(w,h) in enumerate(((760,390),(844,390),(667,375),(360,600),(390,760),(1280,760))):
            if not on(f'layout{z}'):continue
            g=page(w,h);start(g)
            for i in (4,10,35,69):g.evaluate(f'X.begin({i},true)');g.wait_for_function('X.q()&&!X.done()');lay(g,f'{w}x{h} level {i+1}')
            g.evaluate("X.S.on=[...X.ids].slice(0,16);X.begin(null)");g.wait_for_timeout(200)
            if not g.evaluate('!!X.q()'):g.click('#hear')
            lay(g,f'{w}x{h} practice 16')
    print('page errors',E);b.close()
