import sys,os,json,pickle,soundfile as sf
from mix import *;from lines import *;from meas import meas,arousal;from words import err
ROLE={};
for k in 'sel1 go1 nx ready t1 t3 t4 t5 t7 m2 h1 h3 fast nani win0 win2 god late ti1 ti2 ti3 play1 roar kiai1 kiai3'.split():ROLE[k]='hero'
for k in 'sel3 go3 reach t2 t6 m0 m1 h2 h4 h5 f1 win1 play2 kiai2'.split():ROLE[k]='girl'
for k in 'sel2 lock go2 f2'.split():ROLE[k]='demon'
GR=dict(hero=.42,girl=.26,demon=.38);DEEP=dict(hero=.3,girl=.15,demon=.16)
RISE=dict(nani=4.,sel3=2.,play2=2.,h2=1.5,go3=1.5) # end sweeps up; the others drop at the very end
def lead(y,role,rise,g=1.,scoop=2.2,boost=.7):
    P=float(np.clip(8.-.85*meas(y)['r14'],-2.,9.))
    y=bend(y,scoop=scoop,rise=rise,vib=.32);y=y*(1+boost*np.exp(-np.arange(len(y))/SR/.11)) # hit hard on the first syllable
    if role=='hero':
        a=eq(growl(y,GR['hero']*g),190,P,2500,.85,2);d=eq(growl(world(y,0,.82),.6),130,4,1400,1.1,-3)
        o=norm(comp(a,-18,4))+DEEP['hero']*norm(comp(d,-18,4))
        add(o,norm(a),.011,.28)
    elif role=='girl':
        a=eq(growl(y,GR['girl']*g),260,P*.8,2900,.8,3);b=eq(world(y,0,.9),200,4,1600,1.1,-3);o=norm(comp(a,-18,4))+DEEP['girl']*norm(b);add(o,norm(a),.013,.3)
    else:
        a=eq(growl(world(y,-3,.86),GR['demon']),130,P,2100,.95,1);r=eq(growl(y,.5),260,P,2600,.8,1);d=eq(growl(world(y,-16.5,.78),.9),70,4,1100,1.2,-4)
        o=norm(comp(a,-18,4))+.5*norm(comp(r,-18,4))+DEEP['demon']*norm(comp(d,-18,4))
    return norm(level(o))
def dress(y,key,role,lim,crew,ncrowd,skip,big,cg=None,rise=None,imp=None,bed=None):
    n=int(lim*SR);v=lead(y,role,RISE.get(key,-1.8) if rise is None else rise);o=np.zeros(n+SR);add(o,v,0,1.)
    if ncrowd:
        c=crowd(crew[:],len(o),skip);add(o,c,.0,cg or min(.32,.14+.05*ncrowd))
    if big:
        add(o,hp(lp(v,4200),500),.105,.24);add(o,hp(lp(v,3200),600),.215,.12) # slap echo
        w=room(o,1.0);add(o,w,0,.15)
    else:
        w=room(o,.32);add(o,w,0,.13)
    if big and bed is not None:add(o,bed*np.clip(np.arange(len(bed))/(.5*SR),0,1),.42*lim,.14) # the arena roars back
    add(o,burst(int(.16*SR),1.),0,(.08 if big else 0.) if imp is None else imp);return finish(o,lim,.08)
def take(k,i=0):
    d=pickle.load(open(f'new/dry/{k}.pkl','rb'));i=min(i,len(d['ok'])-1);return d['ok'][i],d['crew']
def make(k,i=0,**kw):
    p,crew=take(k,i);cap=500 if ROLE[k]!='girl' else 590;y=p['y'].astype(float);st_=np.clip(12*np.log2(cap/p['m']['f0med']),-2.6,0);y=shift(y,st_) if st_<-.2 else y;tx,cast,lim,tail,nc,_=L[k];return dress(y,k,ROLE[k],lim,crew,nc,p['sid'],lim>=1.6,**kw),p
if __name__=='__main__':
    from hearx import hear2
    for k in sys.argv[1].split(','):
        for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 1):
            o,p=make(k,i);m=meas(o);h=hear2(o)[0];os.makedirs('new/try',exist_ok=True);sf.write(f'new/try/{k}{i}.wav',o,SR)
            print(k,i,p['t'],f"s{p['sid']} dry f{p['m']['f0med']:.0f}/{p['m']['f0pk']:.0f} r{p['m']['r14']:.1f} hnr{p['m']['hnr']:.1f} -> f{m['f0med']:.0f}/{m['f0pk']:.0f} rng{m['rng']:.0f} v{m['voiced']:.2f} r{m['r14']:.1f} hnr{m['hnr']:.1f} rms{m['rms']:.1f} att{m['att']:.0f} {m['sec']:.2f}s A{arousal(m):.1f} \"{h}\" e{err(p['t'],h):.2f}",flush=True)
