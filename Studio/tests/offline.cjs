// Run after 'node Game/scripts/export.cjs'. Chromium is offline throughout.
// Use actual touch input for the game actions, driving requestAnimationFrame
// explicitly so the assertions also work on a slow software GPU.
'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {playScript}=require('./ride.cjs');
const root=path.resolve(__dirname,'../..');
const html=path.resolve(process.argv[2]||path.join(root,'Game/Play.html'));
const out=path.resolve(process.env.CHECK_DIR||path.join(root,'Studio/work/check'));
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||'/usr/bin/chromium',
   args:['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
 try{
  const ctx=await browser.newContext({viewport:{width:360,height:800},isMobile:true,hasTouch:true,offline:true});
  const p=await ctx.newPage(),cdp=await ctx.newCDPSession(p),errors=[],requests=[];
  p.on('pageerror',e=>{console.error(e);errors.push(e.message)});
  // Supply only the self-contained HTML from memory, without a web server.
  // A synthetic origin lets Web Storage behave as it does in the Android app.
  const entry='https://bubble-wash.invalid/Play.html';
  await p.route('**/*',r=>r.abort('internetdisconnected'));
  await p.route(entry,r=>r.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(html)}));
  p.on('request',r=>{if(r.url()!==entry&&/^https?:/i.test(r.url()))requests.push(r.url())});
  await p.addInitScript(()=>{
    const queue=new Map();let next=0,clock=1000;
    window.requestAnimationFrame=cb=>{queue.set(++next,cb);return next};
    window.cancelAnimationFrame=k=>queue.delete(k);
    window.frame=(dt=16.666667)=>{
      const batch=Array.from(queue.values());queue.clear();clock+=dt;
      for(const cb of batch)cb(clock);
    };
  });
  const ready=async()=>{await p.waitForFunction(()=>typeof BW!=='undefined'&&BW.app?.mode==='title',undefined,{timeout:75000,polling:200})};
  await p.goto(entry);await ready();
  const state=()=>p.evaluate(()=>{
    const {mode,g,paint,sound,soundOn}=BW.app;
    return {mode,t:g.t,x:g.x,jump:g.jump,boost:g.boosters,score:g.score,stage:g.stage,clear:g.perfect,
      soundOn,audio:sound.ctx?.state,gl:paint.gl.getError(),valid:[g.vx,g.roll,...paint.cam.R,...paint.cam.U].every(Number.isFinite)};
  });
  const step=async(dt=16.666667)=>p.evaluate(dt=>window.frame(dt),dt);
  async function check(mode){
    const s=await state();assert.equal(s.mode,mode);assert(s.valid);assert.equal(s.gl,0);return s;
  }
  async function button(index){
    const [x,y]=await p.evaluate(i=>{const a=BW.app,b=a.buttons.at(i),r=a.canvas.getBoundingClientRect();
      if(!b)throw Error(a.mode+' has no button '+i);
      return [r.left+b.x*r.width/a.W,r.top+b.y*r.height/a.H]},index);
    await p.touchscreen.tap(x,y);await step();
  }
  async function snap(name){
    const d=await p.evaluate(()=>{
      const a=BW.app;a.draw();
      const c=document.createElement('canvas');c.width=a.canvas.width;c.height=a.canvas.height;
      const q=c.getContext('2d');q.drawImage(a.paint.canvas,0,0,c.width,c.height);q.drawImage(a.canvas,0,0);
      return c.toDataURL().split(',')[1];
    });fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(d,'base64'));
  }
  const touch=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:1}]});
  await step();
  const initial=await p.evaluate(()=>({online:navigator.onLine,font:document.fonts.check('900 18px Pillow'),
   images:Object.values(BW.app.art).filter(a=>a.complete&&a.naturalWidth>0).length,fonts:[...document.fonts].map(f=>f.status)}));
  console.log('Offline boot',initial);assert(initial.font);assert.equal(initial.images,9);
  assert.equal(await p.evaluate(()=>fetch('/connection-probe').then(()=>true,()=>false)),false);
  assert.deepEqual(requests.splice(0),[new URL('/connection-probe',entry).href]);
  await snap('title');await button(2);await check('play');
  await step(80);assert((await check('play')).t>0);
  // A touchMove may be coalesced until Chromium's next compositor cycle.
  // Wait for dispatch before advancing the independent simulation clock.
  const inputSeen=fn=>p.waitForFunction(fn,undefined,{polling:30,timeout:10000});
  await touch('touchStart',185,610);await touch('touchMove',104,608);
  await inputSeen(()=>BW.app.g.target<-.3);await step(100);
  assert((await check('play')).x<-.3);
  await touch('touchMove',246,610);await inputSeen(()=>BW.app.g.target>.3);
  await step(100);await step(100);
  assert((await check('play')).x>0);
  await touch('touchMove',246,480);await touch('touchEnd');
  await inputSeen(()=>BW.app.g.air>=0&&BW.app.drag.id===null);await step(100);
  const jumping=await check('play');assert(jumping.jump>0);
  assert.equal(jumping.audio,'running');
  await snap('touch-jump');
  await button(0);const frozen=await check('pause');await snap('pause');await step(100);assert.equal((await state()).t,frozen.t);
  await button(0);assert.equal((await check('play')).t,frozen.t);
  await step(60);assert((await check('play')).t>frozen.t);
  await p.evaluate(()=>window.gameBackground());await step();await check('pause');
  await button(2);assert(!(await state()).soundOn);await snap('pause-muted');
  assert(await p.evaluate(()=>window.gameBack()));await step();await check('title');
  assert(!await p.evaluate(()=>window.gameBack()));
  await p.reload();await ready();await step();assert(!(await state()).soundOn);
  await button(1);assert((await state()).soundOn);
  console.log('Offline images and font, Quick play, drag both ways, jump, pause, resume, audio and mute persistence passed.');
  await button(0);await check('clip');
  // Freeze the decoder at the midpoint of a precise movie frame. A slow GPU
  // can otherwise advance past the cut while it reads back the screenshot.
  await p.waitForFunction(()=>BW.app.video.readyState>=2,undefined,{polling:50,timeout:30000});
  for (const [frame,name] of [[0,'intro'],[96,'loading'],[144,'start-washer'],[168,'alone'],[227,'surprise'],[228,'whirlpool'],[384,'smile']]){
    await p.evaluate(async frame=>{
      const v=BW.app.video;
      v.pause();
      await new Promise((resolve,reject)=>{
        v.addEventListener('seeked',resolve,{once:true});
        v.addEventListener('error',()=>reject(new Error('Cannot seek movie')),{once:true});
        v.currentTime=(frame+.5)/24;
      });
    },frame);
    assert.equal(await p.evaluate(()=>Math.floor(BW.app.video.currentTime*24)),frame);
    await check('clip');await snap(name);
  }
  await button(0);await check('play');await step(33);await check('play');
  await p.evaluate(()=>{BW.app.advance(101);window.frame()});await check('late');await snap('retry');
  await button(0);assert.equal((await check('play')).score,0);
  await p.evaluate(()=>{BW.app.pause();window.gameBack();window.frame()});
  await button(0);await check('clip');
  const movieTime=async t=>p.waitForFunction(t=>BW.app.video.currentTime>t,t,{polling:30,timeout:25000});
  await movieTime(.1);
  await p.evaluate(()=>BW.app.pause());await check('pause');
  assert(await p.evaluate(()=>BW.app.video.paused));await button(0);await check('clip');
  await movieTime(9.31);await step();await check('clip');
  await movieTime(9.60);await step();await check('clip');
  await p.waitForFunction(()=>BW.app.video.ended||!!BW.app.video.error,undefined,{polling:200,timeout:45000});
  const movie=await p.evaluate(()=>{const v=BW.app.video;return [v.currentTime,v.videoWidth,v.videoHeight,v.error?.message||null]});
  assert.equal(movie[3],null); assert(Math.abs(movie[0]-16.048)<.02);assert(movie[1]>0);
  await step();await check('orbit');await snap('orbit');
  await p.evaluate(()=>{BW.app.advance(1.90);window.frame()});await check('play');await step();await check('play');
  console.log('Story, Skip, idle timeout, retry, offline movie and camera handoff passed.',movie);
  for(const [width,height,top,bottom] of [[320,568,0,0],[360,800,36,25],[393,873,43,34],[412,915,39,30],[432,864,0,20],[768,1024,24,25],[915,412,0,0]]){
    await p.setViewportSize({width,height});
    const info=await p.evaluate(([t,b])=>{
      const a=BW.app;a.set('title');window.safeFrame(t,0,b,0);
      const r=a.root.getBoundingClientRect(),ok=a.buttons.every(e=>e.x-e.w/2>=0&&e.x+e.w/2<=a.W&&e.y-e.h/2>=a.safe.top&&e.y+e.h/2<=a.H-a.safe.bottom);
      return {w:r.width,h:r.height,ok,top:a.safe.top*r.width/400,bottom:a.safe.bottom*r.width/400};
    },[top,bottom]);
    assert(info.ok&&info.top>=top-.01&&info.bottom>=bottom-.01);
    await snap('menu-'+width);
    await button(2);await check('play');await snap('play-'+width);
    console.log('Viewport and safe controls passed',width,height);
  }
  await p.setViewportSize({width:360,height:800});
  await p.evaluate(()=>{window.safeFrame(0,0,0,0);BW.app.start()});
  await step();await p.keyboard.down('ArrowRight');
  for(let i=0;i<6;i++)await step(100);
  await p.keyboard.up('ArrowRight');
  assert((await check('play')).x>2);
  await snap('edge-right');
  await p.keyboard.press('Space');await step(100);assert((await check('play')).jump>0);
  await p.keyboard.press('Escape');await step();await check('pause');
  await p.keyboard.press('Enter');await step();await check('play');
  console.log('Keyboard steering to the edge, jump, pause and resume passed.');
  await p.evaluate(()=>{window.safeFrame(0,0,0,0);BW.app.start()});
  await p.evaluate(playScript);
  await p.evaluate(()=>window.beginRide());
  const events=[],scores={899:87,1799:194,2699:304,3599:350};
  for(const n of [0,899,960,1120,1295,1480,1799,1800,1960,2320,2699,2700,2940,3150,3370,3419,3420,3458,3465,3519,3520,3599]){
    const result=await p.evaluate(n=>{const {data,...r}=window.rideFrame(n);return r},n);
    await check(n<3420?'play':'home');console.log(n,result.mode,result.stage,result.score,result.time.toFixed(5));
    assert.equal(result.stage,Math.floor(n/900));
    if(n in scores)assert.equal(result.score,scores[n]);
    assert(Math.abs(result.time-(n<3420?n/60:57-1/120))<.00001);
    events.push(...result.events);
    await snap('endtoend-'+n);
  }
  const counts={};
  for(const e of events)counts[e[1]]=(counts[e[1]]||0)+1;
  console.log('Live cues',JSON.stringify(counts));
  assert.deepEqual(counts,{ride:1,button:350,boost:11,jump:5,clear:6,splash:9,room:3,unlock:1,threshold:1,home:1,freeze:1,carry:1});
  const end=await state();assert.equal(end.score,350);assert.equal(end.clear,4);assert.equal(end.boost,11);
  await p.evaluate(()=>{BW.app.advance(4.6);window.frame()});
  await snap('home');await check('home');assert.equal(await p.evaluate(()=>BW.app.best),350);
  await button(0);const again=await check('play');
  assert.equal(again.score,0);assert.equal(again.stage,0);
  await p.reload();await ready();assert.equal(await p.evaluate(()=>BW.app.best),350);
  assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
  console.log('Passed all four rooms, return, best score persistence. No page errors or network requests.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
