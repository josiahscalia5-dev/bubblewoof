// peek.cjs folder reel:picture... : how the opening looks on the owner's phone (720x1602), at single pictures. reel 0 = girl, 1 = into the new world, 2 = camera turn
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const [out,...L]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
  const S=await open({w:360,h:801,dpr:2,tube:process.env.TUBE,tunnel:process.env.TUNNEL,stills:process.env.STILLS,movie:process.env.MOVIE||'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cut/mv'}),p=S.page;await p.evaluate(()=>{window.STILL='jpg'});
  for(const q of L){const [r,f]=q.split(':').map(Number);await p.evaluate(async([r,f])=>{const a=BW.app;BW.launchStory(a,r);a.leaving=null;const v=a.movies[r];v.pause();v.currentTime=(f-.5)/24;await v.go(0);a.elapsed=9;a.draw()},[r,f]);await S.grab(`${out}/${r}_${String(f).padStart(3,'0')}.jpg`,[720,1602])}
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
