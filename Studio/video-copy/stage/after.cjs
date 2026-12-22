'use strict';const {open}=require('./stage.cjs');
(async()=>{
  const S=await open({w:400,h:867,dpr:1,tube:process.env.TUBE,stills:process.env.STILLS}),p=S.page,shots=[];
  const go=(n,film=true)=>p.evaluate(async([n,film])=>{for(let i=0;i<n;i++){if(film)await reel(1/30);turn(1000/30)}return [BW.app.mode,BW.app.g.t,BW.app.g.status,BW.app.elapsed]},[n,film]);
  const t0=Date.now();
  await p.evaluate(async()=>{window.STILL='jpg';const a=BW.app;a.ride(0);await reel(0,14.7);a.g.t=14.7;a.g.score=37;for(const b of a.g.buttons)b.gone=true;for(const b of a.g.giants)b.taken=true});
  const shot=async()=>{const n=`${__dirname}/t_${shots.length}.jpg`;await S.grab(n,[400,867]);shots.push(n)};
  console.log(await go(8));await shot();console.log(await go(8));await shot();console.log(await go(5));await shot();console.log(await go(8));await shot();
  console.log(await go(15,false));await shot();console.log(await go(25,false));await shot();console.log(await go(60,false));await shot();
  await p.evaluate(()=>BW.app.ride(0));console.log(await go(30));await shot();
  console.log('gl',await p.evaluate(()=>BW.app.paint.gl.getError()),S.said.slice(0,3).join('\n'),Date.now()-t0+' ms');await S.close();
  require('child_process').execFileSync('montage',[...shots,'-tile','8x','-geometry','+3+3','-background','black','-quality','88',process.argv[2]]);shots.forEach(f=>require('fs').unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
