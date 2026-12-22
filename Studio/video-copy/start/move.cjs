// move.cjs : the start screen over time, pressed and muted (each as the browser shows it)
'use strict';const {open}=require('../r2/stage/stage.cjs'),fs=require('fs');
(async()=>{
  const S=await open({w:360,h:720,dpr:2,tube:process.env.TUBE}),p=S.page;let at=0;
  const to=async t=>{await p.evaluate(n=>{for(let i=0;i<n;i++)turn(1000/60)},Math.round((t-at)*60));at=t};
  const shot=async n=>p.screenshot({path:`mv-${n}.png`});
  await p.evaluate(()=>turn(0));await shot('0');await to(1.2);await shot('1.2');await to(3.02);await shot('3.02');await to(5);await shot('5');await to(6.5);await shot('6.5');await to(8.42);await shot('8.42');await to(12);await shot('12');
  const press=async(id,name)=>{const b=await p.evaluate(id=>{const r=document.getElementById(id).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]},id);await p.mouse.move(b[0],b[1]);await p.mouse.down();await to(at+.25);await shot(name);return b};
  await press('play','play');await p.mouse.move(5,300);await p.mouse.up();await to(at+.5);await press('quick','quick');await p.mouse.move(5,300);await p.mouse.up();await to(at+.5);
  await press('hear','hear');await p.mouse.up();await p.mouse.move(5,300);await to(at+.6);await shot('mute');
  console.log(await p.evaluate(()=>[BW.app.mode,BW.app.soundOn,localStorage.getItem('bubble_wash.sound'),document.getElementById('hear').getAttribute('aria-checked')]));
  await p.keyboard.press('Tab');await to(at+.1);await shot('focus1');await p.keyboard.press('Tab');await to(at+.1);await shot('focus2');await p.keyboard.press('Tab');await to(at+.1);await shot('focus3');
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,4));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
