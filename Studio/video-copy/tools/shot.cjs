// shot.cjs out-folder shot...   {"m":"tube","n":"name","x":0,"vx":0,"h":0,"w":1080,"hh":2340}
'use strict';const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const root=path.resolve(process.env.BW_WORK||path.join(__dirname,'..'),process.env.BW_WORK?'room2/game':'game'),[out,...shots]=process.argv.slice(2);
const T={'.html':'text/html','.js':'text/javascript','.png':'image/png'};
const s=http.createServer((q,r)=>{const f=path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/^\/$/,'/index.html'));
 fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'Content-Type':T[path.extname(f)]||'application/octet-stream'});r.end(b)})});
s.listen(0,'127.0.0.1',async()=>{let b;try{b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:360,height:780}});p.on('pageerror',e=>console.log('PAGE',e.message));p.on('console',m=>console.log('LOG',m.text()));
 await p.goto(`http://127.0.0.1:${s.address().port}/index.html`);
 for(const raw of shots){const o=JSON.parse(raw);const d=await p.evaluate(async o=>{const R=window.ride;window.M=window.M||{};const m=M[o.m]=M[o.m]||await R.load(o.m);
   R.size(o.w||1080,o.hh||2340);R.draw(m,Object.assign({x:0,vx:0,h:0},o));const u=R.cv.toDataURL('image/png').split(',')[1];return[u,R.gl.getError()]},o);
  fs.writeFileSync(path.join(out,(o.n||o.m)+'.png'),Buffer.from(d[0],'base64'));console.log(o.n||o.m,'gl',d[1])}
 }catch(e){console.error(String(e).slice(0,1500));process.exitCode=1}finally{if(b)await b.close();s.close()}});
