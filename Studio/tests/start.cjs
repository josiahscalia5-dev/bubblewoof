// Run against an extracted portable ZIP. Chromium receives only the files
// included in the ZIP. Range handling exercises seeking in the real MP4s.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const root=path.resolve(process.argv[2]||path.join(__dirname,'../..'));
const origin='https://bubble-wash.invalid';
const names=['Wash','Rinse','Spin','Done'];
const files=['Start.html','Game/Play.html','Game/web/art/yarn.webp','Game/web/art/cover.webp',
 'Studio/Rooms.jpg','Game/web/art/nunito.ttf',...names.map((n,i)=>'Clips/0'+(i+1)+' '+n+'.mp4')];
const mime={'.mp4':'video/mp4','.html':'text/html; charset=utf-8','.webp':'image/webp','.jpg':'image/jpeg','.ttf':'font/ttf'};
const data=new Map(files.map(f=>[f,fs.readFileSync(path.join(root,f))]));
const hd=process.argv[3]==='hd';
const dimensions=hd?[720,1280]:[540,960];
const shots=process.env.CHECK_DIR;
if(shots)fs.mkdirSync(shots,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||'/usr/bin/chromium',
   args:['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
 try{
  const p=await browser.newPage({offline:true,hasTouch:true,isMobile:true,viewport:{width:1280,height:800}});
  const errors=[],seen=new Set();
  p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',async r=>{
    const req=r.request(),url=new URL(req.url()),f=decodeURIComponent(url.pathname).slice(1);
    if(url.origin!==origin||!data.has(f)){errors.push('Unexpected file '+req.url());return r.abort()}
    seen.add(f);
    const content=data.get(f),headers={'Content-Type':mime[path.extname(f)],'Accept-Ranges':'bytes'};
    const range=(req.headers().range||'').match(/^bytes=(\d+)-(\d*)$/);
    if(!range)return r.fulfill({headers,body:content});
    const start=+range[1],end=range[2]?Math.min(+range[2],content.length-1):content.length-1;
    headers['Content-Range']='bytes '+start+'-'+end+'/'+content.length;
    return r.fulfill({headers,status:206,body:content.subarray(start,end+1)});
  });
  await p.goto(origin+'/Start.html');
  await p.evaluate(()=>document.fonts.ready);
  assert.equal(await p.locator('.clip').count(),4);
  assert.deepEqual(await p.locator('.clip').allTextContents(),names);
  assert.equal(await p.locator('.cover').getAttribute('href'),'Game/Play.html');
  const snap=async name=>{
    if(shots)await p.screenshot({path:path.join(shots,name+'.png'),fullPage:true});
  };
  const start=async i=>{
    await p.waitForFunction(()=>document.querySelector('video').currentTime>0&&!document.querySelector('video').paused);
    const result=await p.evaluate(()=>{
      const v=document.querySelector('video');
      return [document.querySelector('#room').textContent, v.videoWidth,v.videoHeight,v.duration,
       v.loop,v.muted,v.controls,v.src===document.querySelector('#open').href,
       document.querySelector('#previous').disabled,document.querySelector('#next').disabled];
    });
    assert.deepEqual(result,[names[i],...dimensions,15,false,false,true,true,i===0,i===3]);
  };
  for(const [w,h] of [[1280,800],[360,800],[320,568],[393,873],[768,1024],[915,412],[568,320]]){
    await p.setViewportSize({width:w,height:h});
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await snap('start-'+w);
    await p.locator('.clip').nth(1).tap();
    await start(1);
    const bounds=await p.evaluate(()=>{
      const d=document.querySelector('dialog');
      const r=d.getBoundingClientRect();
      return {l:r.left,t:r.top,r:r.right,b:r.bottom,overflowX:d.scrollWidth-d.clientWidth,overflowY:d.scrollHeight-d.clientHeight};
    });
    assert(bounds.l>=-1&&bounds.t>=-1&&bounds.r<=w+1&&bounds.b<=h+1&&
      bounds.overflowX<=1&&bounds.overflowY<=1,JSON.stringify([w,h,bounds]));
    if(shots)await p.screenshot({path:path.join(shots,'video-'+w+'.png')});
    await p.locator('#close').tap();
    await p.waitForFunction(()=>!document.querySelector('video').hasAttribute('src'));
    console.log('Start page and video controls fit',w,h);
  }
  await p.setViewportSize({width:390,height:844});
  await p.locator('.clip').first().tap();
  for(let i=0;i<4;i++){
    if(i)await p.locator('#next').tap();
    await start(i);
    await p.evaluate(()=>document.querySelector('video').currentTime=14.7);
    await p.waitForFunction(()=>document.querySelector('video').ended);
    assert(await p.evaluate(()=>{const v=document.querySelector('video');return v.paused&&v.currentTime===15}));
    console.log(names[i],'ended at 15 seconds without looping');
  }
  await p.locator('#previous').tap();await start(2);
  await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('dialog').open);
  await p.addInitScript(()=>{window.requestAnimationFrame=cb=>{window.frame=cb;return 1}});
  await p.locator('.cover').tap();
  await p.waitForFunction(()=>typeof BW!=='undefined'&&BW.app?.mode==='title',undefined,{polling:100,timeout:90000});
  assert.equal(p.url(),origin+'/Game/Play.html');
  assert.equal(await p.evaluate(()=>BW.app.paint.gl.getError()),0);
  assert.deepEqual(errors,[]);assert.deepEqual(files.filter(f=>!seen.has(f)),[]);
  console.log('All four recordings and the embedded game opened offline.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
