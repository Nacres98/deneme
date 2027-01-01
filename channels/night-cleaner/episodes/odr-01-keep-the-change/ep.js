// Episode 1 "Keep the Change": draw(T) returns the whole frame as SVG.
(()=>{
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), eo=x=>1-Math.pow(1-cl(x),3), io=x=>{x=cl(x);return x*x*(3-2*x)}, back=x=>{x=cl(x);return 1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
const ev=TL.ev; let T=0,SC=null;
const Ls=k=>TL.lines.find(l=>l.sc==SC.n&&l.k==k), a_=k=>Ls(k).a, b_=k=>Ls(k).b, fr=(k,x)=>a_(k)+(b_(k)-a_(k))*x;   // fr: a fraction of the way through a line
function talk(w){for(const l of TL.lines)if(l.sc==SC.n&&l.w==w&&T>=l.a&&T<l.b)return l.e[Math.floor((T-l.a)*30)]||0;return 0}
const num=(p,q,k)=>p+(q-p)*k, arm2=(p,q,k)=>({...q,a:num(p.a,q.a,k),b:num(p.b,q.b,k)});
const D={expr:'calm',turn:0,look:[0,0],tilt:0,arms:{l:{a:8,b:-6},r:{a:8,b:-6}},dx:0,dy:0};
function pose(ps){let i=0;while(i+1<ps.length&&T>=ps[i+1][0])i++;const full=j=>{let o={...D};for(let q=0;q<=j;q++){const n=ps[q][1];o={...o,...n,arms:{...o.arms,...(n.arms||{})}}}return o};
  const c=full(i);if(!i)return c;const p=full(i-1),k=back((T-ps[i][0])/.3);
  return {...c,turn:num(p.turn,c.turn,k),tilt:num(p.tilt,c.tilt,k),look:[num(p.look[0],c.look[0],k),num(p.look[1],c.look[1],k)],dx:num(p.dx,c.dx,eo((T-ps[i][0])/.45)),dy:num(p.dy,c.dy,eo((T-ps[i][0])/.45)),arms:{l:arm2(p.arms.l,c.arms.l,k),r:arm2(p.arms.r,c.arms.r,k)}}}
function act(n,x,y,s,ps,ex={}){const c=pose(ps),h=n.length*1.7+x*.01,tk=ex.mute?0:talk(ex.voice||n),bl=((T*1.0+h)%3.4)<.11&&c.expr!='shock';
  const br=Math.sin(T*2.1+h);const sh=c.shake?Math.sin(T*60)*c.shake:0;
  c.arms={l:{...c.arms.l,a:c.arms.l.a+br*1.3+tk*3,b:c.arms.l.b+br*1.5+tk*4},r:{...c.arms.r,a:c.arms.r.a-br*1.3+tk*3,b:c.arms.r.b-br*1.5+tk*4}};
  return at(x+c.dx+sh,y+c.dy,s,n,{...ex,...c,tilt:c.tilt+br*.9+(tk?Math.sin(T*9+h)*2.2*tk:0),hx:tk*2,talk:tk,blink:bl})}
// camera: [[start,cx,cy,z0,z1],...]
function cam(shots,w){let i=0;while(i+1<shots.length&&T>=shots[i+1][0])i++;const s=shots[i],e=i+1<shots.length?shots[i+1][0]:SC.b,k=cl((T-s[0])/Math.max(.1,e-s[0]));const z=num(s[3],s[4],k),hx=540/z,hy=960/z;
  let sx=0,sy=0;if(s[5]&&T-s[0]<.35){sx=Math.sin(T*70)*s[5]*(1-(T-s[0])/.35);sy=Math.cos(T*83)*s[5]*(1-(T-s[0])/.35)}
  const cx=cl(s[1],hx,1080-hx)+sx,cy=cl(s[2],hy,1920-hy)+sy;return G(`translate(540,960) scale(${z}) translate(${-cx},${-cy})`,w)}
const V=(t,y,s,f='#14102e',o='')=>T_(540,y,t,s,f,M+' '+o), T_=(x,y,t,s,f,o)=>`<text x="${x}" y="${y}" font-size="${s}" fill="${f}" ${o}>${t}</text>`;
const money=v=>'$'+v.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g,',');
// props
const coin=(s=1)=>G(`translate(0,40) scale(${s})`,'<circle r="26" fill="#d8893a"/><circle r="20" fill="#f4b45f"/>'+T_(0,10,'1¢',24,'#8a4a1c',M));
const coinV=(v,c1,c2)=>'<circle r="27" fill="'+c1+'"/><circle r="21" fill="'+c2+'"/>'+T_(0,8,v,20,'#4b4660',M);
const sandwich=G('translate(0,42) rotate(90)',P('M-58,24 L58,24 L0,-50Z','#f3c98b')+P('M-50,24 L50,24 L44,38 H-44Z','#7cc47f')+P('M-46,36 h92 l-6,16 h-80Z','#e8735a')+P('M-52,52 h104 v14 h-104Z','#f3c98b'));
const parcel=(s=1)=>G(`scale(${s})`,R(-100,-80,200,160,'#c98f52',8)+R(-100,-80,200,40,'#b87c40',8)+R(-22,-80,44,160,'#e8c48c')+R(40,20,46,36,'#fff7ea',4)+S('M48,32 h30 M48,42 h20','#7a5a3a',4));
const phone=G('translate(0,26)',R(-28,-50,56,100,'#14102e',10)+R(-22,-42,44,82,'#8df0b0',5));
const pad=G('translate(0,38) rotate(90)',R(-34,-44,68,88,'#fff7ea',5)+S('M-22,-22 h44 M-22,-6 h44 M-22,10 h30','#7a86ac',5));
const keys=G('translate(0,40)','<circle r="17" fill="none" stroke="#ffd166" stroke-width="7"/>'+S('M0,16 V58 M0,46 h12 M0,56 h10','#ffd166',7)+R(8,10,22,30,'#c2263b',5));
const fan=(...b)=>b.map((v,i)=>G(`translate(${(i-.5)*16},${10+i*4}) rotate(${-70-i*22}) scale(1.2)`,bill(v,i%2?'#8fd18b':'#7cc47f'))).join('');
const umb=G('rotate(6)',S('M0,0 V210 q0,26 24,22','#5a4a6e',9)+P('M-26,14 L0,-10 L26,14 L12,170 H-12Z','#3f6fb0'));
const rain=(x,y,w,h,n=34,o=.5)=>{let s='';for(let i=0;i<n;i++){const u=(i*.618)%1,v=((i*.371+T*(1.5+(i%5)*.12))%1);s+=`M${x+u*w},${y+v*h} l-7,34 `}return `<clipPath id="rc${++_id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath><g clip-path="url(#rc${_id})">${S(s,'#bfe0ff',4,`opacity="${o}"`)}</g>`};
const staff=(x,y,s,o,c)=>at(x,y,s,'chase',{top:c,pants:dk(c,.4),turn:.4,...o});
const bow=k=>({tilt:k*16});
// ---------- scenes
function dealer(hook){const k=a_('h1'),z=b_('h1'),h=a_('h2'),g=b_('h2'); const after=!hook&&T>ev.pay4;
  const gasp=T>g?'shock':'calm'; const w=showroom()+
   [[420,'#3f8f86',{hs:'bob',lash:1}],[985,'#b0506e',{hs:'curls',hair:'#4a2a1c',skin:'#a86f4c'}]].map(([x,c,o],i)=>staff(x,1225,.62,{...o,expr:after?'smile':gasp,turn:i?-.6:.5,tilt:after?(i?-1:1)*10*eo((T-a_('c4'))/.4):0,arms:after?{l:{a:20,b:-80},r:{a:20,b:-80}}:undefined},c)).join('')+
   G('translate(590,1090) scale(1.02)',car())+tag(560,690+Math.sin(T*1.6)*5,'$30',1.5,-6+Math.sin(T*1.3)*1.5);
  const P1={expr:'shout',turn:.7,look:[.9,.1],tilt:-5,arms:{r:{a:128,b:26,hand:'point'},l:{a:34,b:-96}}};
  const cp=[...(hook?[[0,P1]]:[[0,{expr:'cold',turn:.7,look:[.9,.2],arms:{l:{a:44,b:-92},r:{a:44,b:-92}}}],[a_('c1'),{expr:'smirk',arms:{r:{a:70,b:70,hand:'open'}}}],[k-.15,P1]]),
   [fr('h1',.55),{expr:'shout',tilt:3,arms:{r:{a:60,b:64,hand:'point'}}}],[fr('h2',.5),{expr:'shock',tilt:-7,shake:0,arms:{r:{a:40,b:60,hand:'open'},l:{a:40,b:60,hand:'open'}}}],[g,{expr:'shock',shake:3,tilt:-9}]];
  if(!hook)cp.push([a_('c3')-.1,{expr:'shout',shake:0,tilt:-8,arms:{r:{a:58,b:60,hand:'point'},l:{a:34,b:-96}}}],[a_('c4')-.3,{expr:'shock',tilt:4,arms:{r:{a:20,b:110,hand:'open'},l:{a:10,b:-10}}}],[a_('c5')-.1,{expr:'smile',tilt:-6,dx:30,arms:{r:{a:50,b:70,hand:'open'},l:{a:50,b:70,hand:'open'}}}],[b_('c5'),{expr:'worry',tilt:6}],[b_('c6'),{expr:'smile',tilt:12,dy:20,arms:{l:{a:20,b:-80},r:{a:52,b:40,hand:'hold',back:keys}}}]);
  const off=hook?0:num(420,0,eo((T-SC.a)/.9)), bills={a:52,b:50,hand:'hold',back:fan('20','20')};
  const ep=[[0,{expr:'calm',turn:-.8,look:[-.9,0],tilt:2,arms:{l:{a:8,b:-6},r:{a:6,b:-10}}}],[z-.5,{expr:'cold'}],[h-.05,{expr:'smirk',tilt:4,arms:{l:bills}}]];
  if(!hook)ep.push([ev.fake,{expr:'calm',arms:{l:{a:14,b:-20}}}],[a_('c6')-.1,{expr:'smile',tilt:-3,arms:{l:{a:50,b:60,hand:'open'}}}],[b_('c6')+.35,{arms:{l:{a:40,b:70,hand:'hold',back:keys}}}]);
  const body=w+act('chase',235,1760,1.14,cp)+act('eli',850+off,1800,1.14,ep,{walk:off>4?T*11:0});
  if(!hook&&T>=ev.fake&&T<a_('c4')-.12)return machine((T-ev.fake)/(a_('c4')-.12-ev.fake));
  const S0=hook?[[0,540,960,1,1.05]]:[[0,540,960,1,1.04],[a_('c1'),330,1060,1.34,1.4],[a_('c2'),760,1080,1.4,1.46],[k,540,960,1,1.05]];
  S0.push([h,760,1090,1.42,1.5],[g+.02,330,1010,1.5,1.66,14]);
  if(!hook)S0.push([a_('c3'),330,1060,1.3,1.4],[a_('c4')-.12,330,1010,1.5,1.62],[a_('c5'),540,960,1.02,1.06],[a_('c6'),760,1090,1.4,1.45],[b_('c6')+.2,540,960,1.02,1.05]);
  return cam(S0,body)}
function machine(k){const sl=eo(k/.35),ok=k>.62;let s=showroom()+R(0,0,1080,1920,'#120d30',0,'opacity=".45"')+R(-20,1230,1120,700,'#8c5a3c')+R(-20,1216,1120,40,'#c98f52');
  s+=G(`translate(540,${700+sl*300})`,G('scale(2.7)',R(-62,-29,124,58,'#8fd18b',5)+'<circle r="17" fill="#d8f5c8"/>'+T_(0,8,'20',23,'#274a2c',M)));
  if(ok)s+=E(540,1110,420,260,'url(#glow)',`opacity="${.7*(1-eo((k-.62)/.38))+.15}"`);
  s+=R(270,1000,540,250,'#39415e',28)+R(310,980,460,44,'#1d2140',14)+R(330,1060,420,110,'#0c0f24',14)+T_(540,1138,ok?'REAL':(Math.floor(k*14)%2?'· · ·':'· ·'),80,ok?'#8df0b0':'#ffb02e',M)+`<circle cx="700" cy="1208" r="16" fill="${ok?'#8df0b0':'#c2263b'}"/>`;
  return cam([[0,540,1000,1.12,1.25]],s)}
function title(){const t=T-SC.a;let s=R(0,0,1080,1920,'url(#night)');const op=io((t-.55)/.4);s+=E(540,760,620,620,'url(#glow)',`opacity="${.15+.5*op}"`);
  for(let i=0;i<14;i++)s+=P('M0,0 L1500,-44 V44Z','#ffdf9a',`opacity="${.08*op}" transform="translate(540,740) rotate(${i*360/14+6+t*9})"`);
  s+=P('M420,1010 L690,1010 L1010,1920 H110Z','url(#beam)',`opacity="${.6*op}"`);
  const sp=eo(t/.55),sx=Math.cos((1-sp)*Math.PI*4);s+=G(`translate(540,${700}) scale(${sx*(.35+.67*sp)},${.35+.67*sp}) rotate(-4)`,door(146-94*op));
  [[170,420,-24,'1'],[900,470,20,'20'],[140,900,14,'5'],[945,880,-16,'1'],[940,210,-8,'5']].forEach(([x,y,r,n],i)=>{const k=eo((t-.6-i*.04)/.5);if(k>0)s+=G(`translate(${540+(x-540)*k},${740+(y-740)*k+Math.sin(t*3+i)*8}) rotate(${r+t*14*(i%2?1:-1)}) scale(${1.05*k})`,bill(n,'#7cc47f'))});
  const pop=(d,y,q)=>{const k=back((t-d)/.25);return t<d?'':G(`translate(540,${y}) scale(${Math.max(.01,k)}) translate(-540,${-y})`,q)};
  s+=T_(540,300,'ODD DOOR STUDIOS',44,'#ffdf9a',M+` letter-spacing="8" opacity="${op}"`);
  s+=pop(.62,1160,T_(540,1215,'ONE DOLLAR',172,'#14102e',SH+' transform="translate(6,8)"')+T_(540,1215,'ONE DOLLAR',172,'#fff3d6',SH))+pop(.78,1330,T_(540,1400,'RICH',210,'#14102e',SH+' letter-spacing="26" transform="translate(6,8)"')+T_(540,1400,'RICH',210,'url(#gold)',SH+' letter-spacing="26"'));
  s+=pop(.98,1483,R(330,1450,420,66,'#c2263b',33)+T_(540,1498,'EPISODE 1',42,'#fff8ea',M+' letter-spacing="4"'))+pop(1.08,1570,T_(540,1585,'Keep the Change',52,'#fff8ea',M));
  return cam([[0,540,960,1,1.04]],s+R(0,0,1080,1920,'url(#vig)'))}
const ptag=(x,y,a,b)=>{const k=cl((T-ev.flip-.75)/.35),sy=Math.abs(Math.cos(k*Math.PI));return G(`translate(${x},${y}) scale(1,${Math.max(.04,sy)})`,R(-78,-30,156,60,k>.5?'#8df0b0':'#fff3d6',8)+T_(0,15,k>.5?b:a,40,'#14102e',M))};
function store(){const f=ev.flip,fl=T>f&&T<f+1.25, dark=fl&&Math.sin((T-f)*37)>.1;let s=R(0,0,1080,1920,'#2a2358')+R(0,0,1080,1180,'#3a2f73');
  s+=R(640,300,380,520,'#171238',12)+R(656,316,348,488,'url(#night)')+E(920,420,44,44,'#ffe7ae')+R(656,640,130,164,'#1d1b4a')+R(800,580,110,224,'#232057')+[0,1,2,3].map(i=>R(820+i%2*40,610+(i>1)*60,20,28,'#ffd48a',3)).join('');
  for(const[y,sd]of[[470,1],[640,4],[810,2],[980,5]])s+=shelf(60,y,9,sd);
  s+=ptag(170,520,'$2.00','5 / 1¢')+ptag(170,690,'$6.00','2 / 1¢')+ptag(170,860,'$9.00','1¢');
  const q=T<f?0:eo((T-f)/1.0);s+=`<circle cx="880" cy="196" r="96" fill="#14102e"/><circle cx="880" cy="196" r="82" fill="#fff3d6"/>`+G('translate(880,196)',G(`rotate(${num(-12,720,q)})`,S('M0,0 V-60','#14102e',9))+G(`rotate(${num(-3,0,q)})`,S('M0,0 V-42','#c2263b',11))+[0,90,180,270].map(a=>G(`rotate(${a})`,R(-4,-76,8,14,'#14102e',3))).join(''));
  s+=(dark?'':P('M330,90 h420 L1000,1300 H80Z','url(#beam)','opacity=".38"'))+R(310,70,460,34,'#171238',10)+R(326,98,428,14,dark?'#4a4470':'#fff6d8',7);
  s+=act('dev',390,1700,1.16,[[0,{expr:'cold',turn:.5,look:[.8,.1],arms:{l:{a:24,b:-30},r:{a:24,b:-30}}}],[f+.1,{expr:'worry',look:[0,-1],tilt:-5}],[a_('s4')-.15,{expr:'calm',look:[.8,.1],tilt:2}],[a_('s6')-.25,{expr:'shock',look:[.8,.5],tilt:-5,arms:{r:{a:62,b:104,hand:'open'},l:{a:62,b:104,hand:'open'}}}],[fr('s6',0.35),{expr:'shout',tilt:5,arms:{r:{a:50,b:92,hand:'open'},l:{a:60,b:106,hand:'open'}}}],[fr('s7',0.37),{expr:'shock',tilt:0}],[a_('s8')-.15,{expr:'smile',tilt:9,tears:.001+((T*.9)%1),arms:{r:{a:16,b:-118,hand:'rest'},l:{a:16,b:-118,hand:'rest'}}}]]);
  s+=R(-20,1330,1120,600,'#8c3f5e')+R(-20,1316,1120,44,'#f2a65a',8)+R(-20,1360,1120,20,'#5f2747')+[0,1,2,3,4].map(i=>R(40+i*210,1420,170,420,'#7a3352',14)).join('');
  const dsp=T<a_('s2')?'—':T<a_('s3')?'$6.00':T<a_('s4')?'$2.00':'$0.01';
  s+=G('translate(560,1318)',R(-118,-150,236,150,'#232a55',16)+R(-96,-210,192,74,'#14102e',10)+T_(0,-155,dsp,54,'#8df0b0',M)+[0,1,2,3,4,5].map(i=>R(-86+(i%3)*62,-118+(i>2)*48,46,34,'#56608a',7)).join(''));
  if(T>fr('s3',0.25))s+=G('translate(180,1318)',P('M-34,0 V-112 Q-34,-136 -14,-146 V-176 H14 V-146 Q34,-136 34,-112 V0Z','#8fd0ea')+R(-34,-96,68,46,'#2f5fc4')+R(-17,-192,34,22,'#e23e57',5));
  const one={a:46,b:66,hand:'hold',back:G('translate(0,12) rotate(-90) scale(1.25)',bill('1'))};
  s+=act('eli',880,1800,1.16,[[0,{expr:'calm',turn:-.8,look:[-.9,.1],tilt:3,arms:{l:{a:42,b:80,hand:'hold',back:sandwich},r:{a:6,b:-10}}}],[a_('s3')-.05,{expr:'worry',tilt:8,look:[-.5,.8]}],[fr('s3',0.27),{arms:{l:{a:20,b:20,hand:'open'}}}],[f+.1,{expr:'shock',look:[-.2,-1],tilt:-6}],[a_('s5')-.1,{expr:'worry',look:[-.9,0],tilt:5}],[fr('s5',0.39),{arms:{l:one}}],[a_('s6')+.2,{expr:'shock',tilt:9,dx:26}],[a_('s7')-.2,{expr:'worry',tilt:-4,dx:0}],[ev.pay1,{expr:'smile',arms:{l:{a:40,b:50,hand:'open'}}}]]);
  if(dark)s+=R(0,0,1080,1920,'#0a0826',0,'opacity=".62"');
  if(T>f+.95&&T<f+1.5){const k=(T-f-.95)/.55;s+=`<circle cx="880" cy="196" r="${100+k*1500}" fill="none" stroke="#ffe7ae" stroke-width="${44*(1-k)}" opacity="${1-k}"/>`}
  const sh=[[0,540,960,1,1.05],[a_('s1'),540,1010,1.2,1.25],[a_('s3'),800,1090,1.42,1.5],[f,800,400,1.5,1.75],[f+.78,300,690,1.9,1.98],[a_('s4')-.1,540,1000,1.12,1.18],[a_('s5'),800,1100,1.38,1.44],[a_('s6')-.05,390,1060,1.5,1.62,16],[fr('s6',0.35),540,1000,1.1,1.16],[a_('s7'),800,1100,1.36,1.42],[a_('s8')-.15,400,1050,1.46,1.56]];
  return cam(sh,s+R(0,0,1080,1920,'url(#vig)'))}
function hall(){const o=eo((T-ev.door)/.28);let s=R(0,0,1080,1920,'#3c5a63')+R(0,0,1080,1100,'#5f8f8a')+[...Array(9)].map((_,i)=>R(i*126+30,0,46,1100,'#6c9d96')).join('')+R(0,1100,1080,470,'#33474f')+R(0,1086,1080,26,'#e9c58f')+R(0,1560,1080,360,'#8a4f4a')+R(0,1556,1080,14,'#2a2f3f')+P('M0,1700 H1080 V1760 H0Z','#a5635a');
  s+=R(60,420,270,360,'#22313f',10)+R(76,436,238,328,'#ffd9a0')+R(188,436,14,328,'#22313f')+P('M76,764 L-60,1560 H520 L314,764Z','url(#beam)','opacity=".4"');
  s+=R(600,540,410,1030,'#2c2440',8)+R(630,570,350,1000,'#f0b467')+R(630,570,350,620,'#f7cf8c')+R(690,720,130,170,'#8a5a8c',6)+R(704,734,102,142,'#ffe7ae')+R(630,1480,350,90,'#c47f45');
  const bob=i=>Math.max(0,Math.sin((T-SC.a)*15));const pound=T<fr('g1',0.36);
  const pay={a:52,b:54,hand:'hold',back:fan('20','5')};
  const out=T>a_('g6')-.45,EL=o>0?act('eli',830,1700,1.1,[[0,{expr:'worry',turn:-.8,look:[-.9,0],tilt:5}],[fr('g2',0.58),{expr:'shock',tilt:-4}],[fr('g3',0.23),{expr:'calm',tilt:0}],[a_('g4'),{expr:'calm',tilt:6,arms:{l:{a:22,b:-120,hand:'rest'}}}],[fr('g5',0.35),{expr:'smirk',arms:{l:{a:8,b:-6}}}]].concat([[a_('g6')-.45,{dx:-10,dy:60}],[a_('g6')-.3,{expr:'smirk',tilt:3,arms:{l:pay}}],[ev.pay2+.05,{expr:'smile',arms:{l:{a:24,b:30,hand:'open'}}}]])):'';if(!out)s+=clip('M560,540 H1010 V1900 H560Z',EL);
  const dw=350*(1-o*.86);s+=R(630,570,dw,1000,o>.3?'#7a3352':'#a34862',6)+(dw>200?R(662,620,dw-64,370,'#8c3f5e',8)+R(662,1060,dw-64,440,'#8c3f5e',8)+T_(805,700,'4B',74,'#ffd166',M)+`<circle cx="${630+dw-34}" cy="1040" r="17" fill="#ffd166"/>`:'');
  const hips={l:{a:44,b:-92},r:{a:44,b:-92}};
  s+=act('grant',330,1790,1.16,[[0,{expr:'shout',turn:.7,look:[.9,0],tilt:4,arms:{r:{a:96+bob()*16,b:18+bob()*18,hand:'hold'},l:{a:44,b:-92}}}],[fr('g1',0.36),{expr:'shout',tilt:-4,arms:{r:{a:60,b:60,hand:'point'}}}],[b_('g1')+.1,{expr:'cold',arms:hips}],[a_('g3'),{expr:'shout',tilt:5,arms:{r:{a:54,b:58,hand:'point'}}}],[b_('g3'),{expr:'cold',arms:hips}],[a_('g5')-.1,{expr:'smile',tilt:-12,arms:{l:{a:30,b:-100},r:{a:30,b:-100}}}],[b_('g5')+.1,{expr:'smirk',tilt:0,arms:hips}],[ev.pay2,{expr:'shock',tilt:-6,arms:{r:{...pay,a:40,b:70},l:{a:10,b:-10}}}],[a_('g7')-.1,{expr:'worry',tilt:16,dy:26,look:[.6,.5]}]]);if(out)s+=EL;
  return cam([[0,540,960,1.02,1.1],[b_('g1')+.05,760,1020,1.34,1.4],[a_('g3'),370,1020,1.36,1.44],[a_('g4'),760,1040,1.34,1.4],[a_('g5')-.05,540,990,1.08,1.16],[a_('g6')-.3,760,1060,1.4,1.5],[ev.pay2+.05,370,1030,1.46,1.56]],s+R(0,0,1080,1920,'url(#vig)'))}
function street(){const x=num(-160,420,cl((T-SC.a)/1.15)),wk=x<418;let s=R(0,0,1080,1920,'#8fc3dc')+R(0,0,1080,500,'#a9d4ea')+[[200,260,1],[700,180,1.3],[980,330,.8]].map(([a,b,k])=>G(`translate(${a+T*3-60},${b}) scale(${k})`,E(0,0,90,30,'#e9f4f6')+E(-36,-20,46,34,'#e9f4f6')+E(30,-26,52,40,'#e9f4f6'))).join('');
  for(const[a,w,h,c]of[[0,170,520,'#7d9fc0'],[160,140,660,'#6b8db3'],[300,170,440,'#86a8c6']]){s+=R(a,1290-h,w,h,c);for(let i=0;i<h/80-1;i++)for(let j=0;j<w/46-1;j++)s+=R(a+18+j*44,1290-h+26+i*78,22,38,'#d8ecf4',3)}
  s+=E(760,1310,520,120,'#6fae72')+P('M560,1290 V950 H980 V1290Z','#f6e3c5')+P('M520,960 L770,770 L1020,960Z','#b0506e')+R(880,790,50,110,'#8a3b52')+R(720,1110,100,180,'#3f8f86',6)+R(600,1010,96,100,'#8fd0ea',4)+R(850,1010,96,100,'#8fd0ea',4)+`<circle cx="802" cy="1205" r="7" fill="#ffd166"/>`;
  s+=R(0,1290,1080,90,'#7fbb7c')+R(0,1360,1080,560,'#b9b4c4')+R(0,1356,1080,16,'#8f8aa2')+[1,2,3,4].map(i=>S(`M${i*240-60},1372 L${i*300-250},1920`,'#a29cb2',5)).join('');
  s+=R(812,1130,18,300,'#5a4a6e')+G('translate(820,1040)',R(-190,-120,380,230,'#14102e',14,'opacity=".25" transform="translate(8,10)"')+R(-190,-120,380,230,'#c2263b',14)+T_(0,-58,'HOUSE FOR SALE',38,'#fff8ea',M)+R(-165,-36,330,122,'#fff3d6',8)+T_(0,62,'$400',112,'#14102e',M));
  s+=act('eli',x,1800,1.12,[[0,{expr:'calm',turn:.5,look:[.6,0],arms:wk?{l:{a:Math.sin(T*10)*24,b:-14},r:{a:-Math.sin(T*10)*24,b:-14}}:{}}],[SC.a+1.05,{expr:'shock',turn:.8,look:[.9,-.3],tilt:-6,arms:{l:{a:30,b:60,hand:'open'},r:{a:30,b:60,hand:'open'}}}],[b_('t1')+.1,{expr:'calm',turn:0,tilt:8,look:[.5,.9],arms:{l:{a:8,b:-6},r:{a:28,b:110,hand:'hold',back:phone}}}],[a_('t2')+.1,{expr:'shock'}],[fr('t2',0.33),{expr:'smile',look:[0,0],tilt:0}],[fr('t2',0.70),{expr:'smile',tilt:-7,arms:{l:{a:70,b:100,hand:'open'},r:{a:70,b:100,hand:'hold',back:phone}}}]],{walk:wk?T*10:0});
  if(T>b_('t1')+.35&&T<a_('t2')+.02)return phoneShot();
  return cam([[0,540,960,1,1.04],[a_('t1'),610,1060,1.16,1.3],[a_('t2'),430,1070,1.36,1.5],[fr('t2',0.70),500,1020,1.16,1.22]],s+R(0,0,1080,1920,'url(#vig)','0','opacity=".5"'))}
function phoneShot(){return R(0,0,1080,1920,'#3b5f8c')+G('translate(540,960) rotate(-4)',R(-270,-480,540,960,'#14102e',60)+R(-244,-450,488,900,'#fff8ea',40)+T_(0,-250,'MY BALANCE',42,'#7a86ac',M)+T_(0,-150,'$2,113.80',88,'#14102e',M)+[0,1,2].map(i=>R(-200,-50+i*120,400,90,'#e6ebf2',18)+T_(-180,8+i*120,['Rent, 1 year','Water','Tip'][i],30,'#56608a','font-family="Montserrat" font-weight="700"')+T_(180,8+i*120,['-25.20','-0.01','-0.99'][i],30,'#c2263b','text-anchor="end" font-family="Montserrat" font-weight="800"')).join(''))+R(0,0,1080,1920,'url(#vig)')}
function diner(){const ch=eo((T-ev.pay3)/.3);let s=R(0,0,1080,1920,'#7a3352')+R(0,0,1080,1000,'#f2b98a')+R(0,0,1080,70,'#c2263b')+[0,1,2,3,4,5,6].map(i=>P(`M${i*160},70 h80 v40 q-40,40 -80,0Z`,i%2?'#fff3d6':'#c2263b')+P(`M${i*160+80},70 h80 v40 q-40,40 -80,0Z`,i%2?'#c2263b':'#fff3d6')).join('');
  s+=R(70,300,420,440,'#5f2747',14)+R(88,318,384,404,'#bcd3df')+rain(88,318,384,404,20,.6)+R(273,318,14,404,'#5f2747')+R(600,300,400,250,'#14102e',14)+T_(800,385,'EGGS 1¢',52,'#ffd166',M)+T_(800,455,'PANCAKES 1¢',44,'#fff8ea',M)+T_(800,515,'COFFEE 4 / 1¢',40,'#8df0b0',M);
  s+=[250,800].map(x=>S(`M${x},0 V180`,'#14102e',6)+P(`M${x-70},230 q70,-110 140,0Z`,'#2aa198')+E(x,232,40,14,'#ffe7ae')+P(`M${x-60},236 h120 l120,760 h-360Z`,'url(#beam)','opacity=".3"')).join('');
  const pt=[[150,'dev',{top:'#6fa8dc',sleeve:'#6fa8dc',capC:'#c2263b'}],[400,'ruth',{top:'#b48ad0',chest:null}],[690,'grant',{top:'#e07a5f',tache:null,hs:'curls',hair:'#3a2433',age:0,chest:null}],[930,'vera',{top:'#3f8f86',coat:0,hair:'#a85a2a',chest:null,collar:null}]];
  s+=pt.map(([x,n,o],i)=>at(x,1560-ch*Math.abs(Math.sin(T*9+i))*34,.92,n,{...o,expr:T>ev.pay3?'smile':T>fr('d1',0.51)?'shock':'calm',look:[(540-x)/500,.1],turn:(540-x)/700,blink:((T+i*.9)%3)<.1,arms:ch?{l:{a:30+ch*95,b:30,hand:'open'},r:{a:30+ch*95,b:30,hand:'open'}}:undefined})).join('');
  s+=R(-20,1180,1120,60,'#fff3d6',10)+R(-20,1230,1120,700,'#c2263b')+R(-20,1262,1120,20,'#fff3d6')+[120,380,660,900].map((x,i)=>E(x,1182,70,14,'#fff')+E(x,1174,50,16,i%2?'#ffd166':'#f3c98b')).join('');
  const toss=T>ev.pay3-.5?(T-ev.pay3+.5):-1;
  s+=act('tess',290,1860,1.12,[[0,{expr:'smile',turn:.6,look:[.8,0],arms:{r:{a:24,b:96,hand:'hold',back:pad},l:{a:8,b:-6}}}],[a_('d2')-.1,{expr:'shock',tilt:-6,arms:{l:{a:50,b:90,hand:'open'}}}],[fr('d2',0.32),{expr:'shout',tilt:6}],[ev.pay3,{expr:'smile',tilt:-6,arms:{l:{a:110,b:30,hand:'open'},r:{a:110,b:30,hand:'open'}}}]]);
  s+=act('eli',790,1860,1.12,[[0,{expr:'smile',turn:-.3,look:[-.4,-.2],arms:{l:{a:118,b:30,hand:'open'},r:{a:118,b:30,hand:'open'}}}],[b_('d1'),{expr:'smile',turn:-.8,look:[-.9,0],arms:{l:{a:8,b:-6},r:{a:8,b:-6}}}],[a_('d3')-.1,{expr:'smirk',tilt:5,arms:{l:{a:44,b:66,hand:'open'}}}],[ev.pay3+.2,{expr:'smile',arms:{l:{a:120,b:20,hand:'open'},r:{a:120,b:20,hand:'open'}}}]]);
  if(toss>0&&toss<.75)[['25¢','#8f97ad','#c9d0de'],['5¢','#8f97ad','#c9d0de'],['1¢','#a8622a','#e39a55']].forEach((c,i)=>{const k=toss/.75;s+=G(`translate(${num(640,330,k)+i*46},${1330-900*k*(1-k)*1.1-k*60-i*18}) scale(${Math.cos(toss*22+i)},1)`,coinV(...c))});
  if(ch)for(let i=0;i<34;i++){const k=(T-ev.pay3)*1.0;s+=R((i*197)%1080+Math.sin(T*4+i)*20,-60-((i*83)%500)+k*1250,16,26,['#ffd166','#8df0b0','#fff3d6','#6fa8dc'][i%4],4,`transform="rotate(${T*200+i*40},${(i*197)%1080},${-60-((i*83)%500)+k*1250})"`)}
  return cam([[0,540,960,1,1.05],[a_('d2')-.05,360,1100,1.34,1.44],[a_('d3')-.05,740,1100,1.34,1.38],[ev.pay3-.45,540,960,1,1.07]],s+R(0,0,1080,1920,'url(#vig)'))}
function work(){let s=R(0,0,1080,1920,'#4a4f6e')+R(0,0,1080,1350,'#6b7396')+R(360,330,640,1020,'#39405e',8)+R(384,360,592,990,'#a9b9cc')+rain(384,360,592,990,40,.55)+R(384,360,592,150,'#8891ad')+[0,1,2].map(i=>S(`M384,${400+i*38} H976`,'#6b7396',5)).join('')+R(430,170,500,110,'#ffb02e',12)+T_(680,248,'DELIVERY',74,'#14102e',SH+' letter-spacing="8"');
  s+=G('translate(760,1350)',R(-210,-330,330,300,'#fff3d6',14)+P('M120,-250 h70 q50,60 50,120 v100 h-120Z','#fff3d6')+P('M136,-234 h48 q30,40 34,84 h-82Z','#6b8db3')+R(-210,-180,450,30,'#ffb02e')+[-120,150].map(x=>`<circle cx="${x}" cy="-20" r="50" fill="#14102e"/><circle cx="${x}" cy="-20" r="22" fill="#a9b9cc"/>`).join(''));
  for(const y of[520,800,1080])s+=R(0,y,300,22,'#2f3552');for(const[a,b,k]of[[80,440,.9],[220,450,.75],[120,720,.95],[240,740,.6],[70,1010,.8],[215,1000,.95]])s+=G(`translate(${a},${b}) `,parcel(k));s+=R(290,300,20,1060,'#2f3552');
  s+=R(0,1350,1080,570,'#565c7e')+R(0,1346,1080,14,'#2f3552')+P('M0,1620 H1080 V1650 H0Z','#ffb02e','opacity=".6"');
  const give=b_('w4')-1.1,hold={l:{a:14,b:60,hand:'hold'},r:{a:14,b:60,hand:'hold'}};const hb=T>give,hk=eo((T-give)/.3);
  s+=act('boss',290,1790,1.16,[[0,{expr:'shout',turn:.7,look:[.9,0],tilt:4,arms:{r:{a:60,b:56,hand:'point'},l:{a:44,b:-92}}}],[fr('w1',0.40),{tilt:-5,arms:{r:{a:80,b:60,hand:'open'}}}],[b_('w1'),{expr:'cold',arms:{r:{a:44,b:-92}}}],[a_('w3')-.1,{expr:'smile',tilt:-10,arms:{l:{a:30,b:-100},r:{a:30,b:-100}}}],[fr('w4',0.28),{expr:'calm',tilt:0}],[give,{expr:'shock',tilt:-4,arms:{l:{a:20,b:-70},r:{a:20,b:-70}}}]]);
  s+=act('eli',830+(T>b_('w4')?(T-b_('w4'))*420:0),1810,1.12,[[0,{expr:'worry',turn:-.8,look:[-.9,0],arms:{l:{a:30,b:-90,hand:'rest'},r:{a:30,b:-90,hand:'rest'}}}],[a_('w2')-.1,{expr:'calm',tilt:7}],[a_('w4')-.1,{expr:'smirk',tilt:3}],[give,{expr:'smirk',arms:{l:{a:10,b:-8},r:{a:10,b:-8}}}],[b_('w4')+.05,{turn:.9,look:[.9,0],expr:'smile'}]],{walk:T>b_('w4')?T*11:0});
  s+=G(`translate(${num(830,300,hk)},${num(1280,1300,hk)-Math.sin(hk*Math.PI)*120})`,parcel(1.25));
  return cam([[0,370,1040,1.24,1.34],[fr('w1',0.40),540,960,1,1.04],[a_('w2')-.05,750,1060,1.36,1.42],[a_('w3')-.05,360,1030,1.36,1.46],[a_('w4')-.05,750,1060,1.38,1.44],[give-.05,540,970,1.04,1.1]],s+R(0,0,1080,1920,'url(#vig)'))}
function list(k){return R(0,0,1080,1920,'#b98a5e')+[0,1,2,3,4].map(i=>S(`M0,${200+i*400} H1080`,'#a87a50',8)).join('')+G('translate(540,930) rotate(-5)',R(-300,-420,600,860,'#7a5436',10,'opacity=".4" transform="translate(14,18)"')+R(-300,-420,600,860,'#fff8ea',10)+T_(0,-320,'SHOPPING',58,'#2f5fc4',M)+['Bread','Eggs','Rice','Meat'].map((w,i)=>S(`M-250,${-190+i*130} H250`,'#cfd8e6',4)+T_(-230,-208+i*130,w,68,'#3a3050','font-family="Homemade"')).join('')+S(`M-245,166 L${-245+k*300},${166-k*26}`,'#c2263b',13))+G(`translate(${300+k*290},${1120-k*44}) rotate(38)`,R(-16,-300,32,290,'#2f5fc4',8)+P('M-16,-12 h32 l-16,36Z','#f3c98b')+G('translate(4,-250) rotate(200) scale(3)',hand(CAST.ruth,'hold',1)))+R(0,0,1080,1920,'url(#vig)')}
function mom(){if(T<a_('m1')-.02)return cam([[0,540,960,1.08,1.16]],list(io((T-SC.a-.1)/.5)));
  let s=R(0,0,1080,1920,'#53607f')+R(0,0,1080,1260,'#7d8fb0')+R(360,300,380,460,'#39415e',12)+R(378,318,344,424,'#8fa6bd')+rain(378,318,344,424,30,.8)+R(543,318,14,424,'#39415e')+P('M350,290 h130 q-20,220 -110,300Z','#e9c58f')+P('M750,290 h-130 q20,220 110,300Z','#e9c58f');
  s+=R(40,420,250,850,'#dfe6ee',18)+S('M60,720 H270','#a9b5c6',6)+R(250,520,12,120,'#a9b5c6',5)+R(90,500,90,70,'#ffd166',4)+R(110,780,70,90,'#8df0b0',4);
  s+=R(800,380,240,20,'#39415e')+G('translate(850,400)',P('M-50,0 q50,-30 100,0 l30,330 h-160Z','#54436b')+S('M-40,20 l-20,240 M40,20 l20,240','#463757',14))+G('translate(990,410)',umb)+[0,1,2].map(i=>{const k=(T*.8+i*.33)%1;return E(820+i*80,740+k*500,5,11,'#a9d4ea',`opacity="${1-k*.6}"`)}).join('')+E(880,1290,130,14,'#a9d4ea','opacity=".6"');
  s+=R(0,1260,1080,660,'#465070')+R(0,1254,1080,14,'#39415e')+S('M540,0 V130','#39415e',6)+P('M460,190 q80,-130 160,0Z','#c2263b')+P('M470,196 h140 l220,1060 h-580Z','url(#beam)','opacity=".45"');
  s+=act('ruth',300,1720,1.06,[[0,{expr:'worry',turn:.5,look:[.5,.7],arms:{l:{a:30,b:-100},r:{a:30,b:-100}}}],[a_('m2')-.15,{expr:'smile',look:[.8,-.1],tilt:5}],[b_('m2'),{expr:'worry',look:[.2,.8]}],[a_('m4')-.1,{expr:'smile',tilt:-4,look:[.8,0]}],[fr('m5',0.29),{expr:'shock',tilt:0}],[a_('m6')-.1,{expr:'smile',tilt:7,arms:{r:{a:44,b:80,hand:'open'}}}]]);
  s+=act('eli',800,1750,1.12,[[0,{expr:'worry',turn:-.8,look:[-.8,.5],tilt:5,arms:{l:{a:38,b:40,hand:'point'}}}],[b_('m1')+.1,{look:[-.9,0],arms:{l:{a:8,b:-6}}}],[a_('m3')-.1,{tilt:-5,look:[.9,-.1],turn:.2}],[fr('m3',0.56),{look:[-.9,0],turn:-.8}],[a_('m5')-.15,{expr:'calm',tilt:0}],[fr('m5',0.29),{expr:'smile',tilt:4,arms:{l:{a:54,b:10,hand:'rest'}}}],[b_('m6'),{expr:'smirk'}]]);
  s+=G('translate(0,-120)',R(60,1470,960,46,'#c98f52',14)+R(110,1510,40,540,'#a87240')+R(930,1510,40,540,'#a87240')+G('translate(540,1462) scale(1,.34)',R(-70,-60,140,110,'#fff8ea',4)+S('M-50,-36 h70 M-50,-10 h80 M-50,20 h60','#7a86ac',7))+G('translate(330,1470)',R(-30,-56,60,56,'#3f8f86',10)+S('M30,-44 q26,4 2,30','#3f8f86',9)+S(`M-8,-70 q${Math.sin(T*3)*10},-22 0,-44 M12,-74 q${-Math.sin(T*3)*10},-20 0,-40`,'#fff',5,'opacity=".4"')));
  return cam([[0,540,1000,1.06,1.12],[a_('m2')-.05,330,1080,1.44,1.52],[a_('m3')-.05,750,1080,1.34,1.36],[a_('m4')-.05,330,1080,1.48,1.54],[a_('m5')-.1,750,1080,1.42,1.52],[a_('m6')-.05,540,1010,1.12,1.2]],s+R(0,0,1080,1920,'url(#vig)'))}
function vera(){let s=R(0,0,1080,1920,'url(#dusk)')+E(300,820,120,120,'#ffe7ae','opacity=".9"');for(const[a,w,h]of[[0,120,360],[110,150,500],[250,110,300],[350,160,420]]){s+=R(a,1180-h,w,h,'#4a3a72');for(let i=0;i<h/70-1;i++)for(let j=0;j<w/40-1;j++)if((i*5+j*3+a)%3)s+=R(a+14+j*38,1200-h+i*66,18,28,'#ffd48a',2)}
  s+=R(500,420,600,780,'#22305e')+R(530,640,540,540,'#f7cf8c')+[640,760,880,1000].map(x=>R(x,640,10,540,'#22305e')).join('')+R(520,480,560,110,'#14102e',14)+T_(800,560,"CHASE'S CARS",68,'url(#gold)',SH+' letter-spacing="5"')+R(0,1180,1080,740,'#352f63')+R(0,1174,1080,14,'#1d1846')+[[200,1500],[760,1660],[480,1850]].map(([x,y])=>E(x,y,170,18,'#e9806a','opacity=".28"')).join('');
  s+=G('translate(420,1330) scale(1.0)',car())+P('M800,1270 L1080,1230 V1420Z','#fff0c2','opacity=".18"');
  const vx=num(1260,845,eo((T-SC.a)/1.5));
  s+=act('eli',285,1810,1.1,[[0,{expr:'smile',turn:-.2,look:[0,.4],arms:{r:{a:16,b:120,hand:'hold',back:keys}}}],[fr('v1',0.14),{expr:'calm',turn:.8,look:[.9,0]}],[fr('v1',0.74),{expr:'shock',tilt:-5,arms:{r:{a:14,b:10,hand:'hold',back:keys}}}],[a_('v2')-.1,{expr:'shock',tilt:3}],[a_('v4')-.2,{expr:'worry',tilt:6}],[fr('v5',0.24),{expr:'shock',tilt:-4}]]);
  s+=act('vera',vx,1830,1.14,[[0,{expr:'cold',turn:-.8,look:[-.9,0],arms:{l:{a:10,b:-20},r:{a:10,b:-20}}}],[a_('v3')-.1,{tilt:5}],[fr('v3',0.57),{expr:'cold',tilt:-3,look:[-.9,.2]}],[a_('v5')-.1,{tilt:0,arms:{l:{a:16,b:132,hand:'point'}}}],[fr('v5',0.33),{tilt:6,arms:{l:{a:24,b:104,hand:'point'}}}]],{walk:0});
  let o=cam([[0,540,960,1,1.05],[fr('v1',0.37),760,1050,1.36,1.46],[a_('v2')-.25,370,1060,1.42,1.5],[a_('v3')-.05,760,1040,1.4,1.56],[a_('v4')-.1,370,1060,1.46,1.5],[a_('v5')-.05,760,1040,1.44,1.62],[b_('v5')-1.3,370,1050,1.5,1.62]],s+R(0,0,1080,1920,'url(#vig)'));
  const c=T-ev.card;if(c>0){const k=eo(c/.25),n=c>.95?'29':'30',fk=cl((c-.8)/.3),sy=c>.8&&c<1.1?Math.abs(Math.cos(fk*Math.PI)):1;o+=R(0,0,1080,1920,'#0a0826',0,`opacity="${.86*k}"`)+G(`translate(540,800) scale(${.7+.3*back(c/.3)},${(.7+.3*back(c/.3))*Math.max(.03,sy)})`,R(-250,-210,500,400,'#c2263b',36)+R(-250,-210,500,84,'#7d1630',36)+T_(0,120,n,300,'#fff8ea',M))+T_(540,1120,'DAYS LEFT',92,'#fff3d6',SH+' letter-spacing="10"')+(c>1.15?T_(540,1290,'EPISODE 2 IS NEXT',54,'#8df0b0',M+` opacity="${eo((c-1.15)/.3)}"`):'')}
  return o}
// ---------- overlays
function hud(){const P0=[[ev.pay1,2140,2139],[ev.pay2,2139,2113.8],[ev.pay3,2113.8,2113.49],[ev.pay4,2113.49,2073.49]];
  const box=(v,d,k)=>G(`translate(540,${num(-120,225,k)})`,R(-235,-62,470,124,'#14102e',30,'opacity=".88"')+T_(0,-22,"ELI'S MONEY",27,'#ffcf8a',M+' letter-spacing="3"')+T_(0,38,money(v),62,'#8df0b0',M)+(d?T_(300,32,'',1,'#fff',''):''));
  const st=TL.scenes.find(s=>s.n=='store').a+1.3;if(T>st&&T<st+2.3)return box(2140,0,Math.min(eo((T-st)/.3),eo((st+2.3-T)/.3)));
  for(const[t,a,b]of P0)if(T>t-.35&&T<t+1.9){if(SC.n=='deal'&&T<a_('c4')-.12&&T>t)continue;return box(num(a,b,eo((T-t-.05)/.6)),1,Math.min(eo((T-t+.35)/.3),eo((t+1.9-T)/.3)))}return ''}
function subs(){for(const l of TL.lines)if(T>=l.a&&T<l.b+.12){let c=l.subs[0][1];for(const s of l.subs)if(T>=s[0])c=s[1];
  const w=c.split(' '),hi=x=>/^[^a-z]*[A-Z]{3,}[^a-z]*$/.test(x)?`<tspan fill="#8df0b0">${x}</tspan>`:x;let L=[w];if(c.length>24){let i=1,b=99;for(let q=1;q<w.length;q++){const d=Math.abs(w.slice(0,q).join(' ').length-w.slice(q).join(' ').length);if(d<b){b=d;i=q}}L=[w.slice(0,i),w.slice(i)]}
  return `<g text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" stroke="#14102e" stroke-width="11" paint-order="stroke" stroke-linejoin="round" fill="#fff8ea">${L.map((q,i)=>`<text x="540" y="${1500+i*62}">${q.map(hi).join(' ')}</text>`).join('')}</g>`}return ''}
const FN={hook:()=>dealer(true),title,store,hall,street,diner,work,mom,deal:()=>dealer(false),vera};
function draw(t){T=t;_id=0;SC=TL.scenes.find(s=>T>=s.a&&T<s.b)||TL.scenes[TL.scenes.length-1];let s=FN[SC.n]();
  if(SC.n=='store'&&T-SC.a<1.5){const k=Math.min(eo((T-SC.a)/.2),eo((SC.a+1.5-T)/.2));s+=R(0,820,1080,200*k,'#14102e',0,`opacity="${.9*k}"`)+T_(540,945,'18 HOURS EARLIER',84,'#fff3d6',SH+` letter-spacing="8" opacity="${k}"`)}
  if(SC.n!='title')s+=hud()+subs();
  return s}
window.draw=draw})();
