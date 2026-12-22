// ear.cjs [quick|play] : how the game's joins run on a phone with a real loudspeaker. A phone's sound is late (about 0.2 s), and the video player's clock waits for it.
//   xvfb-run -a bash ear.sh 200 node ear.cjs quick      (200 = how late the loudspeaker is, in milliseconds; 30 = like a computer)
// It writes down every picture that reached the glass, and prints where a picture stood longer than 1/12 s and where pictures were skipped or came twice. LIST=1 prints all of them.
// EAR=sound.wav records what the loudspeaker plays, WEB= another copy of the game, OPEN=1 lets the browser say what the films say about themselves.
'use strict';const {open}=require('./stage.cjs'),{spawn}=require('child_process');const C='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cut/';
(async()=>{
  const how=process.argv[2]||'quick',S=await open({w:160,h:347,dpr:1,tube:'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2/stage/tube.webm',tunnel:'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/stage/quick.webm',movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true,launch:{headless:!process.env.DISPLAY,ignoreDefaultArgs:['--mute-audio']}}),p=S.page;
  const ear=process.env.EAR?spawn('parec',['-d','ear.monitor','--file-format=wav','--latency-msec=20',process.env.EAR],{stdio:'ignore'}):null;
  await p.evaluate(()=>{
    window.log=[];const a=BW.app,trip=a.film,F=trip.films[0].constructor.prototype,up=F.upload;
    F.upload=function(gl){up.call(this,gl);this.code=Math.round((this.v.media||0)*24)};
    window.calls=[];const P=HTMLMediaElement.prototype,play=P.play;P.play=function(){const q=this.dataset.file||this.id||'film'+a.movies.indexOf(this);calls.push([performance.now(),q,+this.currentTime.toFixed(3),this.volume]);return play.call(this)};
    [...a.movies,...trip.films.map(f=>f.v)].forEach(v=>{const f=(t,m)=>{v.media=m.mediaTime;(v.told=v.told||[]).push([Math.round(performance.now()),+m.mediaTime.toFixed(3),Math.round(m.expectedDisplayTime),+v.currentTime.toFixed(3)]);v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)});
    // place: seconds on the way from the beginning of the camera's film (0) through room 1 (2.25) and room 2 (15)
    const k=()=>{let place=null,what='';if(a.mode==='clip'){what='film'+a.reel;place=a.video.media===undefined?null:a.video.media+(a.reel===2?0:a.reel===1?-170/24:-9.5-170/24)}
      else if(a.mode==='play'){const f=trip.now;what='room'+(trip.at+1);place=2.25+f.from+(f.code??0)/24}
      log.push([performance.now(),what,place===null?null:+place.toFixed(4),a.mode==='play'&&trip.at?+trip.over.toFixed(2):'',+(a.mode==='play'?trip.now.v.currentTime:a.video.currentTime).toFixed(3),+(a.mode==='play'?trip.now.v.volume:a.video.volume).toFixed(2)]);requestAnimationFrame(k)};requestAnimationFrame(k);
  });
  if(process.env.MUTE)await p.evaluate(()=>{BW.app.toggleSound()});                 // MUTE=1: the player has switched the sound off
  const b=await p.locator(how==='play'?'#play':'#quick').boundingBox();await p.mouse.click(b.x+b.width/2,b.y+b.height/2);
  // JUMP=1: only the last seconds of the girl film and of room 1, that is much quicker
  if(process.env.JUMP){if(how==='play'){await p.waitForFunction(()=>BW.app.video.currentTime>.6,undefined,{timeout:20000});await p.evaluate(()=>{const v=BW.app.video;v.currentTime=v.duration-1.6})}
    await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>2.2,undefined,{timeout:60000,polling:50});await p.evaluate(()=>{BW.app.film.now.v.currentTime=11.1;BW.app.g.t=11.1})}
  await p.waitForFunction(end=>BW.app.mode==='play'&&BW.app.g.t>end,+(process.env.END||14.5),{timeout:90000,polling:100});         // END=2: only two seconds of the ride
  // OPEN=1: what each film said about its own first pictures: milliseconds since it was set off, number of the picture, when it should be seen, its clock
  if(process.env.OPEN)console.log((await p.evaluate(()=>calls.map(q=>{const v=[...document.querySelectorAll('video')].find(v=>(v.dataset.file||'film'+BW.app.movies.indexOf(v))===q[1]);return q[1]+': '+v.told.filter(x=>x[0]>=q[0]).slice(0,9).map(x=>[Math.round(x[0]-q[0]),Math.round(x[1]*24),Math.round(x[2]-q[0]),x[3]].join('/')).join('  ')}))).join('\n'),'\nwaits',JSON.stringify(await p.evaluate(()=>BW.waits)));
  const {log,calls}=await p.evaluate(()=>({log,calls}));if(ear)ear.kill();await S.close();
  const t0=calls[0][0],T=x=>((x-t0)/1000).toFixed(2);
  if(process.env.LIST)for(const x of log)console.log(T(x[0]),...x.slice(1));
  console.log('films set off:',calls.map(q=>`${q[1]} at ${T(q[0])} s, volume ${q[3]}`).join('; '));
  // runs of the same picture
  const run=[];for(const x of log){if(x[2]===null||!x[1])continue;const l=run.at(-1);if(l&&l.place===x[2])l.to=x[0];else{if(l)l.to=x[0];run.push({what:x[1],place:x[2],from:x[0],to:x[0]})}}
  const gone=x=>((x.place-2.25)*24).toFixed(0),mine=x=>process.env.JUMP&&(x.what==='room1'&&(gone(x)>50&&gone(x)<60||gone(x)==266)||x.what==='film0'&&gone(x)<-240);let bad=0;
  for(let i=1;i<run.length;i++){const a=run[i-1],b=run[i],d=(b.place-a.place)*24,ms=a.to-a.from;if(mine(a)||mine(b))continue;
    if(ms>84&&a.place>-16.5){bad=Math.max(bad,ms);console.log(`  ${T(a.from)} s: ${a.what} picture ${gone(a)} stood ${Math.round(ms)} ms${a.what===b.what?'':' (then '+b.what+')'}`)}
    if(d<-.5||d>2.5)console.log(`  ${T(b.from)} s: ${a.what} -> ${b.what}: ${d>0?'skipped '+(d-1).toFixed(0):'went back '+(-d).toFixed(0)} pictures (${gone(a)} -> ${gone(b)})`)}
  console.log(how,'with a loudspeaker',process.env.EARPIPE,'bytes late: longest stand-still',Math.round(bad),'ms;',S.said.filter(x=>!/404/.test(x)).slice(0,4));
})().catch(e=>{console.error('FAILED',e);process.exit(1)});
