// go.cjs out : the first moments after a tap on Play and on Quick play
'use strict';const {open}=require('./stage.cjs');
(async()=>{const out=process.argv[2],list=[];
  for(const [name,up] of [['play',76],['quick',23]]){const S=await open({w:400,h:867,dpr:1,tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE}),p=S.page;
    await p.evaluate(()=>{window.STILL='jpg';safeFrame(32,0,20,0)});const go=n=>p.evaluate(async n=>{for(let i=0;i<n;i++){await movie(1/48);await reel(1/48);turn(1000/48)}},n);
    await go(30);const tap=t=>p.evaluate(([t,up])=>{const b=document.getElementById('menu').getBoundingClientRect();touch(t,b.width/2,b.height-20-up)},[t,up]);
    const shot=async n=>{const f=`${out}-${name}-${n}.png`;await S.grab(f,[400,867]);list.push(f)};await shot(0);await tap('down');await go(2);await tap('up');for(let i=1;i<=8;i++){await go(name==='quick'?4:i<7?4:10);await shot(i)}
    console.log(name,await p.evaluate(()=>[BW.app.mode,BW.app.reel,BW.app.glide]),S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close()}
  require('child_process').execFileSync('montage',[...list,'-tile','9x','-geometry','270x+4+4','-background','black','-quality','90',out+'.jpg']);
})().catch(e=>{console.error(e);process.exit(1)});
