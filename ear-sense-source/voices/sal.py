"""F0 of a dense mix: harmonic salience with inter-harmonic penalty, tracked by Viterbi"""
import numpy as np
SR=44100
C=70*2**(np.arange(0,12*np.log2(900/70),.25)/12);NF=8192;FR=np.fft.rfftfreq(NF,1/SR)
def sal(x,hop=441,win=2205):
    x=np.asarray(x,float);x=x/abs(x).max();x=np.concatenate([np.zeros(win//2),x,np.zeros(win)]);n=(len(x)-win)//hop;W=np.hanning(win)
    S=np.array([abs(np.fft.rfft(x[i*hop:i*hop+win]*W,NF)) for i in range(n)])**.5;e=np.array([(x[i*hop:i*hop+win]**2).mean() for i in range(n)])
    lf=np.arange(0,5000,SR/NF);Q=np.zeros((n,len(C)))
    for j,f in enumerate(C):
        K=np.arange(1,int(min(12,4500/f))+1);w=1/np.sqrt(K);on=S[:,np.round(K*f*NF/SR).astype(int)];off=.5*(S[:,np.round((K-.5)*f*NF/SR).astype(int)]+S[:,np.round((K+.5)*f*NF/SR).astype(int)]);Q[:,j]=((on-off)*w).sum(1)/w.sum()
    Q/=np.sqrt((S[:,:900]**2).mean(1))[:,None]+1e-9
    D=.02*abs(np.arange(len(C))[:,None]-np.arange(len(C))[None]);D=np.minimum(D,.45);P=np.zeros((n,len(C)),int);v=Q[0].copy()
    for i in range(1,n):z=v[:,None]-D;P[i]=z.argmax(0);v=z.max(0)+Q[i]
    k=[int(v.argmax())]
    for i in range(n-1,0,-1):k.append(P[i][k[-1]])
    k=np.array(k[::-1]);s=Q[np.arange(n),k];ok=(e>.06*np.percentile(e,95))&(s>.22);return C[k][ok],ok.mean(),s
def salf(x):
    f,v,_=sal(x)
    if len(f)<5:return dict(med=0.,pk=0.,rng=0.,v=float(v))
    return dict(med=float(np.median(f)),pk=float(np.percentile(f,95)),rng=float(12*np.log2(np.percentile(f,95)/np.percentile(f,5))),v=float(v))
if __name__=='__main__':
    import pickle,glob,soundfile as sf
    for k in ('t1','t2','sel1','sel2','god','m2','t5','h1'):
        p=pickle.load(open(f'new/dry/{k}.pkl','rb'))['ok'][0];a=salf(p['y']);print('dry',k,'harvest %.0f/%.0f'%(p['m']['f0med'],p['m']['f0pk']),{q:round(v,2) for q,v in a.items()})
    for d in ('best','new/pick'):
        R=[]
        for p in sorted(glob.glob(d+'/*.wav')):x,_=sf.read(p);a=salf(x);R.append(list(a.values()));print(d,p.split('/')[-1],{q:round(v,2) for q,v in a.items()})
        print(d,'MEAN',np.round(np.mean(R,0),2))
