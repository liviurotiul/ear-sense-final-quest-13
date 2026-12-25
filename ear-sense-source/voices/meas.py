"""Arousal measures of a shout."""
import numpy as np,pyworld as pw,soundfile as sf
from scipy.signal import welch,butter,sosfiltfilt
SR=44100
def f0track(x,ceil=900):
    x=np.asarray(x,float);x=np.concatenate([np.zeros(2000),x,np.zeros(2000)]);f,t=pw.harvest(x,SR,f0_floor=70,f0_ceil=ceil,frame_period=5);pass
    k=np.clip((t*SR).astype(int),0,len(x)-1);e=np.convolve(x**2,np.ones(882)/882,'same')[k];return np.where(e>e.max()*.01,f,0),e
def AC(s):return np.fft.irfft(abs(np.fft.rfft(s,8192))**2)[:1200]
WA=AC(np.hanning(2205));WA=WA/WA[0]
def meas(x):
    x=np.asarray(x,float);x=x/abs(x).max();f,e=f0track(x);v=f[f>0]
    if len(v)<6:v=np.full(6,80.)
    F,P=welch(x,SR,nperseg=2048);b=lambda a,c:P[(F>=a)&(F<c)].sum()+1e-15
    env=np.sqrt(np.convolve(x**2,np.ones(441)/441,'same'));pk=env[:int(.6*len(env))].max();i=np.argmax(env>.1*pk);j=np.argmax(env>.8*pk)
    # harmonics-to-noise ratio by autocorrelation on the loud voiced frames
    H=[]
    for k in range(0,len(x)-2205,1102):
        s=x[k:k+2205];
        if (s**2).mean()<.1*(env.max()**2):continue
        s=(s-s.mean())*np.hanning(2205);a=AC(s);a=a/(a[0]+1e-12)/WA;r=a[int(SR/700):int(SR/80)].max();H.append(10*np.log10(np.clip(r,.01,.999)/(1-np.clip(r,.01,.999))))
    act=env>.05*env.max()
    return dict(f0med=float(np.median(v)),f0pk=float(np.percentile(v,97)),rng=float(12*np.log2(np.percentile(v,95)/np.percentile(v,5))),voiced=len(v)/len(f),r14=float(10*np.log10(b(1000,4000)/b(60,1000))),att=float((j-i)/SR*1000),hnr=float(np.median(H)) if H else 0.,rms=float(20*np.log10(np.sqrt((x[act]**2).mean()))),sec=len(x)/SR)
def arousal(m):
    """one number: 0 = calm speech, ~10 = scream"""
    return 4*np.log2(m['f0med']/150)+2*np.log2(m['f0pk']/250)+.12*min(m['rng'],24)+.18*(m['r14']+10)+.25*(m['rms']+18)-.05*max(0,m['hnr']-5)-.01*min(m['att'],150)
if __name__=='__main__':
    import glob,sys
    A=[]
    for p in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'best/*.wav')):
        x,_=sf.read(p);m=meas(x);A.append(list(m.values())+[arousal(m)]);print(f"{p.split('/')[-1]:12}",' '.join(f'{k}={v:.2f}' if k in('sec','voiced') else f'{k}={v:.0f}' if abs(v)>=100 else f'{k}={v:.1f}' for k,v in m.items()),f'A={arousal(m):.1f}')
    print('MEAN',dict(zip(list(m)+['A'],np.round(np.mean(A,0),2).tolist())))
