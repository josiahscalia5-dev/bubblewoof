const {run}=require('./scene.cjs'),fs=require('fs'),path=require('path');
const out=path.resolve(__dirname,'../work');
run(async p=>{
 await p.waitForFunction(()=>BW.app?.mode==='title');
 await p.evaluate(()=>{const a=BW.app;a.loop=()=>{};BW.launchStory(a);});
 await p.waitForFunction(()=>BW.app.video.readyState>=2);
 await p.evaluate(()=>BW.app.video.pause());
 const snap=async(m,t,extra=0)=>{
  const result=await p.evaluate(({m,t,extra})=>{
    let a=BW.app; a.set(m);a.elapsed=t;
    if(m==='orbit'){a.blendSmile=true;a.g.orbit=1-extra;a.motion=.1}

    a.draw();const d=document.createElement('canvas');d.width=a.canvas.width;d.height=a.canvas.height;let c=d.getContext('2d');
    c.drawImage(a.paint.canvas,0,0,d.width,d.height);c.drawImage(a.canvas,0,0);
    return [a.video.currentTime,a.video.readyState,d.toDataURL('image/png').split(',')[1]];
  },{m,t,extra});
  fs.writeFileSync(path.join(out,'test-'+m+t+'.png'),Buffer.from(result[2],'base64'));
  console.log(m,t,result[0],result[1])
 };
 for(const n of [.72,2.49,3.98,5.92,6.73,7.57,8.52,9.46,9.51,10.96,15.96]){
   await p.evaluate(t=>new Promise(resolve=>{
     const v=BW.app.video;v.addEventListener('seeked',()=>resolve(),{once:true});v.currentTime=t;
   }),n);
   await snap('clip',n);
 }
 await p.evaluate(()=>{const a=BW.app;a.video.muted=true;return a.video.play()});
 await p.waitForFunction(()=>BW.app.video.ended);
 console.log('Handoff at',await p.evaluate(()=>BW.app.video.currentTime));
 for(let n of [.0,.5,.88,1.12,1.4,1.6,1.86])await snap('orbit',n,Math.max(0,n-.32)/1.54);
 for(const n of [.62,1.55,3.34,4.75])await snap('home',n);
},'Game/web/index.html').catch(e=>{console.error(e);process.exit(1)});
