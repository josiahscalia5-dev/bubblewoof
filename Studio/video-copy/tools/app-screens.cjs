// every menu and story screen of the app in the project, drawn by the app itself
'use strict';const fs=require('fs'),path=require('path');const S=process.env.BW_WORK+'/screens';
const {run}=require('../tests/scene.cjs');
const jobs=process.argv.slice(2);
run(async p=>{
 await p.addInitScript(()=>{window.requestAnimationFrame=f=>{window.cb=f;return 1}});
 await p.goto(await p.evaluate(()=>new URL('/Game/web/index.html',location.href).href));
 await p.waitForFunction(()=>typeof BW!=='undefined'&&!!BW.app,undefined,{polling:100,timeout:75000});
 for(const j of jobs){const [name,arg]=j.split(':');
  const movie=name==='clip'?'data:image/png;base64,'+fs.readFileSync(path.join(S,'movie_'+arg+'.png')).toString('base64'):null;
  const d=await p.evaluate(async({name,arg,movie})=>{
   const app=BW.app,g=app.g;g.reset();app.now=3;app.buttons=[];
   const ctx=app.ctx;let show=()=>app.draw();
   const c=app.canvas,wipe=()=>{ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,c.width,c.height)};wipe();
   let water=true;
   if(name==='title'){app.mode='title';water=false}
   if(name==='clip'){const im=new Image();im.src=movie;await im.decode();const k=document.createElement('canvas');k.width=im.width;k.height=im.height;k.getContext('2d').drawImage(im,0,0);
     Object.assign(k,{readyState:4,seeking:false,videoWidth:im.width,videoHeight:im.height,currentTime:1,pause(){} });const old=app.video;app.video=k;app.mode='clip';app.elapsed=1;app.draw();app.video=old;show=()=>{};water=false}
   if(name==='pause'||name==='late'){Object.assign(g,{s:150,t:8,time:BW.LIMIT-8,score:14});if(name==='late')g.time=0;app.previous={mode:'play',time:8};app.motion=8;app.mode=name}
   if(name==='home'){Object.assign(g,{score:41,time:23});app.best=41;app.mode='home';app.elapsed=Number(arg)}
   show();
   const e=document.createElement('canvas');e.width=c.width;e.height=c.height;const k=e.getContext('2d');k.fillStyle='#000';k.fillRect(0,0,e.width,e.height);
   if(water)k.drawImage(app.paint.canvas,0,0,e.width,e.height);k.drawImage(c,0,0);
   return [e.toDataURL('image/png').split(',')[1],app.paint.gl.getError(),e.width,e.height,BW.resultsAt,BW.LIFT];
  },{name,arg,movie});
  fs.writeFileSync(path.join(S,'s_'+j.replace(':','_')+'.png'),Buffer.from(d[0],'base64'));console.log(j,d.slice(1).join(' '))}
},'Game/web/index.html').catch(e=>{console.error(String(e).slice(0,2000));process.exitCode=1});
