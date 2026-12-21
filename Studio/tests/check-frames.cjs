// Render each saved frame a second time and compare the PNGs byte for byte.
// Mesa's software rasterizer can leave a stray one-pixel line in a frame. It
// is random, so a separate render exposes it. Frames that disagree are drawn
// again until two renders match, and a faulty saved image is replaced.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {run}=require('./scene.cjs'),{init}=require('./ride.cjs');
const dir=path.resolve(__dirname,'../work/Rooms');
const first=Number(process.argv[2]||0),end=Number(process.argv[3]||3600);
assert(first>=0&&first<end&&end<=3600);
const digest=b=>createHash('sha256').update(b).digest('hex');
async function check(p){
  await init(p);
  const replaced=[],misses=[];
  for(let i=first;i<end;i++){
    const file=path.join(dir,String(i).padStart(4,'0')+'.png');
    const seen=new Map([[digest(fs.readFileSync(file)),1]]);
    const saved=seen.keys().next().value;
    for(let tries=0;;tries++){
      assert(tries<6,'No two renders agree at '+i);
      const image=Buffer.from(await p.evaluate(n=>window.rideFrame(n,'png').data,i),'base64');
      const key=digest(image),count=(seen.get(key)||0)+1;
      seen.set(key,count);
      if(count<2)continue;
      if(key!==saved){
        // Keep the faulty image beside the frames so that it can be examined.
        fs.renameSync(file,file.replace('.png','.rejected'));
        fs.writeFileSync(file+'.part',image);fs.renameSync(file+'.part',file);
        replaced.push(i);
      }else if(tries)misses.push(i);
      break;
    }
    if((i+1-first)%150===0)console.log(new Date().toISOString(),i+1-first,'compared,',replaced.length,'replaced');
  }
  console.log('Compared',end-first,'saved frames with a second render. Replaced:',JSON.stringify(replaced),
    'Second render at fault:',JSON.stringify(misses));
}
run(check,'Game/web/index.html').catch(e=>{console.error(e);process.exitCode=1});
