// rings.cjs out.jpg x frames... : the ride a moment after a ring, with the live splash running (ring at the first frame given)
'use strict';const {open}=require('./stage.cjs'),fs=require('fs'),cp=require('child_process');
(async()=>{
  const [out,x,ring,...fs_]=process.argv.slice(2);const S=await open({w:400,h:867,dpr:+(process.env.DPR||1),tube:process.env.TUBE,tunnel:process.env.TUNNEL,stills:process.env.STILLS});
  await S.page.evaluate(()=>{window.STILL='jpg';BW.app.ride(0)});const files=[];
  for(const f of fs_.map(Number)){
    await S.page.evaluate(async([f,x,ring,room])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');const s0=roomStart(room);await reel(0,s0+(f+.5)/24);
      g.t=s0+(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;
      g.fx=[{type:'ring',at:10-(f+.5-ring)/24,x,seed:ring,power:BW.smooth(14,70,Math.abs(x))}];
      for(const b of g.buttons)if(b.t<g.t)b.gone=true;a.draw();
    },[f,+x,+ring,process.env.ROOM||""]);
    const n=`${__dirname}/t_${f}_${process.pid}.jpg`;await S.grab(n,[+(process.env.OW||400),Math.round((process.env.OW||400)*867/400)]);files.push(n);
  }
  const e=await S.page.evaluate(()=>BW.app.paint.gl.getError());if(e||S.said.length)console.log('gl',e,S.said.slice(0,5));
  await S.close();cp.execFileSync('montage',[...files,'-tile',(process.env.COLS||6)+'x','-geometry','+3+3','-background','black','-quality','88',out]);files.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
