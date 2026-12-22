// begin.cjs out.jpg : the start of the game on a phone: title, then right after Play, then the film
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const S=await open({w:400,h:867,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE}),p=S.page;await p.evaluate(()=>{window.STILL='jpg'});const list=[];
  const go=(sec)=>p.evaluate(async sec=>{for(let i=0;i<Math.round(sec*30);i++){await movie(1/30);await reel(1/30);turn(1000/30)}return BW.app.mode+(BW.app.mode==='clip'?BW.app.reel:'')},sec);
  const shot=async n=>{const f=`${process.argv[2]}-${n}.png`;await S.grab(f,[800,1734]);list.push(f)};
  await go(.2);await shot('0title');
  await p.evaluate(()=>{const b=document.getElementById('menu').getBoundingClientRect();touch('down',b.width/2,b.height-76*b.width/400)});await go(.1);await p.evaluate(()=>{const b=document.getElementById('menu').getBoundingClientRect();touch('up',b.width/2,b.height-76*b.width/400)});
  console.log(await go(.1));await shot('1play');console.log(await go(3.6));await shot('2girl');console.log(await go(3.4));await shot('3girl');console.log(await go(1.6));await shot('4girl');console.log(await go(6.4));await shot('5whirl');
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,4));await S.close();
  require('child_process').execFileSync('montage',[...list,'-tile','6x','-geometry','400x867+4+4','-background','black','-quality','90',process.argv[2]+'.jpg']);
})().catch(e=>{console.error(e);process.exit(1)});
