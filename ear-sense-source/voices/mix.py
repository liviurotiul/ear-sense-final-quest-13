"""dry screams -> finished announcer clips: bend, growl, shout EQ, layers, crowd, echo, hall, compression, limiter"""
import numpy as np,pyworld as pw,pickle,warnings;warnings.filterwarnings('ignore')
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
SR=44100;rng=np.random.default_rng(5)
def norm(x):return x/(abs(x).max()+1e-9)
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def f0(x):
    f,t=pw.harvest(x.astype(float),SR,f0_floor=90,f0_ceil=900,frame_period=5);v=f>0
    if v.sum()<5:return np.full(len(x),300.),np.zeros(len(x))
    g=np.interp(np.arange(len(f)),np.where(v)[0],f[v]);n=np.arange(len(x));return np.interp(n/SR,t,g),np.interp(n/SR,t,v.astype(float))
def bend(x,scoop=2.5,rise=0.,vib=.35,vfrom=.45,rate=7.):
    """pitch shape by time-varying resampling (no vocoder): scoop into the note, growing vibrato, sweep at the end. semitones"""
    n=len(x);t=np.arange(n)/SR;T=n/SR;u=t/T
    c=-scoop*np.exp(-t/.035)+vib*np.clip((u-vfrom)/(1-vfrom),0,1)*np.sin(2*np.pi*rate*t+rng.uniform(0,6))+rise*np.clip((t-(T-.16))/.16,0,1)**1.5
    r=2**(c/12);p=np.cumsum(r)-r[0];p*=(n-1)/p[-1] if p[-1]>n-1 else 1;return np.interp(p,np.arange(n),x)
def growl(x,amt):
    """throat roughness: every glottal cycle gets its own strength (period-2/3 patterns plus chance), strongest where the voice is loud"""
    if amt<=0:return x
    f,v=f0(x);ph=np.cumsum(f)/SR;k=np.floor(ph).astype(int);K=k.max()+3;pat=np.where(np.arange(K)%2,1.,.0)*.1+rng.uniform(0,.9,K)
    a=ph-k;w=.5-.5*np.cos(np.pi*np.clip((a-.6)/.4,0,1));g=pat[k]*(1-w)+pat[k+1]*w
    e=np.sqrt(np.convolve(x**2,np.ones(1323)/1323,'same'));e=np.clip(e/e.max()*1.4-.25,0,1);y=x*(1-amt*e*v*np.clip(g,0,1))
    n=bp(rng.standard_normal(len(x)),900,5200)*np.sqrt(np.convolve(x**2,np.ones(110)/110,'same'));return y+n*amt*.22*e
def eq(x,lo=170,pres=8.,f=2500,w=.85,air=2.):
    """zero-phase: cut the chest, push the 1-4 kHz shout band"""
    n=len(x);N=int(2**np.ceil(np.log2(n+4096)));X=np.fft.rfft(x,N);F=np.maximum(np.fft.rfftfreq(N,1/SR),20)
    g=pres*np.exp(-(np.log2(F/f)/w)**2)+air*1/(1+np.exp(-(np.log2(F/6000))*4))-24*1/(1+(F/lo)**4)-5*np.exp(-(np.log2(F/450)/.8)**2)*(pres/8);return np.fft.irfft(X*10**(g/20),N)[:n]
def comp(x,thr=-16,ratio=4.,att=.004,rel=.07,mk=0.):
    e=np.abs(norm(x));o=np.zeros(len(x)//32+1);s=0.;p=np.maximum.reduceat(e,np.arange(0,len(e),32));A,R=np.exp(-32/SR/att),np.exp(-32/SR/rel)
    for i,v in enumerate(p):s=v+(s-v)*(A if v>s else R);o[i]=s
    d=20*np.log10(np.maximum(np.interp(np.arange(len(x)),np.arange(len(p))*32,o[:len(p)]),1e-5));return norm(x)*10**(-np.maximum(0,d-thr)*(1-1/ratio)/20)
def level(x,amt=.55,win=.05):
    """ride the fader: quiet syllables come up, so the shout is at full force from the start"""
    w=int(win*SR);e=np.sqrt(np.convolve(norm(x)**2,np.hanning(w)/np.hanning(w).sum(),'same'));return norm(x)/np.maximum(e,.09)**amt
def sat(x,dr):
    y=resample_poly(norm(x),4,1);y=np.tanh(y*dr+.12*dr*y*y);return resample_poly(y,1,4)[:len(x)]
def limit(x,ceil=.89,look=.0025):
    """look-ahead limiter"""
    p=np.abs(x);w=int(look*SR)|1
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    g=np.minimum(1,ceil/np.maximum(maximum_filter1d(p,2*w+1),1e-6));return x*uniform_filter1d(g,w)
_ir={}
def room(x,dec,lo=350,hi=5500,pre=.015):
    k=(dec,lo,hi)
    if k not in _ir:
        n=int(dec*1.3*SR);r=np.random.default_rng(9);h=bp(r.standard_normal(n)*np.exp(-np.arange(n)/SR*6.9/dec),lo,hi);_ir[k]=h/np.sqrt((h**2).sum())
    return np.concatenate([np.zeros(int(pre*SR)),fftconvolve(x,_ir[k])])
def world(x,st,form):
    """pitch by st semitones and formants by a factor, for the deep layers"""
    x=norm(x).astype(float);f,t=pw.harvest(x,SR,f0_floor=90,f0_ceil=900,frame_period=5);sp=pw.cheaptrick(x,f,t,SR);ap=pw.d4c(x,f,t,SR);n=sp.shape[1];s=np.minimum(np.arange(n)/form,n-1);l=s.astype(int);h=np.minimum(l+1,n-1);w=s-l
    sp=np.exp(np.log(sp[:,l])*(1-w)+np.log(sp[:,h])*w);ap=ap[:,l]*(1-w)+ap[:,h]*w;y=pw.synthesize(f*2**(st/12),np.ascontiguousarray(sp),np.ascontiguousarray(ap),SR,5)
    y=y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)));return norm(y)
def shift(x,st):
    """varispeed copy of the same length"""
    r=2**(st/12);y=np.interp(np.arange(int(len(x)/r))*r,np.arange(len(x)),x);return y
def add(o,x,at,g):
    k=int(at*SR);n=min(len(x),len(o)-k)
    if n>0:o[k:k+n]+=x[:n]*g
def crowd(crew,n,skip,dark=1.):
    """many people shouting along, a little late and out of tune"""
    o=np.zeros(n);c=[y for s,a,y in sorted(crew,key=lambda z:-z[1]) if s!=skip][:7]
    for i,y in enumerate(c):
        for j in range(3):add(o,norm(shift(y,rng.uniform(-2.2,1.2))),rng.uniform(.012,.075),rng.uniform(.5,1.))
    o=eq(o,220,5,1900,1.,-4);return norm(comp(o,-20,3))
def burst(n,g=1.,d=.05):
    """unpitched air hit under the first syllable"""
    t=np.arange(n)/SR;z=rng.standard_normal(n);return norm(bp(z,120,900)*np.exp(-t/d)+.5*hp(z,2500)*np.exp(-t/(d*.35)))*g
def loud(o,target=-9.):
    # push into the limiter until the voiced part sits at the target level (peak stays put)
    for g in np.arange(1.1,3.2,.12):
        y=limit(o*g);e=np.sqrt(np.convolve(norm(y)**2,np.ones(441)/441,'same'));r=20*np.log10(np.sqrt((norm(y)[e>.05*e.max()]**2).mean()))
        if r>=target:break
    return y
def finish(o,lim,fade=.075,drive=1.35,ceil=.891):
    n=int(lim*SR);o=np.pad(o,(0,max(0,n-len(o))))[:n];o=hp(o,130);o=sat(comp(o,-14,2.5),drive);o=norm(o);o=loud(o);m=int(fade*SR);e=n
    a=np.where(abs(o)>.004)[0];b=a[0] if len(a) else 0;o=o[max(0,b-40):];n=len(o)
    q=np.where(abs(o)>.012)[0][-1]+1;o=o[:min(n,q+600)];n=len(o);o=o*np.minimum(1,(n-np.arange(n))/m)**1.0;o[:24]*=np.linspace(0,1,24);return norm(o)*ceil
