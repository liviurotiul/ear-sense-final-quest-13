import sys;sys.argv=['x','none','77']
from factory import *
X=dict(ti1=(['イヤーー、センスーーッ！！！','イヤーセンスーーーッ！！！'],(7,8,9),(1.,.85),.98),
 ti2=(['ファイナルクエストーーーッ！！！','ファイナル、クエストーーッ！！！'],(7,8,9),(1.,.85),1.25),
 ti3=(['サーティーーーーーンッ！！！','サーティーーン！！！！','サーーティーーーーーンッ！！！'],(7,8,9),(.9,.75),1.6),
 roar=(['うおーーーーーーーっ！！！','うおおーーーーーーっ！！！！'],(7,8,9,6),(.9,.75),1.42))
for k,(tx,sids,ks,C) in X.items():
    d=pickle.load(open(f'new/dry/{k}.pkl','rb'));P=[]
    for t in tx:
        for s in sids:
            for q in ks:
                for w in batch(t,s,q,3):
                    y=fit(w,C,1.25);m=meas(y);P.append(dict(t=t,sid=s,y=y.astype(np.float32),m=m,s=score(m,s)+4*min(len(y)/SR/C,1)))
    for p in d['ok']:p['s']+=0 if p.get('x') else 4*min(len(p['y'])/SR/C,1);p['x']=1
    P.sort(key=lambda p:-p['s']);ok=[];per={}
    for p in P[:22]:
        if per.get(p['sid'],0)>=3:continue
        if k=='roar':p['h'],p['e'],p['lp']='-',0,0
        else:p['h'],p['lp']=hear2(p['y']);p['e']=err('サーティーン' if k=='ti3' else p['t'],p['h'])
        p['x']=1
        if p['e']<=.13:ok.append(p);per[p['sid']]=per.get(p['sid'],0)+1
        if len(ok)>=5:break
    d['ok']=sorted(ok+d['ok'],key=lambda p:-p['s']);pickle.dump(d,open(f'new/dry/{k}.pkl','wb'))
    for p in d['ok']:print(k,p['t'],p['sid'],p['h'],round(p['e'],2),f"len{len(p['y'])/SR:.2f} f{p['m']['f0med']:.0f}/{p['m']['f0pk']:.0f} rng{p['m']['rng']:.0f} r{p['m']['r14']:.1f} S{p['s']:.1f}",flush=True)
