// gpu.cjs [browser program] : are the panels (Pause, Time's up, clock, Home safe) right when the graphics chip draws them? Every screen is drawn twice, by the graphics path and without it, and compared.
// Needs a window, or the browser quietly leaves the graphics path out (then "a tiny bit different" is 0 everywhere and the test says nothing):
//   xvfb-run -a node gpu.cjs                            this computer's browser
//   xvfb-run -a node gpu.cjs .../chrome-linux64/chrome  another version, e.g. 113 like the simulated phone's web view: https://storage.googleapis.com/chrome-for-testing-public/113.0.5672.0/linux64/chrome-linux64.zip
'use strict';const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const WEB=process.env.WEB||'/home/user/bubblewoof/Game/web',W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/',C=W+'cut/';
const map={'art/tunnel.mp4':W+'r1/stage/quick.webm','art/tube.mp4':W+'r2/stage/tube.webm','art/landing.mp4':C+'landing.webm','art/whirlpool.mp4':C+'whirlpool.webm','art/turn.mp4':C+'turn.webm'};
const T={html:'text/html',js:'application/javascript',webp:'image/webp',png:'image/png',ttf:'font/ttf',webm:'video/webm'};
(async()=>{
  const s=http.createServer((q,r)=>{const n=decodeURIComponent(q.url.split('?')[0]).slice(1)||'index.html',f=map[n]||path.join(WEB,n);if(!fs.existsSync(f)){r.writeHead(404);r.end();return}
    const size=fs.statSync(f).size,m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');let a=0,b=size-1;if(m){a=+m[1];if(m[2])b=Math.min(b,+m[2])}
    const h={'Content-Type':T[f.split('.').pop()],'Accept-Ranges':'bytes','Content-Length':b-a+1};if(m)h['Content-Range']=`bytes ${a}-${b}/${size}`;r.writeHead(m?206:200,h);fs.createReadStream(f,{start:a,end:b}).on('error',()=>{}).pipe(r)}).listen(0,'127.0.0.1');
  await new Promise(y=>s.on('listening',y));
  const b=await chromium.launch({executablePath:process.argv[2]||chromium.executablePath(),headless:false,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-gpu-rasterization','--enable-features=CanvasOopRasterization']});
  const p=await b.newPage({viewport:{width:360,height:780}});await p.goto('http://127.0.0.1:'+s.address().port+'/index.html');await p.waitForFunction(()=>typeof BW!=='undefined'&&BW.app,undefined,{timeout:60000});
  console.log('browser',b.version());
  console.log(await p.evaluate(()=>{
    const A=BW.app,W=A.canvas.width,H=A.canvas.height,out=[];
    const sheet=(mode,soft)=>{const cv=document.createElement('canvas');cv.width=W;cv.height=H;const q=Object.create(A);
      Object.assign(q,{ctx:cv.getContext('2d',soft?{willReadFrequently:true}:undefined),canvas:cv,mode,previous:{mode:'play',time:0},paint:{draw(){}},buttons:[],pressed:null,hudKey:'',elapsed:9,blend:0});q.draw();return q.ctx.getImageData(0,0,W,H).data};
    const land=BW.drawLanding;BW.drawLanding=()=>{};
    for(const [name,mode] of [['Pause','pause'],["Time's up",'late'],['Ride: clock and buttons','play'],['Home safe','home'],['Start screen','title']]){
      const a=sheet(mode,false),c=sheet(mode,true);let wrong=0,tiny=0;
      for(let i=0;i<a.length;i+=4){const p=a[i+3]/255,q=c[i+3]/255;let d=Math.abs(a[i+3]-c[i+3]);for(let k=0;k<3;k++)d=Math.max(d,Math.abs(a[i+k]*p-c[i+k]*q));if(d>1)tiny++;if(d>40)wrong++}
      out.push(`${name}: ${wrong} points wrong (up to 500 are only smoother edges), ${tiny} a tiny bit different, of ${W*H}`);
    }
    BW.drawLanding=land;return out.join('\n');
  }));
  await b.close();s.close();s.closeAllConnections();
})().catch(e=>{console.error('FAILED',e.message.slice(0,500));process.exit(1)});
