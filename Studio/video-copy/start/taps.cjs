// taps.cjs WxH [top bottom] : real taps on the edges of the buttons, quick double taps, sliding off, the menu and back, a restart, keyboard, calm mode
'use strict';const {open}=require('../r2/stage/stage.cjs'),assert=require('assert');const C='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cut/';
(async()=>{
  const [w,h]=process.argv[2].split('x').map(Number),top=+(process.argv[3]||0),bottom=+(process.argv[4]||0);
  const S=await open({w,h,dpr:1,tube:process.env.TUBE.replace('.mp4','.webm'),movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true}),p=S.page;let n=0;
  const ok=(v,t)=>{n++;assert(v,t)},st=()=>p.evaluate(()=>[BW.app.mode,BW.app.reel,BW.app.soundOn]);
  const cdp=await p.context().newCDPSession(p);
  const touch=async(x,y,hold=40,x2=x,y2=y)=>{await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await p.waitForTimeout(hold);if(x2!==x||y2!==y)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x2,y:y2}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})};
  await p.evaluate(([t,b])=>window.safeFrame(t,0,b,0),[top,bottom]);await p.waitForTimeout(150);
  // where the painted buttons are, worked out from the picture's own grid
  const G={hear:[542,18,83,82],play:[128,1036,384,125],quick:[226,1180,190,39]},at=await p.evaluate(()=>{const a=BW.app,f=a.front.at,k=a.root.getBoundingClientRect().width/a.W;return {x:f.x*k,y:f.y*k,s:f.s*k}});
  const box=n=>{const [x,y,a,b]=G[n];return [at.x+x*at.s,at.y+y*at.s,at.x+(x+a)*at.s,at.y+(y+b)*at.s]};
  const R=await p.evaluate(()=>['hear','play','quick'].map(n=>{const r=document.getElementById(n).getBoundingClientRect();return [n,r.left,r.top,r.right,r.bottom]}));
  for(const [n,l,t,r,b] of R){const q=box(n);ok(l<=q[0]&&t<=q[1]&&r>=q[2]&&b>=q[3],n+' covers the painted one');ok(r-l>=47.9&&b-t>=47.9,n+' is large enough '+(r-l)+' '+(b-t));ok(l>=0&&r<=w&&t>=0&&b<=h-bottom+.6,n+' inside the free area')}
  const [a,b,c]=R;ok(b[4]<=c[2]+.01,'Play and Quick play do not overlap');ok(box('hear')[1]>=top,'sound button below the cut-out');
  const back=async()=>{await p.evaluate(()=>BW.app.set('title'));await p.waitForTimeout(60)};
  // every edge of the painted buttons answers
  for(const [name,want] of [['play',['clip',0]],['quick',['clip',2]]]){
    const [x0,y0,x1,y1]=box(name),mx=(x0+x1)/2,my=(y0+y1)/2,in_=name==='play'?(y1-y0)/2:2;
    for(const [x,y] of [[mx,my],[x0+3,my],[x1-3,my],[mx,y0+2],[mx,y1-2],[x0+in_,y0+3],[x1-in_,y1-3]]){await touch(x,y);await p.waitForTimeout(40);const s=await st();ok(s[0]===want[0]&&s[1]===want[1],name+' at '+[x,y]+' gave '+s);await back()}
  }
  {const [x0,y0,x1,y1]=box('hear'),mx=(x0+x1)/2,my=(y0+y1)/2;let on=(await st())[2];for(const [x,y] of [[mx,my],[x0+2,my],[x1-2,my],[mx,y0+2],[mx,y1-2]]){await touch(x,y);await p.waitForTimeout(60);const s=await st();on=!on;ok(s[0]==='title'&&s[2]===on,'sound at '+[x,y]);ok(await p.evaluate(on=>document.getElementById('hear').getAttribute('aria-checked')===String(on)&&localStorage.getItem('bubble_wash.sound')===(on?'on':'off'),on),'told and remembered')}
    if(!on){await touch(mx,my);await p.waitForTimeout(60)}}
  // nothing else on the picture starts anything
  for(const [x,y] of [[w/2,at.y+700*at.s],[w/2,at.y+200*at.s],[at.x+70*at.s,at.y+1100*at.s],[at.x+585*at.s,at.y+1100*at.s],[w/2,h-3]]){await touch(x,y);await p.waitForTimeout(30);ok((await st())[0]==='title','empty place '+[x,y])}
  // a long press works, sliding off does not start it
  {const [x0,y0,x1,y1]=box('play');await touch((x0+x1)/2,(y0+y1)/2,900);await p.waitForTimeout(40);ok((await st())[0]==='clip','long press');await back();
   await touch((x0+x1)/2,(y0+y1)/2,80,(x0+x1)/2,y0-120);await p.waitForTimeout(40);ok((await st())[0]==='title','sliding off');
   // five quick taps: one start only, no pause, no skip
   const runs=await p.evaluate(()=>{const o=BW.app;window.starts=0;const f=BW.app.sound.reset;o.sound.reset=function(){starts++;return f.call(this)};return 1});
   for(let i=0;i<5;i++)await touch((x0+x1)/2,(y0+y1)/2,12);await p.waitForTimeout(350);const s=await st();ok(s[0]==='clip'&&s[1]===0,'five taps '+s);ok(await p.evaluate(()=>starts)===1,'started once');await p.waitForFunction(()=>BW.app.video.currentTime>.3,undefined,{timeout:8000});await back()}
  // both at once with two fingers
  {const q=n=>{const [x0,y0,x1,y1]=box(n);return {x:(x0+x1)/2,y:(y0+y1)/2}};await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{...q('play'),id:0},{...q('quick'),id:1}]});await p.waitForTimeout(40);await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(80);const s=await st();ok(s[0]==='clip'&&s[1]===0,'two fingers '+s);await back()}
  // muted, then the game is closed and opened again
  {const [x0,y0,x1,y1]=box('hear');await touch((x0+x1)/2,(y0+y1)/2);await p.waitForTimeout(60);await p.evaluate(()=>localStorage.setItem('bubble_wash.best','123'));await p.reload();await p.waitForFunction(()=>typeof BW!=='undefined'&&BW.app,undefined,{timeout:60000});await p.waitForTimeout(200);
   ok((await st())[2]===false,'still muted');ok(await p.evaluate(()=>document.getElementById('hear').getAttribute('aria-checked')==='false'&&BW.app.best===123),'told so, best score kept');await p.screenshot({path:'relaunch-muted.png'});
   await p.evaluate(([t,b])=>window.safeFrame(t,0,b,0),[top,bottom]);await touch((x0+x1)/2,(y0+y1)/2);await p.waitForTimeout(60);ok((await st())[2]===true,'sound on again')}
  // keyboard: Tab to each button, Enter or Space uses it
  await p.evaluate(()=>document.activeElement?.blur());const who=()=>p.evaluate(()=>document.activeElement.id);
  await p.keyboard.press('Tab');if(!await who())await p.keyboard.press('Tab');const w1=await who();await p.keyboard.press('Tab');const w2=await who();await p.keyboard.press('Tab');const w3=await who();ok([w1,w2,w3].join()==='play,quick,hear','Tab order '+[w1,w2,w3]);
  await p.waitForTimeout(500);await p.keyboard.press('Space');await p.waitForTimeout(60);ok((await st())[0]==='title'&&(await st())[2]===false,'Space on the sound button');await p.keyboard.press('Enter');await p.waitForTimeout(60);ok((await st())[2]===true,'Enter on the sound button');
  await p.keyboard.press('Shift+Tab');await p.keyboard.press('Enter');await p.waitForTimeout(80);{const s=await st();ok(s[0]==='clip'&&s[1]===2,'Enter on Quick play '+s)}await back();
  await p.evaluate(()=>document.activeElement?.blur());await p.keyboard.press('Enter');await p.waitForTimeout(80);{const s=await st();ok(s[0]==='clip'&&s[1]===0,'Enter with nothing chosen '+s)}
  // a screen reader's click
  await back();await p.waitForTimeout(500);await p.evaluate(()=>document.getElementById('play').click());await p.waitForTimeout(60);ok((await st())[0]==='clip','screen reader click');
  // names, roles, and the picture is hidden from it
  await back();const tree=await cdp.send('Accessibility.getFullAXTree');const say=tree.nodes.filter(x=>!x.ignored&&!['RootWebArea','none','generic'].includes(x.role?.value)).map(x=>`${x.role.value}: ${x.name?.value}${(x.properties||[]).filter(q=>q.name==='checked').map(q=>' ('+q.value.value+')').join('')}`);
  console.log(say.join(' | '));
  // reduced motion: nothing moves
  await p.emulateMedia({reducedMotion:'reduce'});await p.waitForTimeout(200);const one=await p.evaluate(()=>BW.app.canvas.toDataURL());await p.waitForTimeout(1200);ok(one===await p.evaluate(()=>BW.app.canvas.toDataURL()),'reduced motion stands still');await p.emulateMedia({reducedMotion:'no-preference'});
  console.log(process.argv.slice(2).join(' '),n,'checks passed',S.said.filter(x=>!/404/.test(x)).slice(0,4));await S.close();
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
