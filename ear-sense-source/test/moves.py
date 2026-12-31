"""Checks for the progressions: the chords and their voices against the numbers, the slots, the clock, another home, the cadence, and that nothing piles up.
python moves.py [part ...]   parts: split theory play homes wrong clock away long sound layout"""
import sys,json
from collections import Counter
from shot import levels,load,serve,TMP
from drone_spy import SPY,HIDE
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8');PART=sys.argv[1:];on=lambda n:not PART or n in PART
def ck(n,ok,x=''):print('ok  ' if ok else 'FAIL',n,x,flush=True)
src=load().replace('window.X={','window.X={progress,route,voiced,reading,isOpen,held:()=>held,cur:()=>cur,soft:()=>soft,t0:()=>t0,setC:c=>{C=c},setL:i=>{lvl=i},setQ:x=>{q=x},phrase,choices,',1)
TAP="n=>document.querySelector(`#opts [data-o=\"^${n}\"]`).click()"
ALL="()=>{for(const n of X.q().seq)document.querySelector(`#opts [data-o=\"^${n}\"]`).click()}"
BAD="()=>{const q=X.q(),L=X.C().on.map(i=>i.slice(1));q.seq.forEach((n,i)=>{const m=i?n:L.find(x=>x!==n&&x!==q.seq[1]);document.querySelector(`#opts [data-o=\"^${m}\"]`).click()})}"
# typed by hand: steps from home of every note, the bass first
REF={'I':(0,'0,4,7'),'ii':(2,'2,5,9'),'iii':(4,'4,7,11'),'IV':(5,'0,5,9'),'V':(7,'2,7,11'),'vi':(9,'0,4,9'),'vii°':(11,'2,5,11'),'V/3':(11,'2,7,11'),'I/3':(4,'0,4,7'),'I/5':(7,'0,4,7'),'IV/3':(9,'0,5,9'),'ii/3':(5,'2,5,9')}
LET={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11};pc=lambda n:(LET[n[0]]+n.count('♯')-n.count('♭'))%12
NAME={'I':(0,''),'ii':(2,'m'),'iii':(4,'m'),'IV':(5,''),'V':(7,''),'vi':(9,'m'),'vii°':(11,'dim')}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-gpu','--disable-3d-apis','--autoplay-policy=no-user-gesture-required']);E=[]
    def page(w=390,h=760,save=None,late=False,init=''):
        g=b.new_context(viewport={'width':w,'height':h}).new_page();g.on('pageerror',lambda e:E.append(str(e)));g.add_init_script(SPY+init)
        if save:g.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('chords1',%r)}"%save)
        g.route('**/*',serve(src,late));g.goto('http://x.test/',wait_until='domcontentloaded');g.wait_for_timeout(500);g.click('#title',position={'x':20,'y':20});g.wait_for_timeout(300);return g
    asks=lambda g:g.wait_for_function('X.q()&&!X.done()&&X.q().sure===undefined',timeout=15000)
    L=lambda g,id:g.evaluate("i=>X.LV.findIndex(l=>l.id===i)",id)
    where=lambda g:g.evaluate("location.hash+' '+['title','split','menu','setup','own','options','game'].filter(i=>!document.getElementById(i).hidden)")
    def play(g,id):g.evaluate(f'X.begin({L(g,id)},true)');asks(g)
    slots=lambda g:g.evaluate("[...document.querySelectorAll('#slots button')].map(e=>e.className+':'+e.textContent)")
    if on('split'):
        for w,h,P in((390,760,((200,130),(200,380),(200,630))),(844,390,((130,200),(420,200),(720,200)))):
            g=page(w,h)
            for (x,y),n,name in zip(P,(72,20,15),('chords','drone','moves')):
                g.click('[data-go=mode]');g.wait_for_timeout(700);g.mouse.click(x,y);g.wait_for_timeout(800);ck(f'{w}x{h} {name} opens its list',where(g)=='#levels menu' and g.evaluate("document.querySelectorAll('.tiles button').length")==n and g.evaluate('X.S.book')==name,where(g))
                g.click('#top .bk');g.wait_for_timeout(500);g.click('#split .bk');g.wait_for_timeout(500)
        g.reload();g.wait_for_timeout(400);ck('the choice is remembered',g.evaluate('X.S.book')=='moves')
        g=page(save='{"book":"moves","n":5,"r":4,"lv":{"a1":25,"n1":22,"r1":12,"r2":5}}');levels(g,'moves');ck('medals at 5, 10 and 15',g.evaluate("[...document.querySelectorAll('.tiles button')].slice(0,4).map(e=>e.className)")==['m1','m0','','lock'] and g.inner_text('#info ul').split()==['5','10','15'])
        g.click('#top .bk');g.wait_for_timeout(500);g.click('#split .bk');g.wait_for_timeout(500);levels(g,'moves');g.click('[data-tab=own]');g.wait_for_timeout(300);R='[data-wipe=moves]';g.click(R);ck('reset asks',g.inner_text('#erased')=='Erases 2 progression levels. Tap again to do it.',g.inner_text('#erased'));g.wait_for_timeout(700);g.click(R);ck('and resets the progressions alone',g.evaluate('JSON.parse(localStorage.chords1).lv')=={'a1':25,'n1':22} and g.inner_text(R)=='Reset progressions',g.inner_text('#erased'))
    if on('theory'):
        g=page();ids=g.evaluate('X.LV.map(l=>l.id)');ck('own ids, fifteen levels',len(set(ids))==len(ids) and ids[-15:]==[f'r{i}' for i in range(1,16)])
        seen=set()
        for i in range(1,16):
            R=g.evaluate("""id=>{const i=X.LV.findIndex(l=>l.id===id),l=X.LV[i],o=[];X.setL(i);for(let z=0;z<900;z++){X.setC({...l,streak:[0,4,5,9,10,40][z%6]});const q=X.progress(z%12);o.push([q.seq,q.chords,q.label,q.names[0]])}const f=l.fresh;X.setC(X.S);X.setL(null);return{on:l.on,how:l.moves,f,o}}""",f'r{i}');bad=[];starts=Counter();used=Counter();jump=[];low=[];prev=None
            for z,(seq,ch,lab,key) in enumerate(R['o']):
                k=z%12;n=(3,3,4,4,5,5)[z%6];starts[seq[0]]+=1;used.update(seq)
                ok=len(seq)==n and all(a!=c for a,c in zip(seq,seq[1:])) and all('^'+s in R['on'] for s in seq) and seq!=prev and pc(key.split()[1])==k;prev=seq
                for s,c,t in zip(seq,ch,lab.split()):
                    bs,pcs=REF[s];num,_,sl=s.partition('/');deg,suf=NAME[num];root,_,bn=t.partition('/')
                    ok&=(c[0]-k)%12==bs and ','.join(map(str,sorted({(x-k)%12 for x in c})))==pcs and c==sorted(c) and 41<=c[0] and c[-1]<=77 and (pc(root[:-3] if suf=='dim' else root[:-1] if suf else root)-k)%12==deg and root.endswith(suf) and (not sl or pc(bn)==c[0]%12)
                    if R['how']=='block':ok&=c==[48+k+deg+x for x in ((0,3,7) if suf=='m' else (0,3,6) if suf else (0,4,7))]
                    else:ok&=len(c)==4 and c[1]>=58
                if not ok:bad.append((k,seq,ch,lab,key))
                if R['how']!='block':jump+=[sum(abs(x-y) for x,y in zip(a[1:],c[1:])) for a,c in zip(ch,ch[1:])];low+=[abs(a[0]-c[0]) for a,c in zip(ch,ch[1:])]
            f=R['f'];share=sum(f in o[0] for o in R['o'])/900 if f else 1;N=len(R['on'])
            ck(f"r{i} {R['how']}: notes, names, range, no repeats",not bad,bad[:2]);ck(f'   new one in {share:.0%}, starts at home {starts["I"]/9:.0f}%, every number used',(not f or .74<share<.9) and .15<starts['I']/900<.75 and len(used)==N and min(used.values())>25,dict(used.most_common()))
            if jump:ck(f'   voices move {sum(jump)/len(jump):.1f} in all, never over {max(jump)}; bass {sum(low)/len(low):.1f}, never over {max(low)}',max(jump)<=9 and sum(jump)/len(jump)<6 and max(low)<=10)
            if R['how']=='slash':
                pairs=[(a,c) for o in R['o'] for a,c in zip(o[0],o[0][1:]) if '/' in a+c];st=[min((REF[a][0]-REF[c][0])%12,(REF[c][0]-REF[a][0])%12) for a,c in pairs];ck(f'   the bass mostly walks into and out of slash chords: {sum(x<3 for x in st)/len(st):.0%}',sum(x<3 for x in st)/len(st)>.5)
    if on('play'):
        g=page();play(g,'r1');q=g.evaluate('X.q().seq');ck('three empty slots, three buttons',slots(g)==[':']*3 and g.inner_text('#opts').split()==['I','IV','V'],slots(g));g.wait_for_timeout(150);ck('the slots light up',g.evaluate("document.querySelector('#slots').className")=='go');A=g.evaluate("[...document.querySelectorAll('#slots button')].map(e=>parseFloat(e.style.getPropertyValue('--at')))");ck('one every 0.8 s, with small sounds meanwhile',all(abs(y-x-800)<1 for x,y in zip(A,A[1:])) and 90<A[0]<400 and g.evaluate('X.soft()'),A)
        P="[...document.querySelectorAll('#slots button')].map(e=>Math.round(e.getBoundingClientRect().left))";x0=g.evaluate(P);g.evaluate(TAP,q[0]);g.wait_for_timeout(300);ck('the slots stay in their place',g.evaluate(P)==x0,x0);g.evaluate(TAP,q[0]);ck('a double tap counts once',g.evaluate('X.q().fill')==[q[0],None,None]);g.click('#slots [data-i="0"]');ck('a tap clears a slot',g.evaluate('X.q().fill')==[None]*3)
        g.evaluate(TAP,q[0]);g.evaluate(TAP,q[1]);g.click('#slots [data-i="0"]');g.evaluate(TAP,q[0]);ck('the next number goes into the gap',g.evaluate('X.q().fill')==[q[0],q[1],None]);t=g.evaluate("async n=>{const x=X.q(),t=performance.now(),w=f=>new Promise(r=>{const i=()=>f()?r(performance.now()-t):setTimeout(i,8);i()});document.querySelector(`#opts [data-o=\"^${n}\"]`).click();const a=await w(()=>X.done()),b=await w(()=>X.q()!==x);return[a,b]}",q[2]);ck('right: combo, then the next one soon',300<t[0]<600 and 1100<t[1]<1600 and g.evaluate('X.C().streak')==1,[round(x) for x in t])
        asks(g);q=g.evaluate('X.q().seq');o=next(x for x in('I','IV','V') if x!=q[0]);g.evaluate(TAP,o);g.evaluate(TAP,q[0]);g.click('#slots [data-i="0"]');g.evaluate(TAP,q[0]);ck('a number moves over from the next slot',g.evaluate('X.q().fill')==[q[0],None,None]);g.click('#slots [data-i="0"]')
        g.evaluate("()=>{window.C=[];new MutationObserver(l=>{for(const m of l)if(/good|bad/.test(m.target.className))C.push(performance.now())}).observe(document.querySelector('#slots'),{subtree:true,attributes:true,attributeFilter:['class']})}");g.evaluate(ALL);g.wait_for_timeout(700);c=g.evaluate('C');ck('checked one after the other',all(60<y-x<200 for x,y in zip(c[:3],c[1:3])),[round(y-x) for x,y in zip(c,c[1:])]);ck('all green, chords named',all(s.startswith('good') for s in slots(g)) and 'major' in g.inner_text('#msg'),g.inner_text('#msg').split('\n'))
        asks(g);g.evaluate('X.C().streak=4');g.evaluate(ALL);g.wait_for_timeout(700);ck('5 is bronze and opens level 2',g.inner_text('#cut small')=='Level 2 unlocked' and g.evaluate('X.S.lv.r1')==5);asks(g);ck('from 5 on, four chords',len(slots(g))==4)
        g.evaluate('X.C().streak=9');g.evaluate(ALL);g.wait_for_timeout(900);asks(g);ck('from 10 on, five',len(slots(g))==5);g.evaluate('X.C().streak=14');g.evaluate(ALL);g.wait_for_timeout(700);ck('15 is gold',g.evaluate('X.S.lv.r1')==15 and 'Gold' in g.inner_text('#goal'))
    if on('homes'):
        g=page();play(g,'r4')
        def ask(seq,fill,key=0,homed=False):return g.evaluate("([s,f,h])=>{const q=X.q();q.seq=s;q.fill=f;q.homed=h;return X.reading()}",[seq,fill,homed])
        ck('the same thing from another home',ask(['I','V','I'],['IV','I','IV'])==7 and ask(['I','V','I'],['I','V','I'])==0);ck('not after the cadence',ask(['I','V','I'],['IV','I','IV'],homed=True) is None and ask(['I','V','I'],['I','V','I'],homed=True)==0);ck('not when the kind of chord differs',ask(['I','vi','I'],['V','I','V']) is None and ask(['vi','IV','vi'],['ii','IV','ii']) is None and ask(['IV','V/3','I'],['I','V','IV']) is None and ask(['I','V','vi'],['IV','I','iii']) is None)
        ck('minor chords move along',ask(['vi','IV','I'],['ii','IV','I']) is None and ask(['vi','V','vi'],['iii','ii','iii']) is None and ask(['ii','IV','ii'],['vi','I','vi'])==5)
        g=page();play(g,'r1');g.evaluate("()=>{const q=X.q();q.pc=0;q.seq=['I','V','I']}")
        for n in('IV','I','IV'):g.evaluate(TAP,n)
        g.wait_for_timeout(700);ck('it counts, and is explained',g.evaluate('X.C().streak')==1 and 'Also right from G. From C: I V I' in g.inner_text('#msg'),g.inner_text('#msg'));g.screenshot(path=TMP+'moves_home.png');g.wait_for_timeout(1500);ck('there is time to read it',g.evaluate('X.done()'))
        asks(g);k=g.evaluate("()=>{const q=X.q();q.pc=5;q.seq=['I','V','I'];return q.pc}");g.click('#home');
        import numpy as np
        y=np.array(g.evaluate('Array.from(X.cur().s.buffer.getChannelData(0))'));sr=g.evaluate('X.cur().s.context.sampleRate');H=[]
        for i in range(4):
            s=y[int((i*.48+.06)*sr):int((i*.48+.44)*sr)];F=abs(np.fft.rfft(s*np.hanning(len(s)),2**18));f=np.fft.rfftfreq(2**18,1/sr);lev={m:F[abs(f-440*2**((m-69)/12))<2.5].max() for m in range(48,78)};top=max(lev.values());H.append(sorted({(m-k)%12 for m in lev if lev[m]>.45*top}))
        ck('the cadence is 1 4 5 1 in the right key',[set(h)>=set(r) or set(r)>=set(h) for h,r in zip(H,([0,4,7],[0,5,9],[2,7,11],[0,4,7]))]==[True]*4 and all(len(h)>1 for h in H),H)
        ck('the cadence is marked',g.get_attribute('#home','aria-pressed')=='true' and abs(g.evaluate('X.cur().s.buffer.duration')-2.94)<.01)
        for n in('IV','I','IV'):g.evaluate(TAP,n)
        g.wait_for_timeout(700);ck('after it only one home counts',g.evaluate('X.C().streak')==0 and [s.split(':')[1] for s in slots(g)]==['IIV','VI','IIV'] and [s.split(':')[0] for s in slots(g)]==['bad fix']*3,slots(g))
    if on('wrong'):
        g=page();play(g,'r9');n=len(g.evaluate('X.q().seq'));g.evaluate('LOG.length=0');g.evaluate(BAD);g.wait_for_timeout(900);s=slots(g);ck('the wrong slot shows the right number and yours',s[0].startswith('bad') and all(x.startswith('good') for x in s[1:]),s);g.wait_for_timeout(700);ck('and it plays again, lit',g.evaluate("LOG.filter(s=>Math.abs(s.len-%f)<.02).length"%((n-1)*.8+1.7))==1 and g.evaluate("document.querySelector('#slots').className")=='go');g.screenshot(path=TMP+'moves_wrong.png');asks(g);ck('then a new one, all slots empty',slots(g)==[':']*3)
        g.evaluate('X.C().streak=7');g.evaluate("X.begin(X.LV.findIndex(l=>l.id==='r9'),true)");asks(g);g.evaluate('X.C().streak=7');g.evaluate('LOG.length=0');g.evaluate(BAD);g.wait_for_timeout(2300);ck('it plays again first',g.evaluate("LOG.filter(s=>Math.abs(s.len-3.3)<.02).length")==1 and g.is_visible('#slots') and not g.is_visible('#result'));g.wait_for_selector('#result:not([hidden])',timeout=8000);ck('a lost bronze run gets its card',g.inner_text('#result h2')=='Bronze, 7 in a row' and 'Silver is at 10' in g.inner_text('#result') and not g.is_visible('#slots') and not g.is_visible('#hear'),g.inner_text('#result h2'))
    if on('clock'): # 15 seconds from the last chord on
        g=page();play(g,'r1');T=g.evaluate("async()=>{const x=X.q(),t=performance.now();while(!X.done())await new Promise(r=>setTimeout(r,10));return performance.now()-t}");ck('15 s after the last chord starts',16500<T<17200,round(T));ck('time up: the numbers appear',all(s.startswith('bad fix:') and len(s)>8 for s in slots(g)) and g.evaluate("!document.querySelector('#slots s')") and 'Time up' in g.inner_text('#msg'),slots(g))
        asks(g);ck('Replay and the clock',g.inner_text('#sec')=='15');a=g.evaluate('X.t0()');g.click('#hear');g.click('#home');g.click('#hear');ck('Replay and Cadence do not stop it',g.evaluate('X.t0()')==a and g.evaluate("document.querySelector('#slots').className")=='go')
    if on('away'):
        g=page();play(g,'r2');q=g.evaluate("X.q().seq+' '+X.q().chords");g.evaluate(TAP,g.evaluate('X.q().seq[0]'));g.evaluate(HIDE,True);g.wait_for_timeout(200);g.evaluate(HIDE,False);g.wait_for_timeout(500);ck('back from another app: it waits',not g.evaluate('!!X.q()') and 'same progression is waiting' in g.inner_text('#msg'),g.inner_text('#msg'));g.click('#hear');asks(g);ck('the same one, with empty slots',g.evaluate("X.q().seq+' '+X.q().chords")==q and slots(g)==[':']*3)
        g.evaluate(HIDE,True);g.evaluate(HIDE,False);g.wait_for_timeout(300);ck('twice is a miss',g.evaluate('X.S.n')==1 and 'left twice' in g.inner_text('#msg'));g.click('#hear');asks(g)
        g.evaluate(ALL);g.wait_for_timeout(100);g.evaluate(HIDE,True);g.evaluate(HIDE,False);g.wait_for_timeout(900);ck('leaving while the slots are checked: it counts once',g.evaluate('[X.S.n,X.S.r,X.C().streak]')==[2,1,1],g.inner_text('#msg'));g.click('#hear');asks(g);g.evaluate(BAD);g.wait_for_timeout(100);g.click('#back');g.wait_for_timeout(900);ck('also by the back arrow',g.evaluate('[X.S.n,X.S.r]')==[3,1] and where(g)=='#levels menu');g.wait_for_timeout(1500);ck('and all is silent',g.evaluate('[...SRC].filter(s=>!s.loop).length')==0)
        play(g,'r1');g.evaluate('X.begin(0,true)');g.wait_for_function('X.q()');ck('chords have no slots, no cadence button and 3 seconds',not g.is_visible('#slots') and not g.is_visible('#home') and g.is_visible('#hear') and g.inner_text('#sec')=='3' and g.evaluate("X.q().seq===undefined"))
    if on('long'):
        g=page(init="{const f=window.setTimeout;window.setTimeout=(a,t,...r)=>f(a,t>900?t/6:t,...r)}");play(g,'r15');A=[]
        for n in range(40):
            asks(g);g.wait_for_timeout(120)
            if n%5==2:g.wait_for_timeout(600);A.append(g.evaluate("[SRC.size,OUT.size,document.querySelectorAll('*').length]"))
            g.evaluate(BAD if n%9==8 else ALL);g.wait_for_timeout(2400 if n%9==8 else 750)
            if g.is_visible('#result'):g.click('[data-r=again]')
        ck('sounds, lines and page parts do not pile up',A[-1][0]<=A[0][0]+1 and max(a[0] for a in A)<=20 and max(a[1] for a in A)<=7 and max(a[2] for a in A)-min(a[2] for a in A)<60,A)
    if on('sound'): # what comes out of the loudspeaker, and how clear the bass is
        import numpy as np
        g=page()
        for id in('r1','r2','r15'):
            play(g,id);o=np.array(g.evaluate("Array.from(X.q().wave)"));sr=g.evaluate('X.cur().s.context.sampleRate');c=g.evaluate('X.q().chords');ck(f'{id} peak',abs(abs(o).max()-.4)<.001,round(float(abs(o).max()),3));bad=[]
            for i,v in enumerate(c):
                s=o[int((i*.8+.12)*sr):int((i*.8+.72)*sr)];X=abs(np.fft.rfft(s*np.hanning(len(s)),2**18));f=np.fft.rfftfreq(2**18,1/sr);P=lambda m:X[abs(f-440*2**((m-69)/12))<3].max()
                if min(P(m) for m in v)<.08*X.max():bad.append((v,[round(float(P(m)/X.max()),2) for m in v]))
            ck(f'{id}: every note is there, the bass too',not bad,bad)
        T=g.evaluate("()=>{const q=X.q(),t=performance.now();for(let i=0;i<10;i++)X.phrase(q.chords.map((c,i)=>[c,i*.8,.84,1.35]));return(performance.now()-t)/10}");ck('made in a moment',T<25,round(T,1))
    if on('layout'):
        for w,h in((390,760),(360,600),(844,390),(667,375),(1280,760),(412,915)):
            g=page(w,h)
            for id,st in(('r1',0),('r10',10),('r13',5),('r15',12)):
                g.evaluate(f'X.begin({L(g,id)},true)');g.evaluate(f'X.C().streak={st}');asks(g);r=g.evaluate("""()=>{const bad=[],o=document.querySelector('#opts').getBoundingClientRect();for(const e of document.querySelectorAll('#opts button,#slots button,#hear,#home,#back')){const r=e.getBoundingClientRect();if(r.bottom>innerHeight+1||r.top<0||r.left<-1||r.right>innerWidth+1||r.height<40||e.closest('#opts')&&e.scrollWidth>e.clientWidth+2||e.closest('#opts')&&r.bottom>o.bottom+2)bad.push(e.id+e.textContent+Math.round(r.top)+'-'+Math.round(r.bottom))}const s=document.querySelector('#stage').offsetHeight;if(s<80)bad.push('stage '+s);return bad}""");ck(f'{w}x{h} {id} fits',not r,r)
            g.screenshot(path=TMP+f'moves_{w}x{h}.png')
    print('page errors',E);b.close()
