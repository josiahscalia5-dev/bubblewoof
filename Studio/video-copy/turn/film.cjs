// film.cjs folder scale steps part parts [frames...] : the pictures of the move
const {serve}=require('../r2/stage/stage.cjs'),{chromium}=require('playwright'),fs=require('fs');
(async()=>{const [dir,sc,st,pt,ps,...only]=process.argv.slice(2),k=+sc;fs.mkdirSync(dir,{recursive:true});const s=await serve({'turn.html':__dirname+'/turn.html','turn.js':__dirname+'/turn.js','path.js':__dirname+'/path.js','tex/':__dirname+'/tex/'}),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();
 p.on('pageerror',e=>console.log('ERROR',e.message));await p.goto(`http://127.0.0.1:${s.address().port}/turn.html`);await p.addScriptTag({url:'path.js'});await p.evaluate(([w,h])=>setup(w,h),[Math.round(576*k),Math.round(1120*k)]);const N=await p.evaluate(()=>PATH.N);
 const list=(only.length?only.map(Number):[...Array(N).keys()]).filter((f,i)=>i%+ps===+pt);
 for(const f of list){const q=Date.now(),t=f/(N-1);const n=Math.max(4,Math.round(+st*(.45+.55*Math.sin(Math.PI*t))));const d=await p.evaluate(([t,o])=>shot(t,o),[t,{n,dt:.62/(N-1)}]);fs.writeFileSync(`${dir}/${String(f).padStart(3,'0')}.png`,Buffer.from(d,'base64'));if(f<2||f===20)console.log(f,'steps',n,'ms',Date.now()-q)}
 await b.close();s.close()})().catch(e=>{console.error(e);process.exit(1)});
