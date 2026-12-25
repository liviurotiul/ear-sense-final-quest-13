"""decode the packaged file the way the game does (Chromium decodeAudioData)"""
import sys,json,base64,numpy as np
from playwright.sync_api import sync_playwright
src=open(sys.argv[1]).read()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.goto('about:blank');g.evaluate(src)
    r=g.evaluate("""async()=>{const c=new OfflineAudioContext(1,48000,48000),o={};for(const k in window.VOICES){const s=atob(VOICES[k]),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);
      const d=await c.decodeAudioData(u.buffer),x=d.getChannelData(0);let m=0;for(const v of x)m=Math.max(m,Math.abs(v));let i=0;while(Math.abs(x[i])<m*.05)i++;let j=x.length-1;while(Math.abs(x[j])<m*.01)j--;let clip=0;for(const v of x)if(Math.abs(v)>=.999)clip++;o[k]=[d.duration,i/48,m,j/48000,clip,d.numberOfChannels]}return o}""")
    b.close()
json.dump(r,open('new/chrome.json','w'))
L=dict(sel1=.9,sel2=.9,sel3=.9,lock=1.2,go1=1.9,go2=1.9,go3=1.9,nx=1.8,ready=1,reach=.84,t1=.86,t2=.86,t3=.86,t4=.86,t5=.86,t6=.86,t7=.86,m0=.86,m1=.86,m2=.86,god=.86,h1=.75,h2=.75,h3=.75,h4=.75,h5=.75,fast=.72,f1=1,f2=1,late=.9,nani=1.1,win0=1.9,win1=1.9,win2=1.9,title=4,play1=1.1,play2=1.1,roar=1.6,kiai1=.55,kiai2=.55,kiai3=.55)
print(len(r),'missing',set(L)-set(r),'extra',set(r)-set(L))
for k,(d,on,m,e,c,ch) in r.items():
    bad=[n for n,t in (('long',d>L[k]+.004),('late start',on>15),('clip',c>0),('hot',m>.95)) if t]
    if bad:print(k,bad,round(d,3),round(on,1),round(m,3))
print('max onset ms',max(v[1] for v in r.values()),'peak',min(v[2] for v in r.values()),max(v[2] for v in r.values()),'total s',sum(v[0] for v in r.values()))
