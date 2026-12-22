// turnjam.cjs : is the hang at whirlpool -> camera turn there every time, or only the first time? (Skips to the whirlpool's end, twice in one session.)
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cut/';
(async()=>{
  const S=await open({w:160,h:347,dpr:1,tube:'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2/stage/tube.webm',tunnel:'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1/stage/quick.webm',movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true,launch:{headless:!process.env.DISPLAY}}),p=S.page;
  for(const n of [1,2]){
    await p.evaluate(()=>{BW.app.set('title');BW.loadStory(BW.app,1)});await p.waitForTimeout(1500);
    await p.evaluate(()=>{BW.launchStory(BW.app,1);BW.app.video.currentTime=4.6;window.L=[];let l=0;const k=t=>{const n=performance.now(),a=BW.app;if(l&&n-l>70)L.push([a.mode+a.reel,+a.video.currentTime.toFixed(2),Math.round(n-l)]);l=n;if(a.mode!=='play'||a.g.t<.8)requestAnimationFrame(k)};requestAnimationFrame(k)});
    await p.waitForFunction(()=>BW.app.mode==='play'&&BW.app.g.t>.9,undefined,{timeout:20000,polling:100});
    console.log('time',n,JSON.stringify((await p.evaluate(()=>L)).filter(q=>q[0]!=='clip1'||q[1]>5)));
  }
  await S.close();
})().catch(e=>{console.error('FAILED',e);process.exit(1)});
