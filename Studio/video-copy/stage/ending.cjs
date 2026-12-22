// ending.cjs out.jpg : the ending, the start screen and the panels at fixed moments (WEB=folder for another version of the game), to compare two versions
'use strict';const {open}=require('./stage.cjs'),cp=require('child_process'),fs=require('fs');
(async()=>{
  const out=process.argv[2],S=await open({w:400,h:867,dpr:1,stills:process.env.STILLS}),p=S.page,list=[];
  const shot=async n=>{const f=`${__dirname}/e_${n}_${process.pid}.png`;await S.grab(f,[400,867]);list.push(f)};
  await p.evaluate(()=>{const a=BW.app,g=a.g;a.ride(0);g.score=37;g.time=4.2;a.best=40;a.set('home')});
  for(const t of [.05,.3,.6,.72,.8,1.2,1.6,1.7,1.95,2.3,2.8,3.1,3.6]){await p.evaluate(t=>{BW.app.elapsed=t},t);await shot('home'+t)}
  await p.evaluate(()=>{BW.app.set('title')});await shot('title');
  await S.close();cp.execFileSync('montage',[...list,'-tile','7x','-geometry','+2+2','-background','black',out]);list.forEach(f=>fs.unlinkSync(f));console.log(S.said.filter(x=>!/404/.test(x)).slice(0,3));
})().catch(e=>{console.error(e);process.exit(1)});
