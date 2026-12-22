// ears.cjs [times] : the same two joins again and again with the late loudspeaker (see ear.cjs): camera's film -> room 1, and room 1 -> room 2. Prints for each one how long
// the picture stood and how many pictures were skipped or came twice.   bash ear.sh 65536 node ears.cjs 8
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cut/';
(async()=>{
  const S=await open({w:160,h:347,dpr:1,tube:'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2/stage/tube.webm',tunnel:'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/stage/quick.webm',movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true,launch:{headless:true,ignoreDefaultArgs:['--mute-audio']}}),p=S.page,N=+(process.argv[2]||8);
  await p.evaluate(()=>{
    const a=BW.app,trip=a.film,F=trip.films[0].constructor.prototype,up=F.upload;
    F.upload=function(gl){up.call(this,gl);this.code=Math.round((this.v.media||0)*24)};
    [...a.movies,...trip.films.map(f=>f.v)].forEach(v=>{const f=(t,m)=>{v.media=m.mediaTime;v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)});
    window.log=[];const k=()=>{let place=null;if(a.mode==='clip'&&a.reel===2)place=(a.video.media||0)*24-54;else if(a.mode==='play'){const f=trip.now;place=f.from*24+(f.code??0)}
      log.push([performance.now(),a.mode==='play'?'room'+(trip.at+1):'film',place]);requestAnimationFrame(k)};requestAnimationFrame(k);
  });
  const b=await p.locator('#quick').boundingBox();await p.mouse.click(b.x+b.width/2,b.y+b.height/2);
  const judge=(from,to)=>p.evaluate(([from,to])=>{const run=[];for(const [t,w,x] of log){if(x===null)continue;const l=run.at(-1);if(l&&Math.abs(l.x-x)<.1)l.to=t;else{if(l)l.to=t;run.push({w,x,t,to:t})}}
      let still=0,at='',hop=[];for(let i=1;i<run.length;i++){const a=run[i-1],b=run[i];if(a.x<from||b.x>to)continue;if(a.to-a.t>still){still=a.to-a.t;at=a.w+' '+Math.round(a.x)}const d=b.x-a.x;if(d<-.5||d>2.5)hop.push(Math.round(a.x)+'->'+Math.round(b.x))}return [Math.round(still),at,hop.join(' ')]},[from,to]);
  const all=[];
  for(let i=0;i<N;i++){
    await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>.9,undefined,{timeout:20000,polling:30});const one=await judge(-20,16);
    await p.evaluate(()=>{log.length=0});await p.waitForFunction(()=>BW.app.g.t>1.9,undefined,{timeout:20000,polling:30});await p.evaluate(()=>{BW.app.film.now.v.currentTime=11.3;BW.app.g.t=11.3});
    await p.waitForFunction(()=>BW.app.film.at===1&&BW.app.g.t>13.6,undefined,{timeout:20000,polling:30});const two=await judge(290,326);
    console.log(`ride ${i+1}: into room 1 stood ${one[0]} ms (${one[1]}) ${one[2]} | into room 2 stood ${two[0]} ms (${two[1]}) ${two[2]}`);all.push(one[0],two[0]);
    if(i<N-1){await p.evaluate(()=>{log.length=0;BW.app.set('title')});await p.waitForTimeout(300);await p.evaluate(()=>{log.length=0;BW.app.start()})}
  }
  all.sort((a,b)=>a-b);console.log('stand-stills in ms:',all.join(' '),'| over 100:',all.filter(x=>x>100).length,'of',all.length,await p.evaluate(()=>JSON.stringify(BW.waits)||''),S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
