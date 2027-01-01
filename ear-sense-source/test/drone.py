"""Checks for the drone: the choice after Play, notes against the key, key changes, the cadence, and that nothing piles up over a long run.
python drone.py [part ...]   parts: split theory keys wrong breath ends away options save repeat reset long sound layout"""
import sys
from shot import levels,load,serve,ROOT,TMP
from drone_spy import SPY,HIDE
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8');PART=sys.argv[1:];on=lambda n:not PART or n in PART
def ck(n,ok,x=''):print('ok  ' if ok else 'FAIL',n,x,flush=True)
RIGHT="()=>document.querySelector(`[data-o=\"${X.q().t.id}\"]`).click()"
WRONG="()=>{const t=X.q().t.id;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click()}"
src=load().replace('window.X={','window.X={fxs,sung:()=>cur?cur.g.gain.value:0,key:()=>key,hum:()=>hum,ready:()=>!!humB,setKey:k=>{key=k},step,homeward,setQ:x=>{q=x},setC:c=>{C=c},hz,choir,tune:()=>tune,isOpen,held:()=>held,cur:()=>cur,line:()=>line,cache,tone,turnTo,')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis','--autoplay-policy=no-user-gesture-required']);E=[]
    def page(w=390,h=760,save=None,url='http://x.test/',init='',late=False):
        g=b.new_context(viewport={'width':w,'height':h}).new_page();g.on('pageerror',lambda e:E.append(str(e)));g.add_init_script(SPY+init)
        if save:g.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('chords1',%r)}"%save)
        g.route('**/*',serve(src,late));g.goto(url,wait_until='domcontentloaded');g.wait_for_timeout(500);return g
    def start(g):g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(300)
    asks=lambda g:g.wait_for_function('X.q()&&!X.done()',timeout=12000)
    L=lambda g,id:g.evaluate("i=>X.LV.findIndex(l=>l.id===i)",id)
    where=lambda g:g.evaluate("location.hash+' '+['title','split','menu','setup','options','game'].filter(i=>!document.getElementById(i).hidden)")
    hums="[...SRC].filter(s=>s.loop&&s.buffer.duration===12).length"
    def play(g,id,rerun='true'):g.evaluate(f'X.begin({L(g,id)},{rerun})');asks(g)
    if on('split'):
        for w,h,a,c in((390,760,(195,130),(195,380)),(844,390,(130,200),(420,200))):
            g=page(w,h);start(g);g.click('[data-go=mode]');g.wait_for_timeout(900);ck(f'{w}x{h} Play asks chords or drone',where(g)=='#mode split',where(g))
            g.mouse.click(*c);g.wait_for_timeout(800);ck('the drone half opens its list',where(g)=='#levels menu' and g.evaluate("document.querySelectorAll('.tiles button').length")==20,where(g))
            g.click('#top .bk');g.wait_for_timeout(500);ck('arrow back to the choice',where(g)=='#mode split',where(g));g.wait_for_timeout(500);g.mouse.click(*a);g.wait_for_timeout(800);ck('the chord half opens its list',g.evaluate("document.querySelectorAll('.tiles button').length")==72)
        g2=page(late=True);g2.wait_for_function('window.DRAGON_TALL',timeout=9000);start(g2);levels(g2,'drone');g2.click('#top .bk');g2.wait_for_timeout(700);ck('the back arrow does not wake the dragon',where(g2)=='#mode split' and g2.evaluate("!document.querySelector('#dragon')"),where(g2));g2.click('#split .bk');g2.wait_for_timeout(700);ck('and leads to the title',where(g2).endswith(' title'),where(g2));g2.click('[data-go=mode]');g2.wait_for_timeout(500);g2.mouse.click(195,380);g2.wait_for_timeout(200);g2.mouse.click(195,380);g2.wait_for_timeout(1200);ck('two quick taps on the dragon choose nothing',where(g2)=='#mode split',where(g2));g2.mouse.click(195,380);g2.wait_for_timeout(700);ck('a tap afterwards does',where(g2)=='#levels menu',where(g2))
        g.go_back();g.wait_for_timeout(300);g.go_back();g.wait_for_timeout(300);ck('phone back, twice, is the title',where(g).endswith(' title'),where(g))
        g.click('[data-go=mode]');g.wait_for_timeout(700);g.focus('[data-book=drone]');g.keyboard.press('Enter');g.keyboard.press('Enter');g.wait_for_timeout(700);ck('Enter works, twice does no harm',where(g)=='#levels menu',where(g))
        g.reload();g.wait_for_timeout(500);ck('a reload stays with the drone',g.evaluate("document.querySelectorAll('.tiles button').length")==20,where(g))
        g.evaluate('X.S.lv.n1=20;X.view()');g.click('[data-l="73"]');g.wait_for_timeout(200);g.click('#fight');g.wait_for_timeout(500);g.click('#back');g.wait_for_timeout(500);ck('back from a drone level',where(g)=='#levels menu' and g.evaluate("document.querySelector('#roster [aria-pressed=true]').dataset.l")=='73',where(g))
        g.focus('[data-l="73"]');[g.keyboard.press('ArrowLeft') for _ in range(4)];a=g.evaluate("document.activeElement.dataset.l");g.keyboard.press('End');[g.keyboard.press('ArrowDown') for _ in range(20)];ck('arrow keys stay inside the drone list',a=='72' and g.evaluate("document.activeElement.dataset.l")=='91',a)
    if on('theory'): # against a table typed by hand
        REF={'~0':(0,'1','Do'),'~1':(1,'♭2','Re♭'),'~2':(2,'2','Re'),'~3':(3,'♭3','Mi♭'),'~4':(4,'3','Mi'),'~5':(5,'4','Fa'),'~6':(6,'♯4','Fa♯'),'~7':(7,'5','Sol'),'~8':(8,'♭6','La♭'),'~9':(9,'6','La'),'~10':(10,'♭7','Ti♭'),'~11':(11,'7','Ti')}
        LET={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11};pc=lambda n:(LET[n[0]]+n.count('♯')-n.count('♭'))%12
        g=page();start(g);bad=[];n=0
        for label in(1,2):
            R=g.evaluate("""l=>{X.S.label=l;const o=[];for(const v of X.LV.filter(v=>v.steps)){X.setC({...v,streak:0});for(let k=0;k<12;k++){X.setKey(k);for(const id of v.on)for(let r=0;r<(v.wide?8:1);r++){const q=X.step(X.T[id]);X.setQ(q);o.push([v.id,k,id,q.notes[0],q.names,q.label,X.T[id].name,v.minor,v.wide,X.homeward().map(e=>e[0][0])])}}}X.setQ(null);X.setC(X.S);return o}""",('num','do')[label-1])
            span={}
            for id,k,s,m,nm,lab,nm2,minor,wide,walk in R:
                n+=1;d=(m-k)%12;scale=(0,2,3,5,7,8,10) if minor else (0,2,4,5,7,9,11)
                ok=d==REF[s][0] and lab==nm2==REF[s][label] and pc(nm[0])==m%12 and pc(nm[2])==k and 48<=m<=77 and walk[0]==m and (walk[-1]-k)%12==0 and all((x-k)%12 in scale for x in walk[1:]) and all(0<abs(x-y)<4 for x,y in zip(walk,walk[1:])) and len({x<y for x,y in zip(walk,walk[1:])})<2 and min(walk)>=48 and max(walk)<=77
                if not ok:bad.append((id,k,s,m,nm,lab,walk))
                if wide:span.setdefault((id,k,s),set()).add(m)
            ck('the wide levels use two octaves',sum(len(v)>1 for v in span.values())>.95*len(span))
        ck(f'{n} notes: pitch, name, label and way home',not bad,bad[:4])
        ck('levels grow by small steps, own ids',g.evaluate("(()=>{const i=X.LV.map(l=>l.id);return new Set(i).size===107&&X.LV.filter(l=>l.steps).every((l,i)=>l.id==='n'+(i+1)&&l.n===i+1)})()"))
        # the drone really sounds the key: its strongest low tone, at the speed it is played
        import numpy as np
        o=np.array(g.evaluate("Array.from(X.choir(8000).subarray(0,96000))"));S=abs(np.fft.rfft(o));f=np.fft.rfftfreq(96000,1/8000);pk=sorted(f[np.argsort(-S)[:6]]);root=440*2**((38-69)/12);ck('drone recording is a root with fifth and octaves',all(min(abs(12*np.log2(x/root)-t) for t in(0,7,12,19,24,28,31))<.1 for x in pk),[round(12*np.log2(x/root),2) for x in pk])
    if on('keys'): # one key for five right answers, then the cadence and another key
        g=page(init="");start(g);g.evaluate('X.go("mode")');g.wait_for_function('X.ready()',timeout=9000);g.evaluate('LOG.length=0');play(g,'n6');K=[];W=[];Q=[]
        ck('the first key gets its cadence',g.evaluate("LOG.filter(s=>s.len>2.9&&s.len<3&&!s.loop).length")==1 and g.evaluate(hums)==1)
        for n in range(16):
            asks(g);K.append(g.evaluate('X.key()'));h=g.evaluate('X.hum().k');assert h==K[-1];m=g.evaluate("[X.hum().s.playbackRate.value,X.hum().at<=X.hum().g.context.currentTime]");rate=2**(((K[-1]+3)%12-5)/12);assert abs(m[0]-rate)<1e-4 and m[1],(m,rate)
            g.evaluate('LOG.length=0');W.append(round(g.evaluate("async()=>{const c=X.q(),t=performance.now();document.querySelector(`[data-o=\"${c.t.id}\"]`).click();await new Promise(r=>setTimeout(r,300));window.N=LOG.filter(s=>!s.loop).length;while(X.q()===c||!X.q())await new Promise(r=>setTimeout(r,8));return performance.now()-t}")));Q.append(g.evaluate('N'))
        ck('a key lasts five right answers',all((K[i]==K[i-1])==(i%5!=0) for i in range(1,16)),K);ck('quick inside a key',all(800<w<1000 for i,w in enumerate(W) if i%5!=4),W);ck('the change takes 3 to 5.5 s',all(3000<w<5500 for i,w in enumerate(W) if i%5==4),W[4::5])
        ck('one small sound per answer inside a key, a storm at the change',all(q==1 for i,q in enumerate(Q) if i%5!=4) and all(q>10 for q in Q[4::5]),Q);ck('one drone',g.evaluate(hums)==1)
        for _ in range(4):asks(g);g.evaluate(RIGHT);g.wait_for_timeout(200);asks(g)
        # the 20th is due: skip everything by tapping
        k=g.evaluate('X.key()');g.evaluate('X.C().streak=19');g.evaluate(RIGHT);g.wait_for_timeout(350);g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(350);c=g.evaluate("[X.key(),!!X.q()]");g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(80);ck('taps skip the show, then the cadence',c[0]!=k and not c[1] and g.evaluate('!!X.q()&&!X.done()'),c);g.wait_for_timeout(600);ck('and the drone is there at once',g.evaluate(hums)==1 and g.evaluate('X.hum().g.gain.value')>.1,g.evaluate('X.hum().g.gain.value'));ck('no cadence picture left',g.evaluate("!document.querySelector('#verdict .deg,#verdict .key')"));g.wait_for_timeout(700);ck('none comes later',g.evaluate("!document.querySelector('#verdict .deg,#verdict .key')"))
    if on('wrong'):
        g=page(late=False);start(g);play(g,'n6');k=g.evaluate('X.key()');g.wait_for_timeout(300);g.evaluate('LOG.length=0');s=g.evaluate('X.homeward().length');g.evaluate(WRONG);g.wait_for_timeout(1200);ck('the note walks home',g.evaluate("LOG.filter(s=>!s.loop).some(s=>Math.abs(s.len-%f)<.02)"%((s-1)*.26+.9)),s);asks(g);ck('a miss keeps the key',g.evaluate('X.key()')==k and g.evaluate(hums)==1)
        g.evaluate('X.C().streak=17');g.evaluate(WRONG);g.wait_for_timeout(300);asks(g);ck('17 in a row is no medal yet',g.is_hidden('#result'));g.evaluate('X.C().streak=22');g.evaluate(WRONG);g.wait_for_selector('#result:not([hidden])',timeout=6000);g.wait_for_timeout(700);ck('the medal card silences the drone',g.evaluate(hums)==0 and 'Bronze, 22' in g.inner_text('#result') and 'Silver is at 30' in g.inner_text('#result'),g.inner_text('#result'));g.click('[data-r=again]');asks(g);ck('Again plays on',g.evaluate(hums)==1)
        for i in range(3):g.wait_for_function('X.q()&&X.done()',timeout=9000);asks(g) if i<2 else None
        g.wait_for_timeout(700);ck('nobody there: paused, silent',g.evaluate(hums)==0 and 'Paused' in g.inner_text('#msg'));k=g.evaluate('X.key()');g.click('#hear');asks(g);ck('Play goes on in the same key',g.evaluate('X.key()')==k and g.evaluate(hums)==1)
        g.click('#back');g.wait_for_timeout(700);ck('leaving ends the drone and every sound',g.evaluate('[...SRC].filter(s=>s.loop).length')==0,where(g))
        g.evaluate(f'X.begin({L(g,"n6")},true)');g.wait_for_function("document.querySelector('.deg')");g.evaluate("()=>{const l=X.line();document.querySelector('#back').click();window.LATE=-1;setTimeout(()=>{LATE=l.out.gain.value>.02||X.line()===l?1:0},250)}");g.wait_for_timeout(2500);ck('and no blast comes after leaving',g.evaluate('LATE')==0,g.evaluate('LATE'));ck('leaving during the cadence: no drone, no picture',g.evaluate(hums)==0 and g.evaluate("!X.hum()&&!document.querySelector('.deg')"))
        play(g,'n1');g.evaluate('X.begin(0,true)');asks(g);g.wait_for_timeout(600);ck('chords have no drone',g.evaluate(hums)==0 and g.evaluate("X.LV[0].id==='a1'&&!X.C().steps"))
    if on('breath'): # after a miss the drone is alone before the next note, by itself or by hand, and notes ring for long
        g=page();start(g);play(g,'n6');g.wait_for_timeout(400);ck('a note over the drone rings over 4 s',g.evaluate("Math.max(...LOG.filter(s=>!s.loop).slice(-1).map(s=>s.len))")>4,g.evaluate("LOG.slice(-1)[0].len"));ck('long notes only, none of the other kind',g.evaluate("Object.keys(X.cache).every(k=>k.startsWith('piano+'))"))
        gap="()=>{const L=LOG.filter(s=>!s.loop),n=L[L.length-1],w=L[L.length-2];return[+(w.at+w.len-.1-(n.at-.1)).toFixed(2),+(n.at-w.at-w.len).toFixed(2),+w.len.toFixed(2),+n.len.toFixed(2)]}"
        for n in range(3):
            asks(g);g.evaluate("LOG.length=0");g.evaluate(WRONG);g.wait_for_timeout(200);asks(g);g.wait_for_timeout(30);r=g.evaluate(gap);ck('walk home, then the drone alone for 1.2 to 1.8 s, then the note',1.2<r[1]<1.8 and r[3]>4 and g.evaluate('X.hum().g.gain.value')>.15,r)
        g.evaluate(WRONG);g.wait_for_timeout(900);g.evaluate("window.T=performance.now();LOG.length=0");g.click('#stage',position={'x':8,'y':8});asks(g);r=g.evaluate("[performance.now()-T,LOG.filter(s=>!s.loop).length]");ck('a tap shortens it, to a pause of 0.9 s',800<r[0]<1150 and r[1]==1,r)
        # taps are made inside the page, at exact times: before the walk home (0.38 s after the miss) and during it
        for w in (290,700):
            asks(g);g.wait_for_timeout(200);r=g.evaluate("async w=>{const c=X.q(),t=c.t.id,z=ms=>new Promise(r=>setTimeout(r,ms)),walks=()=>LOG.filter(s=>!s.loop&&s.len<4&&s.len>.85).length,s=document.querySelector('#stage');LOG.length=0;[...document.querySelectorAll('[data-o]')].find(b=>b.dataset.o!==t).click();await z(w);const a=walks();s.click();await z(120);const v=X.sung();s.click();await z(60);const on=X.q()!==c&&!X.done();await z(700);return[a,walks()-a,on,v]}",w)
            ck('two taps go straight on',r[2],(w,r));ck('no walk comes after the taps, and one under way falls silent',r[0]==(w>380) and r[1]==0 and r[3]<.01,(w,r))
        g.evaluate("window.T=performance.now()");g.evaluate(RIGHT);g.wait_for_timeout(20);asks(g);r=g.evaluate('performance.now()-T');ck('after a right answer it is as quick as ever',800<r<1000,r)
        for _ in range(3):g.wait_for_function('X.q()&&X.done()',timeout=9000);g.wait_for_timeout(100);g.wait_for_function("X.q()&&!X.done()||document.querySelector('#msg').textContent.includes('Paused')",timeout=9000)
        g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(1300);ck('paused stays paused when the screen is tapped',g.evaluate('X.done()') and 'Paused' in g.inner_text('#msg'))
        g.evaluate("X.S.book='chords';X.begin(0,true)");asks(g);g.wait_for_timeout(200);ck('chords keep their own length',2.9<g.evaluate("LOG.slice(-1)[0].len")<3.1,g.evaluate("LOG.slice(-1)[0].len"))
    if on('ends'): # nothing of the old key's note over the new key or under the card, and long notes of every instrument outlast the short ones
        for snd in('organ','piano'):
            g=page();start(g);g.evaluate("s=>{X.turnTo('drone');X.S.cad=false;X.S.sound=X.S.snd.drone=s}",snd);play(g,'n4');g.wait_for_timeout(300);g.evaluate('X.C().streak=4');k=g.evaluate('X.key()');g.evaluate(RIGHT);g.wait_for_function('k=>X.key()!==null&&X.key()!==k&&X.hum()&&X.hum().k===X.key()',arg=k,timeout=9000);g.wait_for_timeout(130);ck(f'{snd}: no cadence, the old note makes way for the new key',g.evaluate('X.cur().g.gain.value')<.01 and not g.evaluate('!!X.q()'),g.evaluate('X.cur().g.gain.value'))
            asks(g);g.wait_for_timeout(200);ck('  and the next note sounds in full',g.evaluate('X.cur().g.gain.value')>.99);g.evaluate('X.C().streak=22');g.evaluate(WRONG);g.wait_for_selector('#result:not([hidden])',timeout=9000);g.wait_for_timeout(130);ck('  the missed note ends with the drone at the card',g.evaluate('X.cur().g.gain.value')<.01 and g.evaluate('!X.hum()'),g.evaluate('X.cur().g.gain.value'))
        r=g.evaluate("""()=>{const sr=12000,at=(k,m,t)=>{let e=0;for(let q=0;q<16;q++){const y=X.tone(k,m,sr),f=x=>{let s=1e-9;for(let i=x*sr|0,j=0;j<1200;j++)s+=(y[i+j]||0)**2;return Math.log10(s)};e+=(f(t)-f(.05))*10/16}return e};return['piano','guitar'].map(k=>[48,53,58,63,68,73].map(m=>+(at(k+'+',m,1.5)-at(k,m,1.5)).toFixed(1)))}""");ck('low or high, a long note is louder after 1.5 s than a short one (dB)',all(sum(x)/3>1.2 for a in r for x in(a[:3],a[3:])),r)
    if on('away'):
        g=page();start(g);play(g,'n9');q=g.evaluate("X.q().t.id+' '+X.q().notes+' '+X.key()");g.evaluate(HIDE,True);g.wait_for_timeout(200);g.evaluate(HIDE,False);g.wait_for_timeout(700);ck('back from another app: silent, the note waits',g.evaluate(hums)==0 and 'The same note is waiting' in g.inner_text('#msg'))
        g.click('#hear');asks(g);ck('same note, same key, drone back',q==g.evaluate("X.q().t.id+' '+X.q().notes+' '+X.key()") and g.evaluate(hums)==1,q)
        g.evaluate('X.C().streak=4');g.evaluate(RIGHT);g.wait_for_timeout(1700);g.evaluate(HIDE,True);g.wait_for_timeout(200);g.evaluate(HIDE,False);g.wait_for_timeout(500);ck('away during the cadence: silent',g.evaluate(hums)==0 and not g.evaluate('!!X.q()'));g.click('#hear');asks(g);ck('and on again, streak kept',g.evaluate('X.C().streak')==5 and g.evaluate(hums)==1)
    if on('options'):
        g=page();start(g);g.click('[data-go=options]');g.wait_for_timeout(700);g.click('[data-s="n:do"]');g.click('[data-s=cad]');g.screenshot(path=TMP+'drone_options.png');g.reload();g.wait_for_timeout(500);ck('options kept',g.evaluate("X.S.label==='do'&&X.S.cad===false"))
        g.mouse.click(5,300);g.evaluate('X.go("mode")');g.wait_for_function('X.ready()',timeout=9000);g.evaluate('LOG.length=0');t=g.evaluate('performance.now()');play(g,'n2');ck('without the cadence only the drone comes',g.evaluate("LOG.filter(s=>s.len>2.9&&s.len<3&&!s.loop).length")==0 and g.evaluate(hums)==1);ck('buttons in syllables',g.inner_text('#opts').split()==['Do','Mi','Sol'],g.inner_text('#opts').split())
        # a celebration skipped at once: the new key must not flash the screen a second time within 0.42 s
        asks(g);g.evaluate("()=>{X.C().streak=4;window.Z=[];for(const k of['zoom','lum']){let v=X.FX[k];Object.defineProperty(X.FX,k,{get:()=>v,set:x=>{v=x;Z.push([k,x])}})}}");g.evaluate("async()=>{document.querySelector(`[data-o=\"${X.q().t.id}\"]`).click();await new Promise(r=>setTimeout(r,275));document.querySelector('#stage').click();await new Promise(r=>setTimeout(r,300))}")
        z=g.evaluate('Z');t=sorted(x for k,x in z);ck('flashes stay 0.42 s apart',g.evaluate("!!document.querySelector('#verdict .key')") and all(b-a<.06 or b-a>.42 for a,b in zip(t,t[1:])),z)
    if on('save'): # old progress is untouched, drone medals open drone levels only
        old='{"on":["maj","min"],"inv":true,"invs":[1,2],"name":false,"root":"random","sound":"guitar","r":40,"n":50,"streak":3,"best":31,"timed":true,"fx":true,"voice":false,"drums":false,"lv":{"a1":25,"a6":16,"a7":15}}'
        import json
        g=page(save=old);start(g);levels(g);ck('chord medals are there',g.evaluate("document.querySelectorAll('.tiles .m0,.tiles .m2').length")==3 and g.evaluate("document.querySelector('#roster [aria-pressed=true]').dataset.l")=='3')
        g.click('#top .bk');g.wait_for_timeout(500);g.evaluate("document.querySelector('[data-book=drone]').click()");g.wait_for_timeout(700);ck('the drone starts at its level 1',g.evaluate("document.querySelectorAll('.tiles button:not(.lock)').length")==1 and g.evaluate("document.querySelector('#roster [aria-pressed=true]').dataset.l")=='72')
        g.click('#fight');asks(g);g.evaluate('X.C().streak=14');g.evaluate(RIGHT);g.wait_for_timeout(200);ck('15 is a flame, not a medal',g.inner_text('#cut small')=='15 in a row' and 'Bronze at 20' in g.inner_text('#goal') and not g.evaluate('X.isOpen(73)'),g.inner_text('#cut small'));asks(g);g.evaluate('X.C().streak=19');g.evaluate(RIGHT);g.wait_for_timeout(200);ck('bronze opens drone level 2',g.inner_text('#cut small')=='Level 2 unlocked',g.inner_text('#cut small'));s=g.evaluate('JSON.parse(localStorage.chords1)');o=json.loads(old);ck('old progress unchanged',s['lv']=={**o['lv'],'n1':20} and all(s[k]==o[k] for k in('on','inv','invs','sound','streak','voice','drums')),s['lv'])
        g=page(save='{"book":"zz","label":7,"cad":"no","on":["~1","maj","min"],"lv":{"n3":3}}',url='http://x.test/#levels');ck('a damaged save does no harm',where(g)=='#levels menu' and g.evaluate("X.S.on+''==='maj,min'&&X.S.label==='num'&&X.S.cad===true"))
    if on('repeat'): # no note twice in a row, not over a new key, a miss or an absence either; the two notes of level 1 at most twice
        g=page(init="{const f=window.setTimeout;window.setTimeout=(a,t,...r)=>f(a,t>100?t/12:t,...r)}");start(g)
        for id in('n1','n2','n6','n15','n16','n20'):
            play(g,id);Q=[]
            for i in range(60):
                asks(g);Q.append(g.evaluate('X.q().t.id'));g.evaluate(WRONG if i%7==6 else RIGHT)
                if i%20==10:g.wait_for_timeout(30);g.evaluate(HIDE,True);g.evaluate(HIDE,False);g.wait_for_timeout(80);g.click('#hear')
                g.wait_for_timeout(20)
                if g.is_visible('#result'):g.click('[data-r=again]')
            m=r=1
            for x,y in zip(Q,Q[1:]):r=r+1 if x==y else 1;m=max(m,r)
            ck(f'{id}: 60 notes, longest repeat {m}',m==(2 if id=='n1' else 1) and set(Q)<=set(g.evaluate('X.C().on')) and len(set(Q))>=min(9,len(g.evaluate('X.C().on'))),' '.join(x[1:] for x in Q))
        play(g,'n6');a=g.evaluate('X.q().t.id');g.evaluate(HIDE,True);g.evaluate(HIDE,False);g.wait_for_timeout(80);g.click('#hear');asks(g);b0=g.evaluate('X.q().t.id');g.evaluate(RIGHT);g.wait_for_timeout(20);asks(g);ck('a note left waiting comes back itself, then another',a==b0!=g.evaluate('X.q().t.id'))
    if on('reset'): # each book alone, and only on a second tap
        g=page(save='{"r":40,"n":50,"best":31,"book":"drone","lv":{"a1":25,"a6":16,"n1":35,"n2":20,"n3":19}}');start(g);lv=lambda:g.evaluate('JSON.parse(localStorage.chords1).lv');say=lambda:g.inner_text('#erased')
        levels(g,'drone');ck('medals at 20, 30 and 35',g.evaluate("['m2','m0'].every((c,i)=>document.querySelector(`[data-l=\"${72+i}\"]`).className===c)&&document.querySelector('[data-l=\"74\"]').className===''&&document.querySelector('[data-l=\"75\"]').className==='lock'") and g.inner_text('#info ul').split()==['20','30','35'],g.inner_text('#info ul').split())
        g.click('#top .bk');g.wait_for_timeout(500);B=lambda:(g.evaluate("X.go('options')"),g.wait_for_timeout(200));B();D='[data-wipe=drone]';H='[data-wipe=chords]';all5=lv()
        g.click(D);g.wait_for_timeout(100);g.locator(D).scroll_into_view_if_needed();g.screenshot(path=TMP+'reset_ask.png');ck('one tap only asks',lv()==all5 and '3 drone levels' in say() and g.inner_text(D)=='Tap again',say())
        g.evaluate("X.go('levels')");g.wait_for_timeout(200);B();g.wait_for_timeout(500);ck('leaving the page takes the question back',g.inner_text(D)=='Reset drone' and say()=='');g.click(D);ck('so the next tap only asks again',lv()==all5 and g.inner_text(D)=='Tap again');g.wait_for_timeout(5300);ck('no second tap: nothing happens',lv()==all5 and g.inner_text(D)=='Reset drone' and 'Nothing' in say(),say())
        g.dblclick(D);ck('a double tap only asks',lv()==all5 and g.inner_text(D)=='Tap again',say());g.set_input_files('#file',files=[{'name':'x.json','mimeType':'application/json','buffer':b'{"lv":{"a2":17}}'}]);g.wait_for_timeout(300);all5=lv();ck('loading a file takes the question back',all5.get('a2')==17 and g.inner_text(D)=='Reset drone');ck('and says what it did','improved' in g.text_content('#moved'),g.text_content('#moved'))
        g.focus(D);[(g.keyboard.down('Enter'),g.wait_for_timeout(200)) for _ in range(6)];g.keyboard.up('Enter');ck('a held key only asks',lv()==all5 and g.inner_text(D)=='Tap again',say());g.wait_for_timeout(5200)
        g.click(D);g.wait_for_timeout(700);g.click(D);ck('the drone alone is reset',lv()=={'a1':25,'a2':17,'a6':16} and g.inner_text(D)=='Reset drone',say());g.click(D);ck('nothing left to reset',say()=='Nothing to reset in drone.',say())
        g.evaluate("X.go('mode');document.querySelector('[data-book=drone]').click()");g.wait_for_timeout(800);ck('the drone list starts over, at level 1',g.evaluate("document.querySelectorAll('.tiles button:not(.lock)').length")==1 and g.evaluate("document.querySelector('#roster [aria-pressed=true]').dataset.l")=='72',g.evaluate("[document.querySelectorAll('.tiles button:not(.lock)').length,document.querySelector('#roster [aria-pressed=true]').dataset.l,X.S.lv,X.S.book]"));g.click('#top .bk');g.wait_for_timeout(500);g.evaluate("document.querySelector('[data-book=chords]').click()");g.wait_for_timeout(700);ck('the chord medals are still there',g.evaluate("document.querySelectorAll('.tiles .m0,.tiles .m2').length")==3)
        g=page(save='{"book":"chords","r":40,"n":50,"lv":{"a1":25,"a6":16,"n1":35}}');start(g);B();ck('one reset for each mode',g.evaluate("[...document.querySelectorAll('[data-wipe]')].filter(e=>e.offsetWidth).map(e=>e.dataset.wipe)+''")=='chords,drone,moves');g.click(H);g.wait_for_timeout(700);g.click(H);ck('the answer stands under its button',g.evaluate("document.querySelector('#erased').previousElementSibling.contains(document.querySelector('[data-wipe=chords]'))"));ck('the chords alone are reset',lv()=={'n1':35} and g.evaluate('X.S.n')==50,say());g.reload();g.wait_for_timeout(500);ck('and stay so after a reload',lv()=={'n1':35})
    if on('long'): # what is alive after 10 answers and after 40 must be the same
        g=page();start(g);play(g,'n6');A=[]
        for n in range(40):
            asks(g)
            if n%5==2:g.wait_for_timeout(60);A.append(g.evaluate("[SRC.size,OUT.size,document.querySelectorAll('*').length,"+hums+"]"))
            g.evaluate(RIGHT);g.wait_for_timeout(250)
            if n%5==4: # hurry through the show
                g.click('#stage',position={'x':8,'y':8});g.wait_for_timeout(1500)
                if not g.evaluate('!!X.q()'):g.click('#stage',position={'x':8,'y':8})
        ck('sounds, lines, page parts and drones do not pile up',max(a[0] for a in A[2:])<=max(A[0][0],A[1][0])+2 and max(a[1] for a in A)<=7 and max(a[2] for a in A)-min(a[2] for a in A)<40 and all(a[3]==1 for a in A),A)
    if on('sound'): # what comes out of the loudspeaker
        import numpy as np
        REC="""{const oc=AudioNode.prototype.connect;window.REC=[];AudioNode.prototype.connect=function(d,...a){if(d instanceof AudioDestinationNode&&!this.__tap){const c=this.context;if(!c.__m){c.__m=c.createGain();c.__m.__tap=1;const s=c.createScriptProcessor(4096,1,1);s.__tap=1;s.onaudioprocess=e=>{REC.push([e.playbackTime,new Float32Array(e.inputBuffer.getChannelData(0))])};oc.call(c.__m,s);oc.call(s,c.destination);oc.call(c.__m,c.destination)}return oc.call(this,c.__m)}return oc.call(this,d,...a)}}"""
        g=page(init=REC);start(g);g.evaluate("X.S.drums=false");g.evaluate('X.go("mode")');g.wait_for_function('X.ready()',timeout=9000);M=[];ct=lambda:g.evaluate('X.hum()?X.hum().g.context.currentTime:0')
        for st in(3,14,29):
            play(g,'n6');g.evaluate(f'X.C().streak={st}');g.wait_for_timeout(1000);g.evaluate(RIGHT);t=ct();M.append((st+1,'in key',t-.9,t));g.wait_for_timeout(300);asks(g)
            if st==3:g.wait_for_timeout(500);g.evaluate(RIGHT);t=ct();asks(g);M.append((5,'change',t,ct()))
            else:M.append((st+1,'change',t,ct()))
            g.wait_for_timeout(900);t=ct();M.append((st+1,'new key',t-.9,t))
        g.wait_for_timeout(400);R=g.evaluate('REC.map(r=>r[0])');Y=[]
        for i in range(0,len(R),60):Y+=g.evaluate('k=>REC.slice(k,k+60).map(r=>Array.from(r[1]))',i)
        sr=round(4096/np.median(np.diff(R)));y=np.zeros(int((R[-1]-R[0])*sr)+8192)
        for t,k in zip(R,Y):i=round((t-R[0])*sr);y[i:i+4096]=np.array(k)[:len(y)-i]
        for n,w,a,z in M:s=y[int((a-R[0])*sr):int((z-R[0])*sr)];print(f'    {n:2} {w:8} peak {abs(s).max():.2f} loudness {20*np.log10(s.std()+1e-9):.0f} dB')
        ck('never clips',abs(y).max()<.95,round(float(abs(y).max()),2))
    if on('layout'):
        for w,h in((390,760),(360,600),(844,390),(667,375),(1280,760),(412,915)):
            g=page(w,h,save='{"label":"do","cad":false}');start(g)
            for id in('n1','n4','n14','n15'):
                play(g,id);r=g.evaluate("""()=>{const o=document.querySelector('#opts'),f=o.getBoundingClientRect(),bad=[];for(const e of o.children){const r=e.getBoundingClientRect();if(r.bottom>Math.min(innerHeight,f.bottom)+2||r.left<0||r.right>innerWidth||r.height<44||e.scrollWidth>e.clientWidth+1)bad.push(e.textContent)}const h=document.querySelector('#hear').getBoundingClientRect();if(h.top<0||h.bottom>innerHeight)bad.push('replay');return bad}""");ck(f'{w}x{h} {id} fits',not r,r)
    print('page errors',E);b.close()
