// Flat "door light" cartoon kit (Odd Door Studios). Everything is our own SVG; characters stand on y=0, 900 units tall.
let _id=0; const uid=p=>p+(++_id);
const hex=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16));
const mix=(a,b,k)=>{a=hex(a);b=hex(b);return '#'+a.map((v,i)=>Math.round(v+(b[i]-v)*k).toString(16).padStart(2,'0')).join('')};
const dk=(c,k=.25)=>mix(c,'#1b1440',k), lt=(c,k=.25)=>mix(c,'#fff1d0',k);
const P=(d,f,x='')=>`<path d="${d}" fill="${f}" ${x}/>`;
const S=(d,c,w,x='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const E=(x,y,a,b,f,o='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${o}/>`;
const R=(x,y,w,h,f,r=0,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${o}/>`;
const G=(t,s)=>`<g transform="${t}">${s}</g>`;
const T=(x,y,t,sz,f,o='')=>`<text x="${x}" y="${y}" font-size="${sz}" fill="${f}" ${o}>${t}</text>`;
function clip(shape,inner){const i=uid('c');return `<clipPath id="${i}"><path d="${shape}"/></clipPath><g clip-path="url(#${i})">${inner}</g>`}
// body part with a soft shadow on its left and a warm edge of light on its right
function solid(d,c,sh=26){return P(d,c)+clip(d,`<g transform="translate(${-sh*1.0},8)">`+S(d,dk(c,.3),sh*1.6,'opacity=".0"')+`</g>`+S(d,lt(c,.45),12,'transform="translate(-7,4)" opacity=".0"'))}

const HEAD='M-80,-30 C-84,-122 84,-122 80,-30 L77,22 C72,74 38,102 0,102 C-38,102 -72,74 -77,22 Z';
const HEADS={oval:HEAD,
 wide:'M-92,-26 C-94,-116 94,-116 92,-26 C100,30 92,70 62,92 C36,110 -36,110 -62,92 C-92,70 -100,30 -92,-26 Z',
 long:'M-74,-40 C-78,-128 78,-128 74,-40 L70,34 C66,80 30,120 0,120 C-30,120 -66,80 -70,34 Z'};

function face(c){
  const e=c.expr||'calm', lx=(c.look||[0,0])[0], ly=(c.look||[0,0])[1], ink='#2a1d3a', hb=c.brow||dk(c.hair,.2); let s='';
  const ex=34, ey=-8, big={shock:1.28,shout:1.05,worry:1.1}[e]||1;
  const turn=(c.turn||0)*16; let f='';
  for(const k of[-1,1]){const x=k*ex;
    f+=E(x,ey,19*big,21*big,'#fffaf0');
    f+=E(x+lx*8,ey+ly*8+1,(e=='shock'?6.5:10),(e=='shock'?7:11.5),ink)+E(x+lx*8+3.5,ey+ly*8-3,3,3.4,'#fff');
    const lid=c.blink?.97:{calm:.34,smirk:.5,shout:.28,worry:.18,shock:0,smile:.3,cold:.56}[e]??.3;
    if(lid){const h=42*big*lid, top=ey-21*big; const d=`M${x-23*big},${top-4} h${46*big} v${h} q${-23*big},${e=='smile'?-9:5} ${-46*big},0 Z`; f+=P(d,c.skinS||dk(c.skin,.1)); f+=S(`M${x-20*big},${top-4+h} q${20*big},${e=='smile'?-9:5} ${40*big},0`,ink,5)}
    else f+=S(`M${x-24},${ey-16} q24,-22 48,0`,ink,4.5);
    if(c.lash)f+=S(`M${x+k*20},${ey-10} l${k*9},-7`,ink,5);
    const b={calm:[0,0],smirk:[k>0?-10:2,k>0?-5:3],shout:[6,14],worry:[-6,-13],shock:[-20,-7],smile:[-6,-4],cold:[5,5]}[e]||[0,0];
    f+=S(`M${x-k*20},${ey-37+b[0]+b[1]*.9} Q${x},${ey-46+b[0]-b[1]*.1} ${x+k*23},${ey-35+b[0]-b[1]*.7}`,hb,c.browW||9);
    if(c.age>1)f+=S(`M${x-15},${ey+25} q15,8 30,0`,dk(c.skin,.28),3.5,'opacity=".7"');
  }
  f+=S(`M4,-2 q${c.nose||14},24 2,30 q-10,5 -16,-1`,dk(c.skin,.34),5.5);
  const tooth='#fff7ea', mo='#6b1f35';
  if(c.talk>.05){const w={shout:38,smile:31,shock:19}[e]||24,h=9+c.talk*({shout:58,smile:36,shock:46}[e]||34),y=e=='shout'?46:52,u=e=='worry'||e=='shout'?-7:5;
    const d=`M${-w},${y} q${w},${u} ${2*w},0 q${w*.1},${h} ${-w},${h} q${-w*1.1},0 ${-w},${-h}Z`;f+=P(d,mo)+clip(d,R(-w-4,y-12,2*w+8,10+Math.min(12,h*.35),tooth)+E(0,y+h+4,w*.6,h*.3,'#e2647a'))}
  else{
  if(e=='calm')f+=S('M-20,58 q20,7 40,-2',ink,5.5);
  if(e=='cold')f+=S('M-20,60 q20,-3 42,-6',ink,5.5);
  if(e=='smirk')f+=S('M-22,58 q24,13 46,-10',ink,6)+S('M22,42 q8,5 7,13',dk(c.skin,.3),4);
  if(e=='worry')f+=S('M-20,64 q20,-14 40,0',ink,5.5);
  if(e=='smile'){const d='M-32,46 q32,10 64,0 q-4,36 -32,36 q-28,0 -32,-36Z';f+=P(d,mo)+clip(d,R(-40,40,80,18,tooth)+E(0,86,20,12,'#e2647a'))}
  if(e=='shock'){const d='M-15,58 q15,-16 30,0 q7,38 -15,38 q-22,0 -15,-38Z';f+=P(d,mo)+clip(d,E(0,96,16,13,'#e2647a'))}
  if(e=='shout'){const d='M-40,46 q40,-16 80,0 q4,46 -40,48 q-44,-2 -40,-48Z';f+=P(d,mo)+clip(d,R(-44,34,88,20,tooth)+E(0,98,28,16,'#e2647a'))}
  }
  if(c.tears)for(const k of[-1,1])f+=P(`M${k*ex+k*8},${ey+18+c.tears*46} q-9,15 0,18 q9,-3 0,-18Z`,'#8fd8ff');
  if(c.tache)f+=P('M0,34 c-14,-12 -44,-4 -48,14 c16,6 36,4 48,-4 c12,8 32,10 48,4 c-4,-18 -34,-26 -48,-14Z',c.tache);
  if(c.age)f+=S('M-44,28 q-9,16 -3,30',dk(c.skin,.26),4,'opacity=".75"')+S('M44,28 q9,16 3,30',dk(c.skin,.26),4,'opacity=".75"');
  if(c.glasses){for(const k of[-1,1])f+=`<circle cx="${k*ex}" cy="${ey+2}" r="29" fill="#fff" fill-opacity=".12" stroke="${c.glasses}" stroke-width="5.5"/>`;f+=S(`M-6,${ey} q6,-6 12,0`,c.glasses,5)}
  return G(`translate(${turn},0)`,f);
}
const HAIR={
 messy:h=>[``,P('M-86,-8 C-104,-96 -66,-150 -8,-140 C18,-160 92,-142 92,-76 C94,-46 90,-24 84,-4 C80,-30 74,-46 62,-58 C44,-46 24,-60 14,-66 C4,-50 -22,-48 -34,-60 C-44,-46 -66,-52 -72,-46 C-80,-34 -82,-20 -86,-8Z',h)+S('M-46,-104 q28,-26 58,-16',lt(h,.28),7)],
 slick:h=>[``,P('M-80,-26 C-92,-112 -40,-146 20,-138 C84,-134 92,-84 82,-24 C78,-54 70,-70 54,-82 C18,-76 -34,-78 -60,-84 C-74,-66 -78,-46 -80,-26Z',h)+S('M-48,-104 C-10,-122 34,-118 62,-98',lt(h,.4),6)+S('M-52,-92 C-14,-106 30,-104 62,-86',lt(h,.25),4)],
 bald:h=>[``,P('M-95,16 C-104,-20 -98,-46 -88,-56 C-84,-34 -84,-4 -84,16Z',h)+P('M95,16 C104,-20 98,-46 88,-56 C84,-34 84,-4 84,16Z',h)+E(28,-80,20,9,'#fff','opacity=".32" transform="rotate(18 28 -80)"')],
 bun:h=>[E(0,-136,46,42,h)+P('M-92,18 C-112,-88 -66,-132 0,-132 C66,-132 112,-88 92,18Z',h),P('M-84,-6 C-92,-88 -56,-124 2,-124 C60,-124 92,-88 84,-6 C76,-50 44,-76 8,-84 C-30,-74 -74,-52 -84,-6Z',h)+S('M-40,-98 Q0,-116 44,-96',lt(h,.35),5)],
 bob:h=>[P('M-98,92 C-128,-60 -84,-140 0,-140 C84,-140 128,-60 98,92 C70,104 60,80 62,40 L-62,40 C-60,80 -70,104 -98,92Z',h),P('M-84,40 C-98,-66 -62,-126 4,-126 C66,-126 96,-66 86,40 C80,0 74,-36 54,-66 C10,-52 -48,-58 -60,-50 C-76,-24 -80,10 -84,40Z',h)+S('M-44,-100 Q0,-120 50,-92',lt(h,.3),6)],
 cap:(h,c)=>[P('M-84,30 C-94,-20 -84,-60 0,-60 C84,-60 94,-20 84,30Z',h),P('M-86,-44 C-90,-134 90,-134 86,-44 C40,-58 -40,-58 -86,-44Z',c.capC)+P('M-90,-46 C-50,-70 60,-70 104,-40 C60,-50 -40,-50 -90,-46Z',dk(c.capC,.35))+`<circle cx="0" cy="-88" r="19" fill="${lt(c.capC,.75)}"/>`],
 curls:h=>[[[-70,-40],[-82,-4],[70,-40],[82,-4],[-40,-96],[40,-96]].map(p=>E(p[0],p[1],34,34,h)).join(''),[[-62,-74],[-30,-102],[6,-108],[42,-98],[68,-68]].map(p=>E(p[0],p[1],31,29,h)).join('')+E(0,-122,30,24,h)],
};
function hand(c,kind,flip){const k=c.skin,d=dk(k,.3);
  if(kind=='point')return E(0,18,21,23,k)+S('M4,30 L10,76',k,15)+S('M-12,24 L-10,38',k,14)+S('M-14,8 L-25,22',k,13)+S('M-3,38 q6,4 11,0',d,3);
  if(kind=='hold')return E(0,20,23,24,k)+S('M-14,30 L12,34',k,15)+S('M-12,42 L12,45',k,13)+S('M-12,38 L10,40',d,2.5);
  if(kind=='open')return E(0,20,22,24,k)+[-15,-5,5,15].map((x,i)=>S(`M${x*.8},32 L${x*1.7},${[56,64,64,55][i]}`,k,12)).join('')+S(`M${flip*17},14 L${flip*36},30`,k,13);
  return E(0,20,21,24,k)+S('M-9,34 L-9,46 M1,36 L1,50 M11,34 L10,46',k,12)+S(`M${flip*15},14 L${flip*20},32`,k,12);
}
// arms: {a: shoulder angle, b: elbow angle} in degrees, 0 = hanging down, positive = away from the body
function arm(c,side,A,layer){
  const r=Math.PI/180,sx=side*(c.sh||92),sy=-628,L1=132,L2=118;
  const a=A.a*r*side,b=(A.a+A.b)*r*side;
  const x1=sx+Math.sin(a)*L1,y1=sy+Math.cos(a)*L1,x2=x1+Math.sin(b)*L2,y2=y1+Math.cos(b)*L2;
  const col=c.sleeve||c.top,w=c.armW||56; let s='';
  const pth=`M${sx},${sy} L${x1},${y1} L${x2},${y2}`;
  const hnd=G(`translate(${x2},${y2}) rotate(${-(A.a+A.b)*side}) scale(${c.handS||1.12})`,(A.back||'')+hand(c,A.hand||'rest',-side)+(A.prop||''));
  if(c.short){s+=S(pth,c.skin,w*.72)+S(`M${sx},${sy} L${sx+(x1-sx)*.6},${sy+(y1-sy)*.6}`,col,w)}
  else s+=S(pth,dk(col,.16),w)+S(pth,col,w-15,'transform="translate(5,-3)"')+S(`M${x2-Math.sin(b)*12},${y2-Math.cos(b)*12} L${x2},${y2}`,c.cuff||dk(col,.35),w*.94,'stroke-linecap="butt"');
  return (A.hand=='hold'?hnd+s:s+hnd);
}
function person(c){
  const W=c.sh||92,bl=c.belly||0; let s='';
  const [hb,hf]=HAIR[c.hs](c.hair,c);
  // legs
  const leg=(k)=>{const d=`M${k<0?-62:-4},-372 H${k<0?4:62} L${k*44+28},-30 H${k*44-28}Z`;return `<g transform="rotate(${(c.walk?Math.sin(c.walk)*k*17:0).toFixed(2)},${k*30},-372)">`+P(d,k<0?dk(c.pants,.2):c.pants)+P(`M${k*44-34},0 C${k*44-38},-40 ${k*44+30},-44 ${k*44+34},-22 C${k*44+56+(k<0?-10:0)},-18 ${k*44+52},0 ${k*44+48},0Z`,c.shoe)+'</g>'};
  s+=E(0,0,150,20,'#0c0a24','opacity=".35"');
  if(!c.coat)s+=leg(-1)+leg(1);
  else s+=[-1,1].map(k=>R(k*34-17,-190,34,170,c.pants)+P(`M${k*36-26},0 C${k*36-26},-34 ${k*36+20},-36 ${k*36+28},-18 L${k*40+36},0Z`,c.shoe)).join('');
  // torso
  const hip=c.coat?-170:-345, hw=c.coat?W*1.18:W*.82+bl*.7;
  const t=`M-34,-668 C${-W*.7},-662 ${-W-22},-650 ${-W-24},-606 C${-W-14-bl},-520 ${-hw-bl*.5},-450 ${-hw},${hip} Q0,${hip+18} ${hw},${hip} C${hw+bl*.5},-450 ${W+14+bl},-520 ${W+24},-606 C${W+22},-650 ${W*.7},-662 34,-668Z`;
  const arms=c.arms||{}; const AL=arm(c,-1,arms.l||{a:8,b:-6}),AR=arm(c,1,arms.r||{a:8,b:-6});
  if((arms.l||{}).behind)s+=AL; if((arms.r||{}).behind)s+=AR;
  s+=P(t,c.top)+clip(t,P(`M-240,-700 L${-W*.35},-700 C${-W*.2},-560 ${-W*.5},-420 ${-W*.3},-100 L-240,-100Z`,dk(c.top,.3),'opacity=".55"')+(c.chest?c.chest(c):'')+(c.rim===0?'':S(t,'#ffd48a',11,'transform="translate(-3,0)" opacity=".55" stroke-dasharray="0 2000"')));
  s+=R(-27,-700,54,62,dk(c.skin,.22),20)+(c.collar?c.collar(c):'');
  // head
  const hd=HEADS[c.head||'oval'], tilt=c.tilt||0; let h=hb;
  for(const k of[-1,1])h+=E(k*(c.head=='wide'?96:82),0,16,23,dk(c.skin,k<0?.2:.08))+(c.ear?`<circle cx="${k*84}" cy="27" r="7" fill="${c.ear}"/>`:'');
  h+=P(hd,c.skin)+clip(hd,P('M-130,-140 L-46,-140 C-70,-40 -66,50 -10,112 L-130,140Z',dk(c.skin,.24),'opacity=".5"')+E(-50,42,20,12,'#ff6b5e','opacity=".22"')+E(54,42,20,12,'#ff6b5e','opacity=".22"'));
  h+=face(c)+hf+(c.hat||'');
  s+=G(`translate(${c.hx||0},-776) rotate(${tilt})`,h);
  if(!(arms.l||{}).behind)s+=AL; if(!(arms.r||{}).behind)s+=AR;
  return s;
}
const bill=(n,c='#8fd18b')=>G('translate(0,38)',R(-62,-29,124,58,c,5)+R(-55,-22,110,44,'none',3,`stroke="${dk(c,.45)}" stroke-width="3"`)+`<circle r="17" fill="${lt(c,.5)}"/>`+T(0,8,n,23,dk(c,.7),'text-anchor="middle" font-weight="900" font-family="Montserrat"'));
const star=(x,y,r,c='#ffe6a3')=>P(`M${x},${y-r} Q${x},${y} ${x+r},${y} Q${x},${y} ${x},${y+r} Q${x},${y} ${x-r},${y} Q${x},${y} ${x},${y-r}Z`,c);
// cast
const hood=c=>P('M-62,-676 C-50,-610 50,-610 62,-676 C74,-650 60,-588 0,-584 C-60,-588 -74,-650 -62,-676Z',dk(c.top,.28))+S('M-22,-600 L-26,-530 M22,-600 L26,-536',lt(c.top,.75),5);
const suit=tie=>c=>P('M-34,-672 L0,-470 L34,-672Z','#fbf3e6')+P('M-9,-640 L9,-640 L15,-505 L0,-478 L-15,-505Z',tie)+P('M-36,-674 L-62,-600 L-4,-462 L0,-480Z',lt(c.top,.14))+P('M36,-674 L62,-600 L4,-462 L0,-480Z',lt(c.top,.2));
const CAST={
 eli:{skin:'#e9b48c',hair:'#3a2433',hs:'messy',top:'#f08a3c',pants:'#34456f',shoe:'#f4efe6',collar:hood,chest:c=>P('M-70,-440 h140 l14,70 h-168Z',dk(c.top,.16))+S('M0,-590 V-340',dk(c.top,.3),4),expr:'calm',nose:13},
 ruth:{skin:'#e9b48c',hair:'#b9a9a6',brow:'#8d7b7c',hs:'bun',top:'#3f8f86',pants:'#54436b',shoe:'#7a4b3a',sh:84,age:1,ear:'#ffcf6b',lash:1,expr:'smile',
   chest:c=>P('M-46,-600 L46,-600 L72,-340 L-72,-340Z','#f6e3c5')+R(-38,-470,76,56,'#ecd2a6',8),collar:c=>S('M-40,-664 Q0,-620 40,-664',lt(c.top,.4),12)},
 grant:{skin:'#d99a7c',hair:'#7d7480',hs:'bald',head:'wide',top:'#7f8350',pants:'#4a4636',shoe:'#2c2236',belly:46,sh:104,tache:'#6b616e',age:2,expr:'cold',browW:12,nose:22,
   chest:c=>S('M0,-650 V-340',dk(c.top,.3),4)+[-590,-520,-450,-385].map(y=>`<circle cx="0" cy="${y}" r="7" fill="${lt(c.top,.6)}"/>`).join('')+[-50,50].map(x=>S(`M${x*1.05},-668 L${x*1.2},-340`,'#c8553d',15)).join(''),collar:c=>P('M-42,-676 L0,-630 L-44,-606Z',lt(c.top,.3))+P('M42,-676 L0,-630 L44,-606Z',lt(c.top,.35))},
 chase:{skin:'#e6b08a',hair:'#2b2230',hs:'slick',head:'long',top:'#6b4fc9',pants:'#43328a',shoe:'#3a2030',cuff:'#fbf3e6',collar:suit('#ffc14d'),expr:'smirk',nose:18,chest:c=>P('M52,-566 l34,-4 l-2,16 l-32,4Z','#8df0b0')},
 dev:{skin:'#8f5a3c',hair:'#241a26',hs:'cap',capC:'#2aa198',top:'#2aa198',sleeve:'#f3ead9',pants:'#3b3b5c',shoe:'#efe6d8',expr:'calm',nose:16,chest:c=>P('M-60,-668 L60,-668 L74,-340 L-74,-340Z',c.top)+R(28,-580,52,26,'#fff7ea',4)+S('M34,-567 h38',dk(c.top,.3),5),collar:c=>S('M-36,-668 Q0,-628 36,-668','#f3ead9',14)},
 boss:{skin:'#c9876a',hair:'#4a3a34',hs:'curls',head:'wide',top:'#d9dde6',sleeve:'#5b6a8c',pants:'#39415e',shoe:'#3b2a26',belly:34,sh:106,expr:'shout',nose:20,browW:12,chest:c=>P('M-130,-668 L-34,-668 L-14,-340 L-160,-340Z','#ffb02e')+P('M130,-668 L34,-668 L14,-340 L160,-340Z','#ffb02e')+R(-170,-500,340,24,'#fff6c8'),collar:c=>P('M-40,-676 L0,-632 L-42,-608Z','#fff')+P('M40,-676 L0,-632 L42,-608Z','#fff')},
 tess:{skin:'#f0c09c',hair:'#b5452f',hs:'bob',top:'#ffd166',pants:'#8a3b52',shoe:'#fff3e0',sh:82,lash:1,ear:'#8df0b0',expr:'smile',nose:12,chest:c=>P('M-46,-590 L46,-590 L74,-340 L-74,-340Z','#fff7ea')+R(24,-570,44,22,'#c2263b',4),collar:c=>P('M-40,-672 L0,-628 L-50,-604Z','#fff7ea')+P('M40,-672 L0,-628 L50,-604Z','#fff7ea')},
 vera:{skin:'#c98f6b',hair:'#1f1830',hs:'bob',top:'#c2263b',coat:1,pants:'#2a2036',shoe:'#1c1528',sh:84,lash:1,ear:'#ffd166',expr:'cold',nose:13,
   chest:c=>S('M6,-600 L2,-160',dk(c.top,.35),5)+[-560,-500,-380,-310].map(y=>`<circle cx="26" cy="${y}" r="8" fill="#ffd166"/>`).join('')+P('M-160,-458 h320 v34 h-320Z',dk(c.top,.35))+R(-22,-464,44,46,'none',6,'stroke="#ffd166" stroke-width="7"'),
   collar:c=>P('M-34,-690 L-84,-650 L-46,-566 L0,-610Z',lt(c.top,.1))+P('M34,-690 L84,-650 L46,-566 L0,-610Z',lt(c.top,.18))},
};
const who=(n,o={})=>person({...CAST[n],...o});
const at=(x,y,s,n,o)=>G(`translate(${x},${y}) scale(${s})`,who(n,o));
