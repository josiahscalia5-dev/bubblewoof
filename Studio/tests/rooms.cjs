// Capture both live buffers at each 1/60 s simulation step. Browser readback
// can take longer than a display refresh on software WebGL.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {run,W,H}=require('./scene.cjs'),{init}=require('./ride.cjs');
const dir=path.resolve(__dirname,'../work/Rooms');
fs.mkdirSync(dir,{recursive:true});
const stem=i=>path.join(dir,String(i).padStart(4,'0'));
function save(filename,content){
  fs.writeFileSync(filename+'.part',content);
  fs.renameSync(filename+'.part',filename);
}
async function record(p){
 await init(p);
 const device=await p.evaluate(()=>{
   const gl=BW.app.paint.gl,ext=gl.getExtension('WEBGL_debug_renderer_info');
   return {backend:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
    samples:gl.getParameter(gl.SAMPLES),width:gl.drawingBufferWidth,height:gl.drawingBufferHeight};
 });
 console.log('WebGL 2',device);
 if(W===720&&H===1280){
   assert.equal(device.width,W);assert.equal(device.height,H);
   assert(device.samples>=2,'Antialiasing is unavailable');
 }
 const first=Number(process.argv[2]||0),end=Number(process.argv[3]||3600);
 assert(first>=0&&first<end&&end<=3600);
 if(first)await p.evaluate(n=>window.rideFrame(n-1,'jpeg'),first);
 const start=Date.now();
 for(let i=first;i<end;i++){
   const {data,...info}=await p.evaluate(n=>window.rideFrame(n,'png'),i);
   assert.equal(info.width,W);assert.equal(info.height,H);
   assert.equal(info.mode,i<3420?'play':'home');
   assert.equal(info.stage,Math.floor(i/900));
   assert(Math.abs(info.time-(i<3420?i/60:57-1/120))<.00001);
   const image=Buffer.from(data,'base64');assert(image.length>10000);
   save(stem(i)+'.png',image);
   save(stem(i)+'.json',JSON.stringify(info));
   if(i===first||i%60===59){
     const gl=await p.evaluate(()=>BW.app.paint.gl.getError());assert.equal(gl,0);
     console.log(new Date().toISOString(),i+1,info.stage,info.score,Math.round((Date.now()-start)/(i+1-first))+' ms/frame');
   }
 }
}
run(record,'Game/web/index.html').catch(e=>{console.error(e);process.exitCode=1});
