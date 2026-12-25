"""Measures loop.wav, song.mp3 and stems; draws roll.png, spec.png."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
import song as S
H=S.HERE; N=S.N; SR=S.SR
def load(p): return sf.read(p)[0].T
x=load(f'{H}/loop.wav'); assert x.shape[1]==N
P=lambda x:(np.abs(np.fft.rfft(x))**2).sum(0) if x.ndim>1 else np.abs(np.fft.rfft(x))**2
pw=P(x); f=S.FREQ
print('band share dB (rel total), 1/1 octaves')
bands=[(20,45),(45,90),(90,180),(180,355),(355,710),(710,1000),(1000,1400),(1400,2000),(2000,2800),(2800,4000),(4000,5600),(5600,8000),(8000,11300),(11300,16000)]
print(' '.join(f'{a}-{b}:{10*np.log10(pw[(f>=a)&(f<b)].sum()/pw.sum()):.1f}' for a,b in bands))
def oct3(pw): 
    c=[31.5*2**(i/3) for i in range(28)]; return [(round(q),10*np.log10(pw[(f>=q*2**(-1/6))&(f<q*2**(1/6))].sum()+1e-9)) for q in c]
o=oct3(pw); m=max(v for _,v in o); print('third-octaves', ' '.join(f'{q}:{v-m:.0f}' for q,v in o))
print('mono fold-down vs stereo dB', 10*np.log10((x.mean(0)**2).mean()/((x**2).mean())), 'L/R', 10*np.log10((x[0]**2).mean()/(x[1]**2).mean()))
print('LUFS',S.lufs(x),'TP',S.truepeak(x),'crest',20*np.log10(np.abs(x).max()/np.sqrt((x**2).mean())),'DC',x.mean())
hpx=S.eq(x,S.hp(250,4)); print('phone speaker (250 Hz up) loudness', S.lufs(hpx))
L=[-.691+10*np.log10((S.kweight(x)[:,b*S.BAR:(b+1)*S.BAR]**2).sum(0).mean()) for b in range(32)] if 1 else 0
print('per bar LUFS',' '.join(f'{v:.1f}' for v in L))
if os.path.isdir(f'{H}/stems'):
    for n in sorted(os.listdir(f'{H}/stems')):
        s=load(f'{H}/stems/{n}'); p=P(s); c=[10*np.log10(p[(f>=a)&(f<b)].sum()/p.sum()+1e-9) for a,b in ((20,90),(90,250),(250,1000),(1000,3000),(3000,6000),(6000,16000))]
        print(f'{n:14s}{S.lufs(s):7.1f} LUFS crest {20*np.log10(np.abs(s).max()/np.sqrt((s**2).mean())):.0f} | <90 {c[0]:.0f} 90-250 {c[1]:.0f} 250-1k {c[2]:.0f} 1-3k {c[3]:.0f} 3-6k {c[4]:.0f} >6k {c[5]:.0f}')
# seam: jump at the join compared with ordinary sample steps, and the same through the mp3
d=np.abs(np.diff(np.concatenate([x[:,-SR//10:],x[:,:SR//10]],1),axis=1)); print('seam step',d[:,SR//10-1].max(),'largest nearby',d.max())
subprocess.run([S.FFMPEG,'-y','-loglevel','error','-i',f'{H}/song.mp3','-f','f32le','-ac','2',f'{H}/_d.raw'],check=True)
y=np.fromfile(f'{H}/_d.raw','<f4').reshape(-1,2).T.astype(float); os.remove(f'{H}/_d.raw')
pre=SR//2; print('mp3 samples',y.shape[1],'expected',N+2*pre,'bytes',os.path.getsize(f'{H}/song.mp3'))
ref=x[:,:8*S.STEP].mean(0); q=[]
for lag in range(-1500,1501): q.append((y[:,pre+lag:pre+lag+len(ref)].mean(0)*ref).sum())
lag=int(np.argmax(q))-1500; print('mp3 offset, samples',lag)
z=y[:,pre:pre+N]; j=np.concatenate([z[:,-SR//10:],z[:,:SR//10]],1); dj=np.abs(np.diff(j,axis=1)); print('mp3 loop: step at join',dj[:,SR//10-1].max(),'largest nearby',dj.max(),'true peak',S.truepeak(z))
a=y[:,pre-4000:pre+4000]; b=y[:,pre+N-4000:pre+N+4000]; print('mp3 coding noise vs loop dB',10*np.log10(((z-x)**2).mean()/(x**2).mean()));print('mp3 material before/after both loop points, difference dB',10*np.log10(((a-b)**2).mean()/(a**2).mean()))
ph=np.abs(np.fft.rfft(np.hanning(2048)*j.mean(0)[SR//10-1024:SR//10+1024])); fr=np.fft.rfftfreq(2048,1/SR); print('join window energy above 12 kHz dB',10*np.log10((ph[fr>12000]**2).sum()/(ph**2).sum()))
# chroma per bar half (keys+bass+pads+leads stems, or the mix) against the chart
srcs=[load(f'{H}/stems/{n}.wav').mean(0) for n in ('ep','bass','pad')] if os.path.isdir(f'{H}/stems') else [x.mean(0)]
def chroma(sig,a,b):
    w=sig[a:b]*np.hanning(b-a); n=1<<17; p=np.abs(np.fft.rfft(w,n)); fr=np.fft.rfftfreq(n,1/SR); c=np.zeros(12); k=(fr>60)&(fr<1200); mm=69+12*np.log2(fr[k]/440); near=np.abs(mm-np.round(mm))<.3
    np.add.at(c,np.round(mm[near]).astype(int)%12,p[k][near]**2); return c/c.sum()
sig=sum(srcs); worst=[]; CR=[]
for b in range(32):
    for h,c in enumerate(S.CHART[b]):
        w=16//len(S.CHART[b]); a=(b*16+h*w)*S.STEP; ch=chroma(sig,a,a+w*S.STEP); cm=chroma(x.mean(0),a,a+w*S.STEP); t=S.pcs(S.CH[c][1]); CR.append((b,h,c,cm)); 
        worst.append((ch[list(t)].sum(),cm[list(t|S.pcs(S.CH[c][2]))].sum(),b+1,c+(f'(+{"C Db D Eb E F Gb G Ab A Bb B".split()[max(set(range(12))-t,key=lambda i:ch[i])]}{max(ch[i] for i in set(range(12))-t)*100:.0f})')))
print('chroma inside chord (keys+bass+pad), in chord or tension (whole mix):'); print(' '.join(f'{b}:{c} {p*100:.0f}/{q*100:.0f}' for p,q,b,c in worst))
# tuning of the leads
import warnings
def f0err(fn,m):
    y=fn(m); n=1<<18; p=np.abs(np.fft.rfft(y*np.hanning(len(y)),n)); fr=np.fft.rfftfreq(n,1/SR); t=S.hz(m); k=(fr>t*.94)&(fr<t*1.06); return 1200*np.log2(fr[k][p[k].argmax()]/t)
print('cents: shamisen',[round(f0err(lambda m:S.shamisen(m,.5,.8),m),1) for m in (59,67,75,82)],'koto',[round(f0err(lambda m:S.koto(m,.6),m),1) for m in (55,67,79)],'bass',[round(f0err(lambda m:S.bassnote(m,.6,.8,.5),m),1) for m in (30,36,41,53)],'ep',[round(f0err(lambda m:S.epiano(m,.6,.8),m),1) for m in (55,67)])
# is the tune the most prominent pitch? rank of each melody note's partial among the mix's peaks, 330 to 1300 Hz
rank=[]
for k,v in S.LEADS.items():
    for b,s_,l,m,*_ in v:
        if l<2: continue
        at=(b*16+s_)*S.STEP+900; w=x.mean(0)[at:at+l*S.STEP-900]
        p=np.abs(np.fft.rfft(w*np.hanning(len(w)),1<<17)); fr=np.fft.rfftfreq(1<<17,1/SR); mm=69+12*np.log2(np.maximum(fr,1)/440); e=[p[(mm>q-.5)&(mm<q+.5)].max() for q in range(64,89)]
        rank.append((sum(u>e[m-64]*1.12 for u in e) if m>=64 else 9,k,b+1,s_,20*np.log10(e[m-64]/max(e)) if m>=64 else -99))
print('melody partial strongest in',sum(q[0]==0 for q in rank),'top three in',sum(q[0]<3 for q in rank),'of',len(rank),'notes; weak:',[(q[1],q[2],q[3],round(q[4])) for q in rank if q[0]>=3])
E=[((z-x)[:,k*2205:(k+1)*2205]**2).mean()/((x[:,k*2205:(k+1)*2205]**2).mean()) for k in range(N//2205)]; print('coding noise dB, 50 ms blocks: median',10*np.log10(np.median(E)),'first two',10*np.log10(E[:2]),'last two',10*np.log10(E[-2:]))
# roll
W,HH=2400,1500; im=Image.new('RGB',(W,HH),(16,12,20)); D=ImageDraw.Draw(im)
try: F=ImageFont.truetype('arial.ttf',15)
except Exception: F=ImageFont.load_default()
rows=4; rh=HH/rows; lo,hi=26,89; col={'hook':(255,90,90),'hook2':(255,170,60),'answer':(255,170,60),'answer2':(255,120,80),'bridge':(110,230,170),'solo sh':(255,90,90),'solo sx':(255,170,60),'riff':(255,230,90)}
def rect(at,l,m,c):
    r=int(at//128); X=(at-r*128)/128*W; y=r*rh+rh-6-(m-lo+1)/(hi-lo)*(rh-30); D.rectangle([X+1,y,X+l/128*W-1,y+5],fill=c)
for r in range(rows):
    for b in range(9): D.line([b*W/8,r*rh,b*W/8,(r+1)*rh],fill=(70,60,80))
    for o_ in range(36,84,12): yy=r*rh+rh-3-(o_-lo+1)/(hi-lo)*(rh-30); D.line([0,yy,W,yy],fill=(40,34,48))
S.RNG=np.random.default_rng(1313)
bass=[]
import types
S.NOTES['bass'].clear(); S.NOTES['brass'].clear()
real=S.Bus.add; S.Bus.add=lambda *a,**k:None
for n in ('shamisen','koto','kick','snare','hat','ride','crash','tom','don','shime','rim','kane','clapper','chime','chank','pad','epiano','brass','bassnote','bassghost','voice'): setattr(S,n,lambda *a,**k:np.zeros((2,4)))
S.crash=lambda v,d=1.7:np.zeros((2,int(d*SR)))
S.perform()
for b in range(32):
    for h,c in enumerate(S.CHART[b]): D.text(((b%8+h/2)*W/8+5,b//8*rh+3),f'{b+1 if h==0 else ""} {c}',fill=(230,220,240),font=F)
for b,s,l,v,ms in S.keys():
    for k in ms: rect(b*16+s,l,k,(90,120,220))
for at,l,m,ap in S.NOTES['bass']: rect(at,l,m,(170,100,230) if not ap else (120,80,150))
for at,l,m,_ in S.NOTES['brass']: rect(at,l,m,(150,150,90))
for b,s,l,m,*_ in S.KOTO: rect(b*16+s,l,m,(90,200,230))
for k,v in S.LEADS.items():
    for b,s,l,m,*_ in v: rect(b*16+s,l,m,col[k])
im.save(f'{H}/roll.png')
# spectrogram, log frequency
def spec(sig,name,a=0,b=N):
    n=4096; hop=(b-a)//1800; idx=np.arange(a,b-0,hop)[:1800]; ws=np.concatenate([sig,sig[:n]]); fr=np.fft.rfftfreq(n,1/SR); tg=np.geomspace(50,16000,600); out=[]
    for i in idx: p=np.abs(np.fft.rfft(ws[i:i+n]*np.hanning(n))); out.append(np.interp(tg,fr,p))
    d=20*np.log10(np.array(out).T[::-1]+1e-6); d-=d.max(); v=np.clip((d+70)/70,0,1); im=np.stack([v**.8,v**1.8,np.clip(.5-abs(v-.4),0,1)*1.2],-1); im=Image.fromarray((np.clip(im,0,1)*255).astype('uint8')); D=ImageDraw.Draw(im)
    for q in (100,200,500,1000,3000,8000): yy=599-600*np.log(q/50)/np.log(320); D.line([0,yy,1800,yy],fill=(90,90,90)); D.text((2,yy),str(q),fill=(255,255,255))
    for k in range(0,33):
        X=(k*S.BAR-a)/(b-a)*1800
        if 0<=X<1800: D.line([X,0,X,600],fill=(60,60,90))
    im.save(f'{H}/{name}.png')
if '--spec' in sys.argv:
    spec(x.mean(0),'spec'); 
    for n,a,b in (('shamisen',0,2),('sax',4,6),('shaku',16,18),('ep',0,2),('bass',0,2),('brass',30,32),('drums',6,8),('taiko',30,32)): spec(load(f'{H}/stems/{n}.wav').mean(0),'spec_'+n,a*S.BAR,b*S.BAR)
