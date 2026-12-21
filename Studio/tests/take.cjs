// Capture the live page, including HUD, from the same code shipped with Android.
// The capture clock advances only when a frame has been read back. Rendering
// may take longer than real time on hosts using software WebGL.
'use strict';
const {run,W,H}=require('./scene.cjs'),{init}=require('./ride.cjs');
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const folder=path.resolve(__dirname,'../work',process.env.TAKE||'Take');
const first=Number(process.argv[2]||0),end=Number(process.argv[3]||900);
const format=process.env.FORMAT==='png'?'png':'jpeg';
const extension=format==='png'?'.png':'.jpg';
assert(Number.isInteger(first)&&first>=0&&Number.isInteger(end)&&end>first&&end<=900);
fs.mkdirSync(folder,{recursive:true});
async function record(p){
 await init(p);
 // When resuming a capture, discard the already recorded sound cues.
 if(first)await p.evaluate(n=>{window.rideFrame(n-1,'jpeg')},first);
 const started=Date.now();
 for(let n=first;n<end;n++){
    const {data,...meta}=await p.evaluate(([i,fmt])=>window.rideFrame(i,fmt),[n,format]);
    assert.equal(meta.width,W);assert.equal(meta.height,H);
    assert.equal(meta.mode,'play');assert(Math.abs(meta.time-n/60)<.0001);
    const name=path.join(folder,String(n).padStart(4,'0'));
    const file=Buffer.from(data,'base64');assert(file.length>9000);
    fs.writeFileSync(name+extension,file);
    fs.writeFileSync(name+'.json',JSON.stringify(meta));
    if(n===first||n%30===29)console.log(new Date().toISOString(),n+1,'frames',(meta.score)+' buttons',Math.round((Date.now()-started)/(n+1-first))+' ms/frame');
 }
 const error=await p.evaluate(()=>BW.app.paint.gl.getError());assert.equal(error,0);
}
run(record,'Game/web/index.html').catch(e=>{console.error(e);process.exit(1)})
