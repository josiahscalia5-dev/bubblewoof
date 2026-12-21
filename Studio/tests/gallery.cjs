// Run against the repository or an extracted review ZIP, with network access off.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const root=path.resolve(process.argv[2]||path.join(__dirname,'../..'));
const home='https://bubble-wash.invalid';
const types={'.html':'text/html; charset=utf-8','.ttf':'font/ttf','.webp':'image/webp','.png':'image/png'};
const dir=process.env.CHECK_DIR;
if(dir)fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-dev-shm-usage']});
 try{
  const p=await browser.newPage({isMobile:true,hasTouch:true,offline:true,viewport:{width:1280,height:840}});
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',route=>{
    const url=new URL(route.request().url()),name=decodeURIComponent(url.pathname).slice(1);
    const file=path.resolve(root,name);
    if(url.origin!==home||!file.startsWith(root+path.sep)||!fs.existsSync(file)||!types[path.extname(file)]){
      errors.push(name);return route.abort();
    }
    return route.fulfill({body:fs.readFileSync(file),contentType:types[path.extname(file)]});
  });
  await p.goto(home+'/SCREENS.html');
  await p.evaluate(()=>document.fonts.ready);
  const shots=p.locator('.shot'),count=await shots.count();
  assert(count>=40);
  const actual=await p.evaluate(async()=>{
    const imgs=[...document.querySelectorAll('.shot img')];
    for(let i=0;i<imgs.length;i+=4){
      await Promise.all(imgs.slice(i,i+4).map(async image=>{
        image.loading='eager';await image.decode();
        if(image.naturalWidth!==+image.getAttribute('width')||image.naturalHeight!==+image.getAttribute('height')||
          !image.alt||image.parentElement.href!==image.src)throw Error('Bad image '+image.src);
      }));
    }
    return new Set(imgs.map(image=>image.src)).size;
  });
  assert.equal(actual,count);
  console.log('Decoded',actual,'distinct PNG paths with matching dimensions.');
  for(const button of await p.locator('nav button').all()){
    await button.click();
    const id=await button.getAttribute('data-section');
    const selected=p.locator('section:visible');
    if(id!=='all'){
      assert.equal(await selected.count(),1);assert.equal(await selected.getAttribute('id'),id);
      assert.equal(await p.locator('.shot:visible').count(),+(await selected.locator('h2 span').textContent()));
    }
  }
  await p.locator('[data-section="all"]').click();
  assert.equal(await p.locator('.shot:visible').count(),count);
  for(const [width,height] of [[1280,840],[390,844],[320,568],[768,1024],[915,412],[568,320]]){
    await p.setViewportSize({width,height});
    await p.evaluate(()=>scrollTo(0,0));
    const bounds=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
    assert(bounds[0]<=bounds[1]);
    if(dir)await p.screenshot({path:path.join(dir,'gallery-'+width+'.png')});
    await shots.nth(0).tap();
    await p.locator('dialog[open]').waitFor();
    await p.locator('#display').evaluate(img=>img.decode());
    assert(await p.locator('#prev').isDisabled());
    const ok=await p.locator('dialog').evaluate(d=>{
      const r=d.getBoundingClientRect();
      return r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1&&d.scrollWidth<=d.clientWidth+1&&d.scrollHeight<=d.clientHeight+1;
    });
    assert(ok,'Dialog overflow at '+width+'x'+height);
    if(dir)await p.screenshot({path:path.join(dir,'photo-'+width+'.png')});
    await p.locator('#next').tap();
    assert.equal(await p.locator('#counter').textContent(),'2 / '+count);
    await p.keyboard.press('ArrowLeft');
    assert.equal(await p.locator('#counter').textContent(),'1 / '+count);
    await p.keyboard.press('Escape');await p.locator('dialog').waitFor({state:'hidden'});
    console.log('Gallery and viewer fit',width,height);
  }
  await p.locator('[data-section="ending"]').tap();
  await p.locator('.shot:visible').last().tap();
  assert(await p.locator('#next').isDisabled());
  assert.equal(await p.locator('#original').getAttribute('href'),home+'/Screens/home.png');
  await p.locator('#close').tap();
  await p.locator('dialog').waitFor({state:'hidden'});
  assert.deepEqual(errors,[]);
  console.log('Filters, source links, viewer boundaries, touch and keyboard controls passed.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
