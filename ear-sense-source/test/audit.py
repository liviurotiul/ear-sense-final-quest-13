# Independent check of the game's harmony. The reference below is typed by hand, not derived from the page's code.
import sys,json,re,itertools
import numpy as np
from shot import serve
from playwright.sync_api import sync_playwright
REF={ # semitones above the root, close position; bass = semitones for the note underneath in slash chords
'maj':[0,4,7],'min':[0,3,7],'dim':[0,3,6],'aug':[0,4,8],'pow':[0,7],'sus2':[0,2,7],'sus4':[0,5,7],'add2':[0,2,4,7],'add9':[0,4,7,14],'madd9':[0,3,7,14],
'6':[0,4,7,9],'m6':[0,3,7,9],'69':[0,4,7,9,14],'maj7':[0,4,7,11],'7':[0,4,7,10],'m7':[0,3,7,10],'mM7':[0,3,7,11],'hd':[0,3,6,10],'dim7':[0,3,6,9],'aug7':[0,4,8,10],'7sus4':[0,5,7,10],
'maj9':[0,4,7,11,14],'9':[0,4,7,10,14],'m9':[0,3,7,10,14],'7b9':[0,4,7,10,13],'7s9':[0,4,7,10,15]}
SLASH={'s2':('maj',2),'s4':('maj',5),'ss4':('maj',6),'sb7':('maj',10),'ms2':('min',2),'ms4':('min',5)}
SUF={'maj':'','min':'m','dim':'dim','aug':'aug','pow':'5','sus2':'sus2','sus4':'sus4','add2':'add2','add9':'add9','madd9':'m(add9)','6':'6','m6':'m6','69':'6/9','maj7':'maj7','7':'7','m7':'m7','mM7':'m(maj7)','hd':'m7♭5','dim7':'dim7','aug7':'7♯5','7sus4':'7sus4','maj9':'maj9','9':'9','m9':'m9','7b9':'7♭9','7s9':'7♯9'}
# letters each chord must use, counted from the root letter (third = 2 letters up, ...)
STEP={0:0,1:1,2:1,3:2,4:2,5:3,6:4,7:4,8:4,9:5,10:6,11:6,13:1,14:1,15:1}
SPECIAL={('dim7',9):6,('ss4',6):3}
INVT={'add2':[0,4,7]}
NAT=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
pcof=lambda n:(NAT[n[0]]+n.count('♯')-n.count('♭'))%12
def ref(id,k):
    if id in SLASH:
        b,s=SLASH[id];return [s-12]+REF[b]
    r=REF[id]
    if k==0:return r
    tones=INVT.get(id,[x for x in r if x<12]);b=tones[k]
    return sorted(x+12 if x<b else x for x in r)
def main(path,part='all'):
    # part: all, theory, or levels such as 1-5. Parts can run side by side
    lo,hi=(1,70) if part in('all','theory') else map(int,part.split('-'))
    src=open(path,encoding='utf-8').read();i=src.rindex('view();\n}')
    src=src[:i]+'window.A={T,LV,ids,build,note,sig,active,S,C:()=>C,q:()=>q,done:()=>done,setC:c=>{C=c},fits:(t,k,a,b)=>sig(T[t],k)===sig(T[a],b)};'+src[i:]
    err=[]
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--disable-gpu','--disable-3d-apis']);g=b.new_page(viewport={'width':390,'height':700})
        g.on('pageerror',lambda e:err.append('page error '+str(e)))
        g.add_init_script("""const cs=AudioBufferSourceNode.prototype.start;window.PLAYED=[];AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer&&this.buffer.duration>2.1&&this.buffer.duration<5.5)PLAYED.push(this.buffer);return cs.apply(this,a)}""")
        g.route('**/*',serve(src))
        g.goto('http://x.test/',wait_until='domcontentloaded')
        g.evaluate("()=>{window.EV=[];addEventListener('hashchange',()=>EV.push('hash '+location.hash+' '+Math.round(performance.now())));addEventListener('click',e=>EV.push('click '+(e.target.id||e.target.outerHTML.slice(0,40))+' '+location.hash+' '+Math.round(performance.now())),true)}")
        ids=g.evaluate('A.ids');assert set(ids)==set(REF)|set(SLASH),set(ids)^(set(REF)|set(SLASH))
        TH=part in('all','theory')
        # 1. every type x inversion x root: notes, spelling, name
        n=0
        for id in ids if TH else []:
            nt=1 if id in SLASH else len(INVT.get(id,[x for x in REF[id] if x<12]))
            got=g.evaluate("id=>A.T[id].bass?1:A.T[id].tones.length",id)
            if got!=nt:err.append(f'{id}: {got} positions, expected {nt}')
            for k in range(nt):
                for pc in range(12):
                    c=g.evaluate('([id,k,pc])=>{const c=A.build(A.T[id],k,pc);return{notes:c.notes,names:c.names,label:c.label}}',[id,k,pc]);n+=1
                    r=ref(id,k);want=[c['notes'][0]+x-r[0] for x in r]
                    if c['notes']!=want:err.append(f'{id} inv{k} pc{pc}: {c["notes"]} want {want}')
                    if (c['notes'][0]-r[0])%12!=pc:err.append(f'{id} root wrong')
                    if not 48<=c['notes'][0]<=59 or c['notes'][-1]>77:err.append(f'{id} range')
                    if [pcof(x) for x in c['names']]!=[m%12 for m in c['notes']]:err.append(f'{id} inv{k} pc{pc} names {c["names"]} vs {c["notes"]}')
                    root=re.match(r'[A-G][♯♭]?',c['label'])[0]
                    if pcof(root)!=pc:err.append(f'label root {c["label"]}')
                    if id in SLASH:o=[SLASH[id][1]]+REF[SLASH[id][0]]
                    else:
                        tones=INVT.get(id,[x for x in REF[id] if x<12]);o=[x for _,x in sorted((x+12 if x<tones[k] else x,x) for x in REF[id])]
                    for x,nm in zip(o,c['names']):
                        st=SPECIAL.get((id,x),STEP[x])
                        if 'CDEFGAB'[('CDEFGAB'.index(root[0])+st)%7]!=nm[0]:err.append(f'spelling {c["label"]} {c["names"]}')
                    base=SLASH[id][0] if id in SLASH else id
                    lab=root+SUF[base]+(('/'+c['names'][0]) if (k or id in SLASH) else '')+(f', {["","1st","2nd","3rd"][k]} inversion' if k else '')
                    if c['label']!=lab:err.append(f'label {c["label"]} want {lab}')
        print('chords checked:',n)
        # 2. accepted answers: exactly the pairs that are the same shape
        allp=[(i,k) for i in ids for k in range(1 if i in SLASH else len(INVT.get(i,[x for x in REF[i] if x<12])))]
        sh={x:tuple(v-ref(*x)[0] for v in ref(*x)) for x in allp}
        m=g.evaluate('p=>p.map(a=>p.map(b=>A.fits(a[0],a[1],b[0],b[1])))',[list(x) for x in allp])
        bad=[(a,b2) for i,a in enumerate(allp) for j,b2 in enumerate(allp) if m[i][j]!=(sh[a]==sh[b2])]
        print('answer pairs checked:',len(allp)**2,'wrong:',len(bad));err+=[str(x) for x in bad[:5]]
        same=[(a,b2) for a,b2 in itertools.combinations(allp,2) if sh[a]==sh[b2] and a[0]!=b2[0]];print('identical-sounding pairs:',same)
        # 3. each single note is in tune, on each instrument
        sr=48000;tpl={}
        for s in ['piano','guitar','organ'] if TH else []:
            g.evaluate('s=>{A.S.sound=s}',s);worst=0
            for midi in range(48,78):
                x=np.array(g.evaluate('([m,sr])=>Array.from(A.note(m,sr).subarray(0,sr))',[midi,sr]),dtype=float)
                if s=='piano':tpl[midi]=x
                f=440*2**((midi-69)/12);X=np.abs(np.fft.rfft(x[2000:]*np.hanning(len(x)-2000),2**19));fr=np.fft.rfftfreq(2**19,1/sr)
                w=(fr>f*2**(-.8/12))&(fr<f*2**(.8/12));c=1200*np.log2(fr[w][X[w].argmax()]/f);worst=max(worst,abs(c))
                sub=(fr>40)&(fr<f*.8)
                if X[sub].max()>X[w].max()*.2:err.append(f'{s} {midi} low energy')
            print(s,'worst tuning error (cents):',round(worst,2))
            if worst>4:err.append('tuning '+s)
        g.evaluate("()=>{A.S.sound='piano'}")
        # 4. play every level for real, decode the audio that was sent out, compare with what the game says
        H={}
        def spec(x):
            X=np.abs(np.fft.rfft(x[1200:30000]*np.hanning(28800),2**16))[:12000];return X/np.linalg.norm(X)
        g.evaluate('()=>{A.S.lv=Object.fromEntries(A.LV.map(l=>[l.id,15]))}')
        g.click('#title');g.wait_for_timeout(300);g.click('[data-go=mode]');g.wait_for_timeout(700);g.evaluate("document.querySelector('[data-book=chords]').click()");g.wait_for_timeout(700);cnt=0;okc=0;lv=g.evaluate('A.LV.map(l=>({on:l.on,invs:l.invs}))');SR=None
        seen=set()
        SR=g.evaluate('new AudioContext().sampleRate')
        for midi in range(48,78):H[midi]=np.array(g.evaluate('([m,sr])=>Array.from(A.note(m,sr).subarray(0,30000))',[midi,SR]))
        pin=np.linalg.pinv(np.array([H[m] for m in range(48,78)]).T)
        for li in range(lo-1,hi if part!='theory' else 0):
            try:g.click(f'[data-l="{li}"]',timeout=4000)
            except Exception:print('STUCK',li,g.evaluate("[location.hash,document.querySelector('#menu').hidden,document.querySelector('#setup').hidden,document.querySelector('#game').hidden,A.C().streak,document.querySelector('#verdict').innerText,EV.slice(-14)]"));raise
            g.click('#fight')
            for turn in range(3):
                try:g.wait_for_function('A.q()&&!A.done()',timeout=9000)
                except Exception:print('STUCK level',li+1,'turn',turn,g.evaluate("JSON.stringify([location.hash,['title','menu','setup','options','game'].filter(i=>!document.getElementById(i).hidden),!!A.q(),A.done(),document.querySelector('#hear').textContent,document.querySelector('#msg').textContent,document.querySelector('#verdict').textContent,!!document.querySelector('#dragon'),!!document.querySelector('#vs'),document.hidden,EV.slice(-6)])"));raise
                q=g.evaluate('({id:A.q().t.id,k:A.q().k,notes:A.q().notes,list:A.q().list,label:A.q().label})')
                if SR is None:
                    SR=g.evaluate('PLAYED[PLAYED.length-1].sampleRate')
                    for midi in range(48,78):H[midi]=np.array(g.evaluate('([m,sr])=>Array.from(A.note(m,sr).subarray(0,30000))',[midi,SR]))
                    M=np.array([H[m] for m in range(48,78)]).T;pin=np.linalg.pinv(M)
                x=np.array(g.evaluate('Array.from(PLAYED[PLAYED.length-1].getChannelData(0).subarray(0,30000))'))
                a=pin@x;heard=[48+i for i in range(30) if a[i]>a.max()*.3];peak=np.abs(x).max()
                if heard!=q['notes']:err.append(f'level {li+1}: heard {heard}, game says {q}')
                if peak>.95:err.append('clip')
                if q['id'] not in lv[li]['on'] or (q['k'] and q['k'] not in lv[li]['invs']):err.append(f'level {li+1} plays {q["label"]}')
                if q['id'] not in q['list']:err.append(f'level {li+1}: right answer missing')
                seen.add((q['id'],q['k']))
                # odd turns: a wrong answer that is truly different; must FAIL
                wrong=[o for o in q['list'] if not any(sh[(o,k)]==sh[(q['id'],q['k'])] for k in [0]+lv[li]['invs'] if (o,k) in sh)]
                click=q['id'] if turn!=1 or not wrong else wrong[0]
                before=g.evaluate('A.C().streak')
                g.click(f'[data-o="{click}"]',force=True)
                v=g.inner_text('#verdict');exp='RIGHT' if click==q['id'] else 'FAIL'
                if exp not in v:err.append(f'level {li+1}: clicked {click} for {q["id"]}: {v}')
                if q['label'] not in g.inner_text('#msg'):err.append('label not shown '+q['label']+' / '+g.inner_text('#msg'))
                on=g.evaluate("[...document.querySelectorAll('#keys i')].filter(x=>x.classList.contains('on')).length")
                if on!=len(q['notes']):err.append('keyboard')
                if g.evaluate('A.C().streak')!=(before+1 if exp=='RIGHT' else 0):err.append('streak count')
                cnt+=1
            g.click('#back')
        print('chords played in levels and decoded from the audio:',cnt,'different chord shapes heard:',len(seen))
    print('PROBLEMS:',len(err));[print(' -',e) for e in err[:20]]
main(*sys.argv[1:3])
