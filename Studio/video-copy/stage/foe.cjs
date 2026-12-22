// foe.cjs : Suds in the running game with real video players: pause while he warns, menu while he slides in, no sound, bumps. Says PASS or what is wrong
'use strict';const {open}=require('./stage.cjs'),assert=require('assert/strict');const B0='/tmp/claude-0/s/518830892029/scratchpad/',C=B0+'cut/';
(async()=>{
  const S=await open({w:200,h:434,dpr:1,tube:B0+'r2/stage/tube.webm',tunnel:B0+'r1/stage/tunnel.webm',movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true}),p=S.page;
  await p.evaluate(()=>{const a=BW.app,e=a.sound.event.bind(a.sound);window.heard=[];a.sound.event=(n,v)=>{heard.push([n,v,+a.g.t.toFixed(2)]);e(n,v)};
    window.see=()=>{const c=document.createElement('canvas');c.width=100;c.height=217;const k=c.getContext('2d');a.draw();k.drawImage(document.getElementById('water'),0,0,100,217);const d=k.getImageData(0,0,100,217).data;let h=0;for(let i=0;i<d.length;i+=4)h=(h*31+d[i]+d[i+1]*3+d[i+2]*7)>>>0;return h};
    window.at=()=>{const g=a.g,e=g.foes[0];return {t:g.t,real:g.real,mode:a.mode,film:a.film.now.v.currentTime,rate:a.film.now.v.playbackRate,foe:JSON.stringify(BW.suds.now(e,g)),told:e.told,burst:e.burst,hit:e.hit,side:e.side,met:g.met,n:g.buttons.length,score:g.score,lost:g.lost}}});
  const press=async q=>{const b=await p.locator(q).boundingBox();await p.mouse.move(b.x+b.width/2,b.y+b.height/2);await p.mouse.down();await p.waitForTimeout(30);await p.mouse.up()};
  const until=(f,a)=>p.waitForFunction(f,a,{timeout:40000,polling:15}),at=()=>p.evaluate(()=>window.at());
  const panel=async dy=>{const v=p.viewportSize();const k=v.width/400;await p.mouse.move(v.width/2,v.height/2+dy*k);await p.mouse.down();await p.waitForTimeout(60);await p.mouse.up()};
  // 1. pause while the foam bubbles; hands off, so he bumps into him
  await press('#quick');await until(()=>BW.app.mode==='play'&&BW.app.g.t>2.75);
  await p.keyboard.press('Escape');const a=await at(),h1=await p.evaluate(()=>see());await p.waitForTimeout(1200);const b=await at(),h2=await p.evaluate(()=>see());
  assert.equal(a.mode,'pause');assert(a.foe!=='null','he is there');assert.equal(b.foe,a.foe,'nothing of him moves in the pause');assert.equal(b.t,a.t);assert.equal(h1,h2,'and the picture stands still');
  await p.keyboard.press('Escape');const t0=Date.now();await until(()=>BW.app.g.foes[0].burst>=0);const c=await at(),took=(Date.now()-t0)/1000;
  assert(c.hit,'hands off: bumped into him');assert(took>5.146-a.t-.25,'the rest of the warning is as long as before: '+took.toFixed(2)+' of '+(5.146-a.t).toFixed(2));
  await until(()=>BW.app.film.now.v.playbackRate<1);await until(()=>BW.app.film.now.v.playbackRate===1);const d=await at();assert(d.t-c.t>.25&&d.t-c.t<.9,'slow for a moment '+(d.t-c.t));
  const cues=await p.evaluate(()=>heard.filter(q=>['bubbling','surge','pops','bump'].includes(q[0])));assert.deepEqual(cues.map(q=>q[0]),['bubbling','surge','bump'],JSON.stringify(cues));
  console.log('pause while he warns: PASS (stood still, then',took.toFixed(2),'s to go); bump: slow for',(d.t-c.t).toFixed(2),'s of the film, lost',d.lost.toFixed(2),'s; sounds',JSON.stringify(cues));
  // 2. pause while he slides in, main menu, a new ride
  await p.evaluate(()=>BW.app.set('title'));await p.waitForTimeout(500);await press('#quick');await until(()=>BW.app.mode==='play'&&BW.app.g.foes[0].told>1&&BW.app.g.t<5);
  const n=(await at()).n;await p.keyboard.press('Escape');await p.waitForTimeout(100);await panel(114);await until(()=>BW.app.mode==='title');await p.waitForTimeout(700);
  await press('#quick');await until(()=>BW.app.mode==='play'&&BW.app.g.t>.5&&BW.app.g.t<2);const e=await at();
  assert.equal(e.foe,'null','nothing of him is left');assert.equal(e.told,0);assert.equal(e.burst,-1);assert.equal(e.n,n,'no button twice');assert.equal(e.met,1,'only the ride he was met on counts');assert.equal(e.rate,1);
  console.log('menu while he slides in, then a new ride: PASS');
  // 3. without sound the warning is to be seen all the same; steered out of the way with the finger
  await p.evaluate(()=>{BW.app.toggleSound();heard.length=0});await until(()=>BW.app.g.foes[0].told>0);const q=await at();const v=p.viewportSize();
  await until(()=>BW.app.g.foes[0].told>1);const way=-q.side;await p.mouse.move(v.width/2,v.height*.7);await p.mouse.down();for(let i=1;i<=8;i++){await p.mouse.move(v.width/2+way*i*v.width*.05,v.height*.7);await p.waitForTimeout(16)}await p.mouse.up();
  await until(()=>BW.app.g.foes[0].burst>=0);const f=await at();assert(!f.hit,'a swipe takes him past');assert.equal(await p.evaluate(()=>heard.length),0,'no sound');assert.equal(f.lost,0);
  console.log('no sound, swiped past him (from the',q.side>0?'right':'left',"side): PASS");
  const said=S.said.filter(x=>!/404/.test(x));assert.equal(said.length,0,said.join('\n'));await S.close();
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
