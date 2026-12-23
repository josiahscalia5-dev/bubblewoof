// app.cjs : the finished game in a phone sized window of the test browser, one picture at a time. open({w,h,dpr,k}) -> {page,said,close,shot}. In the page: turn(ms), touch(type,x,y), pilot(BW.app.g).
// The browser here cannot open phone films, so films behave as if they could not start (stub: they end at once), unless real films in webm are given with MOVIES=folder.
'use strict';const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web',PY=__dirname,TYPES={html:'text/html',js:'application/javascript',webp:'image/webp',ttf:'font/ttf',mp4:'video/mp4',webm:'video/webm',jpg:'image/jpeg',png:'image/png',m4a:'audio/mp4',ogg:'audio/ogg',mp3:'audio/mpeg',json:'application/json'};
function serve(){return new Promise(ok=>{const s=http.createServer((q,r)=>{let n=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html',f=n==='pilot.js'?PY+'/pilot.js':path.join(WEB,n);
  if(process.env.MOVIES&&n.endsWith('.mp4')){const m=path.join(process.env.MOVIES,path.basename(n).replace('.mp4','.webm'));if(fs.existsSync(m))f=m}
  if(!fs.existsSync(f)||!fs.statSync(f).isFile()){r.writeHead(404);return r.end()}
  const size=fs.statSync(f).size,m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||''),h={'Content-Type':TYPES[f.split('.').pop()]||'application/octet-stream','Accept-Ranges':'bytes','Cache-Control':'no-store'};let a=0,b=size-1;if(m){a=+m[1];if(m[2])b=Math.min(b,+m[2]);h['Content-Range']=`bytes ${a}-${b}/${size}`}h['Content-Length']=b-a+1;r.writeHead(m?206:200,h);fs.createReadStream(f,{start:a,end:b}).pipe(r)}).listen(0,'127.0.0.1',()=>ok(s))})}
async function open({w=400,h=867,dpr=1.35,samples=4,real=false,query='',seed=5}={}){
  const server=await serve(),browser=await chromium.launch({args:['--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'],env:{...process.env,CHROMIUM_WEBGL_RENDERER:'swiftshader-llvm'}}),page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:dpr}),said=[];
  page.on('pageerror',e=>said.push('ERROR '+(e.stack||e.message).split('\n').slice(0,5).join(' | ')));page.on('console',m=>{if(['error','warning'].includes(m.type())&&!/ReadPixels|Failed to load resource|GPU stall/.test(m.text()))said.push(m.type()+' '+m.text())});
  if(!real)await page.addInitScript(()=>{let T=1000,list=[];window.requestAnimationFrame=f=>{list.push(f);return list.length};performance.now=()=>T;Element.prototype.setPointerCapture=()=>{};
    window.turn=ms=>{T+=ms;const a=list;list=[];for(const f of a)f(T)};
    window.touch=(type,x,y,id=7)=>{const e=new PointerEvent('pointer'+type,{pointerId:id,isPrimary:true,clientX:x,clientY:y,bubbles:true,cancelable:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:T});document.getElementById('menu').dispatchEvent(e)}});
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html${query}`);
  await page.waitForFunction(()=>typeof BW!=='undefined'&&BW.app||/not|could|missing/i.test(document.getElementById('await').innerText),undefined,{polling:100,timeout:90000}).catch(()=>{});
  if(!await page.evaluate(()=>!!(typeof BW!=='undefined'&&BW.app)))throw new Error('The game did not start: '+await page.evaluate(()=>document.getElementById('await').innerText)+'\n'+said.join('\n'));
  await page.addScriptTag({url:'/pilot.js'});await page.evaluate(([n,seed])=>{const p=BW.app.paint;p.rnd=BW.rng(seed);if(p.samples!==n){p.samples=n;p.sheets=null}p.pace=()=>{}},[samples,seed]);
  const shot=async(file,W=w,H=h)=>{const d=await page.evaluate(([W,H])=>{const e=window.sheet=window.sheet||document.createElement('canvas');e.width=W;e.height=H;const k=e.getContext('2d'),a=BW.app;a.paint.painted='';a.hudKey='';a.draw();k.imageSmoothingQuality='high';k.fillStyle='#000';k.fillRect(0,0,W,H);if(!['title','clip','worlds'].includes(a.mode))k.drawImage(document.getElementById('water'),0,0,W,H);k.drawImage(document.getElementById('menu'),0,0,W,H);return e.toDataURL('image/jpeg',.93).split(',')[1]},[W,H]);fs.writeFileSync(file,Buffer.from(d,'base64'))};
  return {page,browser,server,said,shot,close:async()=>{await browser.close();server.close()}};
}
module.exports={open,serve};
if(require.main===module)(async()=>{      // a quick look: node app.cjs NAME step step ... ; a step is JavaScript that runs in the page, then a picture is taken
  const [name,...steps]=process.argv.slice(2),o=await open({});try{let i=0;for(const s of steps){const r=await o.page.evaluate(s=>{const r=(0,eval)(s);return r===undefined||typeof r==='object'?null:r},s);await o.shot('/tmp/claude-0/s/518830892029/scratchpad/v3/shots/'+name+(i++)+'.jpg');if(r!==null)console.log(r)}console.log('said:',o.said.slice(0,6).join('\n')||'nothing')}finally{await o.close()}
})().catch(e=>{console.error(String(e).slice(0,2500));process.exit(1)});
