// chain.cjs play|quick|skip|pause|all : the whole row of files in real time with the real video player: how long is each change-over, does anything flash, does pause work everywhere; all = Quick play with nobody steering, to the very end
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/518830892029/scratchpad/cut/',RIDE=process.env.RIDE||'/tmp/claude-0/s/518830892029/scratchpad/nw/ride_s.webm';
(async()=>{
  const how=process.argv[2]||'play',w=+(process.env.VW||200),S=await open({w,h:Math.round(w*2.1675),dpr:1,ride:RIDE,movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true,query:process.env.Q||''}),p=S.page;
  await p.evaluate(()=>{
    window.rec=[];const a=BW.app,k=document.createElement('canvas');k.width=k.height=8;const kc=k.getContext('2d',{willReadFrequently:true});let was=null,n0=performance.now();
    const tick=()=>{const n=performance.now();kc.drawImage(document.getElementById('water'),0,0,8,8);kc.drawImage(document.getElementById('menu'),0,0,8,8);const d=kc.getImageData(0,0,8,8).data;let m=0,diff=0;for(let i=0;i<256;i+=4){const v=d[i]+d[i+1]+d[i+2];m+=v;if(was)diff+=Math.abs(v-was[i/4])}was=Array.from({length:64},(_,i)=>d[i*4]+d[i*4+1]+d[i*4+2]);
      rec.push([+(n-n0).toFixed(0),a.mode+(a.mode==='clip'?a.reel:''),+a.video.currentTime.toFixed(3),a.film?+a.film.now.v.currentTime.toFixed(3):-1,Math.round(m/192),Math.round(diff/192),+a.blend.toFixed(2)]);requestAnimationFrame(tick)};requestAnimationFrame(tick);
  });
  const tap=async(x,y)=>{const b=await p.evaluate(()=>{const r=document.getElementById('menu').getBoundingClientRect();return [r.width/400,r.height]});await p.mouse.move(x*b[0],y<0?b[1]+y*b[0]:y*b[0]);await p.mouse.down();await p.waitForTimeout(30);await p.mouse.up()};
  const press=async q=>{const b=await p.locator(q).boundingBox();await p.mouse.move(b.x+b.width/2,b.y+b.height/2);await p.mouse.down();await p.waitForTimeout(30);await p.mouse.up()};
  const until=(f,ms=30000)=>p.waitForFunction(f,undefined,{timeout:ms,polling:20});const now=()=>p.evaluate(()=>[BW.app.mode,BW.app.reel,+BW.app.video.currentTime.toFixed(2),BW.app.video.paused,+BW.app.film.now.v.currentTime.toFixed(2),BW.app.film.now.v.paused]);
  await p.waitForTimeout(300);
  if(how==='play'){await press('#play');await until(()=>BW.app.mode==='play'&&BW.app.g.t>1.2)}
  if(how==='quick'){await press('#quick');await until(()=>BW.app.mode==='play'&&BW.app.g.t>1)}
  if(how==='all'){await press('#quick');await until(()=>BW.app.mode==='play'&&BW.app.g.t>.5);await p.evaluate(()=>{window.late=0;const k=()=>{const f=BW.app.film,g=BW.app.g;if(BW.app.mode==='play'&&g.t<18.5)late=Math.max(late,Math.abs(g.t-f.now.time));requestAnimationFrame(k)};k()});
    await until(()=>BW.app.mode==='home'&&BW.app.elapsed>3.6,60000);console.log('home; coins with nobody steering',await p.evaluate(()=>BW.app.g.score),'| largest difference between the game\'s clock and the film',await p.evaluate(()=>+late.toFixed(3)),'s')}
  if(how==='skip'){await press('#play');await p.waitForTimeout(1200);await tap(355,32);await until(()=>BW.app.mode==='play'&&BW.app.g.t>.6);
    await p.evaluate(()=>BW.app.set('title'));await p.waitForTimeout(400);await press('#play');await until(()=>BW.app.reel===0&&BW.app.video.currentTime>.5);console.log('second time, from the menu',await now());
    await p.evaluate(()=>{BW.app.video.currentTime=9.2});await until(()=>BW.app.reel===1&&BW.app.video.currentTime>.6);await tap(355,32);await until(()=>BW.app.mode==='play'&&BW.app.g.t>.6);console.log('skipped the whirlpool',await now())}
  if(how==='pause'){await press('#quick');for(const at of [.5,1.0,1.66]){await p.waitForFunction(at=>BW.app.mode==='clip'&&BW.app.video.currentTime>=at,at,{timeout:9000,polling:8});await p.keyboard.press('Escape');const a=await now();await p.waitForTimeout(500);const b=await now();await p.keyboard.press('Escape');console.log('paused at',at,JSON.stringify(a),'half a second later',JSON.stringify(b))}
    await until(()=>BW.app.mode==='play');await p.evaluate(()=>BW.app.pause());const a=await now();await p.waitForTimeout(500);console.log('paused in the change-over',JSON.stringify(a),JSON.stringify(await now()));await p.evaluate(()=>BW.app.resume());await until(()=>BW.app.g.t>1);console.log('goes on',await now())}
  const r=await p.evaluate(()=>rec);let o=[],last=null,gap=0,lastNew=0;
  for(const x of r){const key=x[1]==='play'?x[3]:x[2];if(last&&x[1]!==last[1])o.push(`${last[1]} -> ${x[1]} at ${(x[0]/1000).toFixed(2)} s (movie ${last[2]} s, ride ${x[3]} s, light ${last[4]} -> ${x[4]}, change ${x[5]})`);last=x}
  console.log(o.join('\n'));
  // the longest stand-still and the darkest picture between the first file and one second into the ride
  let still=0,worst=[0,0],dark=[999,0],prev=null,t0=null;for(const x of r){if(!/clip|play/.test(x[1])){prev=null;continue}const at=x[1]+x[2]+'|'+x[3];if(prev!==at){prev=at;t0=x[0]}else if(x[0]-t0>worst[0])worst=[x[0]-t0,x[1]+' '+x[2]+' '+x[3]];if(x[4]<dark[0])dark=[x[4],x[1]+' '+x[2]]}
  if(process.env.DARK){const i=r.findIndex(x=>x[4]===dark[0]&&/clip|play/.test(x[1]));console.log('round the darkest picture (ms, mode, movie, ride, light, change, blend):');for(const x of r.slice(Math.max(0,i-4),i+5))console.log('  '+JSON.stringify(x));console.log('  dark ones:',r.filter(x=>x[4]<60&&/clip|play/.test(x[1])).length)}
  const d=r.slice(1).map((x,i)=>x[0]-r[i][0]).sort((a,b)=>a-b);console.log(how,'longest stand-still',worst,'darkest',dark,'middle ms',d[d.length>>1],S.said.filter(x=>!/404/.test(x)).slice(0,5));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
