// shot.cjs out.png x jump frame [w h dpr] : the real game screen (laundry room, picture `frame`) as big as wanted, HUD=0 without the signs at the top
'use strict';const {open}=require('/tmp/claude-0/s/518830892029/scratchpad/r2/stage/stage.cjs');
(async()=>{
  const [out,x,jump,f,w=400,h=890,d=2.7]=process.argv.slice(2);const S=await open({w:+w,h:+h,dpr:+d,tube:process.env.TUBE,stills:process.env.STILLS});
  await S.page.evaluate(()=>{BW.app.ride(0)});
  await S.page.evaluate(async([f,x,jump,room])=>{const a=BW.app,g=a.g;g.reset();a.set('play');await reel(0,roomStart(room)+(f+.5)/24);g.t=roomStart(room)+(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;g.score=48;
    if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
    for(const b of g.buttons)if(b.t<g.t)b.gone=true;a.draw()},[+f,+x,+jump,process.env.ROOM||'']);
  await S.page.screenshot({path:out});await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
