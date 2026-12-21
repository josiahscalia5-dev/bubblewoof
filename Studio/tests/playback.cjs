// Exercise real-time playback once in an offline mobile-sized Chromium tab.
'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs');
const assert=require('node:assert/strict');
const file=process.argv[2];assert(file,'Supply the video file.');
const bytes=fs.readFileSync(file);
const expected=Number(process.argv[3]||15);
const compact=process.argv[4]==='small';
const fps=compact?30:60;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,
  args:['--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await browser.newPage({offline:true,viewport:{width:360,height:640},deviceScaleFactor:2});
  const url='https://bubble-wash.invalid/gameplay.mp4';
  await page.route(url,route=>{
    const range=route.request().headers().range;
    const [,a,b]=range?.match(/^bytes=(\d+)-(\d*)$/)||[];
    // The browser requests open-ended byte ranges. Keep each debugging
    // protocol response small even for a complete minute of HD video.
    const first=+(a||0);
    const last=Math.min(b?+b:bytes.length-1,range?first+2*1024*1024-1:bytes.length-1);
    const headers={'Accept-Ranges':'bytes','Content-Type':'video/mp4'};
    if(range)headers['Content-Range']='bytes '+first+'-'+last+'/'+bytes.length;
    return route.fulfill({body:bytes.subarray(first,last+1),status:range?206:200,headers});
  });
  await page.setContent('<style>*{margin:0}video{width:100vw;height:100vh}</style><video playsinline preload="auto"></video>');
  const status=await page.evaluate(async ({url,expected})=>{
    const v=document.querySelector('video');
    let ends=0,played=0,highest=0;
    const done=new Promise((resolve,reject)=>{
      const timeout=setTimeout(()=>reject(new Error('No natural end event during playback')),(expected+45)*1000);
      v.addEventListener('ended',()=>{ends++;clearTimeout(timeout);resolve()});
      v.addEventListener('error',()=>reject(new Error(v.error?.message||'Playback failed')));
      v.addEventListener('playing',()=>played++);
      v.addEventListener('timeupdate',()=>highest=Math.max(highest,v.currentTime));
    });
    v.src=url;await v.play();await done;
    const q=v.getVideoPlaybackQuality();
    return {width:v.videoWidth,height:v.videoHeight,duration:v.duration,currentTime:v.currentTime,
      played,ends,highest,paused:v.paused,ended:v.ended,loop:v.loop,frames:q.totalVideoFrames,dropped:q.droppedVideoFrames};
  },{url,expected});
  console.log(status);
  assert.equal(status.width,compact?540:720);assert.equal(status.height,compact?960:1280);
  assert.equal(status.duration,expected); assert.equal(status.currentTime,expected);
  assert(status.played>0&&status.ends===1&&status.paused&&status.ended&&!status.loop);
  assert(status.frames>=expected*fps-1);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
