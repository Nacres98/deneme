// Episode 2 "Don't Sign": draw(T) returns the whole frame as SVG. Helpers and the title card come from episode 1.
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
CAST.gail={skin:'#f0c09c',hair:'#e9c46a',hs:'bob',top:'#fff7ea',pants:'#2f5fc4',shoe:'#fff3e0',sh:84,lash:1,ear:'#ffd166',expr:'smile',nose:12,chest:c=>S('M0,-610 V-345','#d9cdb4',4)+[-540,-470,-400].map(y=>`<circle cx="16" cy="${y}" r="7" fill="#ffd166"/>`).join(''),collar:c=>P('M-34,-672 L0,-560 L34,-672Z','#ff7f6a')+P('M-36,-674 L-62,-610 L0,-545 L0,-566Z','#efe4cc')+P('M36,-674 L62,-610 L0,-545 L0,-566Z','#f7eeda')};
CAST.hale={skin:'#dcb093',hair:'#cfd3dd',brow:'#8f95a6',hs:'slick',head:'long',top:'#39405e',coat:1,pants:'#232842',shoe:'#14102e',sh:100,age:1,expr:'smirk',nose:20,cuff:'#fbf3e6',
  chest:c=>S('M0,-480 L0,-175',dk(c.top,.35),5)+[-440,-360,-280].map(y=>`<circle cx="24" cy="${y}" r="8" fill="#ffd166"/>`).join(''),collar:suit('#8df0b0')};
const bills50=G('translate(0,12) rotate(-90) scale(1.3)',bill('50'));
const pen=G('translate(0,30) rotate(24)',R(-7,-52,14,84,'#14102e',5)+P('M-7,32 h14 l-7,18Z','#ffd166'));
const deed=G('translate(0,46) rotate(90)',R(-56,-70,112,140,'#fff8ea',5)+S('M-38,-44 h76 M-38,-22 h76 M-38,0 h52','#7a86ac',6)+S('M-38,44 h76','#c2263b',5));
function yacht(){return P('M-470,0 C-440,90 -400,150 -360,170 H400 C450,110 500,30 530,-50 L-470,-10Z','#fffaf0')+P('M-392,110 C-380,140 -372,160 -360,170 H400 C422,146 440,118 458,90Z','#2f5fc4')+P('M-470,-10 L530,-50 L524,-26 L-466,14Z','#ffb84d')+
  P('M-330,-16 L-270,-150 H210 Q300,-130 350,-44Z','#fff3e0')+P('M-286,-60 L-254,-126 H196 Q258,-112 290,-64Z','#3b5f8c')+[-160,-60,40,140].map(x=>R(x,-128,12,68,'#fff3e0')).join('')+
  P('M-210,-150 L-166,-256 H90 Q160,-240 190,-150Z','#fffaf0')+P('M-176,-176 L-150,-234 H80 Q128,-224 148,-178Z','#3b5f8c')+R(-60,-236,12,62,'#fffaf0')+R(40,-236,12,62,'#fffaf0')+
  R(-130,-276,210,22,'#ffb84d',8)+S('M-60,-276 V-400 M-60,-380 h60 M-60,-350 h40','#cfd6e6',9)+P('M-56,-396 L40,-372 L-56,-348Z','#ff6a4d')+[-300,-210,-120,-30,60,150,240].map(x=>`<circle cx="${x}" cy="62" r="17" fill="#8fc0de" stroke="#cfd6e6" stroke-width="6"/>`).join('')+P('M-250,-140 l26,0 l-40,74 h-26Z','#fff','opacity=".3"')}
function marina(tagged=1){let s=R(0,0,1080,1920,'#8fd0ea')+R(0,0,1080,420,'#a9def0')+E(880,300,110,110,'#fff3c4')+E(880,300,170,170,'#fff3c4','opacity=".3"');
  s+=[[180,250,1],[560,190,.8]].map(([a,b,k])=>G(`translate(${a+T*4},${b}) scale(${k})`,E(0,0,110,32,'#f4fbfb')+E(-40,-24,52,38,'#f4fbfb')+E(36,-28,58,42,'#f4fbfb'))).join('');
  s+=P('M0,900 C160,830 300,850 420,890 C600,820 860,830 1080,890 V1000 H0Z','#6fae9a')+[60,150,250,900,990].map((x,i)=>R(x,842+i%2*12,46,60,['#fff3d6','#f2a65a','#ff7f6a'][i%3],4)).join('');
  s+=R(0,940,1080,500,'#2f8fb0')+R(0,940,1080,50,'#57b3cb');for(let i=0;i<16;i++){const x=(i*197+T*26*(i%2?1:-1)+2160)%1180-50;s+=S(`M${x},${1010+i*25} q24,-12 48,0 q24,12 48,0`,'#8fdcea',5,'opacity=".6"')}
  const b=Math.sin(T*1.5);s+=G(`translate(520,${1010+b*7}) rotate(${b*.7}) scale(1.02)`,yacht());if(tagged)s+=S('M560,620 V700','#5a4a6e',6)+tag(540,560+b*6,'$900',2.1,-5+b*1.5);
  s+=R(-20,1400,1120,540,'#b87c40')+R(-20,1386,1120,28,'#e0a763',6)+[0,1,2,3,4].map(i=>S(`M0,${1480+i*98} H1080`,'#9a6330',7)).join('')+[60,1020].map(x=>R(x-28,1290,56,150,'#8a5a30',8)+R(x-32,1280,64,26,'#e0a763',8)).join('');return s}
function contract(){const t=T-b_('a2')-.12,k=eo(t/.5),stop=T>a_('a3')+.02,h=eo((T-a_('a3'))/.14);return R(0,0,1080,1920,'#8a5a30')+[0,1,2,3,4].map(i=>S(`M0,${200+i*400} H1080`,'#744a26',8)).join('')+G('translate(540,900) rotate(-3)',R(-400,-560,800,1180,'#3a2030',26)+R(-370,-500,740,1090,'#fff8ea',8)+R(-110,-590,220,90,'#cfd6e6',16)+T_(0,-360,'SALE CONTRACT',72,'#14102e',M)+G('translate(0,-170) scale(.5)',yacht())+T_(0,80,'$900',150,'#c2263b',M)+S('M-300,160 H300 M-300,210 H300 M-300,260 H120','#cfd8e6',12)+T_(-290,460,'✕',80,'#c2263b','font-family="Montserrat" font-weight="900"')+S('M-210,460 H300','#14102e',7))+
  G(`translate(${num(980,500,k)+(stop?Math.sin(T*50)*3:0)},${num(900,1325,k)})`,G('rotate(38)',R(-22,-330,44,330,'#14102e',14)+R(-22,-60,44,16,'#ffd166')+P('M-22,0 h44 l-22,46Z','#ffd166'))+G('translate(118,-180) rotate(62) scale(4)',S('M0,14 V-90','#f08a3c',34)+hand(CAST.eli,'hold',1)))+
  (h>0?G(`translate(${num(1500,900,h)},${num(700,1010,h)}) rotate(72) scale(4.4)`,S('M0,12 V-110','#c2263b',36)+hand(CAST.vera,'hold',1)):'')+R(0,0,1080,1920,'url(#vig)')}
function dock(){if(T>b_('a2')+.12&&T<fr('a3',.3))return cam([[0,540,1100,1.12,1.2]],contract());const s=marina(!(T>a_('a2')-.08&&T<a_('a3'))), g=a_('a2'), v=a_('a3');
  const ga=[[0,{expr:'smirk',turn:.5,look:[.6,0],arms:{l:{a:110,b:34,hand:'open'},r:{a:34,b:92,hand:'hold',back:deed}}}],[fr('a1',.48),{expr:'shout',tilt:5,arms:{l:{a:44,b:-92}}}],[fr('a2',.55),{expr:'shock',tilt:-7,shake:3}],[b_('a2')+.15,{expr:'smile',shake:0,tilt:5,dx:16,arms:{r:{a:58,b:50,hand:'hold',back:deed}}}],[v-.25,{expr:'shock',tilt:-4}]];
  const el=[[0,{expr:'calm',turn:-.7,look:[-.7,-.5],tilt:3}],[fr('a1',.55),{look:[-.9,0]}],[g-.1,{expr:'smirk',tilt:-3,arms:{r:{a:46,b:66,hand:'hold',back:fan('50','50')}}}],[b_('a2')+.12,{expr:'smile',arms:{r:{a:8,b:-6},l:{a:56,b:44,hand:'hold',back:pen}}}],[fr('a3',.12),{expr:'shock',turn:.8,look:[.9,0],tilt:4}],[fr('a3',.55),{expr:'worry',tilt:-4}]];
  const vx=num(1330,905,eo((T-v+.3)/.4));
  const b=act('gail',215,1770,1.08,ga)+act('eli',575,1790,1.06,el)+(T>v-.35?act('vera',vx,1810,1.12,[[0,{expr:'cold',turn:-.8,look:[-.9,0],arms:{l:{a:64,b:30,hand:'point'},r:{a:10,b:-20}}}],[fr('a3',.45),{tilt:-4,arms:{l:{a:78,b:16,hand:'point'}}}]]):'');
  return cam([[0,540,960,1,1.05],[fr('a1',.48),300,1040,1.22,1.3],[g-.08,620,1080,1.34,1.4],[v-.3,660,1010,1.1,1.16,10],[fr('a3',.5),800,1060,1.36,1.5]],s+b+R(0,0,1080,1920,'url(#vig)',0,'opacity=".45"'))}
function receipt(k){const it=[['1 car','$30','$30,000'],['1 year of rent','$25.20','$25,200'],['Breakfast for all','31¢','$310'],['5 waters','1¢','$10']];let s=R(0,0,1080,1920,'#14102e')+E(540,900,700,800,'url(#glow)','opacity=".25"');
  const row=(i,y)=>{const q=cl((k-.35-i*.22)/.25),sy=Math.max(.04,Math.abs(Math.cos(q*Math.PI))),on=q>.5;return T_(-320,y,it[i][0],44,'#3a3050','font-family="Montserrat" font-weight="700"')+G(`translate(320,${y-14}) scale(1,${sy})`,T_(0,16,on?it[i][2]:it[i][1],54,on?'#c2263b':'#2aa198','text-anchor="end" font-family="Montserrat" font-weight="900"'))};
  const tot=cl((k-1.35)/.2);
  return s+G(`translate(540,${880+(1-eo(k/.3))*900}) rotate(-3)`,P('M-390,-560 H390 V470 '+[...Array(13)].map((_,i)=>`l-30,${i%2?-34:34} l-30,0`).join(' ')+' Z','#fff8ea')+T_(0,-440,"ELI'S BILL",84,'#14102e',SH+' letter-spacing="6"')+S('M-320,-390 H320','#cfc4a8',5,'stroke-dasharray="14 16"')+[0,1,2,3].map(i=>row(i,-280+i*120)).join('')+S('M-320,150 H320','#14102e',6)+T_(-320,235,'DAY 30',46,'#14102e','font-family="Montserrat" font-weight="900"')+(tot>0?G(`translate(0,345) scale(${num(1.7,1,eo(tot))})`,T_(0,35,'$55,520',128,'#c2263b',M)):''))}
function rule(){const t=T-ev.rule,l=eo(t/.25),g0=fr('b6',.48),r=eo((T-g0)/.25);
  const buy=G(`translate(${270-560*(1-l)},960)`,R(-270,-960,540,1920,'#7d1630')+G('translate(0,-140) scale(1.25)',G('translate(0,-150) scale(.92)',G('scale(.5)',car()))+T_(0,110,'BUY',170,'#fff8ea',SH+' letter-spacing="6"')+T_(0,210,'= YOU OWE',62,'#ffb199',M)+S('M-60,300 L60,420 M60,300 L-60,420','#ffb199',26)));
  const give=r>0?G(`translate(${810+560*(1-r)},960)`,R(-270,-960,540,1920,'#1f7a6c')+G('translate(0,-140) scale(1.25)',G('translate(0,-190)',G('rotate(-8) scale(1.9)',G('translate(0,-38)',bill('50')))+G('translate(-120,60) rotate(-70) scale(1.5)',hand(CAST.eli,'open',1))+G('translate(128,70) rotate(70) scale(1.5)',hand(CAST.ruth,'open',-1)))+T_(0,110,'GIVE',170,'#fff8ea',SH+' letter-spacing="6"')+T_(0,210,'= FREE',62,'#b6ffd0',M)+S('M-70,360 L-18,420 L76,300','#b6ffd0',26))):G('translate(810,960)',R(-270,-960,540,1920,'#14102e'));
  return R(0,0,1080,1920,'#14102e')+buy+give+R(534,0,12,1920,'#ffd166')}
function pier(){if(T>=ev.bill&&T<a_('b4')-.02)return receipt(T-ev.bill);if(T>=ev.rule)return rule();
  const s=marina(), y=fr('b2',.5);
  const b=act('gail',130,1720,.96,[[0,{expr:'worry',turn:.6,look:[.8,0],arms:{r:{a:20,b:70,hand:'hold',back:deed}}}],[a_('b4'),{expr:'shock'}]])+
   act('eli',420,1800,1.1,[[0,{expr:'worry',turn:.8,look:[.9,0],tilt:-3,arms:{l:{a:8,b:-6},r:{a:40,b:60,hand:'open'}}}],[fr('b1',.25),{expr:'shout',tilt:4,arms:{l:{a:60,b:60,hand:'open'},r:{a:60,b:60,hand:'open'}}}],[fr('b1',.68),{expr:'smile',tilt:-4,arms:{l:{a:100,b:30,hand:'point'},r:{a:10,b:-10}}}],[a_('b2'),{expr:'calm',tilt:2,arms:{l:{a:8,b:-6}}}],[y,{expr:'worry',tilt:-3}],[a_('b4')-.1,{expr:'shock',tilt:-8,shake:2,arms:{l:{a:30,b:130,hand:'open'},r:{a:30,b:130,hand:'open'}}}],[fr('b4',.55),{expr:'shout',shake:0,tilt:6,arms:{l:{a:50,b:70,hand:'open'},r:{a:60,b:70,hand:'point'}}}],[a_('b5')-.1,{expr:'worry',tilt:8,look:[.5,.7],arms:{l:{a:8,b:-6},r:{a:44,b:70,hand:'hold',back:fan('50','50')}}}]])+
   act('vera',850,1810,1.12,[[0,{expr:'cold',turn:-.8,look:[-.9,0],arms:{l:{a:44,b:-92},r:{a:10,b:-20}}}],[a_('b2')-.1,{tilt:-3,arms:{l:{a:44,b:70,hand:'point'}}}],[y,{tilt:4,arms:{l:{a:50,b:96,hand:'point'}}}],[a_('b3')-.1,{expr:'smirk',tilt:-2,arms:{l:{a:44,b:70,hand:'hold',back:pad}}}],[a_('b4'),{expr:'cold',arms:{l:{a:44,b:-92}}}]]);
  const cal=T>y&&T<b_('b2')?calendar((T-y)/.25,(T-y)):'';
  return cam([[0,520,1040,1.16,1.22],[fr('b1',.25),430,1070,1.36,1.44],[fr('b1',.68),520,960,1.02,1.06],[a_('b2')-.05,790,1060,1.36,1.5],[y,540,1000,1.08,1.12],[a_('b3')-.05,790,1060,1.42,1.48],[a_('b4')-.05,420,1060,1.44,1.5,14],[fr('b4',.55),420,1080,1.3,1.34],[a_('b5')-.05,430,1090,1.44,1.54]],s+b+R(0,0,1080,1920,'url(#vig)',0,'opacity=".5"'))+cal}
function calendar(k,t){const q=back(k),d=Math.min(29,1+Math.floor(t*17)),e=d>=29;return G(`translate(540,620) scale(${Math.max(.01,q)}) rotate(-3)`,R(-250,-220,500,430,'#14102e',36,'opacity=".3" transform="translate(12,16)"')+R(-250,-220,500,430,'#fff8ea',36)+P('M-250,-120 V-184 Q-250,-220 -214,-220 H214 Q250,-220 250,-184 V-120Z','#c2263b')+T_(0,-148,'DAY',60,'#fff8ea',SH+' letter-spacing="12"')+T_(0,125,e?'30':d+1,250,e?'#c2263b':'#14102e',M))}
function home(){let s=R(0,0,1080,1920,'#8a6a86')+R(0,0,1080,1260,'#f2c9a0')+[...Array(14)].map((_,i)=>R(i*80+20,0,26,1260,'#eebd90')).join('');
  s+=R(360,300,380,460,'#8c5a3c',12)+R(378,318,344,424,'#ffd9a0')+R(378,318,344,200,'#f6a982')+E(600,540,54,54,'#fff3c4')+P('M378,742 V640 q90,-60 180,-10 q90,-40 164,10 V742Z','#7a9a6c')+R(543,318,14,424,'#8c5a3c')+P('M350,290 h130 q-20,220 -110,300Z','#3f8f86')+P('M750,290 h-130 q20,220 110,300Z','#3f8f86');
  s+=R(40,420,250,850,'#dfe6ee',18)+S('M60,720 H270','#a9b5c6',6)+R(250,520,12,120,'#a9b5c6',5)+R(90,500,90,70,'#ffd166',4)+R(110,780,70,90,'#8df0b0',4);
  s+=R(800,430,230,290,'#8c5a3c',8)+R(818,448,194,254,'#fff3d6')+G('translate(880,660) scale(.2)',who('ruth'))+G('translate(950,660) scale(.16)',who('eli',{expr:'smile'}));
  return s+R(0,1260,1080,660,'#a8674a')+R(0,1254,1080,16,'#8c5a3c')+S('M540,0 V130','#39415e',6)+P('M460,190 q80,-130 160,0Z','#c2263b')+P('M470,196 h140 l220,1060 h-580Z','url(#beam)','opacity=".35"')}
function letter(){const k=T-ev.letter,y=num(500,0,eo(k/.22));return R(0,0,1080,1920,'#b98a5e')+[0,1,2,3,4].map(i=>S(`M0,${200+i*400} H1080`,'#a87a50',8)).join('')+G(`translate(540,${930+y}) rotate(-4) scale(${1+k*.03})`,R(-360,-430,720,880,'#7a5436',10,'opacity=".4" transform="translate(14,18)"')+R(-360,-430,720,880,'#fff8ea',10)+T_(0,-310,'HOUSE LOAN',70,'#2f5fc4',M)+S('M-280,-250 H280 M-280,-190 H280 M-280,-130 H120','#cfd8e6',12)+T_(0,20,'LATE PAYMENT',50,'#56608a',M)+T_(0,190,'$48.00',170,'#14102e',M)+G(`translate(70,330) rotate(-9) scale(${num(1.8,1,eo((k-.3)/.15))})`,k>.3?R(-250,-58,500,104,'none',10,'stroke="#c2263b" stroke-width="10"')+T_(0,20,'FINAL NOTICE',56,'#c2263b',M):''))+R(0,0,1080,1920,'url(#vig)')}
function mom(){if(T>=ev.letter&&T<fr('m3',.94))return letter();
  let s=home();const env=G('translate(0,38)',R(-50,-36,100,72,'#fff8ea',5)+S('M-46,-32 L0,6 L46,-32','#c2263b',5)),G1=ev.gift;
  s+=act('ruth',300,1720,1.06,[[0,{expr:'worry',turn:.5,look:[.8,0],arms:{l:{a:20,b:60,hand:'hold',back:env},r:{a:10,b:-20}}}],[a_('m2')-.15,{expr:'smile',tilt:7,arms:{l:{a:14,b:-90},r:{a:50,b:86,hand:'open'}}}],[b_('m2')+.05,{expr:'worry',look:[.2,.8],tilt:0,arms:{r:{a:10,b:-20}}}],[a_('m4')-.1,{expr:'worry',look:[.1,.9],tilt:9,tears:.3,arms:{l:{a:20,b:-130},r:{a:20,b:-130}}}],[a_('m5'),{look:[.8,0],tilt:3,tears:0}],[G1,{expr:'shock',tilt:-5,arms:{r:{a:44,b:74,hand:'hold',back:bills50},l:{a:10,b:-10}}}],[a_('m6')-.05,{expr:'smile',tilt:8,tears:.001+((T*.9)%1),arms:{l:{a:20,b:130,hand:'rest'}}}]]);
  s+=act('eli',790,1750,1.12,[[0,{expr:'worry',turn:-.8,look:[-.9,0],tilt:4,arms:{l:{a:30,b:60,hand:'open'}}}],[b_('m2')-.1,{expr:'cold',arms:{l:{a:60,b:30,hand:'open'}}}],[a_('m4')-.1,{expr:'worry',tilt:-5,arms:{l:{a:8,b:-6}}}],[a_('m5')-.15,{expr:'smile',tilt:3,arms:{l:{a:56,b:50,hand:'hold',back:bills50}}}],[G1,{arms:{l:{a:54,b:10,hand:'rest'}}}],[a_('m7')-.1,{expr:'smile',tilt:-6}]]);
  s+=G('translate(0,-120)',R(60,1470,960,46,'#c98f52',14)+R(110,1510,40,540,'#a87240')+R(930,1510,40,540,'#a87240')+G('translate(560,1470)',R(-30,-56,60,56,'#3f8f86',10)+S('M30,-44 q26,4 2,30','#3f8f86',9)+S(`M-8,-70 q${Math.sin(T*3)*10},-22 0,-44 M12,-74 q${-Math.sin(T*3)*10},-20 0,-40`,'#fff',5,'opacity=".6"')));
  const c=T-G1;let o=cam([[0,540,1000,1.1,1.16],[a_('m2')-.05,330,1080,1.4,1.46],[fr('m3',.9),750,1080,1.4,1.42],[a_('m4')-.05,330,1080,1.5,1.6],[a_('m5')-.1,620,1060,1.26,1.3],[a_('m6')-.05,330,1080,1.44,1.5],[a_('m7')-.1,750,1080,1.42,1.5]],s+R(0,0,1080,1920,'url(#vig)'));return o}
function crowd(){const o=eo((T-ev.door)/.22),u=T>=a_('g3')-.05;
  if(u){const s=home()+act('ruth',300,1720,1.06,[[0,{expr:'worry',turn:.5,look:[.9,.2],arms:{l:{a:20,b:-130},r:{a:20,b:-130}}}],[a_('g4')-.1,{expr:'smirk',tilt:10,look:[-.8,-.5],arms:{r:{a:20,b:140,hand:'rest'}}}]])+act('eli',790,1750,1.12,[[0,{expr:'shock',turn:.5,look:[.9,0]}],[a_('g3')+.1,{expr:'worry',turn:-.8,look:[-.9,0],tilt:5,arms:{l:{a:50,b:60,hand:'open'},r:{a:70,b:60,hand:'point'}}}],[a_('g4')-.15,{arms:{l:{a:8,b:-6},r:{a:8,b:-6}}}],[b_('g4')+.05,{expr:'cold',tilt:-3}]]);
    return cam([[0,620,1040,1.2,1.24],[a_('g4')-.05,330,1070,1.5,1.58]],s+R(0,0,1080,1920,'url(#vig)'))}
  let s=R(0,0,1080,1920,'#a8674a')+R(0,0,1080,1500,'#f2c9a0')+[...Array(14)].map((_,i)=>R(i*80+20,0,26,1500,'#eebd90')).join('')+R(0,1490,1080,20,'#8c5a3c');
  s+=R(150,330,780,1180,'#8c5a3c',10)+R(186,366,708,1140,'#f6a982')+R(186,1100,708,410,'#7a9a6c')+E(700,560,70,70,'#fff3c4');
  const c2=a_('g2')-.2,bo=x=>Math.abs(Math.sin(T*7+x))*16,P0=[['dev',330,1400,.82,{capC:'#2aa198'}],['tess',740,1400,.82,{}],['boss',540,1390,.84,{}]];
  s+=clip('M186,366 H894 V1508 H186Z',P0.map(([n,x,y,z,e],i)=>at(x,y-bo(i),z,n,{...e,expr:'smile',look:[0,0],arms:{l:{a:120,b:20,hand:'open'},r:{a:120,b:20,hand:'open'}},blink:((T+i)%3)<.1})).join(''));
  const fl=G('translate(0,20)',S('M0,10 V-60 M0,0 L-24,-50 M0,0 L24,-50','#4c8a52',6)+[[0,-80,'#ff7f6a'],[-32,-62,'#ffd166'],[32,-62,'#b48ad0']].map(([x,y,c])=>E(x,y,22,22,c)+E(x,y,8,8,'#fff8ea')).join(''));
  const gr=act('grant',420,1700,1.12,[[0,{expr:'smile',turn:.1,tilt:-4,arms:{r:{a:60,b:96,hand:'hold',back:G('rotate(180)',fl)},l:{a:100,b:30,hand:'open'}}}],[c2,{expr:'shock',tilt:-12,dx:-120}]]);
  const ch=T>c2?act('chase',num(1250,690,eo((T-c2)/.3)),1740,1.14,[[0,{expr:'smile',turn:-.3,tilt:5,arms:{l:{a:60,b:60,hand:'open'},r:{a:60,b:60,hand:'open'}}}],[fr('g2',.5),{tilt:-5,arms:{l:{a:44,b:110,hand:'open'},r:{a:80,b:50,hand:'open'}}}]]):'';
  if(o>0)s+=gr+ch;const w=708*(1-o*.9);s+=R(186,366,w,1140,o>.3?'#2c6c65':'#3f8f86',6)+(w>300?R(230,420,w-88,440,'#56a79d',8)+R(230,930,w-88,500,'#56a79d',8)+`<circle cx="${186+w-50}" cy="960" r="20" fill="#ffd166"/>`:'');
  const kn=T<ev.door?Math.sin((T-SC.a)*36)*6*(Math.sin((T-SC.a)*9)>0?1:0):0;
  return cam([[0,540,960,1.1,1.2],[ev.door,540,1000,1.06,1.16,12],[c2,620,1060,1.26,1.34]],G(`translate(${kn},0)`,s)+R(0,0,1080,1920,'url(#vig)'))}
const house=(c,r,sold,mine,t)=>P('M-120,0 V-190 H120 V0Z',c)+P('M-150,-180 L0,-320 L150,-180Z',r)+R(-26,-96,52,96,mine?'#ffd166':dk(c,.5),5)+R(-96,-150,48,48,mine?'#ffe7ae':'#8fc0de',4)+R(48,-150,48,48,mine?'#ffe7ae':'#8fc0de',4)+(sold>0?G(`translate(0,-190) rotate(-9) scale(${num(2.4,1,eo(sold))})`,R(-112,-46,224,92,'#c2263b',10)+R(-102,-36,204,72,'none',6,'stroke="#fff8ea" stroke-width="5"')+T_(0,23,'SOLD',64,'#fff8ea',M)):'');
function street(){let s=R(0,0,1080,1920,'url(#dusk)')+E(820,640,100,100,'#ffe7ae','opacity=".9"');
  const H=[[150,820,.72],[400,800,.72],[650,800,.72],[920,820,.72],[190,1180,1.12],[540,1190,1.16],[900,1180,1.12]],C=['#c9b6d8','#e6c9a8','#a9c3d8','#d8b0a8','#b7cfae','#f6e3c5','#cbb7e0'],R0=['#5a4a8c','#8a3b52','#39415e','#54436b','#3b5f8c','#3f8f86','#7a3352'],ord=[2,3,1,0,4,-1,5];
  s+=P('M0,820 H1080 V1200 H0Z','#5d7f62')+P('M0,1180 H1080 V1400 H0Z','#6c8f6a')+H.map(([x,y,z],i)=>G(`translate(${x},${y}) scale(${z})`,house(C[i],R0[i],ord[i]<0?0:(T-ev.sold-ord[i]*.17)/.12,ord[i]<0))).join('');
  if(T>=a_('h3'))s+=E(540,1060,260,250,'url(#glow)',`opacity="${.5+.2*Math.sin(T*4)}"`)+G('translate(540,1190) scale(1.16)',house(C[5],R0[5],0,1));
  s+=R(0,1370,1080,560,'#4a4470')+R(0,1360,1080,18,'#2b2a4e')+[0,1,2,3].map(i=>R(60+i*290,1630,150,16,'#8a80b8',6)).join('');
  const hx=num(1330,850,eo((T-SC.a-.95)/.7));
  s+=act('eli',240,1800,1.1,[[0,{expr:'shock',turn:.2,look:[.3,-.8],tilt:-5}],[a_('h1')-.1,{expr:'worry',turn:.8,look:[.9,0],tilt:2}],[fr('h3',.4),{expr:'shock',look:[.6,-.5]}],[a_('h4')-.1,{expr:'shout',look:[.9,0],tilt:5,arms:{r:{a:64,b:50,hand:'point'},l:{a:20,b:-20}}}],[a_('h5')-.05,{expr:'worry',tilt:-3,arms:{r:{a:10,b:-10}}}],[fr('h5',.55),{expr:'shock',tilt:-7}]]);
  s+=act('hale',hx,1830,1.18,[[0,{expr:'smirk',turn:-.8,look:[-.9,0],arms:{l:{a:10,b:-20},r:{a:30,b:-100}}}],[fr('h1',.3),{tilt:5,arms:{l:{a:44,b:80,hand:'open'}}}],[a_('h3')-.1,{tilt:-3,arms:{l:{a:110,b:24,hand:'open'}}}],[fr('h3',.5),{arms:{l:{a:70,b:60,hand:'point'}},look:[-.7,-.3]}],[a_('h4'),{expr:'calm',look:[-.9,0],arms:{l:{a:10,b:-20}}}],[a_('h5')-.1,{expr:'smirk',tilt:6}],[fr('h5',.5),{expr:'cold',tilt:-4,arms:{l:{a:30,b:130,hand:'rest'}}}]]);
  let o=cam([[0,560,860,1.06,1.12,10],[a_('h1')-.15,760,1050,1.26,1.36],[a_('h2')-.05,330,1060,1.42,1.46],[a_('h3')-.05,540,930,1,1.06],[fr('h3',.5),540,1000,1.5,1.66],[a_('h4')-.05,330,1060,1.44,1.5,10],[a_('h5')-.05,780,1040,1.38,1.44],[fr('h5',.45),800,1000,1.6,1.84],[b_('h5')+.02,330,1050,1.5,1.56]],s+R(0,0,1080,1920,'url(#vig)'));
  const c=T-ev.card;if(c>0){const k=eo(c/.25),n=c>.95?'28':'29',fk=cl((c-.8)/.3),sy=c>.8&&c<1.1?Math.abs(Math.cos(fk*Math.PI)):1;o+=R(0,0,1080,1920,'#0a0826',0,`opacity="${.86*k}"`)+G(`translate(540,800) scale(${.7+.3*back(c/.3)},${(.7+.3*back(c/.3))*Math.max(.03,sy)})`,R(-250,-210,500,400,'#c2263b',36)+R(-250,-210,500,84,'#7d1630',36)+T_(0,120,n,300,'#fff8ea',M))+T_(540,1120,'DAYS LEFT',92,'#fff3d6',SH+' letter-spacing="10"')+(c>1.15?T_(540,1290,'EPISODE 3 IS NEXT',54,'#8df0b0',M+` opacity="${eo((c-1.15)/.3)}"`):'')}
  return o}
function title(){const t=(T-SC.a)*1.7;let s=R(0,0,1080,1920,'url(#night)');const op=io((t-.55)/.4);s+=E(540,760,620,620,'url(#glow)',`opacity="${.15+.5*op}"`);
  for(let i=0;i<14;i++)s+=P('M0,0 L1500,-44 V44Z','#ffdf9a',`opacity="${.08*op}" transform="translate(540,740) rotate(${i*360/14+6+t*9})"`);
  s+=P('M420,1010 L690,1010 L1010,1920 H110Z','url(#beam)',`opacity="${.6*op}"`);
  const sp=eo(t/.55),sx=Math.cos((1-sp)*Math.PI*4);s+=G(`translate(540,${700}) scale(${sx*(.35+.67*sp)},${.35+.67*sp}) rotate(-4)`,door(146-94*op));
  [[170,420,-24,'1'],[900,470,20,'20'],[140,900,14,'5'],[945,880,-16,'1'],[940,210,-8,'5']].forEach(([x,y,r,n],i)=>{const k=eo((t-.6-i*.04)/.5);if(k>0)s+=G(`translate(${540+(x-540)*k},${740+(y-740)*k+Math.sin(t*3+i)*8}) rotate(${r+t*14*(i%2?1:-1)}) scale(${1.05*k})`,bill(n,'#7cc47f'))});
  const pop=(d,y,q)=>{const k=back((t-d)/.25);return t<d?'':G(`translate(540,${y}) scale(${Math.max(.01,k)}) translate(-540,${-y})`,q)};
  s+=T_(540,300,'ODD DOOR STUDIOS',44,'#ffdf9a',M+` letter-spacing="8" opacity="${op}"`);
  s+=pop(.62,1160,T_(540,1215,'ONE DOLLAR',172,'#14102e',SH+' transform="translate(6,8)"')+T_(540,1215,'ONE DOLLAR',172,'#fff3d6',SH))+pop(.78,1330,T_(540,1400,'RICH',210,'#14102e',SH+' letter-spacing="26" transform="translate(6,8)"')+T_(540,1400,'RICH',210,'url(#gold)',SH+' letter-spacing="26"'));
  s+=pop(.98,1483,R(330,1450,420,66,'#c2263b',33)+T_(540,1498,'EPISODE 2',42,'#fff8ea',M+' letter-spacing="4"'))+pop(1.08,1570,T_(540,1585,'Don\'t Sign',52,'#fff8ea',M));
  return cam([[0,540,960,1,1.04]],s+R(0,0,1080,1920,'url(#vig)'))}
// ---------- overlays
function hud(){const box=(v,k)=>G(`translate(540,${num(-120,225,k)})`,R(-235,-62,470,124,'#14102e',30,'opacity=".88"')+T_(0,-22,"ELI'S MONEY",27,'#ffcf8a',M+' letter-spacing="3"')+T_(0,38,money(v),62,'#8df0b0',M));
  if(SC.n=='dock'){const t=a_('a2')-.05;if(T>t&&T<b_('a2')+.12)return box(2073.49,eo((T-t)/.2))}
  const t=ev.gift;if(SC.n=='mom'&&T>t-.3&&T<t+2.4)return box(num(2073.49,2023.49,eo((T-t-.05)/.6)),Math.min(eo((T-t+.3)/.3),eo((t+2.4-T)/.3)))+(T>t+.7?G(`translate(540,360) scale(${Math.max(.01,back((T-t-.7)/.25)*Math.min(1,eo((t+2.4-T)/.3)))})`,R(-190,-36,380,72,'#1f7a6c',36)+T_(0,15,'NEW DEBT: $0',40,'#b6ffd0',M)):'');return ''}
function subs(){for(const l of TL.lines)if(T>=l.a&&T<l.b+.12){let c=l.subs[0][1];for(const s of l.subs)if(T>=s[0])c=s[1];
  const w=c.split(' '),hi=x=>/^[^a-z]*[A-Z]{3,}[^a-z]*$/.test(x)?`<tspan fill="#8df0b0">${x}</tspan>`:x;let L=[w];if(c.length>24){let i=1,b=99;for(let q=1;q<w.length;q++){const d=Math.abs(w.slice(0,q).join(' ').length-w.slice(q).join(' ').length);if(d<b){b=d;i=q}}L=[w.slice(0,i),w.slice(i)]}
  return `<g text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" stroke="#14102e" stroke-width="11" paint-order="stroke" stroke-linejoin="round" fill="#fff8ea">${L.map((q,i)=>`<text x="540" y="${1500+i*62}">${q.map(hi).join(' ')}</text>`).join('')}</g>`}return ''}
const FN={dock,title,pier,mom,crowd,street};
function draw(t){T=t;_id=0;SC=TL.scenes.find(s=>T>=s.a&&T<s.b)||TL.scenes[TL.scenes.length-1];let s=FN[SC.n]();if(SC.n!='title')s+=hud()+subs();return s}
window.draw=draw})();
