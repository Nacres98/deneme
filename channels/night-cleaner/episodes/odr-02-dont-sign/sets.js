const M='text-anchor="middle" font-family="Montserrat" font-weight="900"',SH='text-anchor="middle" font-family="Shoulders"';
const defs=`<defs><radialGradient id=vig cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#0a0826" stop-opacity="0"/><stop offset="1" stop-color="#0a0826" stop-opacity=".62"/></radialGradient>
<linearGradient id=wall x2="0" y2="1"><stop offset="0" stop-color="#17305a"/><stop offset="1" stop-color="#3b5f8c"/></linearGradient>
<linearGradient id=night x2="0" y2="1"><stop offset="0" stop-color="#0d1238"/><stop offset="1" stop-color="#2b2a63"/></linearGradient>
<linearGradient id=beam x2="0" y2="1"><stop offset="0" stop-color="#ffdf9a" stop-opacity=".55"/><stop offset="1" stop-color="#ffdf9a" stop-opacity="0"/></linearGradient>
<linearGradient id=gold x2="0" y2="1"><stop offset="0" stop-color="#fff0c2"/><stop offset="1" stop-color="#ffb84d"/></linearGradient>
<linearGradient id=car x2="0" y2="1"><stop offset="0" stop-color="#ff6a4d"/><stop offset="1" stop-color="#b3203c"/></linearGradient>
<radialGradient id=glow><stop offset="0" stop-color="#ffe2a0" stop-opacity=".85"/><stop offset="1" stop-color="#ffe2a0" stop-opacity="0"/></radialGradient>
<filter id=b6><feGaussianBlur stdDeviation="6"/></filter><filter id=b18><feGaussianBlur stdDeviation="18"/></filter></defs>`;
function sub(a,b){return `<g ${M.replace('900','800')} font-size="50" stroke="#14102e" stroke-width="11" paint-order="stroke" stroke-linejoin="round"><text x="540" y="1500" fill="#fff8ea">${a}</text>${b?`<text x="540" y="1562" fill="#fff8ea">${b}</text>`:''}</g>`}
const K=t=>`<tspan fill="#8df0b0">${t}</tspan>`;
const tag=(x,y,t,s=1,r=-6)=>G(`translate(${x},${y}) rotate(${r}) scale(${s})`,P('M-100,-48 L74,-48 L112,0 L74,48 L-100,48 Q-110,48 -110,38 L-110,-38 Q-110,-48 -100,-48Z','#14102e','opacity=".35" transform="translate(7,9)"')+P('M-100,-48 L74,-48 L112,0 L74,48 L-100,48 Q-110,48 -110,38 L-110,-38 Q-110,-48 -100,-48Z','#fff3d6')+'<circle cx="82" cy="0" r="9" fill="#14102e"/>'+T(-16,26,t,74,'#c2263b',M));
function car(){const w=(x)=>G(`translate(${x},-62)`,'<circle r="66" fill="#191433"/><circle r="38" fill="#cfd6e6"/><circle r="12" fill="#56608a"/>'+[0,72,144,216,288].map(a=>G(`rotate(${a})`,R(-5,-36,10,26,'#7a86ac',4))).join(''));
 return E(0,2,440,24,'#0c0a24','opacity=".4"')+P('M-410,-62 C-430,-150 -400,-196 -300,-206 C-210,-300 -150,-318 -10,-318 C110,-318 160,-280 230,-212 C330,-202 404,-180 410,-112 L408,-62Z','url(#car)')+
 P('M-262,-210 C-200,-282 -140,-296 -30,-296 L-30,-210Z','#a9d4ea')+P('M-8,-296 C90,-296 130,-272 192,-212 L-8,-210Z','#8fc0de')+P('M-200,-214 l60,-74 h34 l-62,74Z','#fff','opacity=".35"')+
 S('M-390,-150 C-200,-172 200,-172 396,-140','#ffb199',5,'opacity=".8"')+S('M-20,-206 V-72','#7d1630',4)+R(20,-176,52,9,'#7d1630',4)+R(-96,-176,52,9,'#7d1630',4)+P('M372,-150 q34,8 36,34 h-50 q-4,-26 14,-34Z','#fff0c2')+R(-416,-148,26,36,'#ffcf6b',6)+w(-262)+w(258)}
function showroom(){let s=R(0,0,1080,1920,'url(#wall)');
 s+=R(60,330,960,640,'#0f1d45',14)+R(76,346,928,608,'#f2a65a')+R(76,346,928,300,'#e9806a')+E(780,640,90,90,'#ffe7ae');
 for(const[x,w,h]of[[76,90,190],[170,120,270],[300,80,150],[386,130,330],[530,100,210],[640,84,290],[736,120,180],[862,142,250]]){s+=R(x,954-h,w,h,'#7d4a78');for(let i=0;i<h/50-1;i++)for(let j=0;j<w/36-1;j++)if((i*7+j*3+x)%4)s+=R(x+14+j*34,954-h+18+i*48,15,22,'#ffd48a',2,'opacity=".75"')}
 for(const x of[386,694])s+=R(x-7,346,14,608,'#0f1d45');
 s+=R(0,1180,1080,740,'#22305e')+P('M0,1180 H1080 V1210 H0Z','#3f5b94')+P('M120,1920 L400,1210 H700 L980,1920Z','#2d3f74');
 for(const x of[240,540,840])s+=P(`M${x-44},150 h88 L${x+230},1180 H${x-230}Z`,'url(#beam)','opacity=".34"')+R(x-52,118,104,36,'#0f1d45',8)+R(x-40,148,80,12,'#fff0c2',6);
 s+=R(190,196,700,104,'#14102e',18)+T(540,272,"CHASE'S CARS",76,'url(#gold)',SH+' letter-spacing="5"');return s}
function shelf(x,y,n,sd){let s=R(x-14,y,n*58+28,16,'#8a5a8c',4);const C=['#f08a3c','#2aa198','#e23e57','#ffd166','#6fa8dc','#b48ad0'];for(let i=0;i<n;i++){const c=C[(i*5+sd)%6],h=70+((i*31+sd*17)%40);s+=((i+sd)%3?R(x+i*58+4,y-h,46,h,c,7)+R(x+i*58+4,y-h*.62,46,h*.28,lt(c,.6)):P(`M${x+i*58+10},${y} v${-h*.6} q0,-18 10,-24 v-18 h14 v18 q10,6 10,24 v${h*.6}Z`,c))}return s}
const door=(open)=>{ // our logo, flat version
 return P('M-190,330 V-120 C-190,-360 190,-360 190,-120 V330Z','#24507a')+P('M-150,330 V-112 C-150,-306 150,-306 150,-112 V330Z','url(#gold)')+
 P(`M-150,330 V-112 C-150,-250 -70,-262 ${open},-240 L${open},352Z`,'#31618a')+P(`M-126,40 V-104 C-124,-180 -90,-206 ${open-26},-204 V40Z`,'#24507a')+P(`M-126,286 V92 H${open-26} V302Z`,'#24507a')+S(`M${open},-240 V352`,'#ffe7ae',5)+`<circle cx="${open-16}" cy="62" r="13" fill="#ffc14d"/>`+S('M-190,330 V-120 C-190,-360 190,-360 190,-120 V330','#3c77a6',12)};
