// shot.cjs OUT WxH s1,s2,... : pictures of the new ride at these places of the river, played by the pilot. HTML page with only the ride, no menus.
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web',S='/tmp/claude-0/s/518830892029/scratchpad/v3/';
const [out='a',size='405x877',places='20,60']=process.argv.slice(2),[W,H]=size.split('x').map(Number),K=Number(process.env.K||1.333),EX=process.env.EX||'';
const html=`<!doctype html><style>body{margin:0;background:#000}canvas{width:${W}px;height:${H}px;display:block}</style><canvas id=c></canvas>
<script src=/base.js></script><script src=/course.js></script><script src=/ride.js></script><script src=/glsl.js></script><script src=/painter.js></script><script src=/scene.js></script><script src=/pilot.js></script>
<script>
let g,p,t=0;const errs=[];window.onerror=(m,u,l)=>errs.push(m+' '+u+':'+l);
async function begin(){const art={};await Promise.all(['wave','foam','steel','neon','goods','laundry','spray','pip'].map(n=>{const i=art[n]=new Image();i.src='/art/'+n+'.webp';return i.decode()}));
 const T=performance.now();g=new BW.Ride();p=new BW.Painter(document.getElementById('c'),art,{samples:${process.env.MS||4}});p.rnd=BW.rng(5);p.size(${Math.round(W*K)},${Math.round(H*K)});p.calm=${process.env.CALM?1:0}===1;${EX};return Math.round(performance.now()-T)}
function to(s){const h=1/60;while(g.s<s-3&&g.status==='riding'){pilot(g);g.step(h);t+=h}g.news.length=0;p.clock=t;p.frame=p.frame||{};
 while(g.s<s&&g.status==='riding'){for(let k=0;k<2;k++){pilot(g);g.step(h);t+=h}p.draw(g,t,${W}/${H})}
 {const q=new Uint8Array(4);p.gl.readPixels(0,0,1,1,p.gl.RGBA,p.gl.UNSIGNED_BYTE,q)}const T=performance.now();p.draw(g,t,${W}/${H});const px=new Uint8Array(4);p.gl.readPixels(0,0,1,1,p.gl.RGBA,p.gl.UNSIGNED_BYTE,px);return {s:g.s.toFixed(1),x:g.x.toFixed(2),h:g.h.toFixed(2),v:g.v.toFixed(1),t:g.t.toFixed(1),keep:g.keep.join('+'),ms:Math.round(performance.now()-T),cards:p.cards.n/4,err:p.gl.getError(),errs:errs.splice(0),url:document.getElementById('c').toDataURL('image/jpeg',.93)}}
</script>`;
(async()=>{
 const server=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(u==='/'){r.setHeader('content-type','text/html');return r.end(html)}const f=u==='/pilot.js'?S+'py/pilot.js':path.join(WEB,u);if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('.js')?'text/javascript':f.endsWith('.webp')?'image/webp':'application/octet-stream');fs.createReadStream(f).pipe(r)}).listen(0);
 const b=await chromium.launch({args:['--ignore-gpu-blocklist'],env:{...process.env,CHROMIUM_WEBGL_RENDERER:'swiftshader-llvm'}});
 try{const page=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});page.on('console',m=>{if((m.type()!=='log'||/error/i.test(m.text()))&&!/ReadPixels/.test(m.text()))console.log('page:',m.text().slice(0,1500))});page.on('pageerror',e=>console.log('page error:',String(e).slice(0,1500)));
 await page.goto('http://127.0.0.1:'+server.address().port+'/');console.log('ready after',await page.evaluate(()=>begin()),'ms');
 for(const s of places.split(',').map(Number)){const r=await page.evaluate(s=>to(s),s);fs.writeFileSync(S+`shots/${out}_${String(s).padStart(4,'0')}.jpg`,Buffer.from(r.url.split(',')[1],'base64'));delete r.url;console.log(JSON.stringify(r))}
 }finally{await b.close();server.close()}
})().catch(e=>{console.error(String(e).slice(0,3000));process.exit(1)});
