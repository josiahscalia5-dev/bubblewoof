// lazy.cjs : phones that are difficult at the start, in real time. "none" = the phone loads no video before it is asked to play (data saver);
//  "stuck" = the first room's film does not come at all, then a tap tries again; "slow" = its first picture needs 24 seconds (longer than the old limit);
//  "one", "fail" = a weak phone that cannot open the second room's film while the first one is open (it waits, or it reports an error);
//  "wait" = like "one", and the player pauses and goes on just while the game waits for the second film;
//  "busy" = the phone does nothing at all for half a second, again and again, just at the golden doorway;
//  "lost" = the film breaks off in the middle of the first room: main menu and Quick play must start a new ride;
//  "noturn" = the phone never opens the camera's film, "late" = only after the first two seconds: Play, Skip
'use strict';const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web',C='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cut/',HERE='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/';
const map={'art/tunnel.mp4':HERE+'r1/stage/quick.webm','art/tube.mp4':HERE+'r2/stage/tube.webm','art/landing.mp4':C+'landing.webm','art/whirlpool.mp4':C+'whirlpool.webm','art/turn.mp4':C+'turn.webm'};
const T={html:'text/html',js:'application/javascript',webp:'image/webp',ttf:'font/ttf',webm:'video/webm',png:'image/png'};
(async()=>{
  const how=process.argv[2]||'none';let full=['one','fail','wait'].includes(how),broken=how==='lost',noturn=how==='noturn'||how==='late',hold=how==='stuck'?1e9:how==='slow'?24000:0;
  const s=http.createServer(async(q,r)=>{const name=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html',file=map[name]||path.join(WEB,name);
    if(!fs.existsSync(file)){r.writeHead(404);r.end();return}
    if(name==='index.html'){let t=fs.readFileSync(file,'utf8');if(how==='none')t=t.replaceAll('preload="auto"','preload="none"');if(how==='stuck')t=t.replace('<script>','<script>window.setTimeout=(f=>(g,ms,...a)=>f(g,ms>=60000?3000:ms,...a))(window.setTimeout);');r.writeHead(200,{'Content-Type':'text/html'});r.end(t);return}
    const size=fs.statSync(file).size,m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');let a=0,b=size-1;if(m){a=+m[1];if(m[2])b=Math.min(b,+m[2])}
    if(name==='art/tunnel.mp4'&&!/-524287$/.test(q.headers.range||'')&&hold){await new Promise(y=>{const t0=Date.now(),k=setInterval(()=>{if(Date.now()-t0>=hold){clearInterval(k);y()}},100)})}
    if(name==='art/tube.mp4'&&!/-524287$/.test(q.headers.range||'')&&full){if(how==='fail'){r.writeHead(404);r.end();return}let gone=false;r.on('close',()=>{gone=true});while(full&&!gone)await new Promise(y=>setTimeout(y,40));if(gone)return}
    if(name==='art/turn.mp4'&&noturn){r.writeHead(404);r.end();return}
    const h={'Content-Type':T[file.split('.').pop()],'Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Length':b-a+1};if(m)h['Content-Range']=`bytes ${a}-${b}/${size}`;r.writeHead(m?206:200,h);const from=fs.createReadStream(file,{start:a,end:b}).on('error',()=>{});
    if(name==='art/tunnel.mp4'&&broken){let at=a;from.on('data',d=>{const x=Math.max(0,size*.4-at|0);if(at+d.length>size*.4)d.fill(0x5a,Math.min(x,d.length));at+=d.length;if(!r.write(d)){from.pause();r.once('drain',()=>from.resume())}});from.on('end',()=>r.end());r.on('close',()=>from.destroy())}
    else from.pipe(r)}).listen(0,'127.0.0.1');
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
  if(noturn){
    const press=async q=>{const x=await p.locator(q).boundingBox();await p.mouse.click(x.x+x.width/2,x.y+x.height/2)};
    await p.waitForTimeout(2000);console.log(sec(),'camera film:',await p.evaluate(()=>{const v=BW.app.movies[2];return v.error?.message+' ready '+v.readyState}));if(how==='late')noturn=false;
    await p.evaluate(()=>{window.seen=[];const k=()=>{const a=BW.app,m=a.mode+(a.mode==='clip'?a.reel:'');if(seen.at(-1)?.[0]!==m)seen.push([m,Math.round(performance.now())]);requestAnimationFrame(k)};k()});
    await press('#play');await p.waitForFunction(()=>BW.app.mode==='clip'&&BW.app.video.currentTime>1,undefined,{timeout:20000});await p.evaluate(()=>{BW.app.video.currentTime=9.6});
    await p.waitForFunction(()=>BW.app.reel===1&&BW.app.video.currentTime>1,undefined,{timeout:20000});await p.evaluate(()=>{BW.app.video.currentTime=5.8});
    await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>1,undefined,{timeout:20000});console.log(sec(),how,'fine:',JSON.stringify(await p.evaluate(()=>seen.map((x,i)=>x[0]+' '+(i?x[1]-seen[i-1][1]:0)+' ms after'))),said.length?said.slice(0,3):'no errors');
    await b.close();s.close();s.closeAllConnections();return;
  }
  const box=await p.locator('#quick').boundingBox();await p.mouse.click(box.x+box.width/2,box.y+box.height/2);
  await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>1.8,undefined,{timeout:30000});console.log(sec(),'rides;',await state());
  if(how==='lost'){
    await p.waitForFunction(()=>BW.app.film.now.v.error,undefined,{timeout:20000});await p.waitForTimeout(500);console.log(sec(),'the film broke off at',await p.evaluate(()=>[BW.app.g.t.toFixed(2),BW.app.film.now.v.error.message].join(' ')));broken=false;
    await p.evaluate(()=>{BW.app.pause();BW.app.set('title')});await p.waitForTimeout(300);const q=await p.locator('#quick').boundingBox();await p.mouse.click(q.x+q.width/2,q.y+q.height/2);
    await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>1&&BW.app.g.t<4,undefined,{timeout:20000});console.log(sec(),'a new ride runs;',await state());
    console.log(how,'fine');await b.close();s.close();s.closeAllConnections();return;        // the browser keeps the broken part of the file for some minutes, so not further
  }
  if(how==='wait'){(async()=>{while(await p.evaluate(()=>!!document.querySelector('[data-file=tunnel]').getAttribute('src')))await p.waitForTimeout(30);
    await p.waitForTimeout(400);await p.evaluate(()=>BW.app.pause());console.log(sec(),'paused while waiting;',await p.evaluate(()=>BW.app.mode+' '+BW.app.g.t.toFixed(2)));await p.screenshot({path:HERE+'../waiting.png'});await p.waitForTimeout(700);
    await p.evaluate(()=>BW.app.resume());console.log(sec(),'goes on');await p.waitForTimeout(600);full=false})().catch(e=>console.log('PAUSE FAILED',e.message))}
  else if(full){const look=setInterval(()=>p.evaluate(()=>!!document.querySelector('[data-file=tunnel]').getAttribute('src')).then(x=>{full=x;if(!x)clearInterval(look)}).catch(()=>{}),30)}
  // Which picture of the first room is on the glass: the last ones (from 311 on) are not finished and must never be seen.
  await p.evaluate(()=>{
    window.shown=[];const F=BW.app.film.films[0].constructor.prototype,up=F.upload,c=document.createElement('canvas');c.width=160;c.height=1;const x=c.getContext('2d',{willReadFrequently:true});
    F.upload=function(gl){up.call(this,gl);const trip=BW.app.film;if(this!==trip.films[0])return;const q=this.v.videoWidth/1920;x.drawImage(this.v,1712*q,1048*q,160*q,1,0,0,160,1);const d=x.getImageData(0,0,160,1).data;let n=0;for(let i=0;i<9;i++)if(d[(16*i+4)*4+1]>127)n|=1<<i;shown.push([n,trip.at?+trip.over.toFixed(2):0])};
  });
  if(how==='busy')await p.evaluate(()=>{const k=()=>{const t=BW.app.film.films[0].time;if(t>11.9&&BW.app.g.t<14.2){const a=performance.now();while(performance.now()-a<500);}requestAnimationFrame(k)};k()});
  await p.evaluate(()=>{window.trip=[];const k=()=>{const f=BW.app.film,g=BW.app.g;trip.push([+(performance.now()/1000).toFixed(3),f.at,+g.t.toFixed(3),+f.time.toFixed(3)]);requestAnimationFrame(k)};k()});
  await p.evaluate(()=>{BW.app.film.now.v.currentTime=11.2;BW.app.g.t=11.2});await p.waitForFunction(()=>BW.app.film.at===1&&BW.app.g.t>14.5,undefined,{timeout:30000}).catch(async e=>{console.log('stands at',await p.evaluate(()=>{const f=BW.app.film;return [BW.app.mode,BW.app.g.status,BW.app.g.t,f.at,f.late,f.called,f.woken,f.failed,f.films.map(x=>[x.held,x.winding,x.v.error?.message,x.v.networkState])].join()}),await state());throw e});console.log(sec(),'second room;',await state(),'sound on:',await p.evaluate(()=>BW.app.soundOn));
  const t=await p.evaluate(()=>trip),i=t.findIndex(x=>x[1]===1);let a=i-1;while(a>0&&t[a-1][2]>t[i-1][2]-.02)a--;console.log('the clock stood still for',(t[i][0]-t[a][0]).toFixed(2),'s before the second room; clock before and after',t[i-1][2],t[Math.min(t.length-1,i+30)][2]);
  const last=await p.evaluate(()=>shown.filter((x,i)=>x[0]>=300&&(!i||shown[i-1][0]!==x[0])));
  console.log('pictures of the first room at the doorway (number, share of the second room):',last.map(x=>x.join(' ')).join(', '));if(last.some(x=>x[0]>310))said.push('FAILED: an unfinished picture of the first room was seen');
  await p.evaluate(()=>{BW.app.film.now.v.currentTime=14.2;BW.app.g.t=27.2});await p.waitForFunction(()=>BW.app.mode==='home'&&BW.app.elapsed>3.6,undefined,{timeout:20000});console.log(sec(),'home;',await state());
  await p.evaluate(()=>BW.app.start());await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.film.at===0&&BW.app.g.t>1,undefined,{timeout:20000});console.log(sec(),'rides again;',await state());
  console.log(how,said.length?'said: '+said.slice(0,4).join(' / '):'no errors');await b.close();s.close();s.closeAllConnections();
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
