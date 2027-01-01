// node tools/toon/stills.js <outdir> [names]: renders the sample frames of odr_stills.html
const {chromium}=require('playwright'),path=require('path');(async()=>{const out=process.argv[2],n=process.argv[3]?process.argv[3].split(','):['cast','hook','title','store'];
const b=await chromium.launch(),p=await b.newPage({viewport:{width:2400,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'odr_stills.html'));for(const k of n){await p.evaluate(async k=>{show(k);await document.fonts.ready},k);await p.waitForTimeout(150);await p.locator('svg').first().screenshot({path:`${out}/${k}.png`})}await b.close()})()
