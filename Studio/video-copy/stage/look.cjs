// look.cjs out.jpg x jump frames... (TAKE=0: without the buttons he took just before) : the ride at given pictures, with him steered to x (video pixels) and in a jump (0..1 of its length)
'use strict';const {open}=require('./stage.cjs'),fs=require('fs'),cp=require('child_process');
(async()=>{
  const [out,x,jump,...fs_]=process.argv.slice(2);const S=await open({w:400,h:867,dpr:+(process.env.DPR||1),tube:process.env.TUBE,stills:process.env.STILLS});
  await S.page.evaluate(()=>{BW.app.ride(0)});const files=[];
  for(const f of fs_.map(Number)){
    await S.page.evaluate(async([f,x,jump,room,take])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');await reel(0,roomStart(room)+(f+.5)/24);
      g.t=roomStart(room)+(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;
      if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
      if(take){                                      // what he has touched on the way: the last 1.2 seconds as the game plays them
        const T=g.t,quiet=g.emit;g.emit=()=>{};for(const b of g.buttons)if(b.t<T-1.3)b.gone=true;for(const q of [...g.giants,...g.rings])if(q.t<T-1.3)q.taken=true;
        for(let i=156;i>=0;i--){const t=T-i/120;g.t=t;g.real=10-i/120;g.meet(t-1/120,t)}
        g.emit=quiet;g.t=T;g.real=10;g.lastButton=-9;
      }else for(const b of g.buttons)if(b.t<g.t)b.gone=true;
      a.draw();
    },[f,+x,+jump,process.env.ROOM||'',process.env.TAKE!=='0']);
    const n=`/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2/stage/t_${f}_${process.pid}.jpg`;await S.grab(n,[+(process.env.OW||400),Math.round((process.env.OW||400)*867/400)]);files.push(n);
  }
  const e=await S.page.evaluate(()=>BW.app.paint.gl.getError());if(e||S.said.length)console.log('gl',e,S.said.slice(0,5));
  await S.close();cp.execFileSync('montage',[...files,'-tile',(process.env.COLS||6)+'x','-geometry','+3+3','-background','black','-quality','88',out]);files.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
