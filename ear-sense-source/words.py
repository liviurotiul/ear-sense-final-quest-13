from letters import *
def tgrad(id,n):return f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x2="0" y2="860">'+''.join(f'<stop offset="{o}" stop-color="var(--{n}{i+1})"/>' for i,o in enumerate((.05,.33,.5,.55,.68,.95)))+'</linearGradient>'
W=[('wR','RIGHT','gGold',dict(mode='rise',grow=.42,seed=2,arc=.02)),('wF','FAIL','gBad',dict(mode='ends',grow=.35,arc=0,seed=4)),('wY','READY','gSteel',dict(mode='mid',grow=.4,arc=0,seed=6)),
('t1','ON FIRE','gTier',dict(mode='rise',grow=.35,arc=0,seed=8)),('t2','BLAZE','gTier',dict(mode='rise',grow=.4,arc=0,seed=9)),('t3','GOLDEN FLAME','gTier',dict(mode='ends',grow=.3,arc=0,seed=10)),('t4','SPIRIT FLAME','gTier',dict(mode='ends',grow=.3,arc=0,seed=11)),('t5','BLUE FLAME','gTier',dict(mode='rise',grow=.3,arc=0,seed=12)),('t6','VOID FLAME','gTier',dict(mode='ends',grow=.3,arc=0,seed=13)),('t7','RAINBOW FLAME','gRain',dict(mode='ends',grow=.3,arc=0,seed=14)),
('bP','PLAY','gGold',dict(mode='rise',grow=.45,arc=0,seed=51)),('bO','OPTIONS','gSteel',dict(mode='rise',grow=.3,arc=0,seed=52)),('bT','PRACTICE','gC0',dict(mode='rise',grow=.3,arc=0,seed=53)),('bG','GENERAL','gSteel',dict(mode='ends',grow=.3,arc=0,seed=57)),
('bC','CHORDS','gGold',dict(mode='rise',grow=.4,arc=0,seed=54)),('bD','DRONE','gSteel',dict(mode='ends',grow=.4,arc=0,seed=55)),
('bM','PROGRESSIONS','gVio',dict(mode='rise',grow=.25,arc=0,seed=56)),
('wL','LEVEL','gGold',dict(mode='ends',grow=.4,arc=0,seed=31)),
('m0','BRONZE','gBrz',dict(mode='ends',grow=.35,arc=0,seed=15)),('m1','SILVER','gSteel',dict(mode='ends',grow=.35,arc=0,seed=16)),('m2','GOLD','gGold',dict(mode='ends',grow=.4,arc=0,seed=17))]
from fonts9 import CF
CC=[('#1636c8','#37b9ff','#eafaff'),('#c21d0a','#ff7a1f','#ffeaa0'),('#6a17c8','#cf5cff','#ffe9ff'),('#04683f','#2fdc86','#eeffe0'),('#c8126c','#ff6bb5','#fff0f7'),('#9a4e00','#ffb31a','#fff7cc'),('#6d0716','#f0243f','#ffd6c4'),('#00656f','#1fd8ca','#e8fffc'),('#5c4300','#ffd62e','#fffef0')]
CN=['MAJOR AND MINOR','TRIADS','SUS CHORDS','SEVENTHS','ADD CHORDS','SIXTHS','NINTHS','SLASH CHORDS','FINAL STAGE']
KN=[('HOME',7),('FIVE NOTES',3),('MAJOR',5),('MINOR',2),('TENSION',6),('WIDE',8),('MAJOR',4),('SLASH CHORDS',7)] # the chapters of the drone, then of the progressions, each with the colours and typeface of a chord chapter
def sheet():
    A={};S=[]
    for id,t,f,o in W:
        side={'wC':('#1c2c66',''),'wY':('#1c2c66',''),'m1':('#1c2c66',''),'wF':('#3a0208',''),'bD':('#1c2c66',''),'bO':('#1c2c66',''),'bT':('#0a1f7a',''),'bG':('#1c2c66',''),'bM':('#3d0a78','')}.get(id,('#7a1206',''))
        if f=='gTier':side=('var(--f0,#5a0a06)','')
        s,a=logo(id,t,f,side=side,**o);S.append(s);A[id]=round(a,3)
    for id,i,t in [(f'c{i}',i,t) for i,t in enumerate(CN)]+[(f'k{k}',i,t) for k,(t,i) in enumerate(KN)]:
        fine=i in(3,6,7,8);a1,a2,a3=CC[i]
        s,a=logo(id,t,f'gC{i}',side=(a1,''),font=f'fonts/{CF[i]}-latin-400-normal.woff2',mode='ends',grow=.22,arc=0,seed=40+i,tol=7 if i in(3,7) else 5 if fine else 6,push=0,track={2:30}.get(i,24),rimw=36);S.append(s);A[id]=round(a,3)
    for d in '0123456789':
        s,a=logo('d'+d,d,'gNum',side=('var(--n0,#1c2c66)',''),mode='flat',arc=0,seed=20+int(d),pad=60,depth=60,rimw=54);S.append(s);A['d'+d]=round(a,3)
    G=GR+[tgrad('gTier','f_'),tgrad('gNum','n'),grad('gVio',[(.05,'#ffffff'),(.34,'#e3a6ff'),(.5,'#8a1ff0'),(.54,'#26004d'),(.68,'#b04dff'),(.95,'#f6e0ff')]),grad('gBrz',[(.05,'#ffe9d0'),(.34,'#f0a060'),(.5,'#a05420'),(.54,'#3a1604'),(.68,'#d07a38'),(.95,'#ffe0b8')])]
    G+=[grad(f'gC{i}',[(.02,'#ffffff'),(.36,c[2]),(.5,c[1]),(.56,c[0]),(.72,c[1]),(.95,c[2])]) for i,c in enumerate(CC)]
    G+=['<linearGradient id="gRain" gradientUnits="userSpaceOnUse" x2="5200" y2="500">'+''.join(f'<stop offset="{i/7:.2f}" stop-color="{c}"/>' for i,c in enumerate(['#ff4d6d','#ff9a2e','#fff36b','#3df08e','#34d6ff','#5a7bff','#d062ff','#ff5ac8']))+'</linearGradient>']
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(G).replace('var(--f_','var(--g')+'</defs>'+''.join(S),A
