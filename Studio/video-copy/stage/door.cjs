// door.cjs out.jpg first pictures [x]: the change-over from room 1 to room 2 as the player sees it, picture by picture (24 a second), from second `first` on; he may be steered to x
'use strict';const {open}=require('./stage.cjs'),cp=require('child_process'),fs=require('fs');
(async()=>{
  const [out,a_,n_,x_='0']=process.argv.slice(2),S=await open({w:400,h:867,dpr:+(process.env.DPR||1),stills:process.env.STILLS}),p=S.page,list=[];
  await p.evaluate(async([t,x])=>{const a=BW.app,g=a.g;a.ride(0);await reel(0,t);cards[0].on=true;g.t=t;g.real=10;g.steered=9;g.leapt=1;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];for(const b of g.buttons)if(b.t<t)b.gone=true;for(const b of g.giants)if(b.t<t)b.taken=true;for(const b of g.rings)if(b.t<t)b.taken=true},[+a_-.5,+x_]);
  await p.evaluate(async x=>{for(let i=0;i<24;i++){await reel(1/48);BW.app.g.target=x;turn(1000/48)}},+x_);
  const say=[];for(let i=0;i<+n_;i++){const f=`${__dirname}/d_${i}_${process.pid}.jpg`;await S.grab(f,[+(process.env.OW||300),Math.round((process.env.OW||300)*867/400)]);list.push(f);say.push(await p.evaluate(()=>[+BW.app.g.t.toFixed(3),BW.app.film.at,+BW.app.film.over.toFixed(2)].join('/')));await p.evaluate(async x=>{for(let i=0;i<2;i++){await reel(1/48);BW.app.g.target=x;turn(1000/48)}},+x_)}
  console.log(say.join(' '),S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();cp.execFileSync('montage',[...list,'-tile',(process.env.COLS||6)+'x','-geometry','+3+3','-background','black','-quality','90',out]);list.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
