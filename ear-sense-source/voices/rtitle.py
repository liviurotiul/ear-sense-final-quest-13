import title as T
from title import *
import sys;sys.argv=['x','']
from final import *;from asr import hear;from scipy.signal import resample_poly;import subprocess
def rt(x):
    z=resample_poly(x,320,441).astype(np.float32);a=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],input=(z*.9).tobytes(),capture_output=True).stdout
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar','44100','-'],input=a,capture_output=True).stdout,np.float32).astype(float)
W='イヤーセンス、ファイナルクエスト、サーティーン';best=None
for s,cg in (((0,4,0),(.12,.2,.36)),((0,5,0),(.12,.2,.36)),((3,5,0),(.12,.2,.36)),((2,5,0),(.14,.2,.36)),((2,4,0),(.12,.2,.36)),((0,4,0),(.08,.2,.36)),((5,5,0),(.1,.2,.36)),((0,0,0),(.08,.2,.36))):
    o,st,end=title(s,cg=cg);y=rt(o);h1,l=hear2(y);h2=hear(y);e=err(W,h1)+err(W,h2);m=meas(o);q=salf(o);m.update(smed=q['med'],spk=q['pk'],srng=q['rng'],sv=q['v']);sc=arousal(m)-60*e+4*l
    print(s,cg,h1,'/',h2,round(e,2),f"f{m['f0med']:.0f}/{m['f0pk']:.0f} S{q['med']:.0f}/{q['pk']:.0f} rms{m['rms']:.1f} sc{sc:.1f}",flush=True)
    if best is None or sc>best[0]:best=(sc,o,s,h2,err(W,h2),l,m)
sc,o,s,h,e,l,m=best;A=[parts(k)[0] for k in ('ti1','ti2','ti3')];P=[A[j][s[j]] for j in range(3)];sf.write('new/pick/title.wav',o,SR,subtype='FLOAT')
json.dump(dict(key='title',text='イヤーセンス！！ ファイナルクエスト！！ サーティーーーン！！！',role='all',sid='/'.join(str(p['sid']) for p in P),sec=m['sec'],heard=h,err=e,lp=l,take=str(s),crowd=5,mean='EAR SENSE, FINAL QUEST, THIRTEEN!!',m=m,dry={k:float(np.mean([p['m'][k] for p in P])) for k in P[0]['m']},A=arousal(m)),open('new/pick/title.json','w'),ensure_ascii=False)
