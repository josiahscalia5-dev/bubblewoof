// real.cjs : the game in real time with the real video player (a copy of the room file this browser can open)
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cut/';
(async()=>{
  const w=+(process.env.VW||200),S=await open({w,h:Math.round(w*2.1675),dpr:1,tube:process.env.TUBE,tunnel:process.env.TUNNEL,movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true,query:process.env.Q||''});const p=S.page;
  await p.evaluate(()=>{
    window.rec=[];const a=BW.app;let last=performance.now();
    const tick=()=>{const n=performance.now();rec.push([+(n-last).toFixed(1),a.mode,+a.g.t.toFixed(3),a.film?+a.film.now.v.currentTime.toFixed(3):-1,a.g.score,a.paint&&a.paint.scale?+a.paint.scale.toFixed(2):0]);last=n;requestAnimationFrame(tick)};requestAnimationFrame(tick);
    const ev=a.sound.event;window.cues=[];a.sound.event=function(n,v){cues.push([+a.g.t.toFixed(2),n]);return ev.call(this,n,v)};
  });
  const [W,H]=await p.evaluate(()=>{const r=document.getElementById('menu').getBoundingClientRect();return [r.width,r.height]});
  const swipe=async(x0,y0,x1,y1)=>{await p.mouse.move(x0,y0);await p.mouse.down();for(let i=1;i<=5;i++){await p.mouse.move(x0+(x1-x0)*i/5,y0+(y1-y0)*i/5);await p.waitForTimeout(12)}await p.mouse.up()};
  await p.evaluate(()=>BW.app.ride(0));
  const wait=t=>p.waitForFunction(t=>BW.app.g.t>=t||BW.app.mode!=='play',t,{timeout:60000,polling:30});
  const now=()=>p.evaluate(()=>[BW.app.mode,+BW.app.g.t.toFixed(3),+BW.app.film.now.v.currentTime.toFixed(3),BW.app.film.now.v.paused]);
  await wait(.8);await swipe(W*.6,H*.8,W*.3,H*.8);await wait(1.8);await swipe(W*.3,H*.8,W*.75,H*.8);await wait(2.7);await swipe(W*.5,H*.85,W*.5,H*.6);
  await wait(4.5);const a=await now();await p.keyboard.press('Escape');await p.waitForTimeout(900);const b=await now();await p.keyboard.press('Escape');await p.waitForTimeout(400);console.log('before pause',a,'paused',b,'after',await now());
  await p.waitForFunction(()=>BW.app.mode!=='play',undefined,{timeout:60000,polling:100});
  const m=await p.evaluate(()=>[BW.app.mode,BW.app.g.score,BW.app.g.t,cues,rec]);console.log('then',m[0],'score',m[1],'t',m[2]);console.log('cues',JSON.stringify(m[3]));
  const r=m[4].filter(x=>x[1]==='play'),d=r.map(x=>x[0]).sort((x,y)=>x-y),off=r.map(x=>Math.abs(x[2]-x[3])).sort((x,y)=>x-y);
  console.log('pictures',r.length,'middle ms',d[d.length>>1],'95%',d[d.length*.95|0],'clock off video: middle',off[off.length>>1].toFixed(3),'95%',off[off.length*.95|0].toFixed(3),'scale',r[r.length-1][5]);
  await p.waitForTimeout(1500);console.log('later',await p.evaluate(()=>BW.app.mode));
  // and once more from the start: the second ride must begin at the first picture again
  await p.evaluate(()=>BW.app.ride(0));await p.waitForTimeout(700);console.log('again',await now(),S.said.slice(0,6));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
