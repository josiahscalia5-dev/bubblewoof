// Runs the real game in a phone-sized browser window, one picture at a time.
// The room's pictures come from the room file itself (unpacked by ffmpeg), because
// this browser cannot open phone videos. Everything else is the game as shipped.
'use strict';
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web';
const TYPES={html:'text/html',js:'application/javascript',webp:'image/webp',ttf:'font/ttf',mp4:'video/mp4',webm:'video/webm',jpg:'image/jpeg',png:'image/png'};
function serve(map={}){
  return new Promise(ok=>{
    const s=http.createServer((q,r)=>{
      let name=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html',file=null;
      for(const k of Object.keys(map))if(name===k||k.endsWith('/')&&name.startsWith(k))file=k.endsWith('/')?path.join(map[k],name.slice(k.length)):map[k];
      file=file||path.join(WEB,name);
      if(!fs.existsSync(file)||!fs.statSync(file).isFile()){r.writeHead(404);r.end();return}
      const size=fs.statSync(file).size,m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||''),h={'Content-Type':TYPES[file.split('.').pop()]||'application/octet-stream','Accept-Ranges':'bytes','Cache-Control':'no-store'};
      let a=0,b=size-1;if(m){a=+m[1];if(m[2])b=Math.min(b,+m[2]);h['Content-Range']=`bytes ${a}-${b}/${size}`}
      h['Content-Length']=b-a+1;r.writeHead(m?206:200,h);fs.createReadStream(file,{start:a,end:b}).pipe(r);
    }).listen(0,'127.0.0.1',()=>ok(s));
  });
}
async function open({w=400,h=867,dpr=2,tube,movies={},stills=null,movie=null,query='',real=false}={}){
  const map={'art/tube.mp4':tube};for(const k in movies)map['art/'+k+'.mp4']=movies[k];if(stills)map['still/']=stills;if(movie)map['movie/']=movie;
  const server=await serve(map),browser=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:dpr});
  const said=[];page.on('pageerror',e=>said.push('ERROR '+(e.stack||e.message).split('\n').slice(0,6).join(' | ')));page.on('console',m=>{if(['error','warning'].includes(m.type())&&!/ReadPixels/.test(m.text()))said.push(m.type()+' '+m.text())});
  if(!real)await page.addInitScript(()=>{
    let T=1000,list=[];window.requestAnimationFrame=f=>{list.push(f);return list.length};
    performance.now=()=>T;Element.prototype.setPointerCapture=()=>{};
    window.turn=ms=>{T+=ms;const a=list;list=[];for(const f of a)f(T)};
    window.touch=(type,x,y)=>{const e=new PointerEvent('pointer'+type,{pointerId:7,isPrimary:true,clientX:x,clientY:y,bubbles:true,cancelable:true,pointerType:'touch'});
      Object.defineProperty(e,'timeStamp',{value:T});document.getElementById('menu').dispatchEvent(e)};
  });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html${query}`);
  await page.waitForFunction(()=>typeof BW!=='undefined'&&BW.app||/not|could|missing/i.test(document.getElementById('await').innerText),undefined,{polling:100,timeout:90000});
  if(!await page.evaluate(()=>!!BW.app))throw new Error('The game did not start: '+await page.evaluate(()=>document.getElementById('await').innerText)+'\n'+said.join('\n'));
  if(!real&&stills)await page.evaluate(()=>{
    const film=BW.app.film,cache=new Map();let t=0,on=false,shown=-1,fresh=true,now=null;
    const last=film.info.frames-1,end=film.info.frames/film.info.fps;
    Object.defineProperties(film,{time:{get:()=>t},ready:{get:()=>true},stopped:{get:()=>false}});
    film.play=()=>{on=true;return Promise.resolve()};film.pause=()=>{on=false};
    film.rewind=()=>{on=false;t=0;fresh=true};film.mute=()=>{};
    film.changed=()=>fresh&&!!now;
    film.upload=gl=>{gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,now);fresh=false};
    const get=async n=>{const r=await fetch('/still/'+String(n).padStart(3,'0')+'.'+(window.STILL||'png'));return createImageBitmap(await r.blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'})};
    window.reel=async(dt=0,force)=>{
      if(on)t=Math.min(end,t+dt);if(force!==undefined){t=force}
      const n=Math.min(last,Math.floor(t*film.info.fps+1e-6));
      if(n!==shown&&!window.skim){if(now)now.close();now=await get(n);shown=n;fresh=true}
      return n;
    };
  });
  // the three opening files, picture by picture, each behaving like the video player it stands for
  if(!real&&movie){
    const count=Object.fromEntries(['landing','whirlpool','turn'].map(n=>[n,fs.readdirSync(path.join(movie,n)).length]));
    await page.evaluate(async count=>{
      const app=BW.app;window.films=[];
      for(const name of ['landing','whirlpool','turn']){
        const k=document.createElement('canvas'),kc=k.getContext('2d'),N=count[name];let mt=0,on=false,cur=-1,busy=null;
        const get=async()=>{const n=Math.min(N-1,Math.floor(mt*24+1e-6));if(n===cur)return;const b=await createImageBitmap(await (await fetch('/movie/'+name+'/'+String(n+1).padStart(4,'0')+'.jpg')).blob());if(cur<0){k.width=b.width;k.height=b.height}kc.drawImage(b,0,0);b.close();cur=n};
        await get();
        Object.assign(k,{readyState:4,seeking:false,videoWidth:k.width,videoHeight:k.height,muted:false,src:'x',duration:N/24,play(){on=true;return Promise.resolve()},pause(){on=false},error:null,name});
        Object.defineProperties(k,{currentTime:{get:()=>mt,set:v=>{mt=v}},ended:{get:()=>mt>=N/24-1e-6},paused:{get:()=>!on}});
        k.go=async dt=>{if(on)mt=Math.min(N/24,mt+dt);if(!window.skim)await get()};films.push(k);
      }
      app.movies=films;app.video=films[0];window.movie=async dt=>{for(const f of films)await f.go(dt)};
    },count);
  }
  const close=async()=>{await browser.close();server.close()};
  // one finished picture of everything on the glass
  const grab=async(file,size,extra='')=>{
    const type=file.endsWith('.png')?'image/png':'image/jpeg';
    const d=await page.evaluate(([W,H,type,extra])=>{
      const e=window.sheet=window.sheet||document.createElement('canvas');e.width=W;e.height=H;const k=e.getContext('2d');
      BW.app.paint.painted='';BW.app.draw();k.imageSmoothingQuality='high';k.fillStyle='#000';k.fillRect(0,0,W,H);
      if(BW.app.mode!=='title')k.drawImage(document.getElementById('water'),0,0,W,H);k.drawImage(document.getElementById('menu'),0,0,W,H);
      if(extra)new Function('k','W','H',extra)(k,W,H);
      return e.toDataURL(type,.95).split(',')[1]},[size[0],size[1],type,extra]);
    fs.writeFileSync(file,Buffer.from(d,'base64'));
  };
  return {page,browser,server,said,close,grab};
}
module.exports={open,serve};
