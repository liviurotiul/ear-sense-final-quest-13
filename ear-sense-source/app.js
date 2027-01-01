const $=i=>document.getElementById(i);
// id, name, suffix, formula, bass degree (slash chords only)
const G={
 'Triads':[['maj','Major','','1 3 5'],['min','Minor','m','1 b3 5'],['dim','Diminished','dim','1 b3 b5'],['aug','Augmented','aug','1 3 #5'],['pow','Power chord','5','1 5']],
 'Sus and add':[['sus2','Sus2','sus2','1 2 5'],['sus4','Sus4','sus4','1 4 5'],['add2','Add2','add2','1 2 3 5'],['add9','Add9','add9','1 3 5 9'],['madd9','Minor add9','m(add9)','1 b3 5 9']],
 'Sixths':[['6','Major 6','6','1 3 5 6'],['m6','Minor 6','m6','1 b3 5 6'],['69','6/9','6/9','1 3 5 6 9']],
 'Sevenths':[['maj7','Major 7','maj7','1 3 5 7'],['7','Dominant 7','7','1 3 5 b7'],['m7','Minor 7','m7','1 b3 5 b7'],['mM7','Minor major 7','m(maj7)','1 b3 5 7'],['hd','Half-diminished','m7b5','1 b3 b5 b7'],['dim7','Diminished 7','dim7','1 b3 b5 bb7'],['aug7','Augmented 7','7#5','1 3 #5 b7'],['7sus4','7sus4','7sus4','1 4 5 b7']],
 'Ninths':[['maj9','Major 9','maj9','1 3 5 7 9'],['9','Dominant 9','9','1 3 5 b7 9'],['m9','Minor 9','m9','1 b3 5 b7 9'],['7b9','7b9','7b9','1 3 5 b7 b9'],['7s9','7#9','7#9','1 3 5 b7 #9']],
 'Slash chords':[['s2','Major over 2nd','','1 3 5','2'],['s4','Major over 4th','','1 3 5','4'],['ss4','Major over #4th','','1 3 5','#4'],['sb7','Major over b7th','','1 3 5','b7'],['ms2','Minor over 2nd','m','1 b3 5','2'],['ms4','Minor over 4th','m','1 b3 5','4']]
};
const SC=[0,2,4,5,7,9,11],LET='CDEFGAB',INV=['Root position','1st inversion','2nd inversion','3rd inversion'];
const mod=(a,b)=>((a%b)+b)%b;
const pretty=s=>s.replace(/#/g,'♯').replace(/([A-G\d(\s]|^)(b+)(?=[\d)/]|$|\s)/g,(m,a,b)=>a+'♭'.repeat(b.length));
const deg=d=>{const n=+d.replace(/\D/g,''),acc=(d.match(/#/g)||[]).length-(d.match(/b/g)||[]).length;
  return {step:(n-1)%7,s:SC[(n-1)%7]+12*Math.floor((n-1)/7)+acc}};
const T={};
for(const g in G)for(const [id,name,suf,f,bass] of G[g]){
  const d=f.split(' ').map(deg),t=T[id]={id,name:pretty(name),suf,d,bass:bass&&deg(bass)};
  t.formula=pretty(f+(bass?' over '+bass:''));
  // notes that can go in the bass: chord tones inside the octave (not the added 2nd)
  t.tones=d.filter(x=>x.s<12&&!(id==='add2'&&x.s===2));
}
const ids=Object.values(G).flat().map(x=>x[0]);

const P={'Major and minor':['maj','min'],'Triads':['maj','min','dim','aug'],'Triads and sevenths':['maj','min','dim','aug','maj7','7','m7','hd','dim7'],'Everything':ids,'Clear':[]};
let S={on:['maj','min','dim','aug'],inv:false,invs:[1,2,3],name:false,root:'random',sound:'piano',r:0,n:0,streak:0,best:0,fx:true,voice:true,drums:true,label:'num',cad:true,book:'chords',drone:'choir',snd:{},pd:{},pm:{},miss:{},lv:{}}; // snd: the instrument of each mode. pd, pm: what practice over the drone and with progressions asks
const SOUNDS=['piano','guitar','organ'],HUMS={choir:['Choir',.2,'Voices that swell and fade.'],deep:['Deep',.21,'One plain low note. The easiest to hear past.'],strings:['Strings',.21,'Warm low strings.']}; // name, loudness, in words
try{const o=JSON.parse(localStorage.getItem('chords1'));if(o)for(const k in S){const a=S[k],b=o[k];if(b!==null&&b!==undefined&&typeof a===typeof b&&Array.isArray(a)===Array.isArray(b))S[k]=b}S.on=S.on.filter(i=>ids.includes(i));S.invs=S.invs.filter(i=>i>0&&i<4)}catch(e){}
S.best=Math.max(S.best,S.streak);
if(!['drone','moves'].includes(S.book))S.book='chords';
if(!SOUNDS.includes(S.sound))S.sound='piano';if(!HUMS[S.drone])S.drone='choir';
for(const b of ['chords','drone','moves'])if(!SOUNDS.includes(S.snd[b]))S.snd[b]=S.sound;S.sound=S.snd[S.book];
// a saved practice, with anything damaged or missing put right
const mend=(o,d,pool)=>{const n={};for(const k in d)n[k]=typeof o[k]===typeof d[k]&&Array.isArray(o[k])===Array.isArray(d[k])?o[k]:d[k];n.on=pool.filter(x=>n.on.includes(x));if(!['random','c'].includes(n.root))n.root='random';if(!(Number.isInteger(n.streak)&&n.streak>=0))n.streak=0;return n};
S.pd=mend(S.pd,{on:[0,2,4,7,9],minor:false,wide:false,root:'random',streak:0,way:'quiz',copy:false,wait:3,pair:''},[0,1,2,3,4,5,6,7,8,9,10,11]);
if(!['free','listen','quiz','mix'].includes(S.pd.way))S.pd.way='quiz';if(![2,3,5].includes(S.pd.wait))S.pd.wait=3;
// notes over the drone taken for each other, lower step first: how often, in levels and in practice. Mix-ups starts with the most frequent pairs
const isPair=p=>{const[a,b]=p.split('-').map(Number);return a>=0&&b<12&&a<b&&a+'-'+b===p};if(!isPair(S.pd.pair))S.pd.pair='';
for(const p in S.miss){if(!(isPair(p)&&S.miss[p]>0&&S.miss[p]<1e5))delete S.miss[p]}
const MIX=['2-9','2-7','4-9','0-7','3-4','5-11'],own=()=>Object.keys(S.miss).filter(p=>S.miss[p]>=2).sort((a,b)=>S.miss[b]-S.miss[a]).slice(0,6),pairs=()=>{const a=[...new Set([...own(),...MIX])].slice(0,6),p=S.pd.pair;if(p&&!a.includes(p))a[5]=p;return a},pair=()=>S.pd.pair||pairs()[0]; // the chosen pair stays, however well it goes
S.pm=mend(S.pm,{on:['I','IV','V'],band:false,len:0,root:'random',streak:0},['I','ii','iii','IV','V','vi','vii°','V/3','I/3','I/5','IV/3','ii/3']);if(![0,3,4,5].includes(S.pm.len))S.pm.len=0;
const save=()=>{try{localStorage.setItem('chords1',JSON.stringify(S))}catch(e){}};

// single notes over a drone: one type for each step above the key note, named by number or by syllable
const STEP=['1','b2','2','b3','3','4','#4','5','b6','6','b7','7'],DO=['Do','Re♭','Re','Mi♭','Mi','Fa','Fa♯','Sol','La♭','La','Ti♭','Ti'];
const nm=s=>S.label==='do'?DO[s]:pretty(STEP[s]),MAJ=SC,MIN=[0,2,3,5,7,8,10];
STEP.forEach((x,s)=>{const d=[deg(x)];T['~'+s]={id:'~'+s,suf:'',d,tones:d,get name(){return nm(s)}}});

// chords by their number in a key: steps from home, the chord, and for a slash chord which of its notes the bass has (1 the third, 2 the fifth)
const NR={I:[0,'maj'],ii:[2,'min'],iii:[4,'min'],IV:[5,'maj'],V:[7,'maj'],vi:[9,'min'],'vii°':[11,'dim'],'V/3':[7,'maj',1],'I/3':[0,'maj',1],'I/5':[0,'maj',2],'IV/3':[5,'maj',1],'ii/3':[2,'min',1]};
for(const n in NR){const[s,c,b=0]=NR[n];T['^'+n]={id:'^'+n,name:n,suf:T[c].suf,d:T[c].d,tones:T[c].d,s,c,b}}

/* ---------- levels ---------- */
// Chapters of steps: name, badge, chords, then [id, inversions] per level.
// Ids are saved with the medals, so an id must keep its chords and inversions.
const R=0,ALL=[1,2,3],two=(a,b)=>[[a,R],[b,ALL]];
const MM=['maj','min'],TRI=[...MM,'dim','aug'],SUS=[...TRI,'sus2','sus4'],S7=['maj7','7','m7'],S7b=[...S7,'hd','dim7'],ALL7=G['Sevenths'].map(x=>x[0]),N9=G['Ninths'].map(x=>x[0]),SL=G['Slash chords'].map(x=>x[0]);
const CH=[
 ['Major and minor',[['Major and minor','Maj/min',MM,[['a1',R],['a6',[1]],['a7',[2]],['a2',ALL]]]]],
 ['Triads',[
  ['Add diminished','+dim',[...MM,'dim'],two('a3','a8')],
  ['Add augmented','+aug',[...MM,'aug'],two('a9','a10')],
  ['Aug or dim','aug/dim',['dim','aug'],two('a11','a12')],
  ['All four triads','Triad',TRI,two('a4','a5')],
  ['Add power chords','+5',[...TRI,'pow'],two('p1','p2')]]],
 ['Sus chords',[
  ['Add sus4','+sus4',[...MM,'sus4'],two('s1','s2')],
  ['Add sus2','+sus2',[...MM,'sus2'],two('s3','s4')],
  ['Sus2 or sus4','sus',[...MM,'sus2','sus4'],two('s5','s6')],
  ['Triads and sus','3+sus',SUS,two('b1','b2')]]],
 ['Sevenths',[
  ['Major 7 or dominant 7','7',['maj7','7'],two('c6','c7')],
  ['Add minor 7','+min7',S7,two('c1','c2')],
  ['Add half-diminished','+ø7',[...S7,'hd'],two('c8','c9')],
  ['Add diminished 7','+dim7',S7b,two('c10','c11')],
  ['Add minor major 7','+minmaj7',[...S7b,'mM7'],two('c12','c13')],
  ['Add augmented 7','+7♯5',[...S7b,'mM7','aug7'],two('c14','c15')],
  ['Add 7sus4','+7sus',ALL7,two('c3','c4')],
  ['Triads and sevenths','3+7',[...TRI,...S7b],two('c16','c5')]]],
 ['Add chords',[
  ['Major add9','+add9',[...MM,'add9'],two('d4','d5')],
  ['Minor add9','minadd9',[...MM,'add9','madd9'],two('d6','d7')],
  ['Major add2','+add2',[...MM,'add9','madd9','add2'],two('d8','d9')]]],
 ['Sixths',[
  ['Major 6','+6',[...MM,'6'],two('h1','h2')],
  ['Minor 6','+min6',[...MM,'6','m6'],two('h3','h4')],
  ['Add 6/9','+6/9',[...MM,'6','m6','69'],two('d2','h5')],
  ['Adds and sixths','add6',[...MM,'add9','madd9','6','m6','69'],two('h6','d3')]]],
 ['Ninths',[
  ['Major 9 or dominant 9','9',['maj9','9'],two('e3','e4')],
  ['Add minor 9','+min9',['maj9','9','m9'],two('e5','e6')],
  ['Add 7♭9','+7♭9',['maj9','9','m9','7b9'],two('e7','e8')],
  ['Add 7♯9','+7♯9',N9,two('e1','e2')],
  ['Sevenths and ninths','7+9',[...S7,...N9],two('e9','e10')]]],
 ['Slash chords',[
  ['Over the 2nd or 4th','C/D',['maj','s2','s4'],[['f3',R]]],
  ['Add over ♯4th and ♭7th','C/B♭',['maj','s2','s4','ss4','sb7'],[['f4',R]]],
  ['Minor slash chords','Cm/D',['min','ms2','ms4'],[['f5',R]]],
  ['All slash chords','Slash',SL,[['f1',R]]],
  ['Slash and triads','3+/',[...TRI,...SL],two('f6','f2')]]],
 ['Final stage',[
  ['No ninths, no slash','Mix',ids.filter(i=>!N9.includes(i)&&!SL.includes(i)),two('g3','g4')],
  ['Every chord','Max',ids,two('g1','g2')]]]
];
const invText=v=>!v?'Root position':v.length>1?'All inversions':v[0]===1?'1st inversion':'2nd inversion';
// The drone's chapters: name, colours (a chord chapter's), then per level: id, name, badge, steps, minor key. {n} is a step's name
const FIVE=[0,2,4,7,9],TWELVE=STEP.map((x,s)=>s);
const DR=[
 ['Home',7,[['n1','Home and {7}','{0} {7}',[0,7]],['n2','Add {4}','+{4}',[0,4,7]]]],
 ['Five notes',3,[['n3','Add {2}','+{2}',[0,2,4,7]],['n4','Add {9}','+{9}',FIVE]]],
 ['Major',5,[['n5','Add {5}','+{5}',[0,2,4,5,7,9]],['n6','All seven','Major',MAJ]]],
 ['Minor',2,[['n7','Home with {3}','{3}',[0,3,7],1],['n8','Add {2} and {5}','+{2} {5}',[0,2,3,5,7],1],['n9','Add {8}','+{8}',[0,2,3,5,7,8],1],['n10','All seven','Minor',MIN,1]]],
 ['Tension',6,[['n11','Add {1}','+{1}',[0,1,2,4,7]],['n12','Add {6}','+{6}',[0,4,5,6,7]],['n13','{1} and {6}','{1} {6}',[0,1,2,4,5,6,7]],['n14','Major with both','Both',[0,1,2,4,5,6,7,9,11]],['n15','All twelve','12',TWELVE]]],
 ['Wide',8,[['n16','Home','{0} {4} {7}',[0,4,7]],['n17','Five notes','5',FIVE],['n18','Major','Major',MAJ],['n19','Minor','Minor',MIN,1],['n20','All twelve','12',TWELVE]]]
];
const dl=x=>x.replace(/\{(\d+)\}/g,(m,s)=>nm(+s));
const LV=CH.flatMap(([ch,st],k)=>st.flatMap(([name,tag,on,vs])=>vs.map(([id,v])=>({book:'chords',ch,k,c:k,id,name,tag,on:ids.filter(i=>on.includes(i)),inv:!!v,invs:v||[],how:vs.length<2?'No inversions':invText(v)}))));
DR.forEach(([ch,c,ls],k)=>ls.forEach(([id,name,tag,on,minor])=>LV.push({book:'drone',ch,k,c,id,get name(){return dl(name)},get tag(){return dl(tag)},on:on.map(s=>'~'+s),steps:true,minor:!!minor,wide:k===5,inv:false,invs:[],how:k===5?'Two octaves':on.length+' notes'})));
// Progressions: per level its id, the numbers in play, and the new one among them. A number comes twice: as blocks, then as a band would play it
const MOVES=[
 ['Major',4,[['r1','r2','I IV V'],['r3','r4','I IV V vi','vi'],['r5','r6','I ii IV V vi','ii'],['r7','r8','I ii iii IV V vi','iii'],['r9','r10','I ii iii IV V vi vii°','vii°']]],
 ['Slash chords',7,['V/3','I/3','I/5','IV/3','ii/3'].map((x,i,a)=>['','r'+(11+i),'I ii iii IV V vi vii° '+a.slice(0,i+1).join(' '),x])]
];
MOVES.forEach(([ch,c,ls],k)=>ls.forEach(([a,b,on,fresh])=>[a,b].forEach((id,j)=>id&&LV.push({book:'moves',ch,k,c,id,name:fresh?'Add '+fresh:on,tag:fresh?'+'+fresh:on,on:on.split(' ').map(x=>'^'+x),moves:k?'slash':j?'band':'block',fresh,inv:false,invs:[],how:k?'Moving bass':j?'Band style':'Root position'}))));
const BOOKS={moves:MOVES.map(([ch,c],k)=>[ch,c,'k'+(k+6)]),chords:CH.map(([ch],k)=>[ch,k,'c'+k]),drone:DR.map(([ch,c],k)=>[ch,c,'k'+k])}; // name, colours, lettering
for(const b in BOOKS)LV.filter(l=>l.book===b).forEach((l,i)=>l.n=i+1);
const after=i=>LV[i+1]&&LV[i+1].book===LV[i].book?i+1:-1; // the level that follows, in the same book
const MED=[['Bronze','#f0b483','#8a4a1c'],['Silver','#f4f7fa','#7d8894'],['Gold','#ffe682','#b87708']];
const AT={chords:[15,20,25],drone:[20,30,35],moves:[5,10,15]},at=i=>AT[LV[i].book]; // right answers in a row for each medal: multiples of 5, up to 35
const LIMIT=3,limit=()=>C.moves?15:LIMIT; // in levels only: practice has no clock
const bestOf=i=>S.lv[LV[i].id]||0,won=i=>bestOf(i)>=at(i)[0],isOpen=i=>LV[i].n===1||won(i-1)||bestOf(i)>0;
const medal=k=>`<svg viewBox="0 0 40 44" aria-hidden="true"><path d="M20 2l16 7v15c0 9-7 14-16 18C11 38 4 33 4 24V9z" fill="${k<0?'#26252a':MED[k][2]}" stroke="${k<0?'#6d6a70':'#000'}" stroke-width="2"/>${k<0?'':`<path d="M20 7l11 5v12c0 6-5 10-11 13z" fill="${MED[k][1]}" opacity=".55"/><path d="M20 11l3 7h7l-6 5 2 8-6-5-6 5 2-8-6-5h7z" fill="${MED[k][1]}"/>`}</svg>`;
const rank=(n,i)=>at(i).filter(m=>n>=m).length-1; // the medal n in a row earns in level i: 0 to 2, or -1
let C=S,lvl=null,sel=0;  // C holds the rules in play: the practice settings, or a level's
// the rules of practice in each mode. The streak is kept in the saved state
const slash=n=>n.includes('/'),free=b=>{if(b==='chords')return S;const p=b==='drone'?S.pd:S.pm,o={inv:false,invs:[],name:false,root:p.root,get streak(){return p.streak},set streak(v){p.streak=v}};
  return Object.defineProperties(b==='drone'?{steps:true,minor:p.minor,wide:p.wide,way:p.way==='free'?p.copy?'copy':'play':p.way,on:(p.way==='mix'?pair().split('-'):p.way==='free'&&!p.copy?TWELVE:p.on).map(s=>'~'+s)}:{moves:p.on.some(slash)?'slash':p.band?'band':'block',len:p.len,on:p.on.map(n=>'^'+n)},Object.getOwnPropertyDescriptors(o))};
const FREE={chords:'Chord practice',drone:'Drone practice',moves:'Progression practice'};

/* ---------- chords ---------- */
const active=t=>t.bass?[0]:[0,...(C.inv?C.invs:[]).filter(k=>k<t.tones.length)].sort();
// semitones above the bass note, ascending, each with its scale step
function voice(t,k){
  let v;
  if(t.bass)v=[{...t.bass,s:t.bass.s-12},...t.d];
  else{const b=t.tones[k].s;v=t.d.map(x=>x.s<b?{...x,s:x.s+12}:x)}
  v=[...v].sort((a,b)=>a.s-b.s);const lo=v[0].s;
  return {lo,v,iv:v.map(x=>x.s-lo)};
}
const sig=(t,k)=>voice(t,k).iv.join();
function spell(pc,t){ // simplest spelling of the root for this chord
  let best;
  for(let l=0;l<7;l++){
    const ra=mod(pc-SC[l]+6,12)-6;if(Math.abs(ra)>1)continue;
    const nm=x=>{const L=(l+x.step)%7,a=mod(pc+x.s-SC[L]+6,12)-6;return{t:LET[L]+(a<0?'♭'.repeat(-a):'♯'.repeat(a)),a:Math.abs(a)}};
    const cost=[...t.d,...(t.bass?[t.bass]:[])].reduce((c,x)=>c+nm(x).a**2,ra&&SC.includes(pc)?5:0); // avoid roots like E sharp
    if(!best||cost<best.cost)best={cost,nm,root:nm({step:0,s:0}).t};
  }
  return best;
}
function build(t,k,pc){
  const o=voice(t,k),sp=spell(pc,t),base=48+mod(pc+o.lo,12);
  const b=t.bass||(k?t.tones[k]:null);
  return {t,k,pc,notes:o.iv.map(i=>base+i),names:o.v.map(x=>sp.nm(x).t),
    label:sp.root+pretty(t.suf)+(b?'/'+sp.nm(b).t:'')+(k?', '+INV[k].toLowerCase():'')};
}


/* ---------- sound ---------- */
let ctx,cur;const cache={};
function audio(){
  if(!ctx){
    try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}
    ctx=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'playback'}); // bigger buffers, so drawing never starves the sound
    warm();setTimeout(voices,30);
  }
  if(ctx.state!=='running'&&!document.hidden)ctx.resume();
}
const hz=m=>440*2**((m-69)/12);
function pluck(m,sr,long){
  const dull=long?.25:.5,d=sr/hz(m)-dull,n=Math.floor(sr*(long?4.5:3)),keep=long?Math.max(.9985,Math.exp(-.35/hz(m))):.997,o=new Float32Array(n),st=Math.ceil(d)+2;let q=0,p=0;
  for(let i=0;i<st;i++){q+=.45*(Math.random()*2-1-q);o[i]=q}
  for(let i=st;i<n;i++){const x=i-d,j=Math.floor(x),r=x-j,a=o[j]*(1-r)+o[j+1]*r;o[i]=keep*((1-dull)*a+dull*p);p=a}
  return o;
}
function partials(m,sr,organ,long){
  const amps=organ?[1,.6,.35,.25,0,.12]:[1,.5,.3,.18,.1,.06,.04],n=Math.floor(sr*(long?organ?3.6:4.5:organ?2.2:3)),o=new Float32Array(n);
  amps.forEach((a,i)=>{
    const h=i+1,w=2*Math.PI*hz(m)*h*(organ?1:Math.sqrt(1+.0004*h*h))/sr,c=2*Math.cos(w),k=organ?1:Math.exp(-(2+i*1.1)*(long?.45:1)/sr);
    let y1=Math.sin(i*2),y2=Math.sin(i*2-w),e=a; // sine by recurrence, partials out of phase
    for(let j=0;j<n;j++){o[j]+=y1*e;const y=c*y1-y2;y2=y1;y1=y;e*=k}
  });
  return o;
}
// one note, faded at both ends and scaled to a peak of 1
const kind=()=>S.sound+(S.book==='drone'?'+':''),note=(m,sr)=>cache[kind()+m]||(cache[kind()+m]=tone(kind(),m,sr)); // over the drone a note rings on for longer: piano+, guitar+, organ+
function tone(kind,m,sr){
  const long=kind.endsWith('+'),organ=kind.startsWith('organ'),o=kind.startsWith('guitar')?pluck(m,sr,long):partials(m,sr,organ,long),n=o.length,a=sr*(organ?.04:.012),z=sr*.4;
  // thin the lows, which small speakers turn into buzz, and soften the edge
  const hp=Math.exp(-2*Math.PI*170/sr),lp=1-Math.exp(-2*Math.PI*4500/sr);
  for(let i=0,x1=0,y=0,l=0;i<n;i++){const x=o[i];y=hp*(y+x-x1);x1=x;l+=lp*(y-l);o[i]=l}
  let pk=0;for(let i=0;i<n;i++){o[i]*=Math.min(1,i/a,(n-1-i)/z);pk=Math.max(pk,Math.abs(o[i]))}
  for(let i=0;i<n;i++)o[i]/=pk;
  return o;
}
// the whole chord is mixed first and then scaled, so its peak can never clip
function mix(c,arp,sr){
  const gap=Math.floor(sr*(arp?.45:S.sound==='guitar'?.018:0)),ns=c.notes.map(m=>note(m,sr)),o=new Float32Array(ns[0].length+gap*ns.length);
  ns.forEach((x,i)=>{for(let j=0;j<x.length;j++)o[j+i*gap]+=x[j]});
  let pk=0;for(const x of o)pk=Math.max(pk,Math.abs(x));
  for(let i=0;i<o.length;i++)o[i]*=.4/pk;
  return o;
}
function sound(c,arp){if(c.seq)return play(c);audio();hush();strike(mix(c,arp,ctx.sampleRate))}
function strike(o){
  const sr=ctx.sampleRate,b=ctx.createBuffer(1,o.length,sr),t=ctx.currentTime;b.getChannelData(0).set(o);
  if(cur){const a=cur.g.gain,v=a.value;a.cancelScheduledValues(t);a.setValueAtTime(v,t);cur.g.gain.linearRampToValueAtTime(0,t+.07);try{cur.s.stop(t+.09)}catch(e){}}
  const g=ctx.createGain(),n=ctx.createBufferSource();n.buffer=b;n.connect(g);g.connect(ctx.destination);n.start(t+.1);n.onended=()=>g.disconnect();cur={s:n,g};rang(); // nothing stays connected once it is silent
}
// several notes or chords one after the other in one piece, each [notes, start, length, weight of the first note], scaled like a chord
function phrase(ev){
  const sr=ctx.sampleRate,o=new Float32Array(Math.ceil(sr*Math.max(...ev.map(e=>e[1]+e[2]))));let pk=0;
  for(const [ms,at,len,low=1] of ev)for(const m of ms){const x=note(m,sr),w=m===ms[0]?low:1,a=Math.floor(at*sr),n=Math.min(Math.floor(len*sr),x.length,o.length-a),z=sr*.05;for(let j=0;j<n;j++)o[a+j]+=x[j]*w*Math.min(1,(n-j)/z)}
  for(const x of o)pk=Math.max(pk,Math.abs(x));for(let i=0;i<o.length;i++)o[i]*=.4/pk;
  return o;
}

// The drones, twelve seconds in stereo. Every wave fits those seconds a whole number of times, so the loop has no seam, and one
// recording serves all twelve keys. Choir: a root with its fifth, a slow choir of overtones that swell one by one. Deep and strings
// have no fifth and little above the root's octaves, so that the note played over them stands clear
const LOWEST=33; // the drone's lowest key, A, 55 Hz; it sounds from there up to A flat
function choir(sr,kind='choir'){
  const len=12,n=sr*len,o=new Float32Array(n*2),F=hz(LOWEST+5),B=256;let pk=0,id=0;
  const part=(f,a,sw=.38)=>{ // a steady wave; its loudness drifts differently on the left and on the right
    const w=2*Math.PI*Math.round(f*len)/len/sr,c=2*Math.cos(w),k=id++,turns=[1,2,3,5][k%4],env=(i,s)=>a*(1-sw+sw*Math.sin(2*Math.PI*turns*i/n+k*2.4+s*1.3));let y1=Math.sin(k),y2=Math.sin(k-w);
    for(let i=0;i<n;i+=B){const m=Math.min(B,n-i),l0=env(i,0),r0=env(i,1),dl=(env(i+m,0)-l0)/m,dr=(env(i+m,1)-r0)/m;for(let j=0;j<m;j++){o[i+j]+=y1*(l0+dl*j);o[n+i+j]+=y1*(r0+dr*j);const y=c*y1-y2;y2=y1;y1=y}}};
  if(kind==='deep'){part(F,1.15,0);part(F*2,.7,.04);part(F*2+.17,.18,0);part(F*3,.05,.1);part(F*4,.62,.1);part(F*8,.3,.1)} // the upper octaves carry it on a phone, whose speaker has no lows
  else if(kind==='strings')for(let k=1;k<11;k++){const a=(k<2?1.15:1.1/k)*Math.exp(-((F*k/900)**2))*(k%4?1:2.6)*(k%3?1:.45)*(k%5?1:.2)*(k%7?1:.2);part(F*k,a,.12);part(F*k+k*.085,a*.45,.25);part(F*k-k*.17,a*.35,.25)}
  else{
    for(let k=1;k<15;k++){const a=(k<2?.95:1.1/k)*(k%4?1:k%8?1.5:2)*(k%3?1:.62)*(k%5?k%7?1:.35:.22);part(F*k,a);if(k>1&&k<9)part(F*k+k*.09,a*.5)} // the third and the seventh among the overtones stay quiet, and on a small speaker the root must stay stronger than the fifth
    for(let k=1;k<8;k++)part(F*1.5*k-.1,(k<2?.5:k<4?.3/k:.21/k)*(k%5?1:.22));
  }
  for(const x of o)pk=Math.max(pk,Math.abs(x));for(let i=0;i<o.length;i++)o[i]/=pk;
  return o;
}
let humB=null,humK='',humAsked='',hum=null; // humB: the recording of drone humK. hum: the drone that sounds now, or is about to
const humOk=()=>humB&&humK===S.drone;
function needHum(){
  const k=S.drone;if(humOk()||humAsked===k)return;humAsked=k;const sr=desk().sampleRate;
  if(helper())smith.postMessage([2,k,0,sr]);else setTimeout(()=>keepHum(k,k===S.drone?choir(sr,k):[],sr),30);
}
function keepHum(k,o,sr){
  if(humAsked===k)humAsked='';if(k!==S.drone||humOk())return;humK=k; // another one may have been chosen meanwhile
  const n=o.length/2;humB=desk().createBuffer(2,n,sr);humB.getChannelData(0).set(o.subarray(0,n));humB.getChannelData(1).set(o.subarray(n));
  if(hum&&!hum.s){const h=hum;hum=null;drone(h.k,Math.max(0,h.at-ctx.currentTime))}
}
// the chosen drone by itself, then with a note over it, under the menu's music
let tryT=0;
function tryHum(){
  clearTimeout(tryT);drone(null);drone(0);let n=0;dip(0,9,.04);
  const go=()=>{if(!hum)return;if(!hum.s)return void(tryT=setTimeout(go,60));if(n++)return dip(0,.3,.04),drone(null);tryT=setTimeout(()=>{if(!hum)return;strike(mix({notes:[67]},false,ctx.sampleRate));tryT=setTimeout(go,3200)},900)};go();
}
// Sound the drone of key k, `late` seconds from now; null ends it. There is never more than one, plus one that is fading out
function drone(k,late=0){
  if(!ctx)return;const t=ctx.currentTime;
  if(hum&&(hum.k!==k||hum.at>t+.05)){const h=hum;hum=null;if(h.s){const g=h.g.gain,v=g.value;g.cancelScheduledValues(t);g.setValueAtTime(v,t);g.linearRampToValueAtTime(0,t+.35);h.s.stop(t+.4);h.s.onended=()=>h.g.disconnect()}}
  if(k===null||hum)return;const h=hum={k,at:t+late};if(!humOk())return needHum();
  const s=h.s=ctx.createBufferSource(),g=h.g=ctx.createGain();s.buffer=humB;s.loop=true;s.playbackRate.value=2**((mod(k-LOWEST,12)-5)/12);
  g.gain.value=0;g.gain.setValueAtTime(0,h.at);g.gain.linearRampToValueAtTime(HUMS[humK][1],h.at+.6);s.connect(g);g.connect(ctx.destination);s.start(h.at,Math.random()*11);
}
function humTo(x){if(hum&&hum.s){const t=ctx.currentTime,g=hum.g.gain,v=g.value;g.cancelScheduledValues(t);g.setValueAtTime(v,t);g.linearRampToValueAtTime(HUMS[humK][1]*x,t+.25)}}


// render the notes of the chosen instrument ahead of time, one per idle moment
let warming=0;const DEEP=41; // only the band's bass goes below 48
function warm(){
  const me=++warming,s=kind();let m=S.book==='moves'?DEEP:48,turn=0;for(const k in cache)if(k.replace(/\d+$/,'')!==s)delete cache[k];
  if(helper()){asked.clear();const sr=ctx.sampleRate,ks=Object.keys(LEN).filter(k=>!fxs[k]);for(;m<78;m++){if(!cache[s+m])order(1,s,m,sr);if(ks.length)order(0,ks.shift(),0,sr)}for(const k of ks)order(0,k,0,sr);return}
  const later=f=>window.requestIdleCallback?requestIdleCallback(f,{timeout:120}):setTimeout(f,16);
  const go=()=>{if(me!==warming||s!==kind())return;const k=Object.keys(LEN).find(k=>!fxs[k]);if(k&&(m>=78||turn++%2))forge(k);else if(m<78)note(m++,ctx.sampleRate);else return;later(go)};later(go);
}
// hits and whooshes: noise and clangs with no pitch, so they never colour the next chord
const fxs={};
// Everything but the chord goes through two lines that fall silent when a chord begins: the announcer's, and the
// effects', which ends in a clipper. The clipper caps the level, and from a streak of 25 it is driven hard on purpose.
let soft=false; // inside a key the effects are small, so that the drone and the note stay clear
const DRIVE=[2.7,2.8,2.9,3.1,3.5,5,7.5,11],CAP=.36;
let line=null,vline=null;const drive=()=>($('game').hidden||soft?1.2:DRIVE[tier()])*.78;
const CURVE=(()=>{const c=new Float32Array(2049);for(let i=0;i<2049;i++){const x=i/1024-1;c[i]=Math.tanh(x*2.4)/Math.tanh(2.4)}return c})();
function bus(){
  if(!line){line=ctx.createGain();line.gain.value=drive();const w=ctx.createWaveShaper(),o=ctx.createGain();w.curve=CURVE;w.oversample='4x';o.gain.value=CAP;line.connect(w);w.connect(o);o.connect(ctx.destination);line.out=o}
  return line}
function vbus(){if(!vline){vline=ctx.createGain();vline.connect(ctx.destination)}return vline}
// when a chord begins the effects stop, while the announcer's echo rings out quietly underneath
function hush(quiet=true){const t=ctx.currentTime,off=(g,to,a,b)=>{const v=g.gain.value;g.gain.cancelScheduledValues(t);g.gain.setValueAtTime(v,t);g.gain.linearRampToValueAtTime(to,t+a);if(to)g.gain.linearRampToValueAtTime(0,t+b);setTimeout(()=>g.disconnect(),b*1000+150)};
  if(line)off(line.out,0,.09,.1);if(vline&&quiet){off(vline,.22,.12,1.5);vline=null}line=null}
const talking=()=>ctx?vend-ctx.currentTime:0; // seconds of words still to come
function duck(to=.35){if(cur){const t=ctx.currentTime,g=cur.g.gain;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(to,t+.07)}}
// the announcer
const VO=window.VOICES||{},DRY=window.DRY||{},VB={};let vsrc=null,vend=0; // vend: when the words end, on the sound clock; only the echo is left after that
// decoded before the first touch where the browser can, so the title call never comes late
function voices(){let c=ctx;try{c=c||new OfflineAudioContext(1,1,48000)}catch(e){return}const next=()=>{const k=['title',...Object.keys(VO)].find(k=>VO[k]&&!(k in VB));if(!k)return;VB[k]=null;c.decodeAudioData(bytes(VO[k]).buffer,d=>{VB[k]=d},()=>{delete VB[k]});setTimeout(next,8)};next()}
function say2(k,late=0){
  if(!S.voice||!ctx||!VB[k])return 0;const t=ctx.currentTime+late,s=ctx.createBufferSource(),g=ctx.createGain();
  if(vsrc){try{const v=vsrc.g.gain.value;vsrc.g.gain.cancelScheduledValues(ctx.currentTime);vsrc.g.gain.setValueAtTime(v,ctx.currentTime);vsrc.g.gain.linearRampToValueAtTime(0,ctx.currentTime+.16);vsrc.s.stop(ctx.currentTime+.2)}catch(e){}}
  s.buffer=VB[k];g.gain.value=.5;s.connect(g);g.connect(vbus());s.start(t);vsrc={s,g};vend=t+(DRY[k]||VB[k].duration);dip(late,vend-t);
  return VB[k].duration;
}
// at a milestone the explosions step back when the word ends, so that its echo is heard, and return for the finish
function clearing(){
  const o=bus().out.gain,g=vsrc.g.gain,e=vend;o.setValueAtTime(CAP,e-.12);o.linearRampToValueAtTime(CAP*.3,e);o.setValueAtTime(CAP*.3,e+.75);o.linearRampToValueAtTime(CAP,e+1);
  g.setValueAtTime(.5,e-.08);g.linearRampToValueAtTime(.9,e+.08);
}
const any=(...a)=>a[Math.floor(Math.random()*a.length)];
// files that come after the page: the song and the dragon
const loads={},load=f=>loads[f]||(loads[f]=new Promise((ok,no)=>{const s=document.createElement('script');s.src=f;s.onload=ok;s.onerror=()=>{delete loads[f];s.remove();no(new Error(f))};document.head.append(s)}));
const bytes=b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
// the song behind the menus (music/song.py). It goes on from where it stopped
let tune=null,song=null,songAt=0;const SONGVOL=.34;
function getSong(){if(song||!S.drums)return;load('music.js').then(()=>{const c=ctx||new OfflineAudioContext(1,1,48000);c.decodeAudioData(bytes(window.SONG.b).buffer,d=>{song=d;window.SONG.b='';music()},()=>{})}).catch(()=>{})}
function music(){
  if(!S.drums||!ctx||tune||!$('game').hidden)return;if(!song)return getSong();
  const s=ctx.createBufferSource(),g=ctx.createGain(),t=ctx.currentTime,{pre,loop}=window.SONG;s.buffer=song;s.loop=true;s.loopStart=pre;s.loopEnd=pre+loop;
  g.gain.value=0;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(SONGVOL,t+.25);s.connect(g);g.connect(ctx.destination);s.start(t,pre+songAt);tune={s,g,t,loop};if(hum)dip(0,9,.04)}
function still(){if(!tune)return;const t=ctx.currentTime,d=tune;tune=null;songAt=(songAt+t-d.t)%d.loop;d.g.gain.cancelScheduledValues(t);d.g.gain.setValueAtTime(d.g.gain.value,t);d.g.gain.linearRampToValueAtTime(0,t+.25);d.s.stop(t+.3);d.s.onended=()=>d.g.disconnect()}
function dip(late,len,to=.4){if(!tune)return;const d=tune.g.gain,n=ctx.currentTime,t=n+late,e=t+len;d.cancelScheduledValues(n);d.setValueAtTime(d.value,n);d.linearRampToValueAtTime(SONGVOL*to,t+.06);d.setValueAtTime(SONGVOL*to,e);d.linearRampToValueAtTime(SONGVOL,e+.5)} // under a shout or a chord
const LOUD={hit:.24,up:.22,no:.24,go:.2,sel:.2,lock:.18,start:.2,tap:.12,back:.16,reach:.2,tock:.1,coin:.14,glass:.13,slash:.17,win:.24,
  reel:.12,stop:.2,lever:.22,kyuin:.2,bell:.13,boom:.3,boom2:.34,siren:.13,laser:.15,jack:.17,down:.2,
  pachin:.26,triple:.3,zap:.17,power:.2,cash:.25,trill:.17,slam:.26,fever:.15,combo:.13,spin:.13,crash:.2,roar:.36,rush:.2,chomp:.38};
const LEN={hit:.4,no:.6,roar:1.7,rush:.9,chomp:.8,boom2:2.2,up:1.1,go:.8,sel:.5,lock:.3,start:1.9,tap:.07,back:.3,reach:.8,tock:.06,coin:1,glass:.7,slash:.32,win:1.4,reel:.3,stop:.2,lever:.55,kyuin:.26,bell:.9,boom:1.5,siren:.85,laser:.3,jack:1.5,down:.9,
  pachin:.8,triple:.62,zap:.42,power:.6,cash:.75,trill:.5,slam:.6,fever:1.2,combo:.42,spin:.55,crash:.9};
let early=null;
const desk=()=>ctx||early||(early=new OfflineAudioContext(1,1,48000));
function keep(kind,o,sr){const B=desk().createBuffer(1,o.length,sr);B.getChannelData(0).set(o);return fxs[kind]=B}
const forge=kind=>{const sr=desk().sampleRate;return keep(kind,wave(kind,sr),sr)};
function wave(kind,sr){
    const len=LEN[kind],n=Math.floor(sr*len),o=new Float32Array(n);let ph=0,p2=0,a=0,b=0,c=0,pk=0;const res=[0,0,0,0,0,0];
    const cl=[2217,3401,4789,6133,7411],gong=[131,197,263,331,412,523,611,744,893,1080],R=Array.from({length:40},()=>Math.random());
    const ping=(t,at,f,d)=>t<at?0:Math.sin(6.2832*f*(t-at))*Math.exp(-(t-at)*d),bang=(t,at,d)=>t<at?0:Math.sin(6.2832*(56*(t-at)+5.2*(1-Math.exp(-(t-at)*26))))*Math.exp(-(t-at)*d),puff=(t,m,w)=>Math.exp(-(((t-m)/w)**2));
    for(let i=0;i<n;i++){
      const t=i/sr,z=Math.random()*2-1;a+=.35*(z-a);b+=.05*(z-b);c+=.012*(z-c);const hi=z-a;let v=0;
      const f=kind==='no'?38+70*Math.exp(-t*16):52+130*Math.exp(-t*24);ph+=2*Math.PI*f/sr;
      if(kind==='hit')v=Math.sin(ph)*Math.exp(-t*12)*.9+hi*Math.exp(-t*70)*.8+cl.reduce((s,q,j)=>s+Math.sin(2*Math.PI*q*t+j),0)*Math.exp(-t*20)*.06;
      if(kind==='no')v=Math.sin(ph)*Math.exp(-t*9)*.9+b*4*Math.exp(-t*8)+(hi*.7)*puff(t,.05,.02);
      if(kind==='go')v=bang(t,0,12)+bang(t,.13,12)*1.1+hi*Math.exp(-t*60)*.6+(t>.13?hi*Math.exp(-(t-.13)*60)*.8:0)+hi*puff(t,.3,.12)*.25;
      if(kind==='up')v=Math.sin(ph)*Math.exp(-t*4.5)+c*11*Math.exp(-t*3.6)+b*3*Math.exp(-t*7)+hi*.5*Math.min(1,t/.06)**2*Math.exp(-Math.max(0,t-.06)*7)+cl.reduce((s,q,j)=>s+Math.sin(2*Math.PI*q*1.13*t+j),0)*Math.exp(-t*5)*.05;
      if(kind==='sel')v=bang(t,.05,14)*.8+hi*puff(t,.05,.03)*.9+cl.reduce((s,q,j)=>s+ping(t,.05,q*1.31,9+j*2),0)*.13; // a sword leaves its sheath
      if(kind==='lock')v=bang(t,0,22)*.7+[311,467,733,1187].reduce((s,q)=>s+ping(t,0,q,30)+ping(t,.09,q*.94,30),0)*.22;
      if(kind==='start')v=gong.reduce((s,q,j)=>s+Math.sin(6.2832*q*t+j*1.7+Math.sin(t*(4+j))*.4)*Math.exp(-t*(1.7+j*.35)),0)*.13+bang(t,0,7)+bang(t,.17,9)*.8+bang(t,.3,8)+hi*Math.exp(-t*30)*.7+hi*puff(t,.1,.05)*.5;
      if(kind==='tap')v=hi*Math.exp(-t*120)+Math.sin(6.2832*180*t)*Math.exp(-t*60)*.7;
      if(kind==='back')v=(a-b)*puff(t,.12,.06);
      if(kind==='reach'){const k=(t*22)%1/22;v=(hi*.7+Math.sin(6.2832*820*k)*.5)*Math.exp(-k*90)*(.25+t)+a*.25*(t/.8)**2;v*=t<.74?1:0}
      if(kind==='tock')v=Math.sin(6.2832*1250*t)*Math.exp(-t*130)+hi*Math.exp(-t*220)*.5;
      if(kind==='coin')for(let j=0;j<16;j++)v+=ping(t,R[j]*.62,3300+R[j+16]*4200,26)*.3;
      if(kind==='glass'){v=hi*Math.exp(-t*45)*.8;for(let j=0;j<22;j++)v+=ping(t,R[j]*R[j]*.4,2600+R[j+9]*6400,34)*.16}
      if(kind==='slash')v=(hi*.8+a*.4)*puff(t,.07,.035)+cl.reduce((s,q,j)=>s+ping(t,.08,q*1.6,24),0)*.05;
      if(kind==='win'){for(const at of [0,.16,.32,.4,.48,.64])v+=bang(t,at,11)*.8+(t>at?hi*Math.exp(-(t-at)*70)*.5:0);v+=gong.reduce((s,q,j)=>s+ping(t,.64,q*1.5,2.4+j*.3),0)*.09}
      // the slot machine
      if(kind==='reel'){const u=t/.3,k=(38*t+30*t*t)%1;v=(hi*.8+Math.sin(6.2832*2100*k/40)*.5)*Math.exp(-k*9)*(1-u*.4)}
      if(kind==='stop')v=bang(t,0,38)*.9+[523,871,1393,2011,3127].reduce((s,q,j)=>s+ping(t,.004,q,44+j*9)+ping(t,.045,q*.91,60),0)*.2+hi*Math.exp(-t*160)*.8;
      if(kind==='lever'){for(let j=0;j<7;j++)v+=t>j*.032?hi*Math.exp(-(t-j*.032)*260)*.6:0;v+=bang(t,.25,16)+[407,691,1129,1873].reduce((s,q)=>s+ping(t,.25,q,16),0)*.16+(t>.25?hi*Math.exp(-(t-.25)*60)*.6:0)}
      if(kind==='kyuin'){const f=t<.1?900*Math.pow(6.2,t/.1):5580*Math.exp(-(t-.1)*2.6);ph+=6.2832*f/sr-2*Math.PI*(52+130*Math.exp(-t*24))/sr;v=(Math.sin(ph)+.5*Math.sin(2*ph)+.3*Math.sin(3*ph)+.25*Math.sign(Math.sin(ph)))*Math.min(1,t/.008)*Math.exp(-Math.max(0,t-.1)*13)}
      if(kind==='bell'){const k=(t*27)%1/27;v=[1873,2741,3911,5273,6947].reduce((s,q,j)=>s+Math.sin(6.2832*q*t+j)*(.5+.5*Math.exp(-k*70)),0)*.2*Math.min(1,(.9-t)*6)+hi*Math.exp(-k*260)*.3}
      if(kind==='boom'||kind==='boom2'){const L=kind==='boom'?1:1.7;v=hi*Math.exp(-t*90)*1.3+a*Math.exp(-t*16/L)*1.1+b*5*Math.exp(-t*6/L)+c*16*Math.exp(-t*3.2/L)+Math.sin(6.2832*(34*t+7*(1-Math.exp(-t*11))))*Math.exp(-t*3.4/L)*1.3;v=Math.tanh(v*1.4);if(Math.random()<.0009/L&&t>.12)b+=z*2;if(L>1)v+=t>.13?Math.tanh((a*Math.exp(-(t-.13)*12)+Math.sin(6.2832*48*(t-.13))*Math.exp(-(t-.13)*5))*1.2)*.6:0}
      if(kind==='siren'){const k=(t*7)%1;ph+=6.2832*(650+1500*k)/sr-2*Math.PI*(52+130*Math.exp(-t*24))/sr;v=(Math.sin(ph)+.4*Math.sign(Math.sin(ph)))*Math.min(1,k*20,(1-k)*12)}
      if(kind==='laser'){ph+=6.2832*(260+5200*Math.exp(-t*17))/sr-2*Math.PI*(52+130*Math.exp(-t*24))/sr;v=(Math.sin(ph)+.5*Math.sign(Math.sin(ph)))*Math.exp(-t*9)}
      if(kind==='jack'){for(let j=0;j<40;j++)v+=ping(t,j*.034+R[j]*.03,2900+R[(j*7)%40]*4700,30)*.34;const k=(t*30)%1/30;v+=hi*Math.exp(-k*330)*.35}
      if(kind==='down'){ph+=6.2832*(1400*Math.exp(-t*3.4)+45)/sr-2*Math.PI*(52+130*Math.exp(-t*24))/sr;const k=(t*(26-20*t))%1;v=(Math.sin(ph)+.35*Math.sign(Math.sin(ph)))*Math.exp(-t*2.2)*.7+hi*Math.exp(-k*9)*.4*Math.exp(-t*2)}
      if(kind==='pachin')for(let j=0;j<26;j++){const at=.68*(1-(1-j/26)**1.7)+R[j]*.02;if(t>=at&&t<at+.09)v+=(ping(t,at,1700+R[j]*3300,55)+ping(t,at,3900+R[j+9]*3000,80)*.6+hi*Math.exp(-(t-at)*500)*.8)*(.5+R[j+4]*.5)} // steel balls down the pins
      if(kind==='triple')for(let j=0;j<3;j++){const at=[0,.15,.33][j],w=[.7,.8,1.3][j];if(t>=at)v+=(bang(t,at,j>1?13:30)+[523,871,1393,2011,3127].reduce((s,q,m)=>s+ping(t,at,q*(1-j*.06),(j>1?18:44)+m*8),0)*.22+hi*Math.exp(-(t-at)*150)*.9)*w} // three reels lock, the last one hardest
      if(kind==='spin'){p2+=(16+70*t)/sr;const k=p2%1;v=(hi*.9+Math.sin(6.2832*1500*k/(16+70*t))*.6)*Math.exp(-k*7)*Math.min(1,t*12)+a*.3*t}
      if(kind==='zap'){p2+=6.2832*(95+60*Math.sin(t*61)+900*Math.max(0,b))/sr;v=Math.sign(Math.sin(p2))*(.7+a*.5)*(Math.sin(6.2832*(23*t+9*t*t))>-.3?1:.12)*Math.exp(-t*5)+hi*Math.exp(-t*60)}
      if(kind==='power'){p2+=(150*Math.pow(19,t/.6)*(1+.05*Math.sin(t*150)))/sr;const s=p2%1*2-1;v=(s*.6+Math.sin(6.2832*p2)+.5*Math.sin(6.2832*p2*1.503))*(.25+t*1.4)*(.75+.25*Math.sin(t*240))+hi*.4*(t/.6)**3}
      if(kind==='cash')v=hi*Math.exp(-t*70)*.9+bang(t,0,40)*.5+puff(t,.07,.02)*a+[2310,3190,4470,5890,7230].reduce((s,q,j)=>s+ping(t,.1,q,7+j*2)+ping(t,.17,q*1.13,9+j*2)*.7,0)*.2; // the till flies open
      if(kind==='trill'){const j=Math.floor(t/.034);p2+=6.2832*(820+2700*R[j%16]+300*(j%3))/sr;v=(Math.sin(p2)+.4*Math.sign(Math.sin(p2))+.3*Math.sin(p2*2.02))*(1-(t%.034)/.05)}
      if(kind==='slam')v=bang(t,0,8)*1.1+[183,277,419,631,947,1423].reduce((s,q,j)=>s+Math.sin(6.2832*q*t+j)*Math.exp(-t*(7+j*4)),0)*.24+hi*Math.exp(-t*80)+a*Math.exp(-t*18)*.7;
      if(kind==='fever'){const j=Math.floor(t*11)%2;p2+=6.2832*(j?1870:1310)*(1+t*.25)/sr;const k=(t*29)%1/29;v=(Math.sin(p2)+.35*Math.sign(Math.sin(p2)))*.6+[2741,3911,5273].reduce((s,q)=>s+Math.sin(6.2832*q*t),0)*.18*Math.exp(-k*60)+hi*Math.exp(-k*260)*.35;v*=Math.min(1,(1.2-t)*5)}
      if(kind==='combo')for(let j=0;j<6;j++){const at=j*.055;if(t>=at)v+=(ping(t,at,1500*Math.pow(1.21,j),48)+ping(t,at,2417*Math.pow(1.21,j),70)*.6+hi*Math.exp(-(t-at)*400)*.6)*(.5+j*.1)}
      if(kind==='crash')v=hi*Math.exp(-t*5)*.8+[2217,3401,4789,6133,7411].reduce((s,q,j)=>s+Math.sin(6.2832*q*t+j+2*Math.sin(t*700+j)),0)*Math.exp(-t*6)*.13+bang(t,0,10)*.7;
      // the dragon: a torn, rattling throat with a screech on top; the air it moves; its jaws
      if(kind==='roar'){const e=Math.min(1,t/.16)*Math.min(1,(1.7-t)/.7)**1.5,f=(54+64*Math.sin(Math.min(1,t/1.1)*3.14))*(1+.07*Math.sin(t*41)+b*.8);p2+=f/sr;const w=x=>x%1*2-1,g=.3+.7*Math.max(0,Math.sin(6.2832*(24*t+.7*Math.sin(t*11))+b*12)); // vocal folds that rattle about 24 times a second
        const x=Math.tanh((w(p2)+.8*w(p2*1.497+.3)+.7*w(p2*2.03)+b*5)*g*2)*e,o1=Math.sin(Math.min(1,t/1.2)*3.14); // the mouth opens and closes: three moving resonances
        [[230+330*o1,.03,1.1],[620+620*o1,.05,.9],[1900+700*o1,.09,.35]].forEach(([q,d,m],n)=>{const F=2*Math.sin(3.1416*q/sr);res[n*2]+=F*res[n*2+1];res[n*2+1]+=F*(x-res[n*2]-d*3*res[n*2+1]);v+=res[n*2+1]*m});v+=x*.35+c*5*e}
      if(kind==='rush')v=(a*.8+b*2.2)*puff(t,.62,.24)*(1+.4*Math.sin(t*95))+c*9*puff(t,.7,.2);
      if(kind==='chomp')v=bang(t,0,5)*1.4+hi*Math.exp(-t*55)*1.2+a*Math.exp(-t*12)+[0,.018,.041].reduce((s,at)=>s+[211,347,613,1129,1951].reduce((x,q,j)=>x+ping(t,at,q,11+j*5),0),0)*.12+c*12*Math.exp(-t*5);
      o[i]=v*Math.min(1,i/50,(n-i)/500);pk=Math.max(pk,Math.abs(o[i]));
    }
    for(let i=0;i<n;i++)o[i]=o[i]/pk*LOUD[kind];
    return o;
}
// A helper beside the page makes them, so nothing on screen waits. Without one (an old browser, a strict host) the page makes them itself in quiet moments
let smith=null;const asked=new Set();
function helper(){
  if(smith!==null)return smith;
  try{const u=URL.createObjectURL(new Blob([`const LEN=${JSON.stringify(LEN)},LOUD=${JSON.stringify(LOUD)},hz=${hz},LOWEST=${LOWEST};${pluck}${partials}${tone}${wave}${choir}onmessage=e=>{const[t,k,m,sr]=e.data,o=t>1?choir(sr,k):t?tone(k,m,sr):wave(k,sr);postMessage([t,k,m,sr,o],[o.buffer])}`],{type:'text/javascript'}));
    smith=new Worker(u);smith.onmessage=e=>{const[t,k,m,sr,o]=e.data;if(t>1)keepHum(k,o,sr);else if(!t){if(!fxs[k])keep(k,o,sr)}else if(k===kind()&&sr===ctx.sampleRate&&!cache[k+m])cache[k+m]=o};
    smith.onerror=()=>{smith=false;asked.clear();if(ctx)warm();if(humAsked){humAsked='';needHum()}}}
  catch(e){smith=false}
  return smith;
}
function order(t,k,m,sr){const id=[t,k,m,sr].join();if(asked.has(id))return;asked.add(id);smith.postMessage([t,k,m,sr])}
const MUST=['hit','up','no','go','sel','start','tap','back','lock'];
function sfx(kind,late=0,rate=1,vol=1){
  if(!S.fx||!ctx||!fxs[kind]&&!MUST.includes(kind))return;const s=ctx.createBufferSource();s.buffer=fxs[kind]||forge(kind);s.playbackRate.value=rate;
  if(vol!==1){const g=ctx.createGain();g.gain.value=vol;s.connect(g);g.connect(bus())}else s.connect(bus());const at=ctx.currentTime+late;s.start(at);return{s,at};
}
// the machine pays out. Every right answer is played by one of seven machines, never the same one twice running;
// each has its own set of sounds, and all of them get louder, faster and more crowded as the streak grows
let machine=-1;
const MACHINES=[
  (t,k,j)=>{sfx('lever',0,j(),.8);sfx('spin',.04,j());sfx('triple',.2,j());if(t>1)sfx('coin',.52,j())},
  (t,k,j)=>{sfx('pachin',.02,j());sfx('kyuin',.12,j(),.6);sfx('stop',.4,j());if(t>1)sfx('pachin',.22,j()*1.2,.8)},
  (t,k,j)=>{sfx('cash',.04,j());sfx('coin',.14,j());sfx('coin',.3,j()*1.15,.8);if(t>1)sfx('bell',.2,j(),.7)},
  (t,k,j)=>{sfx('zap',.03,j());sfx('power',.1,j()*1.1);sfx('laser',.36,j(),.8);if(t>1)sfx('zap',.44,j()*1.3)},
  (t,k,j)=>{sfx('slash',.0,j());sfx('slash',.1,j()*1.25);sfx('slam',.2,j());sfx('glass',.23,j());if(t>1)sfx('slash',.34,j()*.8)},
  (t,k,j)=>{sfx('trill',.04,j());for(let i=0;i<4;i++)sfx('stop',.12+i*.085,.85+i*.13,.7);if(t>1)sfx('trill',.4,j()*1.3,.8)},
  (t,k,j)=>{sfx('reel',.0,j());sfx('reel',.14,j()*1.2);sfx('combo',.1,j());sfx('crash',.42,j(),.7);if(t>1)sfx('kyuin',.46,j())}];
function payout(n,up,medalWon){
  const t=tier(),k=((n-1)%5+5)%5,j=()=>(1+t*.035+k*.025)*rnd(.92,1.1);
  sfx(up?'up':'hit',0,up?1:j());
  let m;do m=Math.floor(Math.random()*MACHINES.length);while(m===machine);machine=m;MACHINES[m](t,k,j);
  if(k>1)sfx('combo',.05,.8+k*.12,.5+k*.12); // the closer to the next flame, the higher it climbs
  if(t>2){let x;do x=Math.floor(Math.random()*MACHINES.length);while(x===m);setTimeout(()=>{if(done)MACHINES[x](t-2,k,j)},140)} // a second machine joins in
  if(t>2)sfx(any('bell','fever'),.1,j(),.4+t*.07);
  if(up){sfx('triple',.1,j());sfx('jack',.2);sfx('fever',.12,.9+t*.04);sfx('power',0,j(),.8);sfx('crash',.02);for(let i=0;i<2+Math.floor(t/2);i++)sfx('kyuin',.16+i*.1,rnd(.85,1.2)*(1+i*.07),.65+t*.06);sfx(t>3?'boom2':'boom',.04,rnd(.9,1.05))}
  else if(t>3)sfx(t>5?'boom2':'boom',.02,rnd(.85,1.15),t>4?1:.6);
  if(t>4){sfx('laser',.12,rnd(.7,1.4));sfx('boom',.3,rnd(.8,1.3),.7)}
  if(t>5){sfx('siren',.06,rnd(.9,1.2));sfx('zap',.33,rnd(.6,1.5))}
  if(medalWon){sfx('lever',0);sfx('cash',.15);sfx('bell',.2,1.1);sfx('coin',.5)}
}

const buzz=p=>{try{if(S.fx&&navigator.vibrate)navigator.vibrate(p)}catch(e){}};

/* ---------- flames: a new one every 5, the last at 35 ---------- */
// name, then outer, middle and core colours, then the Japanese name
const F=[null,['On fire','#e0200c','#ff7a14','#ffe25a','炎'],['Blaze','#ff5a00','#ffa81e','#fff3a8','爆炎'],['Golden flame','#e08a00','#ffd62e','#fffce0','黄金'],['Spirit flame','#0a9a55','#3df08e','#ecffd8','翠炎'],['Blue flame','#1650f0','#34baff','#e6fcff','蒼炎'],['Void flame','#8420e6','#d062ff','#ffe6ff','冥炎'],['Rainbow flame','#ff2f86','#ffd62e','#ffffff','虹']];
const ICE=['#1f7ae0','#7fdcff'],MJ=['銅','銀','金'];
const easy=()=>lvl===null; // practice is quiet: no flames, explosions, flashes, shaking, slot machines or shouts, whatever the streak
const tier=()=>easy()?0:Math.min(7,Math.floor(C.streak/5));
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
const FXW=['正解','ドン！','ズバッ！','ドカン！','バキッ！'];let fxw=0;
const cr=(t,c='')=>`<span class="cr ${c}" data-t="${t}">${t}</span>`;
const now=()=>performance.now()/1000;
// the forged lettering: width over height of each word
const AR=/*@AR*/{};
const logo=(id,c='')=>`<svg class="lg ${c}" viewBox="0 0 ${Math.round(AR[id]*1000)} 1000" aria-hidden="true"><use href="#${id}"/></svg>`;

/*@FX*/
const replay=(el,c)=>{el.classList.remove(c);void el.offsetWidth;el.classList.add(c)};

// shrapnel behind the word: long uneven blades, black with a burning rim
const SPIKE=(()=>{const blade=(n,k,m)=>{let d='';for(let i=0;i<n;i++){const a=i/n*6.283+.09*Math.sin(i*7.3),r=i%2?.4+.09*Math.sin(i*2.7):k*(.62+.38*Math.abs(Math.sin(i*5.1+m)));d+=(i?'L':'M')+(500+500*r*Math.cos(a)).toFixed(0)+' '+(300+300*r*Math.sin(a)).toFixed(0)}return d+'z'};
  const a=blade(46,1.12,0),b=blade(38,.98,1.7);return`<svg id="spike" viewBox="0 0 1000 600" aria-hidden="true"><defs><pattern id="dots" width="15" height="15" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="7" cy="7" r="4.2" fill="var(--f1)"/></pattern></defs><path d="${a}" fill="var(--f1)" stroke="#fff" stroke-width="7" stroke-linejoin="miter" stroke-miterlimit="8"/><path d="${a}" fill="#070103" transform="translate(30 18) scale(.94)"/><path d="${b}" fill="var(--f2)" transform="translate(95 57) scale(.81)"/><path d="${b}" fill="#0b0204" transform="translate(120 72) scale(.76)"/><path d="${b}" fill="url(#dots)" opacity=".75" transform="translate(120 72) scale(.76)"/></svg>`})();
// a wrong answer cracks the screen from the middle outwards, never twice the same way
function crack(x,y){
  if(calm)return;const W=innerWidth,H=innerHeight,n=13,L=[],R=Math.hypot(W,H);let d='',e='',g='';
  for(let i=0;i<n;i++){let a=i/n*6.283+rnd(-.16,.16),r=0,px=x,py=y;const pts=[[x,y]];while(r<R*.75){r+=rnd(26,90)*(1+r/260);a+=rnd(-.13,.13);px=x+r*Math.cos(a);py=y+r*Math.sin(a);pts.push([px,py])}L.push(pts)}
  const f=v=>v.toFixed(0);
  L.forEach((p,i)=>{d+='M'+p.map(q=>f(q[0])+' '+f(q[1])).join('L');const o=L[(i+1)%n];for(let k=1;k<Math.min(p.length,o.length,5);k++)if(Math.random()<.72)e+=`M${f(p[k][0])} ${f(p[k][1])}L${f(o[k][0])} ${f(o[k][1])}`;
    if(Math.random()<.5)for(let k=1;k<3;k++)g+=`<path d="M${f(p[k][0])} ${f(p[k][1])}L${f(o[k][0])} ${f(o[k][1])}L${f(o[k+1][0])} ${f(o[k+1][1])}z"/>`});
  const v=document.createElement('div');v.id='crack';v.innerHTML=`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" fill="none" aria-hidden="true"><g fill="#cfe0ff" opacity=".13">${g}</g><path d="${d}${e}" stroke="#000" stroke-width="5" opacity=".55"/><path d="${d}" stroke="#fff" stroke-width="2"/><path d="${e}" stroke="#d6e4ff" stroke-width="1.2" opacity=".9"/></svg>`;
  const old=$('crack');if(old)old.remove();document.body.append(v);setTimeout(()=>v.remove(),1150);
}
// Every fifth right answer in a row is a moment of its own: the next chord waits, and the show goes on in waves until then
const HOLD=[0,1500,1900,1900,2500,2500,3100,3100],hold=n=>!easy()&&n&&n%5===0?(calm?1500:HOLD[tier()])*(C.steps?.66:1):0; // over a drone the cadence is the rest of the show
function encore(n){
  const h=hold(n),x=q,u=cur,t=tier(),k=Math.round((h-800)/600);if(!h||calm)return;
  for(let i=1;i<=k;i++)setTimeout(()=>{
    if(q!==x||cur!==u||!done||$('game').hidden||document.hidden||!FX.box)return;const W=innerWidth,[cx,ky,z]=FX.box.K,last=i===k,s=i%2?1:-1;
    blast(cx+s*W*rnd(.16,.4),ky+rnd(-.9,.9)*z,.7+t*.1+(last?.35:0));blast(cx-s*W*rnd(.05,.42),FX.box.by+rnd(275,350)*FX.box.z,1+t*.08,true);
    launch(16+t*5,()=>{const a=rnd(0,6.28),v=rnd(300,1300);return[cx,ky-z*.6,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.4,.9),rnd(26,58),0,...FX.col[1]]});
    launch(8+t*4,()=>[rnd(0,W),-20,rnd(-60,60),rnd(80,420),rnd(0,.35),rnd(.9,1.4),rnd(13,23),1,1,1,1]);
    replay($('game'),'shake');buzz(last?[25,30,45]:20);
    sfx(last?'boom2':'boom',0,rnd(.85,1.1),.55+t*.05);sfx(['coin','cash','jack','triple'][(i+t)%4],.05,rnd(.95,1.1),.8);sfx('kyuin',.12,.8+i*.14,.6);if(last)sfx('crash',.03,1,.7);
  },100+i*600);
}
function impact(ok,perfect,up,medalWon,run=0){
  const n=now(),old=FX.gem;if(!easy()){FX.hit=n;FX.kind=ok?1:-1}FX.ease=ok?Math.max(1,hold(C.streak)/1250):1;if(FX.dirty||!FX.box)measure();
  const [x,ky,z]=FX.box.K,y=ky-z*.6;
  if(easy()){FX.boom[4]=0;$('verdict').style.setProperty('--pw',1);if(ok&&!calm)launch(12,()=>{const a=rnd(0,6.28),v=rnd(120,420);return[x,y,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.5),rnd(16,32),0,...FX.gem[1]]});return} // a few sparks
  const [sx,sy]=FX.box.I,c=ok?FX.col[1]:[.62,.68,.9],W=innerWidth,E=FX.box.E;
  // an explosion in the simulation: place, radius, seconds, push
  const ti=tier(),wild=1+ti*.22;FX.boom=ok?up?[sx,sy,46+ti*6,.12,1500+ti*120]:[x,y,ti?30+ti*5:22,.08,ti?900+ti*110:700]:[x,y,24,.04,900];
  if(calm)return;
  $('game').style.setProperty('--sh',ok?.35+ti*.16:1+Math.min(1.2,run/20));$('verdict').style.setProperty('--pw',ok?1+ti*.022:1);
  if(!ok)crack(x,ky);else if(n-FX.lum>.42){FX.lum=n;replay($('flash'),'go')}
  if(!ok||ti>1||up)replay($('game'),'shake');
  if(typeof blast==='function'){ // from 15 the background blows up, from 25 the foreground does
    const k=ok?up?ti>4?6:ti>2?3:1:[0,0,0,1,1,3,4,5][ti]:run>=25?5:run>=15?2:0;
    for(let i=0;i<k;i++)setTimeout(()=>{if(!$('game').hidden)blast(rnd(W*.06,W*.94),rnd(FX.box.S[2],E),(ti>4||run>=25?1:.6)*rnd(.7,1.4))},30+i*(110+rnd(0,60)))}
  launch(Math.round((ok?16:26)*wild),()=>{const a=rnd(0,6.28),v=ok?rnd(160,560):rnd(40,240);return[x+rnd(-z*.3,z*.3),y+rnd(-z*.8,z*.8),Math.cos(a)*v,Math.sin(a)*v-(ok?160:60),0,rnd(.45,.85),rnd(12,30),2,...old[1]]});
  if(ok)launch(Math.round((perfect?46:28)*wild),()=>{const a=rnd(0,6.28),v=rnd(300,1500);return[x,y,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.6),rnd(26,58),0,...c]});
  if(up){FX.zoom=n;launch(60,()=>{const a=rnd(-3.0,-.14),v=rnd(300,1100);return[sx,sy-20,Math.cos(a)*v,Math.sin(a)*v,rnd(0,.1),rnd(.35,.8),rnd(24,54),0,...FX.col[1]]})}
  if(up||medalWon)launch(medalWon?64:18+ti*5,()=>{const a=rnd(-2.75,-.4),v=rnd(260,medalWon?880:620);return[sx,sy,Math.cos(a)*v,Math.sin(a)*v,rnd(0,medalWon?.35:.12),rnd(.8,1.25),rnd(14,24),1,1,1,1]});
  else if(ok&&ti>2)launch(ti*4,()=>[rnd(0,W),-20,rnd(-60,60),rnd(80,420),rnd(0,.3),rnd(.7,1.1),rnd(13,22),1,1,1,1]); // coins rain
}

/* ---------- the streak gauge: fills over 5, then starts again under a bigger fire ---------- */
let cutT=0;
const mark=(n,full)=>n>=35?[30,35,1]:full&&n&&n%5===0?[n-5,n,1]:[n-n%5,n-n%5+5,n%5/5]; // from, to, how full
function gauge(full){
  const n=C.streak,[a,b,f]=mark(n,full),t=tier(),w=$('streak').clientWidth||340,nx=F[Math.min(7,b/5)],st=$('streak').style;
  $('fill').style.transform=`scaleX(${f})`;$('num').style.left=Math.max(n>9?64:34,Math.min(w-64,6+f*(w-44)))+'px';
  $('from').textContent=a;$('to').textContent=n>=35?'Max':b;$('goalk').textContent=n>=35?'極':nx[4].slice(-1)==='炎'&&nx[4].length>1?nx[4][0]:nx[4][0];
  st.setProperty('--k1',nx[1]);st.setProperty('--k2',nx[2]);
  const re=!easy()&&n%5===4&&n<35;$('streak').classList.toggle('reach',re);
  const old=$('reach');if(re&&!old)$('streak').insertAdjacentHTML('beforeend','<span id="reach" class="jp" aria-hidden="true">リーチ</span>');else if(!re&&old)old.remove();
  $('rumble').innerHTML=t>=2&&!done&&q?[[4,8,-14],[1,34,-8],[6,60,-16],[88,4,10],[91,30,14],[86,57,8]].slice(0,t>=4?6:4).map(([x,y,r],i)=>`<span class="jp" style="left:${i>2?'auto':x+'%'};right:${i>2?100-x-8+'%':'auto'};top:${y}%;--r:${r}deg;animation-delay:-${i*.05}s">ゴ</span>`).join(''):'';
  FX.dirty=true;
}
function streak(hit,news){
  const n=C.streak,t=tier(),f=F[t||1],st=document.documentElement.style,set=(k,v)=>st.setProperty(k,v);
  set('--f1',f[1]);set('--f2',f[2]);set('--f3',f[3]);
  const dark='#'+[1,3,5].map(i=>Math.round(parseInt(f[1].slice(i,i+2),16)*.34).toString(16).padStart(2,'0')).join('');
  set('--f0',dark);['#ffffff',f[3],f[2],dark,f[2],f[3]].forEach((c,i)=>set('--g'+(i+1),c));
  (!t?['#ffffff','#a8c4e6','#46608c','#101a36','#7ea2d6','#f2f8ff']:t===7?['#ff8aa0','#ffb02e','#fff36b','#3df08e','#34c6ff','#d062ff']:['#ffffff',f[3],f[2],dark,f[2],f[3]]).forEach((c,i)=>set('--n'+(i+1),c));set('--n0',t?dark:'#1c2c66');
  $('num').className=(t===7?'t7 ':'')+(hit?'hit':'');$('num').innerHTML=`<span class="sr">${n}</span>`+[...String(n)].map(d=>logo('d'+d)).join('');
  gauge(hit);
  FX.col=[1,2,3].map(i=>rgb(f[i]));FX.gem=t?[rgb(f[1]),rgb(f[2])]:lvl===null?ICE.map(rgb):['--a1','--a2'].map(k=>rgb(getComputedStyle($('game')).getPropertyValue(k).trim()));
  const k=lvl===null?-1:rank(n,lvl);
  $('goal').innerHTML=lvl===null?'':k===2?medal(2)+'Gold':medal(k)+`${MED[k+1][0]} at ${at(lvl)[k+1]}`;
  const up=!easy()&&hit&&n>0&&n%5===0&&n<=35,j=up&&lvl!==null?at(lvl).indexOf(n):-1;
  if(up){
    const old=$('cut');if(old)old.remove();
    const c=document.createElement('div'),show=Math.round(hold(n)*.66);c.id='cut';c.style.setProperty('--show',show+'ms');const id=j>=0?'m'+j:'t'+t,jp=j>=0?MJ[j]:f[4];
    c.innerHTML=`<svg class="eye" viewBox="0 0 840 190" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#eyes"/></svg><div class="nm">${j>=0?medal(j).replace('<svg','<svg class="md"'):''}<span class="jp" aria-hidden="true">${jp}</span><div style="--w:${Math.round(Math.min(AR[id]*62,420))}px"><span class="sr">${j>=0?MED[j][0]:f[0]}</span>${logo(id)}<small>${news||(j>=0?`${f[0]}, ${n} in a row`:`${n} in a row`)}</small></div></div>`;
    $('streak').append(c);clearTimeout(cutT);cutT=setTimeout(()=>c.remove(),show);
    const g=document.createElement('span');g.id='ghost';g.className='jp';g.ariaHidden='true';g.textContent=f[4];g.style.animationDuration=show*.85+'ms';$('stage').prepend(g);setTimeout(()=>g.remove(),show*.85);
  }
  wake();return{up,medal:j>=0};
}

/* ---------- 3 second clock ---------- */
const bars=[...document.querySelectorAll('#clock i')];
function clock(left){
  const c=$('clock'),L=limit(),near=L>LIMIT?3:1,low=timed()&&left<=near&&!!q&&!done;c.className=timed()?left<=near?low?'low run':'low':'':'off';$('vig').className=low&&!calm?'on':'';
  const n=String(Math.max(0,Math.ceil(left)));if($('sec').dataset.t!==n){$('sec').dataset.t=n;$('sec').textContent=n}
  bars.forEach((b,i)=>b.style.transform=`scaleX(${Math.max(0,Math.min(1,(left+(i%2?0:left<L?.14*L/LIMIT:0))/L))})`);
}
let tocks=0;
function tick(x,t0){
  if(q!==x||done||x.sure!==undefined)return;const left=Math.min(limit(),limit()-(performance.now()-t0)/1000);clock(left);
  const k=left<=1&&!C.steps?Math.floor((1-left)*3)+1:0;if(k>tocks&&k<4)sfx('tock');tocks=k;
  if(left<=0)answer(null);else requestAnimationFrame(()=>tick(x,t0));
}

/* ---------- the dragon: rendered in 3D (dragon3d/), played back as frames ---------- */
let beast=null;
const tall=()=>innerHeight>=innerWidth,herd=()=>window[tall()?'DRAGON_TALL':'DRAGON_WIDE'];
const getDragon=()=>calm?0:load(tall()?'dragon-tall.js':'dragon-wide.js').then(()=>{const d=herd();if(d)for(const k of ['bite','play'])for(let i=0;i<4;i++)frame(d[k],i)}).catch(()=>{});
// frames stay packed; only the next few are unpacked at any time
function frame(s,i){
  if(i>=s.f.length)return;if(!s.im)s.im={};if(s.im[i])return;const e=s.im[i]={};
  if(window.createImageBitmap)createImageBitmap(new Blob([bytes(s.f[i])],{type:'image/webp'})).then(b=>{if(s.im[i]===e)e.b=b;else b.close()},()=>{if(s.im[i]===e)delete s.im[i]});
}
const drop=(s,i)=>{const e=s.im&&s.im[i];if(e){delete s.im[i];if(e.b)e.b.close()}};
// Play one shot after `wait` ms. onCover runs once, while the jaws hide the whole screen; it always runs, even if the shot is cut short.
// Gives back when the cover and the end come, in ms, or null when there is no dragon to show.
function dragon(name,wait=0,onCover){
  const set=herd(),s=set&&set[name];if(calm||!s||!s.im||!s.im[0]||!s.im[0].b)return null;if(beast)beast.stop(); // no frames, no show
  const F=set.fps,n=s.f.length,[c0,c1]=s.cover,cv=document.createElement('canvas'),x=cv.getContext('2d');cv.width=set.w;cv.height=set.h;cv.id='dragon';cv.setAttribute('aria-hidden','true');document.body.append(cv);
  const born=performance.now();let t0=born+wait,at=-1,hid=false,raf2=0,over=false,snd=[];
  const mute=()=>{for(const x of snd)if(x&&x.at>ctx.currentTime)x.s.stop();snd=[]},snap=late=>[sfx('chomp',Math.max(0,late-.05)),sfx('boom2',late,1,.8)];
  const cover=()=>{if(hid)return;hid=true;if(onCover)onCover()};
  const stop=()=>{if(over)return;over=true;mute();cancelAnimationFrame(raf2);FX.veil=false;if(beast===me)beast=null;cv.remove();for(const i in s.im||{})if(i>3)drop(s,i);cover()};
  const me=beast={name,stop,skip(){if(hid)return;if(at<0)return stop();mute();snap(0);t0=Math.min(t0,performance.now()-c0/F*1000)}};
  const step=()=>{
    if(over)return;const t=performance.now();let i=Math.floor((t-t0)/1000*F);
    if(i>c1&&!hid&&at<c0){t0=t-c1/F*1000;i=c1;if(t-born>4000+wait)return stop()} // never past the cover before it has been seen
    for(let j=Math.max(0,i);j<i+6;j++)frame(s,j);
    let d=Math.min(i,n-1);while(d>at&&!(s.im[d]&&s.im[d].b))d--;
    if(d>at){x.clearRect(0,0,cv.width,cv.height);x.drawImage(s.im[d].b,0,0,cv.width,cv.height);for(let j=4;j<d;j++)drop(s,j);at=d}
    FX.veil=at>=c0&&at<=c1;
    if(at>=c0&&!hid){cover();if(!calm&&!$('game').hidden)replay($('game'),'shake');buzz([60,30,90]);FX.shake=9}
    if(i>=n)return stop();raf2=requestAnimationFrame(step)};
  step();
  const w=wait/1000;snd=[...(name==='bite'?[sfx('rush',w),sfx('roar',w+.12,1.15)]:[sfx('rush',w,.8),sfx('roar',w+.57),sfx('rush',w+c0/F-.65)]),...snap(w+c0/F)];
  return{cover:wait+c0/F*1000,end:wait+n/F*1000};
}

/* ---------- playing ---------- */
const LO=48,HI=77,isB=m=>[1,3,6,8,10].includes(m%12);
function keys(c){
  if(c&&c.seq)c=null; // a progression has its row of slots instead
  let w=0,h='';const whites=[];for(let m=LO;m<=HI;m++)if(!isB(m))whites.push(m);
  const u=100/whites.length;
  if(c)for(let m=LO;m<=HI;m++){
    const i=c.notes.indexOf(m),b=isB(m),hm=c.t.id[0]==='~'&&mod(m-c.pc,12)===0;
    h+=`<i class="${b?'b':'w'}${i<0?'':' on'}${hm?' hm':''}" style="left:${b?w*u-u*.32:w*u}%;width:${b?u*.64:u}%"></i>`;
    if(!b)w++;
  }
  $('keys').innerHTML=h;
  $('keys').hidden=!c;if(c)$('keys').setAttribute('aria-label',C.steps?'Play the note: '+c.names.join(' '):'Play note by note: '+c.names.join(', '));
}
let q=null,done=false,pick=null,lastPc=-1,shown=null;
const asks=()=>C.inv&&C.name&&C.invs.length>0,timed=()=>lvl!==null; // practice has no clock
const say=h=>{$('msg').innerHTML=h;if(h&&!calm){const e=$('msg');e.style.animation='none';void e.offsetWidth;e.style.animation=''}};
function score(){$('total').textContent=S.n?`${S.r} of ${S.n} right`:'No guesses yet'}
function fits(t,k){return C.steps?t===q.t:sig(t,k)===sig(q.t,q.k)}
// against the clock every answer must fit without scrolling: past 12 types, offer 9 of them
const tooMany=()=>timed()&&C.on.length>12;
function choices(id){
  if(!tooMany())return C.on;
  const rest=C.on.filter(i=>i!==id).map(i=>[Math.random(),i]).sort((a,b)=>a[0]-b[0]).slice(0,8).map(x=>x[1]);
  return C.on.filter(i=>i===id||rest.includes(i));
}
function opts(){
  $('opts').className='opts'+(C.moves?' steps nums':C.steps?' steps':C.on.length>6?' many':'');$('game').classList.toggle('lots',C.on.length>(C.steps||C.moves?8:6));if(C.steps)$('opts').style.setProperty('--cols',{2:2,4:2,7:4,8:4,10:4,11:4,12:4}[C.on.length]||3);if(C.moves)$('opts').style.setProperty('--cols',{3:3,6:3,5:5,9:5,10:5}[C.on.length]||4);
  $('opts').innerHTML=(q?q.list:tooMany()?[]:C.on).map(i=>{const t=T[i];let c='';
    if(C.moves);else if(done){if(active(t).some(k=>fits(t,k)))c='good';else if(pick===i)c='bad'}else if(pick===i)c='sel';
    return `<button data-o="${i}" class="${c}" ${C.way==='play'?keyed&&!waiting?'':'disabled':q&&C.way!=='listen'&&(q.sure===undefined||done&&lvl===null)?'':'disabled'}>${t.name}</button>`}).join('');
  const ai=asks()&&q&&!done&&pick;$('invs').hidden=!ai;
  if(ai)$('invrow').innerHTML=[0,...C.invs].sort().map(k=>{const ok=active(T[pick]).includes(k);
    return `<button data-k="${k}" ${ok?'':'disabled'}>${INV[k].replace(' inversion','')}</button>`}).join('');
  more();
  $('hear').textContent=!q||paused?'Play':done?'Next':'Replay';
  $('hear').style.visibility=waiting||lvl!==null&&done&&!paused?'hidden':'';$('keys').disabled=lvl!==null;
  {const h=$('home'),re=done&&lvl===null;h.hidden=!C.moves;h.textContent=re?'Replay':'Cadence';h.style.visibility=!q||done&&!re?'hidden':'';h.disabled=!q||q.sure!==undefined&&!re;h.setAttribute('aria-pressed',!!(q&&q.homed&&!re))}
  if(lvl===null&&C.steps){const w=C.way,a=$('hear'),h=$('home'),two=w==='play'||w==='copy';
    if(w==='play'){a.textContent=keyed?'New key':'Play';if(keyed&&C.root==='c')a.style.visibility='hidden'}else if(w==='listen')a.textContent=q&&!paused?'Pause':'Play';
    h.hidden=!two;h.textContent='Take me home';h.style.visibility=two&&keyed&&!waiting&&!done?'':'hidden';h.disabled=false;h.setAttribute('aria-pressed','false')}
  FX.want=!done&&!waiting?1:0;wake();
}
let autoT=0,autoF=null,waiting=false,paused=false,missed=0,t0=0,doneAt=0,bitten=false;const held={},slot=()=>lvl!==null?'level':C===S?'free':S.book;const BITE=300;
const WAYS={free:'Free play',listen:'Listen',quiz:'Quiz',mix:'Mix-ups'};
const auto=(ms,f=next)=>{clearTimeout(autoT);autoF=f;autoT=setTimeout(skip,ms)};
// going on by hand after a miss over the drone: the walk home stops, and the drone is alone for a moment here as well
const missedNote=()=>C.steps&&q&&done&&!q.ok&&!waiting&&!(autoF&&autoF.card);
function breathe(){lit++;if(beast)beast.stop();waiting=true;shown={...shown};duck(0);humTo(1);opts();auto(BREATH*.6)}
function skip(){const f=autoF;clearTimeout(autoT);autoF=null;if(f)f()}
const word=n=>logo('wL')+'<span style="width:3%"></span>'+[...String(n)].map(d=>logo('d'+d)).join('');
function clash(){ // the show before a level; a tap skips it
  const l=LV[lvl],v=document.createElement('div');waiting=true;missed=0;opts();v.id='vs';v.className='ch'+l.c;v.setAttribute('aria-hidden','true');
  v.innerHTML=`<div class="pa"></div><div class="pb"></div><span class="jp">${NUM[l.k]}</span><svg class="eye2" viewBox="0 0 840 190" preserveAspectRatio="xMidYMid slice"><use href="#eyes"/></svg><div class="cut2"></div><div class="big">${word(l.n)}</div><div class="nm2">${l.name}<small>${l.how}</small></div>`;
  const old=$('vs');if(old)old.remove();document.body.append(v);const end=()=>{v.remove();if(waiting&&!q)skip()};
  v.addEventListener('click',end);sfx('start');sfx('boom',.02,.9);sfx('kyuin',.85);if(talking()<.35)say2(sel2n?'nx':any('go1','go2','go3'),Math.max(.2,talking()));sel2n=0;auto(1130,ready);setTimeout(()=>v.remove(),1250);
}
let sel2n=0,hv='';
function ready(){
  waiting=true;missed=0;opts();if(talking()>1.3||talking()<.2)say2('ready',.06);FX.zoom=now();
  $('verdict').className='';$('verdict').innerHTML=`<em class="jp" aria-hidden="true">始め</em><div class="word rdy"><span class="sr">READY</span>${logo('wY')}</div><span class="rate" style="animation-delay:0s">Level ${LV[lvl].n}</span>`;sfx('go');auto(Math.max(950,S.voice&&ctx?(vend-ctx.currentTime)*1000+40:0));if(FX.box){launch(40,()=>{const a=rnd(0,6.28),v=rnd(300,1300);return[FX.box.K[0],FX.box.K[1],Math.cos(a)*v,Math.sin(a)*v,0,rnd(.3,.6),rnd(26,58),0,...FX.gem[1]]})}
}
const more=()=>{const o=$('opts');o.classList.toggle('more',o.scrollHeight-o.scrollTop-o.clientHeight>9)};
function result(show){$('foot').classList.toggle('res',!!show);$('result').hidden=!show;if(show)$('result').innerHTML=show;FX.dirty=true}
// leaving the app or the screen in the middle of a question: the same chord waits. Leave it twice and it counts as a miss
function walkout(){
  if(!q||done||C.way==='listen'||C.way==='copy')return;
  if(q.sure!==undefined){const ok=q.sure;bank(ok);streak();return ok?'That one was right.':'That one was a miss.'} // all the numbers were in
  if(timed()&&q.left){held[slot()]=null;S.n++;C.streak=0;save();streak();return'You left twice, so that one is a miss.'}
  q.left=true;held[slot()]=q;if(C===S)keepQ(q);return`The same ${C.steps?'note':C.moves?'progression':'chord'} is waiting for you.`;
}
// chord practice keeps its open question between visits
const keepQ=x=>{try{x?localStorage.setItem('chords1q',JSON.stringify([x.t.id,x.k,x.pc,1])):localStorage.removeItem('chords1q')}catch(e){}};
try{const[a,k,pc]=JSON.parse(localStorage.getItem('chords1q'))||[];if(T[a]&&(k===0||!T[a].bass&&T[a].tones[k])&&Number.isInteger(pc)&&pc>=0&&pc<12){held.free=build(T[a],k,pc);held.free.left=true}}catch(e){}
function idle(){
  clearTimeout(tryT);
  if(beast&&beast.name==='bite')beast.stop();
  const v0=$('vs');if(v0)v0.remove();if(turning&&ctx)hush(false);turning=0;keyed=false;if(hum){drone(null);dip(0,.3,.04)}if((C.steps||C.moves)&&cur)duck(0);
  clearTimeout(autoT);autoF=null;waiting=paused=false;heard=0;lit++;result();
  q=null;done=false;pick=null;shown=null;keys();opts();slots();clock(limit());
  say('');$('verdict').className='';$('verdict').textContent='';
}
/* ---------- a key and its drone ---------- */
let due=false; // practice: the next question comes in a new key
let last='',runs=0; // the note asked last, and how many times running
let key=null,lastKey=-1,keyed=false,turning=0; // keyed: the key is set and its drone sounds. turning: when the change to a new key began
const tonic=()=>54+mod(key-6,12),where=()=>spell(key,T[C.minor?'min':'maj']);
function step(t){ // a question: one note in the key
  const {s}=t.d[0],a=[];if(C.wide){for(let m=LO;m<=HI;m++)if(mod(m-key-s,12)===0)a.push(m)}else a.push(tonic()+s);
  const w=where();return{t,k:0,pc:key,minor:C.minor,notes:[any(...a)],names:[w.nm(t.d[0]).t,'in',w.root+(C.minor?' minor':'')],label:t.name};
}
// after a wrong answer the note walks down or up the scale until it is home
function homeward(){
  const s=q.t.d[0].s,n=q.notes[0],o=n-s,sc=C.minor?MIN:MAJ,up=o+12<=HI&&(s>7||s&&o<LO);
  return(up?[s,...sc.filter(x=>x>s),12]:[s,...sc.filter(x=>x<s).reverse()]).map((x,i,a)=>[[o+x],i*.26,i<a.length-1?.3:.9]);
}
/* ---------- practice over the drone: free play, copy it, listen ---------- */
let heard=0,lit=0; // heard: how many notes Listen has played in this key. lit: which row of lights is running
// the other notes, as near to the one that was asked as they go
const near=t=>{const m=q.notes[0]-q.t.d[0].s+t.d[0].s;return m+(m>HI?-12:m<LO?12:0)};
function glow(id){for(const b of $('opts').children)b.classList.toggle('now',b.dataset.o===id)}
// the buttons light up along with what sounds: [id, seconds] each, and null puts the light out
function lights(a){const me=++lit,lag=90+1000*(ctx.outputLatency||ctx.baseLatency||0);for(const[id,at]of a)setTimeout(()=>{if(me===lit)glow(id)},lag+at*1000)}
// after a miss: the right note, the one that was picked, the right one again, and from there home
function compare(t){
  const h=homeward(),a='~'+q.t.d[0].s;lights([[a,0],[t.id,1.3],[a,2.6],[null,3.8]]);
  return[[q.notes,0,1.25],[[near(t)],1.3,1.25],[q.notes,2.6,h.length>1?1.1:1.6],...h.slice(1).map(([m,at,len])=>[m,3.4+at,len])];
}
// any note, at a touch. In Copy it one of them is the note that was played
function touch(id){
  if(waiting||!keyed||q&&done)return;
  const t=T[id],w=where();lit++;pick=id;shown={t,k:0,pc:key,notes:[q?near(t):tonic()+t.d[0].s],names:[w.nm(t.d[0]).t,'in',w.root+(C.minor?' minor':'')],label:t.name};
  keys(shown);humTo(1);sound(shown);if(q&&t===q.t)return answer(id);
  say(`<b>${shown.label}</b>${shown.names.join(' ')}`);for(const b of $('opts').children)b.classList.toggle('sel',b.dataset.o===id);glow();
}
function takeHome(){
  if(waiting||!keyed)return;const o=tonic();audio();hush();humTo(1);shown=null;pick=null;keys();say('<b>Home</b>');for(const b of $('opts').children)b.classList.remove('sel');strike(phrase([[[o],0,.62],[[o+7],.6,.62],[[o],1.2,1.6]]));lights([['~0',0],['~7',.6],['~0',1.2],[null,2.4]]);
}
function newKey(){due=true;keyed=false;next()}
// Listen: after a pause the number shows and the note sounds again. It goes on by itself
function reveal(){done=true;keys(q);say(`<b>${q.label}</b>${q.names.join(' ')}`);opts();sound(q);auto(3400)}
function rest(){clearTimeout(autoT);autoF=null;paused=done=true;duck(0);drone(null);opts();say('Paused')}
const BREATH=1500; // after a miss the drone hums alone this long, so that the next note is not taken for the end of the walk home
const CAD=[[0,7,12,16,19],[5,9,12,17,21],[7,11,14,19],[0,7,12,16,19]],CADM=[[0,7,12,15,19],[5,8,12,17,20],[7,11,14,19],[0,7,12,15,19]],BEAT=.48;
// A new key: 1 4 5 1, one explosion for each chord, and the new drone rises under the last one
function rekey(){
  if(due){due=false;key=null}if(key===null&&C.root==='c')key=lastKey=0;if(key===null){do key=Math.floor(Math.random()*12);while(key===lastKey);lastKey=key}
  keyed=true;q=shown=null;done=false;pick=null;waiting=true;soft=easy();keys();opts();clock(LIMIT);gauge(false);drone(null);
  const me=turning=performance.now(),l=LV[lvl],root=where().root,b=48+key,cad=S.cad,t4=tier(),lag=1000*(ctx.outputLatency||ctx.baseLatency||0);
  $('lname').textContent=`${l?`${l.n}. ${l.name}`:WAYS[S.pd.way]}, ${root} ${C.minor?'minor':'major'}`;
  const show=i=>{
    if(turning!==me||$('game').hidden||document.hidden)return;const end=i===3,n=now();
    $('verdict').className='';$('verdict').innerHTML=`${end?'':`<em class="jp" aria-hidden="true">${'壱四五'[i]}</em>`}<div class="word rdy ${end?'key':'deg'}">${end?`<small>${C.minor?'Minor':'Major'} key</small>${cr(root)}`:logo('d'+'145'[i])}</div>`;
    if(easy())return;FX.hit=n;FX.kind=1;buzz(end?[30,20,60]:25);if(calm||!FX.box)return;
    const W=FX.box.W,[cx,ky,z]=FX.box.K,s=i%2?1:-1;$('game').style.setProperty('--sh',end?1.5:.8+i*.15);replay($('game'),'shake');const free=cad||n-FX.lum>.42; // no second flash right after a skipped celebration
    blast(cx+s*W*rnd(.18,.4),ky+rnd(-.9,.7)*z,.9+i*.15+t4*.05);if(end){blast(cx-W*.3,FX.box.by+300*z,1.3);if(free)FX.zoom=n;if(n-FX.lum>.42){FX.lum=n;replay($('flash'),'go')}}
    launch(end?64:26,()=>{const a=rnd(0,6.28),v=rnd(300,1500);return[cx,ky-z*.6,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.3,.8),rnd(26,58),0,...FX.col[1]]});
  };
  hush(false);if(!cad)duck(0); // the cadence ends the old key's last note by itself
  if(cad){
    strike(phrase((C.minor?CADM:CAD).map((c,i)=>[[...new Set(c.map(x=>b+x>HI?b+x-12:b+x))],i*BEAT,i<3?BEAT+.03:1.5])));
    const t=ctx.currentTime,g=bus(),o=g.out.gain;g.gain.value=1.5+t4*.22; // the blasts make room at once, so that each chord rings through
    if(easy())for(let i=0;i<4;i++)setTimeout(show,90+lag+i*BEAT*1000,i);
    else for(let i=0;i<4;i++){const at=.1+i*BEAT;o.setValueAtTime(CAP,t+at-.01);o.linearRampToValueAtTime(CAP*.28,t+at+.3);
      sfx(i<3?'boom':'boom2',at,.95+i*.06,.75);sfx('slam',at,.85+i*.08);sfx(['stop','triple','glass','crash'][i],at,1,.8);setTimeout(show,90+lag+i*BEAT*1000,i)}
    if(!easy())sfx('jack',.1+3*BEAT,1,.8);drone(key,.1+3*BEAT);auto(100+3000*BEAT+1250);
  }else if(easy()){show(3);drone(key,.1);auto(1300)}
  else{sfx('boom2',.03);sfx('slam',.03);sfx('triple',.03);sfx('crash',.05,1,.8);sfx('jack',.12);show(3);drone(key,.2);
    const o=bus().out.gain,t=ctx.currentTime;o.setValueAtTime(CAP,t+.4);o.linearRampToValueAtTime(CAP*.15,t+.9);auto(1750)} // the blast makes way for the drone
}
/* ---------- progressions ---------- */
// How often each number follows another in real music. A slash chord comes where the bass can walk through it
const WAY={I:{ii:2,iii:2,IV:3,V:3,vi:3,'vii°':1,'V/3':4,'I/3':3,'IV/3':2,'ii/3':2},ii:{I:1,iii:1,IV:1,V:5,vi:1,'vii°':2,'I/3':2,'I/5':3,'V/3':1},iii:{I:1,ii:1,IV:4,V:1,vi:4,'ii/3':2,'IV/3':1},
 IV:{I:3,ii:2,iii:1,V:4,vi:1,'vii°':1,'I/3':3,'I/5':4,'V/3':1},V:{I:5,ii:1,iii:1,IV:2,vi:4,'I/3':3,'IV/3':3,'V/3':1},vi:{I:1,ii:3,iii:2,IV:4,V:3,'V/3':3,'I/5':1,'ii/3':1},'vii°':{I:5,iii:2,vi:2,'I/3':2},
 'V/3':{I:4,vi:4,'IV/3':1},'I/3':{IV:5,ii:2,'ii/3':3},'I/5':{V:4,IV:2,'IV/3':2,vi:1},'IV/3':{V:3,I:1,'V/3':3,'I/5':2},'ii/3':{V:5,'I/5':3,'V/3':1}};
// how often a number comes first. Low for the new ones, since four in five progressions are drawn again until they hold the new one
const FIRST={I:3,'I/5':0,'vii°':.1,'V/3':.15,'I/3':.15,'IV/3':.15,'ii/3':.15},GAP=.8,span=()=>C.len?C.len:C.streak<5?3:C.streak<10?4:5; // three chords, then four from 5 in a row and five from 10
const lot=(L,w)=>{let r=Math.random()*L.reduce((s,x)=>s+w(x),0);for(const x of L)if((r-=w(x))<0)return x;return L[L.length-1]};
let lastMove='';
function route(){ // the numbers. Four times in five the level's new one is among them
  const n=span(),f=lvl===null?'':LV[lvl].fresh,want=f&&Math.random()<.8,on=C.on.map(i=>i.slice(1)).filter(x=>want||x!==f);let L;
  for(let i=0;i<400;i++){
    L=[lot(on,x=>FIRST[x]===undefined?1:FIRST[x])];
    while(L.length<n){const p=L[L.length-1],w=WAY[p],ways=on.filter(x=>w[x]);L.push(ways.length?lot(ways,x=>w[x]):any(...on.filter(x=>x!==p)))} // practice may hold numbers that seldom meet
    if((!want||L.includes(f))&&L.join()!==lastMove)break;
  }
  lastMove=L.join();return L;
}
const tri=n=>T[NR[n][1]].d.map(x=>x.s);
// the notes, lowest first. Blocks: every chord in root position, higher for a higher number. Otherwise the upper three
// move as little as they can, over a bass that takes the shortest way
function voiced(L,k){
  if(C.moves==='block')return L.map(n=>tri(n).map(x=>48+k+NR[n][0]+x));
  let best=null;const go=(i,p,c)=>{if(best&&c>=best.c)return;if(i===L.length){best={p,c};return}
    const[s,,b=0]=NR[L[i]],w=mod(k+s+tri(L[i])[b],12);for(let m=DEEP;m<58;m++)if(m%12===w){const d=i?Math.abs(m-p[i-1]):0;go(i+1,[...p,m],c+d+(d>7?4:0)+Math.abs(m-49)*.15)}};go(0,[],0);
  const S3=L.map(n=>{const t=tri(n),A=[];for(let m=58;m<76;m++){const j=t.findIndex(x=>mod(k+NR[n][0]+x-m,12)===0);if(j<0)continue;const v=[0,1,2].map(z=>m+mod(t[(j+z)%3]-t[j],12));if(v[2]<=HI)A.push(v)}return A});
  const far=(a,b)=>a.reduce((s,x,z)=>s+Math.abs(x-b[z]),0),ways=S3[0].map(v=>{const p=[v];let c=0,m=0;for(const A of S3.slice(1)){const l=p[p.length-1],w=A.reduce((a,b)=>far(b,l)<far(a,l)?b:a),d=far(w,l);c+=d;m=Math.max(m,d);p.push(w)}return{p,c:c+m}}),least=Math.min(...ways.map(w=>w.c));
  const top=any(...ways.filter(w=>w.c<least+3)).p;return L.map((n,i)=>[best.p[i],...top[i]]);
}
const chordName=(n,w)=>{const[s,c,b]=NR[n],at=x=>w.nm({step:SC.indexOf(mod(s+x,12)),s:mod(s+x,12)}).t;return at(0)+T[c].suf+(b?'/'+at(tri(n)[b]):'')};
function progress(k,old){
  const seq=old||route(),w=spell(k,T.maj),name=n=>chordName(n,w),notes=voiced(seq,k);
  return{t:T['^'+seq[0]],k:0,pc:k,seq,chords:notes,notes:notes[0],names:['in '+w.root+' major'],label:seq.map(name).join(' ')};
}
function play(x){
  audio();hush();if(!x.wave)x.wave=phrase(x.chords.map((c,i)=>[c,i*GAP,i<x.seq.length-1?GAP+.04:1.7,C.moves==='block'?1:1.35]));strike(x.wave);
  const e=$('slots'),lag=100+1000*(ctx.outputLatency||ctx.baseLatency||0);[...e.children].forEach((b,i)=>b.style.setProperty('--at',lag+i*GAP*1000+'ms'));replay(e,'go'); // each slot lights up with its chord
}
// one slot for each chord. Afterwards a wrong one shows the right number, with yours small above it
function slots(){
  const e=$('slots');e.hidden=!C.moves;if(!C.moves)return;const n=q?q.seq.length:span();e.className='';FX.dirty=true;
  e.innerHTML=Array.from({length:n},(x,i)=>`<button data-i="${i}"></button>`).join('');for(let i=0;i<n;i++)slot1(i);
}
function slot1(i,c=''){
  const b=$('slots').children[i],mine=q&&q.fill[i];if(!b)return;
  b.className=c+(c==='bad'&&done?' fix':'');b.disabled=done?lvl!==null:!mine||q.sure!==undefined;b.setAttribute('aria-label',`Chord ${i+1}: ${mine||'empty'}${b.disabled?'':done?', tap to hear it':mine?', tap to clear':''}${c==='bad'?', it was '+q.seq[i]:''}`);
  b.innerHTML=c==='bad'&&done?q.seq[i]+(mine?`<s>${mine}</s>`:''):mine||'';
}
// The same music counted from another home is right as well, until the cadence has shown where home is. Gives back how far away that home is, or null
function reading(){
  let far=null;
  for(let i=0;i<q.seq.length;i++){const[a,c,b=0]=NR[q.seq[i]],[a2,c2,b2=0]=NR[q.fill[i]],d=mod(a-a2,12);if(c!==c2||b!==b2||far!==null&&d!==far)return null;far=d}
  return far&&q.homed?null:far;
}
function put(n){
  const f=q.fill,i=f.indexOf(null);if(done||q.sure!==undefined||i<0)return;
  if(f[i-1]===n)return sfx('lock',0,1.2,.5); // no number comes twice in a row, so this was a double tap
  if(f[i+1]===n){f[i+1]=null;slot1(i+1)} // the number moves over from the next slot
  f[i]=n;slot1(i,'set');sfx('tap',0,.9+i*.08);buzz(10);if(f.includes(null))return;
  // all in: the slots are checked one after the other, like the hits of a combo
  const x=q,far=reading();x.at=performance.now();x.far=far;x.sure=far!==null;opts();$('slots').classList.remove('go');duck(.3);
  f.forEach((m,j)=>setTimeout(()=>{if(q!==x||done||$('game').hidden)return;const good=x.sure||m===x.seq[j];slot1(j,good?'good':'bad');good?sfx('stop',0,.85+j*.13):sfx('no',0,1.3,.4);buzz(good?12:30);
    if(good&&!calm&&!easy()){const r=$('slots').children[j].getBoundingClientRect();launch(12,()=>{const a=rnd(0,6.28),v=rnd(120,620);return[r.left+r.width/2,r.top+r.height/2,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.2,.45),rnd(16,34),0,...FX.gem[1]]})}},60+j*120));
  setTimeout(()=>{if(q===x&&!done&&!$('game').hidden)answer(x.sure?'right':'wrong')},80+f.length*120);
}
// practice, after the answer: one chord by itself, the way it was played if it was in there
function lone(n,i=q.seq.indexOf(n)){
  $('slots').classList.remove('go');shown=null;audio();hush();strike(phrase([[i<0?voiced([n],q.pc)[0]:q.chords[i],0,1.7,C.moves==='block'?1:1.35]]));say(`<b>${chordName(n,spell(q.pc,T.maj))}</b>${n} ${q.names[0]}`);
}
function home(){ // the cadence, plainly: from here on only one home counts. In practice, after the answer, the progression once more
  if(q&&done&&lvl===null){shown={...q};return play(q)}
  if(!q||done||q.sure!==undefined)return;q.homed=true;audio();hush();$('slots').classList.remove('go');opts();
  strike(phrase(CAD.map((c,i)=>[[...new Set(c.map(x=>48+q.pc+x>HI?36+q.pc+x:48+q.pc+x))],i*BEAT,i<3?BEAT+.03:1.5])));
}
function next(){
  if(C.on.length<2||(q&&!done))return;
  if(beast)beast.stop();clearTimeout(autoT);autoF=null;waiting=paused=false;result();for(const i of ['cut','ghost']){const e=$(i);if(e)e.remove()} // a skipped pause leaves nothing over the clock
  turning=0;if(C.steps){if(heard>7){heard=0;due=true;keyed=false}if(!keyed)return rekey();drone(key);humTo(1);lit++;
    if(C.way==='play'){q=shown=null;done=false;pick=null;$('verdict').className='';$('verdict').textContent='';keys();opts();return say('Tap any note')}}
  // over a drone no note comes twice in a row. Only where there are two to choose from may one come back once, or the answers would just alternate
  const on=C.steps?C.on.filter(i=>i!==last||C.on.length<3&&runs<2):C.on,t=T[on[Math.floor(Math.random()*on.length)]],a=active(t),k=a[Math.floor(Math.random()*a.length)];
  let pc=0;if(C.root==='random'){do pc=Math.floor(Math.random()*12);while(pc===lastPc);lastPc=pc}
  let w=held[slot()],fit=false;held[slot()]=null;
  if(w&&C.steps&&(w.minor!==C.minor||C.root==='c'&&w.pc))w=step(w.t);else if(w&&C.root==='c'&&w.pc&&w.seq&&w.seq.every(n=>C.on.includes('^'+n)))w=progress(0,w.seq); // practice moved to C or to minor since: the same question, there
  if(w&&C.steps)w.label=w.t.name;
  if(w){w.wave=null;fit=C.on.includes(w.t.id)&&active(w.t).includes(w.k)&&(!C.steps||w.pc===key&&w.minor===C.minor)&&(!w.seq||w.seq.every(n=>C.on.includes('^'+n)));if(!fit){C.streak=0;save();streak()}} // settings that rule the waiting chord out end the run
  q=shown=fit?w:C.steps?step(t):C.moves?progress(pc):build(t,k,pc);if(C.moves){q.fill=q.seq.map(()=>null);q.sure=undefined;soft=true;slots()}if(easy())soft=true;if(C.steps&&!fit){runs=last===q.t.id?runs+1:1;last=q.t.id}if(C===S)keepQ(q);q.list=choices(q.t.id);done=false;pick=null;FX.arp=0;say('');$('verdict').className='';$('verdict').textContent='';keys();opts();clock(limit());
  gauge(false); // a full gauge starts over, under its new fire
  sound(q);t0=performance.now()+100+1000*(ctx.outputLatency||ctx.baseLatency||0)+(q.seq?(q.seq.length-1)*GAP*1000:0);if(timed())tick(q,t0);if(C.way==='listen'){heard++;auto(S.pd.wait*1000+100,reveal)}
}
function bank(ok){ // keep the score. Gives back the news, if a level opened
  let news='';const count=C.way!=='copy';S.n+=count;if(ok){S.r+=count;C.streak++;S.best=Math.max(S.best,C.streak);
    if(lvl!==null&&C.streak>bestOf(lvl)){const nx=after(lvl),was=nx>0&&isOpen(nx);S.lv[LV[lvl].id]=C.streak;if(C.streak===at(lvl)[0]&&nx>0&&!was)news=`Level ${LV[nx].n} unlocked`}
  }else C.streak=0;save();score();return news;
}
function answer(id,k){
  const t=C.moves?id:T[id],ok=C.moves?id==='right':!!t&&(k==null?active(t).some(x=>fits(t,x)):fits(t,k)),took=Math.max(0,((q.at||performance.now())-t0)/1000),run=C.streak; // no id: time ran out
  done=true;q.ok=ok;if(C===S)keepQ(null);doneAt=performance.now();pick=id;if(C.steps&&t){if(!ok){const p=[q.t.d[0].s,t.d[0].s].sort((a,b)=>a-b).join('-');S.miss[p]=(S.miss[p]||0)+1}else if(C.way==='mix'){const p=C.on.map(x=>x.slice(1)).join('-');if(S.miss[p]>0&&(S.miss[p]-=.25)<=0)delete S.miss[p]}}const news=bank(ok);clock(t?Math.max(0,limit()-took):0);
  const turn=C.steps&&ok&&C.streak%5===0;soft=easy()||!!C.steps&&!turn;if(line&&(soft||C.steps||C.moves))line.gain.value=drive();
  const jw=FXW[fxw++%FXW.length],slow=C.moves?3:1,perfect=ok&&timed()&&took<slow,e=streak(ok,news);
  keys(q);impact(ok,perfect,e.up,e.medal,run);duck(soft&&ok?.8:ok?.4:.3);if(turn&&!easy())humTo(.25);if(soft)ok?sfx('hit',0,rnd(.95,1.1),.4):sfx('no',0,1,.6);else if(ok){payout(C.streak,e.up,e.medal);encore(C.streak)}else{sfx('no');sfx('glass',.02);if(run>=5)sfx('down',.06);if(run>=15)sfx('boom',.02)}
  if(!soft&&ok&&C.streak%5===4&&C.streak<35){sfx('reach',.1);sfx('kyuin',.3,.7);sfx('kyuin',.44,.8)}FX.cut=ok&&!easy()?e.up?3:perfect?2:1:0;if(e.up)FX.fly=now();
  // the announcer speaks only when the bar changes colour: a new flame or medal, or a burning run lost
  if(e.up){const m=lvl===null?-1:at(lvl).indexOf(C.streak);if(say2(m>=0?'m'+m:'t'+tier(),.1)&&S.fx)clearing()}else if(!ok&&run>=5&&!easy())say2('nani',.08);
  buzz(easy()?ok?10:25:ok?e.up?[20,40,60]:15:[50,40,50]);
  $('verdict').innerHTML=easy()?`<div class="word ${ok?'ok':'no'}"><span class="sr">${ok?'RIGHT':'FAIL'}</span>${logo(ok?'wR':'wF')}</div>`:ok?`${SPIKE}<em class="jp${jw.length>3?' four':jw.length>2?' three':''}" aria-hidden="true">${jw}</em><div class="word ok"><span class="sr">RIGHT</span>${logo('wR')}</div>${timed()?`<span class="rate">${took.toFixed(2)} s <b>${perfect?'Perfect!':took<1.8*slow?'Great!':'Good'}</b></span>`:''}`
    :`<div id="gloom"></div><em class="jp no${t?'':' four'}" aria-hidden="true">${t?'失敗':'時間切れ'}</em><div class="word no">${logo('wF')}${logo('wF')}<span class="sr">FAIL</span></div>`;
  {const h=ok?hold(C.streak):0;$('verdict').className=h&&!calm&&lvl!==null?'mile':'';$('verdict').style.setProperty('--hold',h+'ms')}
  const bass=mod(q.notes[0],12),same=[];
  if(!C.steps&&!C.moves)for(const i of C.on){const u=T[i];for(const x of active(u))if((u!==q.t||x!==q.k)&&fits(u,x))same.push(build(u,x,mod(bass-voice(u,x).lo,12)).label)}
  say(`<b>${t?'':'Time up: '}${q.label}</b>${q.names.join(' ')}${same.length?`<br>Same sound as ${same[0]}`:''}${q.far?`<br>Also right from ${spell(mod(q.pc+q.far,12),T.maj).root}. From ${spell(q.pc,T.maj).root}: ${q.seq.join(' ')}`:''}${lvl===null&&C.steps&&!ok?`<br>You picked ${t.name}. Hear the difference`:''}`);
  if(C.moves){$('slots').classList.remove('go');q.seq.forEach((n,i)=>slot1(i,ok||q.fill[i]===n?'good':'bad'))}
  if(lvl!==null){ // levels run by themselves; three time-ups in a row means nobody is there
    missed=t?0:missed+1;
    // the dragon bites on the first miss after entering a level, and whenever a run of 5 or more is lost
    const bite=!ok&&missed<3&&(run>=5||!bitten)?dragon('bite',BITE):0;if(bite)bitten=true;
    if(!ok&&run>=at(lvl)[0]){const f=()=>summary(run);f.card=true;
      if(C.moves){const x=q,w=bite?bite.end-200:Math.max(700,talking()*1000);setTimeout(()=>{if(q===x&&done&&!paused&&!$('game').hidden&&!document.hidden)play(x)},w);auto(w+(x.seq.length-1)*GAP*1000+1800,f)} // the right numbers once more, then the card
      else auto(bite?bite.cover+40:1300,f)}
    else if(missed>=3){missed=0;paused=true;keyed=false;drone(null);$('msg').innerHTML+='<br>Paused'}
    else if(C.steps&&!ok){const x=q,p=homeward(),w=bite?bite.end-200:Math.max(380,talking()*1000),[,at,len]=p[p.length-1];if(bite)humTo(.5);
      setTimeout(()=>{if(q===x&&done&&!waiting&&!$('game').hidden&&!document.hidden){humTo(1);strike(phrase(p))}},w);auto(w+(at+len)*1000+BREATH)}
    else if(C.moves&&!ok){const x=q,w=bite?bite.end-200:Math.max(700,talking()*1000);setTimeout(()=>{if(q===x&&done&&!$('game').hidden&&!document.hidden)play(x)},w);auto(w+(x.seq.length-1)*GAP*1000+1800)} // once more, with the right numbers
    else auto(ok?Math.max(q.far?3000:850,hold(C.streak),e.up&&S.voice&&vend?(vend-ctx.currentTime)*1000+40:0):bite?bite.end+1150:1900); // a shout may finish; after the bite there is time to read the answer
    if(turn){key=null;keyed=false}
  }else{ // practice waits for Next. After a miss the note walks home, or the progression comes once more; touching anything calls that off
    if(turn){keyed=false;due=true}if(C.way==='copy')auto(1500);
    if(!ok&&(C.steps||C.moves)){const x=q;setTimeout(()=>{if(q===x&&done&&shown===x&&!$('game').hidden&&!document.hidden)C.steps?strike(phrase(compare(t))):play(x)},Math.max(C.steps?380:700,talking()*1000))}
  }
  opts();
}
// a medal run has ended: show what it earned
function summary(run){
  const k=rank(run,lvl),nx=after(lvl)>0&&isOpen(after(lvl));paused=true;keyed=false;drone(null);soft=false;if(C.moves||C.steps)duck(0);sfx('win');sfx('jack',.7);sfx('bell',.75);if(k>1)sfx('boom2',.6);say2('win'+k,.45);if(FX.box)launch(60,()=>[rnd(0,FX.box.W),FX.box.E+20,rnd(-120,120),-rnd(500,1000),rnd(0,.5),rnd(1,1.5),rnd(14,24),1,1,1,1]);
  result(`<div class="sum">${medal(k)}<div><h2>${MED[k][0]}, ${run} in a row</h2><p>Best in this level: ${bestOf(lvl)}. ${k<2?`${MED[k+1][0]} is at ${at(lvl)[k+1]}.`:'You have the top medal here.'}</p></div></div><div class="two"><button class="main${nx?' alt':''}" data-r="again">Again</button>${nx?`<button class="main" data-r="next">Level ${LV[lvl].n+1}</button>`:'<button class="main alt" data-r="levels">Levels</button>'}</div><button data-r="drill">Practise this</button>`);
}
function choose(id){
  if(C.way==='play'||C.way==='copy')return touch(id);if(C.way==='listen')return;
  if(!q||waiting||done&&(lvl!==null||performance.now()-doneAt<400))return;if(C.moves)return done?lone(id.slice(1)):put(id.slice(1));const t=T[id];
  if(done&&C.steps){
    const w=spell(q.pc,T[C.minor?'min':'maj']);lit++;glow();shown={...q,t,notes:[near(t)],names:[w.nm(t.d[0]).t,...q.names.slice(1)],label:t.name};keys(shown);humTo(1);sound(shown);
    say(`<b>${shown.label}</b>${shown.names.join(' ')}${t===q.t?'':`<br>The answer was ${q.label}`}`);return}
  if(done){const a=active(t);shown=build(t,a.includes(q.k)?q.k:0,q.pc);keys(shown);FX.arp=0;sound(shown);
    say(`<b>${shown.label}</b>${shown.names.join(' ')}${shown.label===q.label?'':`<br>The answer was ${q.label}`}`);return}
  if(asks()){const a=active(t);if(a.length>1){pick=id;opts();return}return answer(id,a[0])}
  answer(id);
}

/* ---------- menus ---------- */
const btn=(a,l,on)=>`<button data-s="${a}" aria-pressed="${!!on}">${l}</button>`;
const full=g=>G[g].every(([i])=>S.on.includes(i));
const sw=(a,l,on)=>`<button class="sw" data-s="${a}" aria-pressed="${!!on}">${l}</button>`;
function soundset(){
  for(const e of document.querySelectorAll('[data-snd]')){const k=e.dataset.snd;e.innerHTML=SOUNDS.map(s=>btn(`s:${k}.${s}`,s[0].toUpperCase()+s.slice(1),S.snd[k]===s)).join('')}
  for(const e of document.querySelectorAll('.humset'))e.innerHTML=Object.keys(HUMS).map(k=>btn('h:'+k,HUMS[k][0],S.drone===k)).join('');for(const e of document.querySelectorAll('.humnote'))e.textContent=HUMS[S.drone][2];
  $('labels').innerHTML=btn('n:num','1 2 3',S.label==='num')+btn('n:do','Do Re Mi',S.label==='do');$('cadset').innerHTML=sw('cad','<b>Cadence</b>',S.cad);
  document.querySelector('.fxset').innerHTML=sw('voice','<b>Announcer</b>',S.voice)+sw('fx','<b>Hit sounds</b>',S.fx)+sw('drums','<b>Menu music</b>',S.drums);
}
function settings(){
  $('presets').innerHTML=Object.keys(P).map(p=>btn('p:'+p,p,P[p].length===S.on.length&&P[p].every(i=>S.on.includes(i))&&P[p].length)).join('');
  $('groups').innerHTML=Object.keys(G).map(g=>`<div class="head"><h3>${cr(g)}</h3><button data-s="g:${g}" aria-label="${g}: ${full(g)?'none':'all'}">${full(g)?'None':'All'}</button></div><div class="grid">${G[g].map(([i])=>btn('t:'+i,T[i].name,S.on.includes(i))).join('')}</div>`).join('');
  $('inv1').innerHTML=sw('inv','<b>Inversions</b>',S.inv)+(S.inv?`<div class="grid">${[1,2,3].map(k=>btn('k:'+k,INV[k].split(' ')[0],S.invs.includes(k))).join('')}</div>`+sw('name','I name the inversion too',S.name)+'<p class="note">Root position always stays in the mix.</p>':'');
  $('rootset').innerHTML=btn('r:random','Random',S.root==='random')+btn('r:c','Always C',S.root==='c');
  const d=S.pd,m=S.pm,same=(a,b)=>a.length===b.length&&a.every(x=>b.includes(x)),key=(a,p)=>btn(a+':random','Random',p.root==='random')+btn(a+':c','Always C',p.root==='c'),LY=Object.keys(NR);
  const v=d.way==='free'?d.copy?'copy':'play':d.way,mine=own();for(const e of document.querySelectorAll('[data-for]'))e.hidden=!e.dataset.for.split(' ').includes(v);
  $('dway').innerHTML=Object.keys(WAYS).map(k=>btn('dv:'+k,WAYS[k],d.way===k)).join('');$('dsay').textContent={play:'Play any note over the drone and hear how it feels.',copy:'A note plays. Find it on the buttons. Wrong tries cost nothing.',listen:'Nothing to press: a note, a pause, its number, the note again.',quiz:'Name the note. After a miss you hear the right one, yours, and the right one again.',mix:'Two notes that are easy to confuse, one against the other.'}[v];
  $('dcopy').innerHTML=btn('dc:0','Just play',!d.copy)+btn('dc:1','Copy it',d.copy);$('dwait').innerHTML=[2,3,5].map(n=>btn('dt:'+n,n+' seconds',d.wait===n)).join('');
  $('dpairs').innerHTML=pairs().map(p=>btn('dx:'+p,p.split('-').map(nm).join(' or '),p===pair())).join('');$('dpnote').textContent=mine.length?'The ones you mix up most come first.':'Common mix-ups. Your own come first once you have made some.';
  $('dkeynote').textContent=v==='play'?'New key picks another one at random.':v==='listen'?'A random key changes after every 8 notes.':v==='copy'?'A random key changes after every 5 notes you find.':'A random key changes after every 5 right in a row.';
  $('rules').textContent=S.book!=='drone'||v==='quiz'||v==='mix'?'No clock here. After an answer, tap the others to compare.':'';
  $('dpicks').innerHTML=Object.keys(PD).map((p,i)=>btn('dp:'+p,i?p:PD[p][0].map(nm).join(' '),d.on.length&&same(PD[p][0],d.on)&&d.minor===PD[p][1])).join('');$('dnotes').innerHTML=STEP.map((x,s)=>btn('dn:'+s,nm(s),d.on.includes(s))).join('');
  $('dkey').innerHTML=btn('dm:0','Major',!d.minor)+btn('dm:1','Minor',d.minor);$('dwide').innerHTML=btn('dw:0','One octave',!d.wide)+btn('dw:1','Two octaves',d.wide);$('droot').innerHTML=key('dr',d);
  $('mpicks').innerHTML=Object.keys(PM).map(p=>btn('mp:'+p,p,m.on.length&&same(PM[p],m.on))).join('');$('mnums').innerHTML=LY.filter(n=>!slash(n)).map(n=>btn('mn:'+n,n,m.on.includes(n))).join('');$('mslash').innerHTML=LY.filter(slash).map(n=>btn('mn:'+n,n,m.on.includes(n))).join('');
  const sl=m.on.some(slash);$('mband').innerHTML=btn('ms:0','Root position',!m.band&&!sl).replace('<button',sl?'<button disabled':'<button')+btn('ms:1','Band style',m.band||sl);$('mnote').textContent=sl?'Slash chords always come in band style.':m.band||sl?'The chords connect, the bass plays the root.':'Every chord in root position.';
  $('mlen').innerHTML=[3,4,5].map(n=>btn('ml:'+n,n,m.len===n)).join('')+btn('ml:0','Grows',!m.len);$('mroot').innerHTML=key('mr',m);
  const[n,least,what]={chords:[S.on.length,2,'chords'],drone:[d.on.length,2,'notes'],moves:[m.on.length,3,'numbers']}[S.book];if(S.book==='drone'&&(v==='play'||v==='mix')){$('start').disabled=false;$('start').textContent=v==='mix'?'Start, '+pair().split('-').map(nm).join(' or '):'Start';return}$('start').disabled=n<least;$('start').textContent=n<least?`Pick ${least>2?'three':'two'} or more`:`Start, ${n} ${what}`;
}
// quick picks for practice: over the drone with the kind of key, then for progressions
const PD={'1 3 5':[[0,4,7],false],'Five notes':[FIVE,false],'Major':[MAJ,false],'Minor':[MIN,true],'All twelve':[TWELVE,false],'Clear':[[],false]},PM={'I IV V':['I','IV','V'],'I IV V vi':['I','IV','V','vi'],'All seven':['I','ii','iii','IV','V','vi','vii°'],'All with slash':Object.keys(NR),'Clear':[]};
// Play and Practice both ask for a mode first, then open its levels or its practice page
const NAME={chords:['Chords','bC'],drone:['Drone','bD'],moves:['Progressions','bM']};
function head(v){
  const b=S.book;$('book').className='on-'+b;$('bname').textContent=NAME[b][0];$('sel').querySelector('.lg').outerHTML=logo(NAME[b][1]);
  const got=[2,1,0].map(k=>[k,LV.filter((l,i)=>l.book===b&&rank(bestOf(i),i)===k).length]).filter(x=>x[1]);const p=v==='practice',at=p?'drills':'mode',from=history.state&&history.state.up,to=p&&from==='levels'?from:at,bk=$('sel').querySelector('.bk');bk.dataset.go=to;bk.setAttribute('aria-label',to===at?'Back to chords, drone or progressions':'Back to the level'); // a shortcut leads back to where it was taken
  $('tally').innerHTML=p?'<span class="sd">Practice</span>':got.map(([k,n])=>`<span aria-label="${n} ${MED[k][0]}">${medal(k)}${n}</span>`).join('');
}
const stuck=()=>$('top').classList.toggle('stuck',scrollY>4);addEventListener('scroll',stuck,{passive:true});
const NUM='壱弐参四五六七八九';
let roster='';
const halo=document.createElement('span');halo.className='halo';halo.setAttribute('aria-hidden','true');
document.fonts.ready.then(()=>ring());
function ring(){const e=$('roster').querySelector('[aria-pressed=true]');if(!e||!e.offsetWidth)return;halo.remove();for(const [k,v] of [['left',e.offsetLeft],['top',e.offsetTop],['width',e.offsetWidth],['height',e.offsetHeight]])halo.style[k]=v+'px';e.after(halo)}
function menu(){
  const tile=(l,i)=>{const o=isOpen(i),k=rank(bestOf(i),i);return `<button data-l="${i}" class="${o?k>=0?'m'+k:'':'lock'}" tabindex="-1" aria-pressed="false" aria-label="Level ${l.n}: ${l.name}, ${l.how}${o?'':', locked'}"><span class="row1">${l.n}${o?medal(k):'<svg viewBox="0 0 24 26"><path d="M7 12V8a5 5 0 0 1 10 0v4" fill="none" stroke="currentColor" stroke-width="3"/><path d="M4 11h16v12H4z" fill="currentColor"/></svg>'}</span><i style="--fs:${[0,60,54,46,38,33,28,25,22][l.tag.length]||20}px">${l.tag}</i><span>${l.how}</span></button>`};
  const cols=Math.max(1,Math.floor(((Math.min(720,innerWidth)-36)+0)/108)),html=BOOKS[S.book].map(([ch,c,lg],k)=>{const x=LV.map((l,i)=>[l,i]).filter(y=>y[0].book===S.book&&y[0].k===k);
    return `<section class="ch${c}" style="--tall:${88+118*Math.ceil(x.length/cols)}px"><div class="chead"><span class="jp" aria-hidden="true">${NUM[k]}</span><h3 class="sr">${ch}</h3>${logo(lg)}<span>${x.filter(y=>won(y[1])).length} of ${x.length}</span></div><div class="tiles">${x.map(y=>tile(...y)).join('')}</div></section>`}).join('');
  if(html!==roster){roster=html;$('roster').innerHTML=html}
  for(const e of $('roster').querySelectorAll('[aria-pressed=true],.slam,.deny')){e.classList.remove('slam','deny');e.setAttribute('aria-pressed','false');e.tabIndex=-1;void e.offsetWidth}
  {const e=$('roster').querySelector(`[data-l="${sel}"]`);e.setAttribute('aria-pressed','true');e.tabIndex=0;ring()}
  const l=LV[sel],b=bestOf(sel),o=isOpen(sel),n=l.on.length;
  $('info').className='win ch'+l.c;$('info').innerHTML=`<p><b class="cn">${l.n}. ${l.name}</b>${l.moves?`${l.moves==='block'?'Every chord in root position':l.moves==='band'?'The chords connect, the bass plays the root':`${l.fresh}: the ${l.fresh[0]==='i'?'minor ':''}chord ${l.fresh.split('/')[0]} with its ${l.fresh.endsWith('5')?'fifth':'third'} in the bass`}. 3 to 5 chords, new key every time.`:l.steps?`${n>7?n+' notes':l.on.map(i=>T[i].name).join(', ')} over a drone${l.minor?', minor':''}${l.wide?', two octaves':''}. New key every 5 in a row.`:(n>6?n+' chord types':l.on.map(i=>T[i].name).join(', '))+', '+(l.inv?'root position and '+(l.invs.length>1?'all inversions':l.how):'root position only')+'.'}${b?` Best ${b}.`:''}</p><ul>${at(sel).map((m,k)=>`<li>${medal(b>=m?k:-1)}${m}</li>`).join('')}</ul>`;
  $('fight').disabled=!o;$('fight').textContent=o?'Start level':`Bronze in level ${l.n-1} first`;$('fight').style.fontSize=o?'':'19px';$('drill').hidden=!o;
}
function options(){calmDown();$('erased').textContent='';score();soundset()}
let picks=0;
function picked(){ // choosing a level hits like a move
  const e=$('roster').querySelector(`[data-l="${sel}"]`),o=isOpen(sel),b=e.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,cs=getComputedStyle(e),[c1,c2]=['--a2','--a3'].map(k=>rgb(cs.getPropertyValue(k).trim()));
  e.focus({preventScroll:true});sfx(o?'sel':'lock');if(o){sfx('reel');sfx('stop',.2)}buzz(o?18:[20,30,20]);
  if(!o){e.classList.add('deny');if(talking()<=0)say2('lock',.05);return}
  e.classList.add('slam');$('info').classList.add('in');if(!calm)replay($('menu'),'shake');
  if(talking()<=0)say2(['sel1','sel3','sel2'][picks++%3],.06);
  launch(44,()=>{const a=rnd(0,6.28),v=rnd(200,1100);return[x,y,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.6),rnd(22,50),0,...c1]});
  launch(10,()=>{const a=rnd(0,6.28),v=rnd(120,420);return[x,y,Math.cos(a)*v,Math.sin(a)*v-120,0,rnd(.5,.9),rnd(14,28),2,...c2]});
  FX.kind=1;FX.vibe=LV[sel].c;
}
const wipe=()=>{if(calm)return;const w=document.createElement('div');w.id='wipe';document.body.append(w);setTimeout(()=>w.remove(),430)};
const nextUp=()=>{const mine=(l,i)=>l.book===S.book,n=LV.findIndex((l,i)=>mine(l)&&isOpen(i)&&!won(i));return n<0?LV.findIndex(mine):n};
// Play first asks: chords, drone or progressions. Each keeps its own list, medals, place in the list and instrument
function turnTo(b){const s=kind();S.book=b;S.sound=S.snd[b];if(ctx&&(s!==kind()||b==='moves'&&!cache[kind()+DEEP]))warm()}
const SEL={};
function split(){
  const p=location.hash==='#drills';$('side').textContent=p?'Practice':'Play';$('split').className='';needHum();
}
function shift(b){if(S.book!==b){SEL[S.book]=sel;turnTo(b);sel=SEL[b]===undefined?nextUp():SEL[b];save()}else turnTo(b)}
function enter(b){
  const p=$('split'),h=location.hash,drill=h==='#drills';if(p.className)return;p.className='to-'+b;audio();shift(b);
  sfx('slash');sfx('sel',.03);sfx('boom',.05,1.1,.8);sfx('stop',.3);buzz(25);if(!drill&&talking()<=0)say2(any('sel1','sel2'),.05);
  if(!calm){const [at,co]={chords:[.2,'#ff7a1f'],drone:[.5,'#37b9ff'],moves:[.8,'#cf5cff']}[b];launch(60,()=>{const a=rnd(0,6.28),v=rnd(300,1500);return[innerWidth/2,innerHeight*at,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.6),rnd(26,56),0,...rgb(co)]});setTimeout(wipe,130)}
  setTimeout(()=>{if(location.hash===h)go(drill?'practice':'levels')},calm?120:330);
}
let viewed=null;
// from a level to practice with the same sounds
function drill(i,card){
  const l=LV[i];if(l.book==='chords'){S.on=[...l.on];S.inv=l.inv;if(l.inv)S.invs=[...l.invs]}
  else if(l.steps)Object.assign(S.pd,{on:l.on.map(x=>+x.slice(1)),minor:l.minor,wide:l.wide,way:'quiz'});else Object.assign(S.pm,{on:l.on.map(x=>x.slice(1)),band:l.moves!=='block'});
  shift(l.book);sel=i;save();audio();sfx('sel',0,1.1,.7);buzz(12);card?swap('practice'):go('practice');
}
const VIEWS={title:'title',mode:'split',drills:'split',levels:'menu',practice:'setup',options:'options'};
let armed=false; // the title waits for one touch, because browsers allow no sound before it
function view(){
  viewed=location.hash;clearTimeout(upT);
  const h=location.hash.slice(1),g=h==='play'&&playing,v=g?'':h==='play'&&lvl!==null?'levels':VIEWS[h]?h:'title'; // the phone's own back button may land on a finished game
  if(v!=='title')armed=true;
  if(!g){if(line)line.gain.value=.94;if(playing&&(lvl===null||q&&q.sure!==undefined))walkout();playing=false;idle();if(cur){const x=cur;cur=null;x.g.gain.setTargetAtTime(0,ctx.currentTime,.05);x.s.stop(ctx.currentTime+.4)}}
  for(const i of ['cut','ghost']){const e=$(i);if(e)e.remove()}$('verdict').style.setProperty('--pw',1); // no banner of a level just left
  $('game').hidden=!g;for(const i of new Set(Object.values(VIEWS)))$(i).hidden=VIEWS[v]!==i;const b=v==='levels'||v==='practice';$('book').hidden=!b;if(b)head(v);
  $('game').className='in'+(g?lvl===null?' easy'+(C.way?' w-'+C.way:''):' ch'+LV[lvl].c+' vibe':'');FX.easy=!!g&&lvl===null;FX.vibe=g?lvl===null?-1:LV[lvl].c:v==='levels'?LV[sel].c:-1;
  if(g){$('lname').textContent=lvl===null?C.steps?WAYS[S.pd.way]:FREE[S.book]:`${LV[lvl].n}. ${LV[lvl].name}, ${LV[lvl].how.toLowerCase()}`;idle();streak();if(lvl!==null)(again||calm?ready:clash)();else if(C.steps)next();again=false}
  else{setTimeout(music,60);const f=F[1];FX.col=[1,2,3].map(i=>rgb(f[i]));({practice(){settings();soundset()},mode:split,drills:split,levels:menu,options,title:front2})[v]()}
  scrollTo(0,0);stuck();if(v==='levels'&&LV[sel].n>3)$('roster').querySelector(`[data-l="${sel}"]`).scrollIntoView({block:'center'}); // back to where you were
  $('opts').scrollTop=0;wake();
}
function front2(){$('press').hidden=armed;$('cmds').hidden=!armed;if(armed&&ctx)call(.25)}
let called=-1e9;
function call(at){if(performance.now()-called<20000)return;called=performance.now();let n=0;const say=()=>{if(!$('title').hidden&&!say2('title',at)&&S.voice&&n++<12)setTimeout(say,150)};say()} // the title call, not more than once in a while
function arm(){
  audio();armed=true;try{navigator.storage.persist().catch(()=>{})}catch(e){}sfx('start');sfx('boom2',.02);sfx('jack',.2);buzz([30,40,60]);$('press').hidden=true;$('cmds').hidden=false;if(!calm)replay($('title'),'shake');
  if(FX.box){const n=now();FX.zoom=n;FX.fly=n+.1;launch(80,()=>{const a=rnd(0,6.28),v=rnd(300,1600);return[innerWidth/2,innerHeight*.35,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.3,.8),rnd(26,60),0,...FX.col[1]]})}
  setTimeout(()=>{call(0);setTimeout(music,300)},VB.title?120:420);
}
let playing=false,again=false;
function begin(i,rerun=false){
  again=rerun;
  held.level=null;key=null;due=false;soft=i===null;if(!rerun)bitten=false;if(i!==null&&S.book!==LV[i].book){turnTo(LV[i].book);sel=i}
  lvl=i;C=i===null?free(S.book):{steps:LV[i].steps,moves:LV[i].moves,minor:LV[i].minor,wide:LV[i].wide,on:LV[i].on,inv:LV[i].inv,invs:LV[i].invs,name:false,root:'random',streak:0};
  if(i===null&&C.steps&&held.drone&&(C.root!=='c'||!held.drone.pc))key=held.drone.pc; // the note that waits, waits in its key
  playing=true;audio();still();hush(false);if(i===null)sfx('go',0,1,.5);if(location.hash==='#play')view();else go('play');
}
// The on-screen arrow and the phone's own back button share one history: an arrow undoes the step that led here.
function go(h){try{history.pushState({up:location.hash.slice(1)||'title'},'','#'+h)}catch(e){location.hash=h}view()}
let upT=0;
function up(h){
  const from=location.hash,put=()=>{try{history.replaceState(null,'','#'+h)}catch(e){location.hash=h}view()};
  if(!(history.state&&history.state.up===h))return put();
  history.back();clearTimeout(upT);upT=setTimeout(()=>{if(location.hash===from)put()},260); // in case nothing happened; view() calls this off
}
const flip=(a,x)=>a.includes(x)?a.filter(y=>y!==x):[...a,x];
// one page of a mode takes the place of another
function swap(h){if(location.hash==='#'+h)return;try{history.replaceState(history.state,'','#'+h)}catch(e){location.hash=h}view()}
$('drill').addEventListener('click',()=>drill(sel));
for(const root of [$('setup'),$('options')])root.addEventListener('click',e=>{
  const b=e.target.closest('[data-s]');if(!b)return;const key=b.dataset.s,j=key.indexOf(':'),a=j<0?key:key.slice(0,j),v=key.slice(j+1);
  if(a==='s'){const[k,x]=v.split('.');S.snd[k]=x;shift(k);audio();warm();if(S.book==='drone')tryHum();else{sound(build(T.maj,0,0));dip(0,2.2,.15)}}
  else if(a==='h'){S.drone=v;shift('drone');audio();tryHum()}
  else if(a==='fx'){S.fx=!S.fx;audio();sfx('hit')}
  else if(a==='voice'){S.voice=!S.voice;audio();say2('sel1')}
  else if(a==='n'){S.label=v;audio();sfx('tap')}
  else if(a==='cad'){S.cad=!S.cad;audio();sfx('tap')}
  else if(a==='drums'){S.drums=!S.drums;audio();S.drums?music():still()}
  else{
    audio();sfx('tap');
    if(a==='p')S.on=[...P[v]];
    if(a==='t'){const s=flip(S.on,v);S.on=ids.filter(i=>s.includes(i))}
    if(a==='g'){const x=G[v].map(y=>y[0]),f=full(v);S.on=ids.filter(i=>x.includes(i)?!f:S.on.includes(i))}
    if(a==='inv')S.inv=!S.inv;
    if(a==='k')S.invs=flip(S.invs,+v).sort();
    if(a==='dp'){S.pd.on=[...PD[v][0]];if(v!=='Clear')S.pd.minor=PD[v][1]}
    if(a==='dn')S.pd.on=flip(S.pd.on,+v).sort((x,y)=>x-y);
    if(a==='dm')S.pd.minor=v==='1';
    if(a==='dw')S.pd.wide=v==='1';
    if(a==='dr')S.pd.root=v;
    if(a==='dv'||a==='dc'||a==='dx'){if(a==='dv')S.pd.way=v;else if(a==='dc')S.pd.copy=v==='1';else S.pd.pair=v;S.pd.streak=0;held.drone=null}
    if(a==='dt')S.pd.wait=+v;
    if(a==='mp')S.pm.on=[...PM[v]];
    if(a==='mn'){const s=flip(S.pm.on,v);S.pm.on=Object.keys(NR).filter(n=>s.includes(n))}
    if(a==='ms')S.pm.band=v==='1';
    if(a==='ml')S.pm.len=+v;
    if(a==='mr')S.pm.root=v;
    if(a==='name')S.name=!S.name;
    if(a==='r')S.root=v;
  }
  save();if(root.id==='setup')settings();soundset();
  const f=[...root.querySelectorAll('[data-s]')].find(x=>x.dataset.s===key);if(f)f.focus({preventScroll:true});
});
$('opts').addEventListener('click',e=>{const b=e.target.closest('[data-o]');if(b)choose(b.dataset.o)});
$('opts').addEventListener('scroll',more,{passive:true});
$('home').addEventListener('click',()=>C.steps?takeHome():home());
$('slots').addEventListener('click',e=>{const b=e.target.closest('[data-i]');if(!b||!q)return;if(done){if(lvl===null&&performance.now()-doneAt>400)lone(q.seq[+b.dataset.i],+b.dataset.i);return}if(q.sure!==undefined)return;q.fill[+b.dataset.i]=null;slot1(+b.dataset.i);sfx('back',0,1.3,.7);if(!e.detail)$('opts').firstElementChild.focus()});
$('invrow').addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b&&q&&!done&&pick)answer(pick,+b.dataset.k)});
$('hear').addEventListener('click',()=>{if(q&&q.sure!==undefined&&!done)return;
  if(C.way==='play')return keyed?newKey():next();if(C.way==='listen')return q&&!paused?rest():next();
  if(easy()&&missedNote())return breathe(); // practice: Next after a miss
  if(q&&!done){FX.arp=0;sound(q)}else next()});
$('keys').addEventListener('click',()=>{if(shown){shown={...shown};sound(shown,true);FX.arp=shown.notes.length*.45}});
// in a level, tapping the stage after an answer skips the wait
$('stage').addEventListener('click',()=>{const t=performance.now();if(lvl!==null&&done&&t-doneAt>250||turning&&t-turning>250)missedNote()&&autoF?breathe():skip()});
$('result').addEventListener('click',e=>{const b=e.target.closest('[data-r]');if(!b)return;const r=b.dataset.r;
  if(r==='again')begin(lvl,true);else if(r==='next'){sel=after(lvl);sel2n=1;begin(sel)}else if(r==='drill')drill(lvl,true);else{sel=nextUp();up('levels')}});
// progress as a file, to carry medals to another phone or browser. Loading never lowers a medal
$('export').addEventListener('click',()=>{calmDown();const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({game:'ear-sense-13',save:S})],{type:'application/json'}));a.download='ear-sense-progress.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);$('moved').textContent='Saved as ear-sense-progress.json.'});
$('import').addEventListener('click',()=>$('file').click());
$('file').addEventListener('change',e=>{const f=e.target.files[0];e.target.value='';if(!f)return;calmDown();f.text().then(x=>{
  const o=JSON.parse(x),d=o&&o.save||o,ok=v=>Number.isInteger(v)&&v>0&&v<1e5;if(!d||typeof d.lv!=='object'||!d.lv||Array.isArray(d.lv))throw 0;let n=0;
  for(const l of LV)if(ok(d.lv[l.id])&&d.lv[l.id]>bestOf(LV.indexOf(l))){S.lv[l.id]=d.lv[l.id];n++}
  if(ok(d.best))S.best=Math.max(S.best,d.best);if(ok(d.n)&&d.n>S.n&&d.r>=0&&d.r<=d.n){S.n=d.n;S.r=d.r|0}
  save();for(const k in SEL)delete SEL[k];sel=nextUp();options();$('moved').textContent=n?`Loaded. ${n} level${n>1?'s':''} improved.`:'Loaded. You already had all of it.';
}).catch(()=>{$('moved').textContent='That file is not a saved game.'})});
document.addEventListener('contextmenu',e=>e.preventDefault()); // a long press is not a menu
$('reset').addEventListener('click',()=>{S.r=S.n=0;save();score()});
// starting over, for the chords, the drone or the progressions alone. The first tap only asks, and a double tap or a held key is no answer
let sure=null,sureT=0,sureAt=0;
const calmDown=()=>{clearTimeout(sureT);if(sure){sure.textContent=sure.dataset.name;sure.classList.remove('sure')}sure=null};
for(const b of document.querySelectorAll('[data-wipe]')){b.addEventListener('keydown',e=>{if(e.repeat)e.preventDefault()});b.addEventListener('click',()=>{
  if(sure===b&&performance.now()-sureAt<600)return;
  b.parentNode.after($('erased'));const k=b.dataset.wipe,L=LV.filter(l=>l.book===k&&S.lv[l.id]),n=L.length,was=sure===b;audio();calmDown();
  if(!n){sfx('tap');$('erased').textContent=`Nothing to reset in ${k==='moves'?'progressions':k}.`;return}
  if(!was){sfx('lock');sure=b;sureAt=performance.now();b.textContent='Tap again';b.classList.add('sure');$('erased').textContent=`Erases ${n} ${{chords:"chord",drone:"drone",moves:"progression"}[k]} level${n>1?'s':''}. Tap again to do it.`;sureT=setTimeout(()=>{calmDown();$('erased').textContent='Nothing was erased.'},5000);return}
  for(const l of L)delete S.lv[l.id];if(k==='drone')S.miss={};delete SEL[k];if(S.book===k)sel=nextUp();save();sfx('glass');sfx('boom',.02);buzz([30,40,60]);
  $('erased').textContent=`${{chords:'Chords',drone:'Drone',moves:'Progressions'}[k]} reset. You start again at level 1.`;
})}
$('roster').addEventListener('click',e=>{const b=e.target.closest('[data-l]');if(!b)return;sel=+b.dataset.l;audio();menu();picked()});
$('roster').addEventListener('keydown',e=>{const b=e.target.closest('[data-l]');if(!b)return;
  const n=getComputedStyle(b.parentNode).gridTemplateColumns.split(' ').length,d={ArrowRight:1,ArrowLeft:-1,ArrowDown:n,ArrowUp:-n}[e.key];if(!d)return;
  e.preventDefault();sel=Math.max(LV.findIndex(l=>l.book===S.book),Math.min(LV.findLastIndex(l=>l.book===S.book),+b.dataset.l+d));menu();picked();$('roster').querySelector(`[data-l="${sel}"]`).scrollIntoView({block:'nearest'})});
for(const b of document.querySelectorAll('[data-book]'))b.addEventListener('click',()=>enter(b.dataset.book));
$('fight').addEventListener('click',()=>begin(sel));
$('start').addEventListener('click',()=>begin(null));
$('title').addEventListener('click',()=>{if(!armed)arm()});
for(const b of document.querySelectorAll('[data-go]'))b.addEventListener('click',e=>{
  if(!armed)return;if(beast&&beast.name==='play')return beast.skip();const to=b.dataset.go,home=b.classList.contains('bk');audio();e.stopPropagation();sfx(home?'back':'sel');if(!home){sfx('lever');sfx('kyuin',.24);sfx('stop',.3)}
  if(!home){buzz(25);if(talking()<=0)say2(to==='mode'?any('play1','play2'):any('sel1','sel2'),.04);if(!calm)replay(b,'go');
    const q=b.getBoundingClientRect(),c=getComputedStyle(b).getPropertyValue('--k1').trim();launch(60,()=>{const a=rnd(-.9,.9)+(Math.random()<.5?3.14:0),v=rnd(300,1500);return[q.left+rnd(0,q.width),q.top+q.height/2,Math.cos(a)*v,Math.sin(a)*v,0,rnd(.25,.6),rnd(26,56),0,...rgb(c)]})}
  // Play wakes the dragon: it swallows the screen, and the choice is inside. A tap skips ahead
  if(!home&&to==='mode'){const from=location.hash;if(dragon('play',120,()=>{if(location.hash===from)go(to)})){const v=$('dragon');v.style.pointerEvents='auto';v.addEventListener('pointerdown',()=>beast&&beast.skip());return}}
  setTimeout(wipe,home?0:150);setTimeout(()=>(home?up:go)(to),home?190:340);
});
for(const e of document.querySelectorAll('svg[data-w]')){const w=AR[e.dataset.w];e.setAttribute('viewBox',`0 0 ${Math.round(w*1000)} 1000`)}
$('back').addEventListener('click',()=>{if(turning&&ctx){turning=0;hush(false)}sfx('back');if(lvl!==null)sel=won(lvl)?nextUp():lvl;up(lvl===null?'practice':'levels')});
for(const e of ['popstate','hashchange'])addEventListener(e,()=>{if(location.hash!==viewed)view()});
addEventListener('resize',()=>{ring();if(!herd()&&!calm)getDragon();if(playing)gauge(false);more();wake()});
document.addEventListener('pointerdown',()=>{if(!ctx||ctx.state!=='running'){audio();setTimeout(music,120)}},true); // browsers allow sound after the first touch
document.addEventListener('visibilitychange',()=>{if(ctx){if(document.hidden)ctx.suspend();else ctx.resume()}if(document.hidden&&beast)beast.stop();if(!document.hidden)return wake();if(autoF&&autoF.card)skip();else if(playing&&$('result').hidden&&(lvl!==null||turning||C.way==='play'||C.way==='listen'||q&&!done)){const m=walkout();idle();if(m)say(m)}}); // a question never times out in the background
sel=nextUp();
requestAnimationFrame(()=>setTimeout(()=>{boot();wake();setTimeout(voices,500);['start','boom2','jack','lever','kyuin','stop','sel','roar','rush','chomp'].forEach((k,i)=>{try{if(helper())order(0,k,0,desk().sampleRate);else setTimeout(()=>{try{fxs[k]||forge(k)}catch(e){}},150+i*60)}catch(e){}});setTimeout(()=>{getSong();getDragon()},900)})); // the page first, the fireworks after
view();
