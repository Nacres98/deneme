// node render.js still <out.jpg-dir> t1,t2,.. | node render.js part k/n <out.mp4>
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path');const TL=JSON.parse(require('fs').readFileSync(__dirname+'/tl.json'));
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});let bad=0;p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});
await p.goto('file://'+path.join(__dirname,'page.html'));await p.evaluate(async()=>{for(const f of['900 40px Montserrat','40px Shoulders','40px Homemade'])await document.fonts.load(f)});
const shot=t=>p.evaluate(t=>{show(t)},t).then(()=>p.screenshot({type:'jpeg',quality:96}));
if(process.argv[2]=='still'){for(const t of process.argv[4].split(',')){require('fs').writeFileSync(`${process.argv[3]}/${(+t).toFixed(2).padStart(6,'0')}.jpg`,await shot(+t))}}
else{const N=Math.round(TL.dur*30),q=process.argv[3],fr=q.includes('-')?q.split('-').map(Number):null,[k,n]=q.split('/').map(Number),a=fr?fr[0]:Math.floor(N*(k-1)/n),z=fr?fr[1]:Math.floor(N*k/n);   // k/n, or frames a-z (z not included)
const f=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-threads','1',process.argv[4]],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){const d=await shot((i+.5)/30);if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r));if((i-a)%150==0)console.log(k,i-a,'/',z-a)}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close();process.exit(bad?1:0)})()
