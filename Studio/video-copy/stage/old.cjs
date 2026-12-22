// the four earlier rooms, still reachable with ?old until both new rooms are done
'use strict';const {open}=require('./stage.cjs');
(async()=>{const S=await open({w:200,h:433,dpr:1,real:true,query:'?old',movies:{landing:'/tmp/claude-0/s/518830892029/scratchpad/cut/landing.webm',whirlpool:'/tmp/claude-0/s/518830892029/scratchpad/cut/whirlpool.webm'}}),p=S.page;
  await p.waitForTimeout(500);await p.screenshot({path:'old0.png'});await p.evaluate(()=>BW.app.start());await p.waitForTimeout(2500);console.log(await p.evaluate(()=>[BW.app.mode,BW.app.g.time,!!BW.app.film]));await p.screenshot({path:'old1.png'});
  await p.evaluate(()=>{BW.app.set('title')});await p.waitForTimeout(200);await p.evaluate(()=>BW.launchStory(BW.app));await p.waitForTimeout(900);await p.screenshot({path:'old2.png'});await p.evaluate(()=>{BW.app.movies[0].currentTime=9.3});await p.waitForTimeout(1500);await p.evaluate(()=>{BW.app.movies[1].currentTime=6.2});await p.waitForTimeout(3500);console.log(await p.evaluate(()=>[BW.app.mode,BW.app.g.time]));await p.screenshot({path:'old3.png'});
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,4));await S.close()})().catch(e=>{console.error(e);process.exit(1)});
