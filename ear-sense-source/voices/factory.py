"""takes -> fitted, measured, checked by the recogniser; best ones saved to new/dry"""
import sys,json,time,os,subprocess,pickle,warnings;warnings.filterwarnings('ignore')
from tts2 import *;from meas import meas,arousal;from hearx import hear2;from words import err;from lines import *
os.makedirs('new/dry',exist_ok=True)
mu,md=TTL.mean(0),DPS.mean(0);rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 11)
def trim(x,th=.05):
    e=np.convolve(np.abs(x),np.ones(221)/221,'same');i=np.where(e>th*e.max())[0];return x[max(0,i[0]-60):i[-1]+200]
def tempo(x,r):
    if r<1.02:return x
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','-','-af',f'atempo={r:.4f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True);return np.frombuffer(p.stdout,np.float32).copy()
def fit(x,C,mx=1.32):
    x=trim(x);x=trim(tempo(x,np.clip(len(x)/SR/C,1,mx)));n=int(C*SR)
    if len(x)>n:x=x[:n]*np.minimum(1,(n-np.arange(n))/(SR*.045))
    return x/abs(x).max()
def score(m,sid):
    lo,hi=(300,470) if sid>4 else (400,640) # keep the men men and the girls out of chipmunk land
    a=arousal(m);a-=8*max(0,np.log2(m['f0med']/hi))*(1 if sid>4 else 1.5);return a
def batch(t,sid,k,n):
    a=rng.choice([.6,.8,1.,1.2],n);ttl=mu+a[:,None,None]*(TTL[sid]-mu);dps=md+a[:,None,None]*(DPS[sid]-md)
    return takes(t,ttl,dps,n,8,speed=1/k,seed=int(rng.integers(1<<30)))
def run(key):
    tx,cast,lim,tail,crowd,_=L[key];C=lim-tail;P=[];t0=time.time()
    for t in tx[:2]:
        for s in cast:
            for k in ((.85,1.05) if C<1.2 else (1.1,)):
                for w in batch(t,s,k,3):
                    y=fit(w,C);m=meas(y);P.append(dict(t=t,sid=s,y=y.astype(np.float32),m=m,s=score(m,s)-(3 if len(y)/SR<.6*min(C,.8) else 0)))
    P.sort(key=lambda p:-p['s']);ok=[]
    for i,p in enumerate(P[:16]):
        if key in WORDLESS:p['h'],p['e'],p['lp']='-',0,0;ok.append(p)
        else:
            p['h'],p['lp']=hear2(p['y']);p['e']=err(p['t'],p['h'])
            if p['e']<=.13:ok.append(p)
        if len(ok)>=3:break
    if not ok:ok=sorted([p for p in P if 'e' in p],key=lambda p:p['e']*20-p['s'])[:4]
    crew=[]
    if crowd:
        for s,x in enumerate(takes(tx[0],TTL,DPS,10,8,speed=1/1.05,seed=int(rng.integers(1<<30)))):x=fit(x,C);crew.append((s,arousal(meas(x)),x.astype(np.float32)))
    pickle.dump(dict(ok=ok,crew=crew,n=len(P)),open(f'new/dry/{key}.pkl','wb'))
    b=ok[0];print(f"{key:6} {time.time()-t0:4.0f}s n={len(P)} ok={len(ok)}",*[f"| {p['t']} s{p['sid']} \"{p['h']}\" e{p['e']:.2f} lp{p['lp']:.2f} len{len(p['y'])/SR:.2f} f{p['m']['f0med']:.0f}/{p['m']['f0pk']:.0f} rng{p['m']['rng']:.0f} r{p['m']['r14']:.1f} S{p['s']:.1f}" for p in ok[:3]],flush=True)
if __name__=='__main__':
    ks=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else list(L)
    for k in ks:
        if len(sys.argv)<2 or sys.argv[1]!='all' or not os.path.exists(f'new/dry/{k}.pkl'):run(k)
