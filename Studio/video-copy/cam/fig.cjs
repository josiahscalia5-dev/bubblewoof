// fig.cjs plan.json folder part parts : him alone (3D figure of turn/), one picture per entry of the plan {view:[x,y,w,h],px:[w,h],list:{name:[[th,d,h,hy,s,pose],...]}}
const {serve}=require('../r2/stage/stage.cjs'),{chromium}=require('playwright'),fs=require('fs');
(async()=>{const [pl,out,pt,ps]=process.argv.slice(2),A=JSON.parse(fs.readFileSync(pl)),T=__dirname+'/../turn/';const s=await serve({'turn.html':T+'turn.html','turn.js':__dirname+'/fig.js','tex/':T+'tex/'}),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();
 p.on('pageerror',e=>console.log('ERROR',e.message));await p.goto(`http://127.0.0.1:${s.address().port}/turn.html`);await p.evaluate(a=>setup(...a),A.px);await p.evaluate(v=>view(v),A.view);fs.mkdirSync(out,{recursive:true});let i=0;
 for(const k in A.list){if(i++%(+ps||1)!==(+pt||0))continue;const t=Date.now(),d=await p.evaluate(l=>fig(l),A.list[k]);fs.writeFileSync(`${out}/${k}.png`,Buffer.from(d,'base64'));console.log(k,((Date.now()-t)/1000).toFixed(1),'s')}
 await b.close();s.close()})().catch(e=>{console.error(e);process.exit(1)});
