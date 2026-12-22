// secs.cjs folder part parts : each second of the ride: nobody steering (a), and steered or jumping (b); the glass on top as the player sees it
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const [out,part,parts]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
  const S=await open({w:400,h:867,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS}),p=S.page;await p.evaluate(()=>{window.STILL='jpg';BW.app.ride(0)});
  const moves=[[80,0],[-80,0],[45,.5],[80,0],[-80,0],[-45,.4],[80,0],[-80,0],[0,.5],[80,0],[-80,0],[60,.6],[80,0],[-80,0],[-30,.5],[70,0]];
  for(let s=+part;s<16;s+=+parts)for(const kind of ['a','b']){
    const f=Math.min(360,s*24),[x,jump]=kind==='a'?[0,0]:moves[s];
    await p.evaluate(async([f,x,jump])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');await reel(0,(f+.5)/24);g.t=(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;
      if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
      for(const b of g.buttons)if(b.t<g.t)b.gone=true;for(const b of g.giants)if(b.t<g.t){b.taken=true;g.score+=10}a.draw();
    },[f,x,jump]);
    await S.grab(`${out}/${String(s).padStart(2,'0')}${kind}.png`,[480,1040]);
  }
  await S.close();if(S.said.length)console.log(S.said.slice(0,3));
})().catch(e=>{console.error(e);process.exit(1)});
