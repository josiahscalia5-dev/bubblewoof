// panels.cjs out.jpg : what stands behind "Wash paused" and "Time's up!" in both rooms
'use strict';const {open}=require('./stage.cjs'),cp=require('child_process'),fs=require('fs');
(async()=>{
  const out=process.argv[2],keep=process.env.KEEP,S=await open({w:400,h:867,dpr:2,stills:process.env.STILLS}),p=S.page,list=[];
  const shot=async n=>{const f=`${__dirname}/p_${n}_${process.pid}.jpg`;await S.grab(f,[720,1560]);list.push(f);if(keep)fs.copyFileSync(f,`${keep}/${n}.jpg`)};
  const run=async s=>p.evaluate(async s=>{for(let i=0;i<Math.round(s*48);i++){await reel(1/48);turn(1000/48)}},s);
  const at=t=>p.evaluate(async t=>{const a=BW.app,g=a.g;g.reset();a.ride(0);await reel(0,t);cards.forEach((o,i)=>o.on=i===a.film.at);g.t=t;for(const b of g.buttons)if(b.t<t)b.gone=true;for(const b of g.giants)if(b.t<t)b.taken=true;for(const b of g.rings)if(b.t<t)b.taken=true},t);
  for(const t of [5,20]){await at(t);await run(.5);await p.evaluate(()=>BW.app.pause());await run(.2);await shot('pause'+t);await p.evaluate(()=>BW.app.set('title'));}
  for(const t of [5,20]){await at(t);await p.evaluate(t=>{BW.app.g.limit=t+.5},t);await run(1.5);await shot('late'+t);console.log(await p.evaluate(()=>[BW.app.mode,BW.app.film.at].join()));await p.evaluate(()=>{BW.app.set('title')})}
  await S.close();cp.execFileSync('montage',[...list,'-tile','4x','-geometry','+4+4','-background','black','-quality','90',out]);list.forEach(f=>fs.unlinkSync(f));console.log(S.said.filter(x=>!/404/.test(x)).slice(0,3));
})().catch(e=>{console.error(e);process.exit(1)});
