// sweep.cjs out.jpg x jump frames... : the ride itself (no glass on top) steered to x, many pictures on one sheet
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const [out,x,jump,...fs_]=process.argv.slice(2),W=+(process.env.OW||230),H=Math.round(W*867/400),C=+(process.env.COLS||10);
  const S=await open({w:400,h:867,dpr:1.5,tube:process.env.TUBE,stills:process.env.STILLS}),p=S.page;
  await p.evaluate(([W,H,C,n])=>{window.STILL='jpg';BW.app.ride(0);const e=window.sheet=document.createElement('canvas');e.width=C*W;e.height=Math.ceil(n/C)*H},[W,H,C,fs_.length]);
  let i=0;for(const f of fs_.map(Number)){
    await p.evaluate(async([f,x,jump,i,W,H,C,room])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');await reel(0,roomStart(room)+(f+.5)/24);g.t=roomStart(room)+(f+.5)/24;g.time=9;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.lastButton=-9;
      if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
      for(const b of g.buttons)if(b.t<g.t)b.gone=true;
      const c=document.getElementById('water'),k=window.sheet.getContext('2d');k.imageSmoothingQuality='high';a.paint.painted='';a.paint.draw(g,0,400/867);
      k.drawImage(c,(i%C)*W,Math.floor(i/C)*H,W-2,H-2);k.fillStyle='#fff';k.font='13px sans-serif';k.fillText(f,(i%C)*W+4,Math.floor(i/C)*H+14)},[f,+x,+jump,i++,W,H,C,process.env.ROOM||'']);
  }
  const d=await p.evaluate(()=>window.sheet.toDataURL('image/jpeg',.9).split(',')[1]);fs.writeFileSync(out,Buffer.from(d,'base64'));
  const e=await p.evaluate(()=>BW.app.paint.gl.getError());if(e||S.said.length)console.log('gl',e,S.said.slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
