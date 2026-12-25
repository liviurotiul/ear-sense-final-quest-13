import json,numpy as np,soundfile as sf
from asr import M
from scipy.signal import resample_poly
y,sr=sf.read('/tmp/game.wav');ev=json.load(open('/tmp/ev.json'));print(sr)
ch=[a for a,b in ev if 2.1<b<5.5]
def seg(a,b,name):
    x=y[int(max(0,a)*sr):int(b*sr)];z=resample_poly(np.concatenate([np.zeros(sr//4),x,np.zeros(sr)]),160,sr//100).astype(np.float32);z*=.8/abs(z).max()
    s,_=M.transcribe(z,language='ja',beam_size=5,condition_on_previous_text=False,without_timestamps=True);print(f'{name:22} {a:6.2f}-{b:6.2f}  "{"".join(q.text for q in s)}"')
seg(ch[0]-2.3,ch[0]-.95,'level start');seg(ch[0]-.95,ch[0]+.03,'ready')
for i in range(1,len(ch)):
    seg(ch[i]-.93,ch[i]+.02,f'after right {i}')
seg(ch[-1]+.6,ch[-1]+2.2,'fail');seg(ch[-1]+2.4,ch[-1]+5,'result')
