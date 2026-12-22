// film.cjs out w h reel:picture ... : single pictures of the opening films as the game shows them on a phone of that size
'use strict';const {open}=require('./stage.cjs');
(async()=>{
  const [out,w_,h_,...at]=process.argv.slice(2),w=+w_,h=+h_,S=await open({w,h,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE}),p=S.page,list=[];await p.evaluate(()=>{window.STILL='jpg'});
  for(const a of at){const [r,f]=a.split(':').map(Number);await p.evaluate(async([r,f])=>{const a=BW.app;BW.launchStory(a,r);const v=a.movies[r];v.pause();v.currentTime=(f+.5)/24;await v.go(0);a.draw()},[r,f]);const n=`${out}-${r}-${f}.png`;await S.grab(n,[w*2,h*2]);list.push(n)}
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,4));await S.close();require('child_process').execFileSync('montage',[...list,'-tile',(process.env.COLS||7)+'x','-geometry',`${process.env.TW||300}x+4+4`,'-background','black','-quality','90',out+'.jpg']);
})().catch(e=>{console.error(e);process.exit(1)});
