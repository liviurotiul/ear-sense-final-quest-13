"""Give the shouts room to end: voices/dry.js (tight clips that stop dead) -> ../voices.js (the clips the game uses).
Run from this folder: python tails.py
1. The last held sound is carried on for about 0.3 s, sinking and fading, instead of being chopped.
2. Every line gets a short room. Lines for a new flame colour or a medal get a hall and an echo that grow with the streak.
Also writes window.DRY: how long each line really speaks, without its echo. The game waits for that before the next chord."""
import base64,glob,io,json,os,shutil,subprocess,tempfile
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR=32000
KEEP='title sel1 sel2 sel3 lock go1 go2 go3 nx ready t1 t2 t3 t4 t5 t6 t7 m0 m1 m2 nani win0 win1 win2 play1 play2'.split()
# wet level, reverb time, echo level, echo gap, echo feedback
BIG={f't{i}':(.30+.035*i,1.1+.2*i,.50+.035*i,.30,.46+.025*i) for i in range(1,8)}
BIG|={f'm{i}':(.42+.05*i,1.7+.3*i,.62+.05*i,.32,.54+.03*i) for i in range(3)}
BIG|={'title':(.34,2.2,.2,.24,.35),'nani':(.4,1.8,.42,.2,.5),**{f'win{i}':(.34,1.9,.22,.24,.35) for i in range(3)}}
def ffmpeg():
    n=shutil.which('ffmpeg')
    if n:return n
    import imageio_ffmpeg;return imageio_ffmpeg.get_ffmpeg_exe()
FF=ffmpeg()
band=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def carry(x,rng):
    """carry the final sound on: grains of the last steady 0.2 s, each a little lower, duller and softer"""
    cut=len(x)-int(.075*SR);seg=x[max(0,cut-int(.2*SR)):cut];g=int(.07*SR);hop=g//4;w=np.hanning(g);T=.42;n=int(T*SR)
    t=np.zeros(n+2*g);norm=np.zeros(n+2*g)
    for i in range(0,n,hop):
        r=2**(-3.5*(i/n)**1.3/12);m=int(g*r)+2;a=rng.integers(0,max(1,len(seg)-m));t[i:i+g]+=np.interp(np.arange(g)*r,np.arange(m),seg[a:a+m])*w;norm[i:i+g]+=w
    t=(t/np.maximum(norm,.5))[g//2:g//2+n];k=np.arange(n)/SR
    t*=np.sqrt((seg**2).mean()/max(1e-9,(t[:int(.12*SR)]**2).mean()))*np.exp(-k/.105)*np.minimum(1,(T-k)/.08)
    dull=sosfilt(butter(1,2200,'low',fs=SR,output='sos'),t);mixd=np.minimum(1,k/.3);t=t*(1-mixd)+dull*mixd
    f=int(.03*SR);y=np.zeros(cut-f+n);y[:cut]=x[:cut];y[cut-f:cut]*=np.cos(np.linspace(0,np.pi/2,f));t[:f]*=np.sin(np.linspace(0,np.pi/2,f));y[cut-f:]+=t;return y
def hall(rt,rng):
    n=int(rt*1.1*SR);k=np.arange(n)/SR;h=np.zeros((n,2))
    for c in(0,1):
        z=rng.standard_normal(n);hi=sosfilt(butter(2,2600,'high',fs=SR,output='sos'),z);h[:,c]=(z-hi)*10**(-3*k/rt)+hi*10**(-3*k/(rt*.45))
        for _ in range(9):h[int(rng.uniform(.008,.07)*SR),c]+=rng.choice([-1,1])*rng.uniform(2,5)
    h[:int(.012*SR)]*=np.linspace(0,1,int(.012*SR))[:,None];return h/np.sqrt((h**2).sum(0))
def room(x,k,rng):
    big=k in BIG;wet,rt,ec,gap,fb=BIG.get(k,(.17,.55,0,.2,0));send=band(x,320,6500)
    L=len(x)+int((rt*.9+(1. if big else .1))*SR);y=np.zeros((L,2));y[:len(x)]=x[:,None]
    e=np.zeros((L,2));d=send
    if ec:  # ping-pong echo, each repeat duller
        for i in range(7):
            d=sosfilt(butter(1,5200,'low',fs=SR,output='sos'),d);a=int(gap*(i+1)*SR);g=ec*fb**i;m=min(len(d),L-a)
            if m<=0 or g<.01:break
            e[a:a+m,i%2]+=d[:m]*g;e[a:a+m,1-i%2]+=d[:m]*g*.35
        if k[0] in 'tm' and k!='title':  # the repeats wait under the word and come up when it ends, so both stay clear
            up=np.clip((np.arange(L)/SR-(len(x)/SR-.42))/.18,0,1);e*=(.35+.65*up)[:,None]
    h=hall(rt,rng)
    for c in(0,1):y[:,c]+=e[:,c];r=fftconvolve(send+0,h[:,c]);r2=fftconvolve(e[:,c],h[:,c]);m=min(L,len(r));y[:m,c]+=wet*r[:m];m=min(L,len(r2));y[:m,c]+=wet*.6*r2[:m]
    lvl=np.abs(y).max(1);on=np.where(lvl>lvl.max()*.004)[0][-1];y=y[:min(L,on+int(.05*SR))];f=int(.12*SR);y[-f:]*=np.linspace(1,0,f)[:,None]
    return y if big else y.mean(1,keepdims=True)
def mp3(y,tmp):
    g=.87/abs(resample_poly(y,4,1,axis=0)).max()
    for _ in range(8):  # ffmpeg needs a real file: through a pipe Chromium starts the clip 35 ms late
        subprocess.run([FF,'-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(y.shape[1]),'-i','-','-c:a','libmp3lame','-b:a','80k' if y.shape[1]>1 else '64k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0',tmp],input=(y*g).astype(np.float32).tobytes(),check=True)
        b=open(tmp,'rb').read();d,_=sf.read(io.BytesIO(b));pk=abs(resample_poly(d,4,1,axis=0)).max()
        if pk<=.9:break
        g*=.88/pk
    return b,pk
if __name__=='__main__':
    s=open('dry.js',encoding='utf-8').read();V=json.loads(s[s.index('{'):s.rindex('}')+1]);O={};D={};tmp=tempfile.mkdtemp()+'/a.mp3'
    for i,k in enumerate(KEEP):
        rng=np.random.default_rng(100+i);x,sr=sf.read(io.BytesIO(base64.b64decode(V[k])));assert sr==SR
        y=carry(x,rng);D[k]=round((len(x)+.13*SR)/SR,2);z=room(y,k,rng);b,pk=mp3(z,tmp);O[k]=base64.b64encode(b).decode()
        print(f'{k:6} {len(x)/SR:.2f} -> {len(z)/SR:.2f} s, peak {pk:.2f}, {len(b)} bytes')
    shutil.rmtree(os.path.dirname(tmp));out='window.VOICES='+json.dumps(O,separators=(',',':'))+';window.DRY='+json.dumps(D,separators=(',',':'))+';\n'
    open('../voices.js','w',encoding='utf-8',newline='\n').write(out);print(len(out),'bytes in voices.js')
