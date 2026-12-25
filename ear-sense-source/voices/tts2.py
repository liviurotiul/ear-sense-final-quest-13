"""Direct ONNX driver for Supertonic 3: free choice of style vectors, duration and noise temperature, batched takes."""
import numpy as np,onnxruntime as ort,re,unicodedata
def _s(n):
    o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
    return ort.InferenceSession(f'st/{n}.onnx',o,providers=['CPUExecutionProvider'])
DP,TE,VE,VC=map(_s,('duration_predictor','text_encoder','vector_estimator','vocoder'))
IDX=np.fromfile('st/unicode_indexer.bin',dtype=np.int32)
b=open('st/voice.bin','rb').read();TTL=np.frombuffer(b[48:48+128000*4],np.float32).reshape(10,50,256).copy();DPS=np.frombuffer(b[48+128000*4:],np.float32).reshape(10,8,16).copy()
SR=44100;HOP=3072
def ids(t):
    t=unicodedata.normalize('NFKD',t)
    if not re.search(r'[.!?;:,。…]$',t):t+='.'
    return IDX[[ord(c) for c in f'<ja>{t}</ja>']].astype(np.int64)
def takes(text,ttl,dps,n=4,steps=10,speed=1.,dur=None,temp=1.,seed=None):
    """n takes of one text; ttl (50,256) or (n,50,256). returns list of waveforms"""
    r=np.random.default_rng(seed);i=ids(text);T=np.repeat(i[None],n,0);M=np.ones((n,1,len(i)),np.float32)
    ttl=np.asarray(ttl,np.float32);dps=np.asarray(dps,np.float32)
    if ttl.ndim==2:ttl=np.repeat(ttl[None],n,0);dps=np.repeat(dps[None],n,0)
    d=DP.run(None,{'text_ids':T,'style_dp':dps,'text_mask':M})[0]/speed if dur is None else np.full(n,dur,float)
    L=np.ceil(d*SR/HOP).astype(int);L=np.maximum(L,3);m=L.max();LM=(np.arange(m)[None]<L[:,None]).astype(np.float32)[:,None]
    E=TE.run(None,{'text_ids':T,'style_ttl':ttl,'text_mask':M})[0];x=(r.standard_normal((n,144,m))*temp).astype(np.float32)*LM;tot=np.full(n,steps,np.float32)
    for k in range(steps):x=VE.run(None,{'noisy_latent':x,'text_emb':E,'style_ttl':ttl,'latent_mask':LM,'text_mask':M,'current_step':np.full(n,k,np.float32),'total_step':tot})[0]
    w=VC.run(None,{'latent':x})[0];return [w[j,:int(min(d[j]*SR,L[j]*HOP))] for j in range(n)]
