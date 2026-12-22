// lazy.cjs : phones that are difficult at the start, in real time. "none" = the phone loads no video before it is asked to play (data saver);
//  "stuck" = the first room's film does not come at all, then a tap tries again; "slow" = its first picture needs 24 seconds (longer than the old limit)
'use strict';const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web',C='/tmp/claude-0/s/518830892029/scratchpad/cut/',HERE='/tmp/claude-0/s/518830892029/scratchpad/';
const map={'art/tunnel.mp4':HERE+'r1/stage/quick.webm','art/tube.mp4':HERE+'r2/stage/tube.webm','art/landing.mp4':C+'landing.webm','art/whirlpool.mp4':C+'whirlpool.webm','art/turn.mp4':C+'turn.webm'};
const T={html:'text/html',js:'application/javascript',webp:'image/webp',ttf:'font/ttf',webm:'video/webm',png:'image/png'};
(async()=>{
  const how=process.argv[2]||'none';let hold=how==='stuck'?1e9:how==='slow'?24000:0;
  const s=http.createServer(async(q,r)=>{const name=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html',file=map[name]||path.join(WEB,name);
    if(!fs.existsSync(file)){r.writeHead(404);r.end();return}
    if(name==='index.html'){let t=fs.readFileSync(file,'utf8');if(how==='none')t=t.replaceAll('preload="auto"','preload="none"');if(how==='stuck')t=t.replace('<script>','<script>window.setTimeout=(f=>(g,ms,...a)=>f(g,ms>=60000?3000:ms,...a))(window.setTimeout);');r.writeHead(200,{'Content-Type':'text/html'});r.end(t);return}
    const size=fs.statSync(file).size,m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');let a=0,b=size-1;if(m){a=+m[1];if(m[2])b=Math.min(b,+m[2])}
    if(name==='art/tunnel.mp4'&&!/-524287$/.test(q.headers.range||'')&&hold){await new Promise(y=>{const t0=Date.now(),k=setInterval(()=>{if(Date.now()-t0>=hold){clearInterval(k);y()}},100)})}
    const h={'Content-Type':T[file.split('.').pop()],'Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Length':b-a+1};if(m)h['Content-Range']=`bytes ${a}-${b}/${size}`;r.writeHead(m?206:200,h);fs.createReadStream(file,{start:a,end:b}).on('error',()=>{}).pipe(r)}).listen(0,'127.0.0.1');
  await new Promise(y=>s.on('listening',y));
  const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:200,height:434}});
  const said=[];p.on('pageerror',e=>said.push('ERROR '+e.message));p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/ReadPixels|404/.test(m.text()))said.push(m.text())});
  const t0=Date.now(),sec=()=>((Date.now()-t0)/1000).toFixed(1)+' s';
  await p.goto(`http://127.0.0.1:${s.address().port}/index.html`);
  if(how==='stuck'){
    await p.waitForFunction(()=>/try again/.test(document.getElementById('await').textContent),undefined,{timeout:20000});console.log(sec(),'says:',JSON.stringify(await p.locator('#await').innerText()));
    await p.screenshot({path:HERE+'../stuck.png'});hold=0;await p.mouse.click(100,250);console.log(sec(),'tapped');
  }
  await p.waitForFunction(()=>typeof BW!=='undefined'&&BW.app,undefined,{timeout:60000});console.log(sec(),'started; the message box says',JSON.stringify(await p.evaluate(()=>document.getElementById('await').textContent)));
  const state=()=>p.evaluate(()=>[...document.querySelectorAll('video')].map(v=>(v.src.split('/').pop()||'-')+' ready '+v.readyState+' at '+v.currentTime.toFixed(2)+(v.paused?' stands':' runs')+(v.muted?' muted':'')).join(' | '));console.log(sec(),await state());
  const box=await p.locator('#quick').boundingBox();await p.mouse.click(box.x+box.width/2,box.y+box.height/2);
  await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>1.8,undefined,{timeout:30000});console.log(sec(),'rides;',await state());
  await p.evaluate(()=>{BW.app.film.now.v.currentTime=11.2;BW.app.g.t=11.2});await p.waitForFunction(()=>BW.app.film.at===1&&BW.app.g.t>14.5,undefined,{timeout:30000});console.log(sec(),'second room;',await state(),'sound on:',await p.evaluate(()=>BW.app.soundOn));
  console.log(how,said.length?'said: '+said.slice(0,4).join(' / '):'no errors');await b.close();s.close();s.closeAllConnections();
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
