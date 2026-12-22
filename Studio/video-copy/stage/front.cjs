// front.cjs out w h [top bottom] ... : the first screen on different phones
'use strict';const {open}=require('./stage.cjs');
(async()=>{const out=process.argv[2],list=[];
  for(const q of process.argv.slice(3)){const [w,h,t=0,b=0]=q.split('x').map(Number),S=await open({w,h,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE});await S.page.evaluate(([t,b])=>{window.STILL='jpg';safeFrame(t*2,0,b*2,0);for(let i=0;i<40;i++)turn(1000/30)},[t,b]);const n=`${out}-${w}x${h}.png`;await S.page.screenshot({path:n});list.push(n);console.log(q,S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close()}
  require('child_process').execFileSync('montage',[...list,'-tile','x1','-geometry','x900+6+6','-background','#222','-quality','92',out+'.jpg']);
})().catch(e=>{console.error(e);process.exit(1)});
