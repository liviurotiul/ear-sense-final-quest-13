"""new/pick/*.wav -> final/*.wav, mp3s, voices.js, voices_report.md"""
import os,json,glob,subprocess,base64,numpy as np,soundfile as sf,warnings;warnings.filterwarnings('ignore')
from meas import meas,arousal;from lines import L;from scipy.signal import resample_poly;from mix import limit
SR=44100;os.makedirs('final',exist_ok=True);os.makedirs('new/mp3',exist_ok=True)
LIM={k:v[2] for k,v in L.items() if not k.startswith('ti') };LIM['title']=4.0
def dec(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','32000','-'],capture_output=True).stdout;return np.frombuffer(b,np.float32)
def enc(x,p):
    x=np.concatenate([x,np.zeros(0)]).astype(np.float32);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0',p],input=x.tobytes(),check=True)
V={};Q=[]
for k in [*L,'title']:
    if k.startswith('ti') and k!='title':continue
    x,_=sf.read(f'new/pick/{k}.wav');n=int(LIM[k]*SR);x=x[:n]
    z=resample_poly(x,320,441);z=limit(np.pad(z,(0,0))/.891*1.0,.86,.002)
    bst=None;g=1.
    for i in range(12):
        enc(z*g,f'new/mp3/{k}.mp3');d=dec(f'new/mp3/{k}.mp3');pk=abs(resample_poly(d,4,1)).max()
        if pk<=.9 and (bst is None or pk>bst[0]):bst=(pk,g,d)
        if .87<=pk<=.9:break
        g*=(.885/pk)**(1. if i<3 else .5)
    pk,g,d=bst;enc(z*g,f'new/mp3/{k}.mp3');x=resample_poly(z,441,320)[:n]
    y=x*g;sf.write(f'final/{k}.wav',np.clip(y,-1,1),SR,subtype='PCM_16');b=open(f'new/mp3/{k}.mp3','rb').read();V[k]=base64.b64encode(b).decode()
    on=np.argmax(abs(d)>.03*pk)/32;Q.append((k,len(d)/32000,LIM[k],pk,on,len(b)))
    if len(d)/32000>LIM[k]+.002 or on>15 or pk>.95:print('CHECK',Q[-1])
s='window.VOICES='+json.dumps(V,separators=(',',':'))+';\n';open('new/voices.js','w').write(s)
print(len(V),'keys',len(s)//1000,'KB','peak max',max(q[3] for q in Q),'min',min(q[3] for q in Q),'onset max ms',max(q[4] for q in Q),'missing',[k for k in LIM if k not in V])
