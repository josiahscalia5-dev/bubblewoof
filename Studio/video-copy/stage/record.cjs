// record.cjs folder first last : someone playing the whole game: title, girl, whirlpool, camera move, ride, ending. Times are pictures at 48 a second.
'use strict';const {open}=require('./stage.cjs'),fs=require('fs'),path=require('path');
const [out,a_,b_]=process.argv.slice(2),first=+a_,last=+b_,FPS=48,W=720,H=1560;
const PLAN=JSON.parse(fs.readFileSync(process.env.PLAN||path.join(__dirname,'plan-play.json')));
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const S=await open({w:400,h:867,dpr:+(process.env.DPR||2),tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE});
  const p=S.page;await p.evaluate(()=>{window.STILL='jpg'});await p.addScriptTag({path:path.join(__dirname,'hands.js')});
  await p.evaluate(async([FPS,PLAN,W,H])=>{
    const app=BW.app;window.log=[];window.modes=[];window.stepNo=0;app.soundOn=true;
    const note=(name,v)=>window.log.push([window.stepNo,name,v]);
    const ev=app.sound.event;app.sound.event=function(name,v){note(name,v)};app.sound.unlock=()=>{};app.sound.reset=()=>{};app.sound.sleep=()=>{};
    for(const f of films){const go=f.play,no=f.pause;f.play=()=>{if(f.paused)note('@'+f.name,f.currentTime);return go()};f.pause=()=>{if(!f.paused)note('@stop '+f.name,f.currentTime);no()}}
    {const f=app.film,go=f.play,no=f.pause;f.play=()=>{note('@tube',f.time);return go()};f.pause=()=>{note('@stop tube',f.time);no()}}
    window.finger={x:200,y:0,on:0};let hand=null;const dt=1/FPS;
    window.one=async n=>{
      window.stepNo=n;const f=window.finger,t=n/FPS,box=document.getElementById('menu').getBoundingClientRect();
      if(Math.abs(t-2.5)<dt/2){f.x=box.width/2;f.y=box.height-76*box.width/400;f.on=1;touch('down',f.x,f.y)}
      if(Math.abs(t-2.625)<dt/2)touch('up',f.x,f.y);
      await movie(dt);await reel(dt);
      if(app.mode==='play'){hand=hand||hands(PLAN);hand(app.g.t,dt)}else if(t>2.625)f.on=Math.max(0,f.on-dt/.16);
      if(window.skim){const d=app.draw;app.draw=()=>{};turn(1000*dt);app.draw=d}else turn(1000*dt);
      window.modes.push([n,app.mode+(app.mode==='clip'?app.reel:''),app.g.score,+app.g.x.toFixed(1),+app.g.jump.toFixed(1),+app.g.t.toFixed(4),+app.g.time.toFixed(2)]);
    };
    window.shot=()=>{
      const e=window.sheet=window.sheet||document.createElement('canvas');e.width=W;e.height=H;const c=e.getContext('2d');c.imageSmoothingQuality='high';c.fillStyle='#000';c.fillRect(0,0,W,H);
      app.paint.painted='';app.hudKey='';app.draw();
      if(!['title','clip'].includes(app.mode))c.drawImage(document.getElementById('water'),0,0,W,H);c.drawImage(document.getElementById('menu'),0,0,W,H);drawFinger(c,W,H);
      return e.toDataURL('image/jpeg',.94).split(',')[1];
    };
  },[FPS,PLAN,W,H]);
  const t0=Date.now();
  await p.evaluate(async n=>{window.skim=true;for(let i=0;i<n;i++)await one(i);window.skim=false;await movie(0);await reel(0)},first);
  if(process.env.DRY){const m=await p.evaluate(()=>[window.log,window.modes]);fs.writeFileSync(path.join(out,'dry.json'),JSON.stringify(m));let was='';for(const r of m[1])if(r[1]!==was){console.log((r[0]/FPS).toFixed(2)+' s',r[1]);was=r[1]}console.log(JSON.stringify(m[0].filter(x=>x[1][0]==='@')),'score',m[1][m[1].length-1][2],S.said.slice(0,4));await S.close();return}
  for(let n=first;n<last;n++){
    const d=await p.evaluate(async n=>{await one(n);return shot()},n);
    fs.writeFileSync(path.join(out,String(n).padStart(5,'0')+'.jpg'),Buffer.from(d,'base64'));
  }
  const m=await p.evaluate(()=>[window.log,window.modes,BW.app.paint.gl.getError()]);
  fs.writeFileSync(path.join(out,`log-${first}.json`),JSON.stringify(m));
  console.log(first,last,Math.round((Date.now()-t0)/(last-first))+' ms a picture','gl',m[2],S.said.slice(0,4));
  await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
