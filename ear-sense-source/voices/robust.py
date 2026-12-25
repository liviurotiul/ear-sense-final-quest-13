import sys,itertools
import build as B
from final import *;from asr import hear;from scipy.signal import resample_poly
import subprocess
def rt(x):
    z=limit(resample_poly(x,320,441)/.891,.86,.002).astype(np.float32);a=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],input=(z*.95).tobytes(),capture_output=True).stdout
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar','44100','-'],input=a,capture_output=True).stdout,np.float32).astype(float)
for k in sys.argv[1].split(','):
    d=pickle.load(open(f'new/dry/{k}.pkl','rb'));nc=L[k][4];best=None;bd=bed()
    for i,cg in itertools.product(sorted(range(len(d['ok'])),key=lambda i:-d['ok'][i]['s']),((None,.12) if nc else (None,))):
        o,p=make(k,i,bed=bd,imp=0.,cg=cg);y=rt(o);h1,l1=hear2(y);h2=hear(y);e=err(p['t'],h1)+err(p['t'],h2);m=meas(o);q=salf(o);m.update(smed=q['med'],spk=q['pk'],srng=q['rng'],sv=q['v']);s=p['s']+l1-30*e
        print(k,i,cg,p['t'],p['sid'],h1,h2,round(e,2),f"dry {p['m']['f0med']:.0f}/{p['m']['f0pk']:.0f} r{m['r14']:.1f} rms{m['rms']:.1f} s{s:.1f}",flush=True)
        if best is None or s>best[0]:best=(s,o,m,h2,err(p['t'],h2),l1,i,p,e)
        good=globals().setdefault('GOOD',{});good[k]=good.get(k,0)+(e==0)
        if good[k]>=2:break
    s,o,m,h,e,l,i,p,E_=best;print('->',k,i,h,round(E_,2));sf.write(f'new/pick/{k}.wav',o,SR,subtype='FLOAT')
    json.dump(dict(key=k,text=p['t'],role=ROLE[k],sid=p['sid'],sec=m['sec'],heard=h,err=e,lp=l,take=i,imp=0,crowd=nc,mean=L[k][5],m=m,dry=p['m'],A=arousal(m)),open(f'new/pick/{k}.json','w'),ensure_ascii=False)
