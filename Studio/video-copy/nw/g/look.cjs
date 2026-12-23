// look.cjs out.jpg x jump picture picture ... : the ride at given pictures as the game draws it, with him steered to x (-80..80) and in a jump (0..1 of its length). TAKE=0: without what he took just before. OW= width, COLS= per row, WW= HH= the phone's screen (400x867)
'use strict';const NW='/tmp/claude-0/s/518830892029/scratchpad/nw/';process.env.STILL=process.env.STILL||'png';
const {open}=require('/tmp/claude-0/s/518830892029/scratchpad/r2/stage/stage.cjs'),fs=require('fs'),cp=require('child_process');
(async()=>{
  const [out,x,jump,...list]=process.argv.slice(2),OW=+(process.env.OW||400),S=await open({w:+(process.env.WW||400),h:+(process.env.HH||867),dpr:+(process.env.DPR||1),ride:NW+'g/quick.webm',stills:'ride='+(process.env.PICS||NW+'pk')});
  await S.page.evaluate(()=>{BW.app.ride(0)});const files=[];
  for(const [i,f] of list.entries()){
    const [n,xx,jj]=f.split(':');
    await S.page.evaluate(async([f,x,jump,take])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');const fps=a.film.now.info.fps,T=(f+.5)/fps;await reel(0,T);
      g.t=T;g.time=g.limit-T;g.real=10;g.x=g.target=x*g.free;g.past=[{t:0,x:g.x,on:1},{t:10,x:g.x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;
      if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
      if(take){const quiet=g.emit;g.emit=()=>{};for(const b of g.buttons)if(b.t<T-1.3)b.gone=true;for(const q of [...g.giants,...g.rings,...g.magic])if(q.t<T-1.3)q.taken=true;
        for(let i=156;i>=0;i--){const t=T-i/120;g.t=t;g.real=10-i/120;g.meet(t-1/120,t)}g.emit=quiet;g.t=T;g.real=10;g.lastButton=-9;
      }else for(const b of g.buttons)if(b.t<g.t)b.gone=true;
      a.draw();
    },[+n,+(xx??x),+(jj??jump),process.env.TAKE!=='0']);
    const o=NW+`g/look_${process.pid}_${i}.jpg`;await S.grab(o,[OW,Math.round(OW*(+(process.env.HH||867))/(+(process.env.WW||400)))],`k.font='900 ${Math.round(OW/16)}px sans-serif';k.fillStyle='#fff';k.strokeStyle='#000';k.lineWidth=4;k.strokeText('${f}',8,H-12);k.fillText('${f}',8,H-12)`);files.push(o);
  }
  const e=await S.page.evaluate(()=>BW.app.paint.gl.getError());if(e||S.said.filter(x=>!/404/.test(x)).length)console.log('gl',e,S.said.filter(x=>!/404/.test(x)).slice(0,5));
  await S.close();cp.execFileSync('montage',[...files,'-tile',(process.env.COLS||6)+'x','-geometry','+3+3','-background','black','-quality','88',out]);files.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
