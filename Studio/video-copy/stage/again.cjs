// again.cjs : how many videos are open at each moment, and does everything open again: ride to its end, Play again, main menu, Play, the clock running out
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cut/';
(async()=>{
  const S=await open({w:200,h:434,dpr:1,tube:process.env.TUBE,tunnel:process.env.TUNNEL,movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true}),p=S.page;
  const until=(f,ms=30000)=>p.waitForFunction(f,undefined,{timeout:ms,polling:20});let worst=0;
  const press=async q=>{const b=await p.locator(q).boundingBox();await p.mouse.move(b.x+b.width/2,b.y+b.height/2);await p.mouse.down();await p.waitForTimeout(30);await p.mouse.up()};
  const tapText=async i=>{const b=await p.evaluate(i=>{const a=BW.app,r=document.getElementById('menu').getBoundingClientRect(),q=a.buttons[i];return [q.x*r.width/a.W,q.y*r.width/a.W]},i);await p.mouse.move(b[0],b[1]);await p.mouse.down();await p.waitForTimeout(30);await p.mouse.up()};
  const say=async what=>{const r=await p.evaluate(()=>[[...document.querySelectorAll('video')].filter(v=>v.hasAttribute('src')).map(v=>v.getAttribute('src').replace(/.*\/|\.mp4/g,'')),BW.app.mode,BW.app.reel,+BW.app.video.currentTime.toFixed(2),+BW.app.g.t.toFixed(2),BW.app.g.score]);worst=Math.max(worst,r[0].length);console.log(what.padEnd(34),r[0].length,'open:',r[0].join(' '),'|',r.slice(1).join(' '))};
  await say('start screen');await press('#quick');await until(()=>BW.app.reel===2&&BW.app.video.currentTime>.6);await say('camera round him');
  await until(()=>BW.app.mode==='play'&&BW.app.g.t>.3);await say('ride begins');await until(()=>BW.app.g.t>2.6);await say('in ROOM 1');
  await p.evaluate(()=>{const f=BW.app.film;f.now.v.currentTime=12});await until(()=>BW.app.film.at===1&&BW.app.film.over===1);await say('in ROOM 2');
  await p.evaluate(()=>{const f=BW.app.film;f.now.v.currentTime=14.2});await until(()=>BW.app.mode==='home');await say('ending');await until(()=>BW.app.elapsed>BW.resultsAt+.3&&BW.app.buttons.length>0);
  await tapText(0);const t0=Date.now();await until(()=>BW.app.mode==='clip'&&BW.app.reel===2&&BW.app.video.currentTime>.05);console.log('  Play again: the film runs after',Date.now()-t0,'ms');await say('Play again');
  await until(()=>BW.app.mode==='play'&&BW.app.g.t>1.3);await say('second ride');await p.evaluate(()=>BW.app.pause());await p.waitForTimeout(200);await say('pause');
  await p.evaluate(()=>BW.app.set('title'));await p.waitForTimeout(500);await say('main menu');await press('#play');const t1=Date.now();await until(()=>BW.app.mode==='clip'&&BW.app.reel===0&&BW.app.video.currentTime>.05);console.log('  Play: the film runs after',Date.now()-t1,'ms');await say('girl film');
  await until(()=>BW.app.video.currentTime>1);await p.evaluate(()=>{BW.app.video.currentTime=9.2});await until(()=>BW.app.reel===1&&BW.app.video.currentTime>.5);await say('whirlpool');
  await p.evaluate(()=>{BW.app.video.currentTime=6.1});await until(()=>BW.app.reel===2&&BW.app.video.currentTime>.5);await say('camera round him');await until(()=>BW.app.mode==='play'&&BW.app.g.t>1.3);
  await p.evaluate(()=>{BW.app.g.time=.05;BW.app.film.limit=BW.app.g.t+.05;BW.app.g.limit=BW.app.g.t+.05});await until(()=>BW.app.mode==='late');await p.waitForTimeout(300);await say('time is up');
  await tapText(0);await until(()=>BW.app.mode==='play'&&BW.app.g.t>1.3);await say('third ride');
  console.log('most videos open at once',worst,S.said.filter(x=>!/404/.test(x)).slice(0,5));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
