"""try several finished versions of every line, keep the most excited one that is still understood"""
import sys,os,json,pickle,itertools,soundfile as sf
import build as B
from build import *;from hearx import hear2
from words import err
from sal import salf
os.makedirs('new/pick',exist_ok=True)
def bed():
    if not os.path.exists('new/dry/roar.pkl'):return None
    c=pickle.load(open('new/dry/roar.pkl','rb'))['crew'];return crowd(c,int(1.6*SR),-1)
def grade(o,t,wordless=False):
    m=meas(o);q=salf(o);m.update(smed=q['med'],spk=q['pk'],srng=q['rng'],sv=q['v']);mm=dict(m,f0med=max(q['med'],80),f0pk=max(q['pk'],80));A=arousal(mm)-6*max(0,.8-q['v'])-10*max(0,np.log2(max(q['med'],80)/720))-1.2*max(0,2-m['hnr'])
    if wordless:return A,m,'-',0.,0.
    h,lp_=hear2(o);e=err(t,h);return A+1.5*lp_-40*max(0,e-.0),m,h,e,lp_
def run(k):
    d=pickle.load(open(f'new/dry/{k}.pkl','rb'));best=None;bd=bed();tx,cast,lim,tail,nc,mean=L[k];n=len(d['ok'])
    order=[i for i in sorted(range(n),key=lambda i:-d['ok'][i]['s']) if not(k=='roar' and len(d['ok'][i]['y'])/SR<1.35)]
    if k in FORCE:order=FORCE[k]
    for i in order:
        for imp in ((.08,0.) if lim>=1.6 else (.04,0.)):
            o,p=make(k,i,bed=bd,imp=imp);A,m,h,e,l=grade(o,p['t'],k in WORDLESS);s=p['s']-.012*max(0,m['att']-60)+.35*(m['rms']+9)+min(m['hnr'],4)*.6+1.5*l-40*e-(4 if m['sv']<.75 else 0)
            if best is None or s>best[0]:best=(s,o,m,h,e,l,i,imp,p)
            if e==0:break
        if best[4]==0 and best[2]['hnr']>=1.5 and best[2]['sv']>=.75:break
    s,o,m,h,e,l,i,imp,p=best;sf.write(f'new/pick/{k}.wav',o,SR,subtype='FLOAT');r=dict(key=k,text=p['t'],role=ROLE[k],sid=p['sid'],sec=m['sec'],heard=h,err=e,lp=l,take=i,imp=imp,crowd=nc,mean=mean,m=m,dry=p['m'],A=arousal(m))
    json.dump(r,open(f'new/pick/{k}.json','w'),ensure_ascii=False)
    print(f"{k:6}{p['t']} {ROLE[k]} s{p['sid']} take{i} \"{h}\" e{e:.2f} {m['sec']:.2f}s dry {p['m']['f0med']:.0f}/{p['m']['f0pk']:.0f}/{p['m']['rng']:.0f} mix {m['f0med']:.0f}/{m['f0pk']:.0f} S{m['smed']:.0f}/{m['spk']:.0f} v{m['sv']:.2f} r{m['r14']:.1f} hnr{m['hnr']:.1f} rms{m['rms']:.1f} att{m['att']:.0f} A{arousal(m):.1f}",flush=True)
FORCE=dict(sel3=[2,0,1])
if __name__=='__main__':
    ks=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else [k for k in L if not k.startswith('ti')]
    for k in ks:
        if os.path.exists(f'new/dry/{k}.pkl'):run(k)
