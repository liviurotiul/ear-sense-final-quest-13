"""title call: three screams in a row, the crowd and the hall growing with each"""
import build as B
from build import *;from final import bed,hear2
import itertools
def parts(k):d=pickle.load(open(f'new/dry/{k}.pkl','rb'));return d['ok'],d['crew']
def title(sel,LIM=4.0,cg=(.17,.22,.38),deep=.35):
    n=int(LIM*SR);o=np.zeros(n+2*SR);at=0.;starts=[]
    for j,k in enumerate(('ti1','ti2','ti3')):
        ok,crew=parts(k);p=ok[sel[j]];y=shift(p['y'].astype(float),(1.,1.3,1.8)[j]);role='hero' if p['sid']>4 else 'girl'
        v=lead(y,role,[0,0,2.][j],(.7,.9,1.2)[j],(.4,1.,2.2)[j],(.15,.3,.7)[j]);L_=len(v)/SR
        add(o,v,at,1.);c=crowd(crew,len(v)+int(.12*SR),p['sid']);add(o,c,at,cg[j])
        # a demon under the hero and a girl over him: the whole cast shouts the name
        low=[w for s,a,w in crew if s in (6,8)];
        if j==2:add(o,norm(growl(eq(world(y,-12,.8),70,4,1100,1.2,-4),.6)),at,deep*.6)
        add(o,burst(int(.2*SR),1.),at,(0,0,.09)[j]);starts.append(at)
        if j==2:
            for m,g in ((.17,.34),(.34,.22),(.51,.14),(.68,.09)):add(o,hp(lp(v,3800-1500*m),500),at+m,g)
        else:add(o,hp(lp(v,4000),600),at+.11,.2)
        at+=L_+(.02 if j<1 else .03)
    w=room(o,1.5,pre=.02);add(o,w,0,.17)
    b=bed();
    if b is not None:add(o,b*np.clip(np.arange(len(b))/(.6*SR),0,1),starts[2]+.35,.24)
    return finish(o,LIM,.09,1.35),starts,at
if __name__=='__main__':
    T='イヤーセンス、ファイナルクエスト、サーティーン';A=[parts(k)[0] for k in ('ti1','ti2','ti3')];C=[]
    for s in itertools.product(*[range(len(a)) for a in A]):
        P=[A[j][s[j]] for j in range(3)];same=len({p['sid'] for p in P});C.append((sum(p['s'] for p in P)-6*(same-1)-20*sum(p['e'] for p in P),s))
    C.sort(reverse=True);best=None
    for q,s in [c for c in C if c[1][1] in(0,1,4,5) and c[1][2]==0 and A[2][0]['sid']==A[1][c[1][1]]['sid']][:2]:
        o,st,end=title(s);h,l=hear2(o);e=err(T,h);m=meas(o);sc=arousal(m)+q/3-60*e;print(s,[A[j][s[j]]['sid'] for j in range(3)],np.round(st,2),round(end,2),f'"{h}" e{e:.2f} lp{l:.2f} f{m["f0med"]:.0f}/{m["f0pk"]:.0f} rng{m["rng"]:.0f} r{m["r14"]:.1f} rms{m["rms"]:.1f} {m["sec"]:.2f}s A{arousal(m):.1f}',flush=True)
        if best is None or sc>best[0]:best=(sc,o,s,h,e,l,m,st)
    sc,o,s,h,e,l,m,st=best;P=[A[j][s[j]] for j in range(3)];sf.write('new/pick/title.wav',o,SR,subtype='FLOAT')
    json.dump(dict(key='title',text='イヤーセンス！！ ファイナルクエスト！！ サーティーーーン！！！',role='all',sid='/'.join(str(p['sid']) for p in P),sec=m['sec'],heard=h,err=e,lp=l,take=str(s),crowd=5,mean='EAR SENSE, FINAL QUEST, THIRTEEN!!',m=m,dry={k:float(np.mean([p['m'][k] for p in P])) for k in P[0]['m']},A=arousal(m)),open('new/pick/title.json','w'),ensure_ascii=False)
