const {chromium}=require('playwright');
const path=require("path"),fs=require('fs'),{pathToFileURL}=require('url');
const W=Number(process.env.W||540),H=Number(process.env.H||960);
const root=path.resolve(__dirname,'../../Game/web');
// Optional Mesa software rendering for Linux machines with no hardware GPU.
// Keep Chromium's SwiftShader path as the portable default.
const mesa=process.env.BW_GL==='mesa';
const flags=['--disable-dev-shm-usage','--use-gl=angle','--mute-audio','--no-first-run','--disable-backgrounding-occluded-windows','--disable-background-timer-throttling','--disable-renderer-backgrounding'];
if(mesa)flags.push('--ignore-gpu-blocklist','--enable-webgl','--use-angle=gl-egl','--ozone-platform=headless','--disable-software-rasterizer','--enable-gpu');
else flags.push('--enable-unsafe-swiftshader','--use-angle=swiftshader');
const env=mesa?{...process.env,EGL_PLATFORM:'surfaceless',LIBGL_ALWAYS_SOFTWARE:'1',LP_NUM_THREADS:process.env.LP_NUM_THREADS||'4'}:process.env;
async function run(fn,where) {
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:flags,env});
const base=path.resolve(__dirname,'../..');
const server=require('node:http').createServer((req,res)=>{
  const file=path.resolve(base,'.'+decodeURIComponent(req.url.split('?')[0]));
  if(!file.startsWith(base+'/')||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end();return}
  const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript','.png':'image/png','.webp':'image/webp','.mp4':'video/mp4','.woff2':'font/woff2','.css':'text/css'}[path.extname(file)];
  const stat=fs.statSync(file);
  if(req.headers.range){
    const [from,to]=req.headers.range.slice(6).split('-'),start=Number(from),end=to?Number(to):stat.size-1;
    res.writeHead(206,{'Content-Type':mime,'Accept-Ranges':'bytes','Content-Range':'bytes '+start+'-'+end+'/'+stat.size,'Content-Length':end-start+1});fs.createReadStream(file,{start,end}).pipe(res);
  }else{res.writeHead(200,{'Content-Type':mime||'application/octet-stream','Content-Length':stat.size,'Accept-Ranges':'bytes'});fs.createReadStream(file).pipe(res)}
});
await new Promise(go=>server.listen(0,'127.0.0.1',go));
const localURL=file=>'http://127.0.0.1:'+server.address().port+'/'+path.relative(base,file);
try {
const p=await b.newPage({viewport:{width:W,height:H},hasTouch:true,isMobile:true});
p.on('pageerror',e=>console.error('ERROR',e));
p.on('console',m=>{if(!m.text().includes('GPU stall'))console.log(m.type(),m.text().slice(0,2000))});
if(where==='scene') {
const source=['track','play','quality','gl','shading','channel','render','park','objects','toy','effects','sound','ui','arrival','story'].filter(n=>fs.existsSync(root+'/'+n+'.js'));
fs.writeFileSync(path.join(__dirname,'scene.local.html'),'<meta name="viewport" content="width=device-width,initial-scale=1"><style>*{margin:0}body{background:black}canvas{position:absolute;inset:0;}</style><canvas id=gfx></canvas><canvas id=hud></canvas>'+source.map(k=>'<script src="../../Game/web/'+k+'.js"></script>').join(''));
await p.goto(localURL(path.join(__dirname,'scene.local.html')));
await p.evaluate(async ({W,H})=>{
 const a=window.art={};await Promise.all(['ripples','yarn','plush','cover','basket','door','smile','return','nest'].map(async name=>{
 let image=a[name]=new Image();image.src='../../Game/web/art/'+name+'.webp';await image.decode();
 }));
 if(!BW.Toy)BW.Toy=class{draw(){}};
 const start=performance.now();
 const r=window.r=new BW.Paint(document.getElementById('gfx'),a);
 window.hud=document.getElementById('hud');hud.width=W;hud.height=H;
 r.size(W,H);console.log('renderer ready',performance.now()-start);
 window.g=new BW.Ride();window.sim=(s,opts={})=>{
   const t=performance.now();Object.assign(g,{s},opts);
   r.draw(g,opts.t??s/13.2);
   if(BW.testHUD)BW.testHUD(hud,r);
   const out=document.createElement('canvas');out.width=W;out.height=H;
   const c=out.getContext('2d');c.drawImage(gfx,0,0);c.drawImage(hud,0,0);
   const data=out.toDataURL('image/png').split(',')[1];
   console.log(s.toFixed(2),Math.round(performance.now()-t)+' ms',r.gl.getError());
   return data;
 };
}, {W,H})
} else if(where)await p.goto(localURL(path.resolve(where)))
return await fn(p)
}finally{server.close();await b.close()}
}
async function gallery(p){
 for(let v of process.argv.slice(2)){
  const opts=v.split(',').map(Number);
  const data=await p.evaluate(o=>{
   const [s,x=0,h=0,boost=0,orbit=0,vx=0]=o;
   g.reset();return sim(s,{stage:BW.roomAt(s),arrival:Math.max(0,BW.ARRIVAL-(BW.FINISH-s)/9.4),x,jump:h,boost,orbit,vx,follow:x,t:s/13.2,air:h?.71:-1})
  },opts);
  fs.writeFileSync(path.resolve(__dirname,'../work/'+(process.env.OUT||'frame')+'-'+v+'.png'),Buffer.from(data,'base64'));
 }
}
module.exports={run,W,H,root};
if(require.main===module)run(gallery,'scene').catch(e=>{console.error(e);process.exit(1)})
