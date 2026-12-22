// ride.cjs [most pictures] [seconds between] [one] : Quick play in the web view of the simulated phone, with swipes, through the web view's own debugging door (so the phone's own screen does
// not matter). Prints a line about the game each time and writes ride_01.jpg ... ; stops 4 pictures after the end of the ride.
// "on" as a fourth word: go on with the ride that is running. When the phone's own windows take the screen the game pauses, as it should; the script then taps Resume.
// "one": the second room's film only opens when the first one has closed, as on a weak phone; the emulator does not survive two big films at once.
'use strict';const {execSync}=require('child_process'),fs=require('fs');const A='/opt/android-sdk/platform-tools/adb -s emulator-5554 ',E=__dirname+'/';
(async()=>{
  const most=+(process.argv[2]||60),gap=+(process.argv[3]||3)*1000;for(const f of fs.readdirSync(E))if(/^ride_\d+\.(jpg|png)$/.test(f))fs.unlinkSync(E+f);
  const sock=execSync(A+'shell cat /proc/net/unix').toString().match(/@(webview_devtools_remote_\d+)/);if(!sock)throw Error('no web view open');execSync(A+`forward tcp:9333 localabstract:${sock[1]}`);
  const ws=new WebSocket((await (await fetch('http://127.0.0.1:9333/json')).json())[0].webSocketDebuggerUrl);await new Promise((y,n)=>{ws.onopen=y;ws.onerror=n});
  let id=0;const wait={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id&&wait[d.id]){wait[d.id](d.result||d.error);delete wait[d.id]}};ws.onclose=()=>{console.log('the web view is gone');process.exit(1)};
  const ask=(method,params={})=>new Promise((y,n)=>{const k=++id,late=setTimeout(()=>{delete wait[k];y({late:method})},90000);wait[k]=r=>{clearTimeout(late);y(r)};ws.send(JSON.stringify({id:k,method,params}))});
  const run=async e=>{const r=await ask('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});return r.result?r.result.value??r.result.description:JSON.stringify(r)},now=()=>new Date().toISOString().slice(11,19),pause=ms=>new Promise(y=>setTimeout(y,ms));
  const touch=async(x0,y0,x1,y1)=>{await ask('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x0,y:y0}]});for(let i=1;i<=4;i++){await ask('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x0+(x1-x0)*i/4,y:y0+(y1-y0)*i/4}]})}await ask('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})};
  const state=`(()=>{const a=BW.app,f=a.film,g=a.g;return a.mode+(a.mode==='clip'?a.reel+' at '+a.video.currentTime.toFixed(2):'')+' | room '+(f.at+1)+(f.over<1?' coming':'')+' | '+f.films.map(x=>'ready '+x.v.readyState+' at '+x.v.currentTime.toFixed(2)+(x.held!==null?' held':'')+(x.v.error?' ERROR '+x.v.error.message:'')).join(', ')+' | clock '+g.time.toFixed(2)+' score '+g.score+' x '+g.x.toFixed(0)+' | '+(window.count||0)+' pictures drawn'})()`;
  await run(`window.said=[];addEventListener('error',e=>said.push(e.message));window.count=0;{const d=BW.app.paint.draw;BW.app.paint.draw=function(...a){count++;return d.apply(this,a)}}`);
  // Which pictures of the first room are seen at the doorway: 311 and later ones are not finished and must never be seen.
  await run(`{window.shown=[];const F=BW.app.film.films[0].constructor.prototype,up=F.upload,c=document.createElement('canvas');c.width=160;c.height=1;const x=c.getContext('2d',{willReadFrequently:true});F.upload=function(gl){up.call(this,gl);const trip=BW.app.film;if(this!==trip.films[0]||this.v.currentTime<12)return;x.drawImage(this.v,1712,1048,160,1,0,0,160,1);const d=x.getImageData(0,0,160,1).data;let n=0;for(let i=0;i<9;i++)if(d[(16*i+4)*4+1]>127)n|=1<<i;shown.push(n+' at '+this.v.currentTime.toFixed(2)+(trip.at?' share of the second '+trip.over.toFixed(2):''))}}`);
  if(process.argv[4]==='one'&&process.argv[5]!=='on')await run(`{const f=BW.app.film,w=f.wake;f.wake=function(n){if(this.now.held===null){this.woken=true;return}return w.call(this,n)}}`);
  const [x,y,w,h]=JSON.parse(await run(`JSON.stringify((r=>[r.x,r.y,innerWidth,innerHeight])(document.getElementById('quick').getBoundingClientRect()))`));console.log(now(),'page',w,'x',h);
  if(process.argv[5]!=='on')await run(`document.getElementById('quick').click()`);let done=0,blank=false;
  for(let i=1;i<=most&&done<5;i++){
    const s=await run(state);console.log(now(),s);const p=blank?{}:await ask('Page.captureScreenshot',{format:'jpeg',quality:85});if(/^play/.test(s)&&!(p.data?.length>12000))blank=true;if(/^home/.test(s))blank=true;const file=E+'ride_'+String(i).padStart(2,'0');
    if(p.data&&p.data.length>12000)fs.writeFileSync(file+'.jpg',Buffer.from(p.data,'base64'));else try{const q=execSync(A+'exec-out screencap -p',{maxBuffer:3e7,timeout:60000});if(q.length>9000)fs.writeFileSync(file+'.png',q);else console.log('no picture')}catch(e){console.log('no picture:',e.message.slice(0,80))}
    if(/^pause/.test(s))await run('BW.app.resume()');
    if(/^play/.test(s))await [()=>touch(w*.5,h*.65,w*.78,h*.65),()=>touch(w*.5,h*.65,w*.5,h*.4),()=>touch(w*.5,h*.65,w*.15,h*.65),()=>touch(w*.5,h*.65,w*.75,h*.65)][i%4]();
    if(/^(home|late)/.test(s))done++;await pause(gap);
  }
  console.log('pictures of the first room at the doorway:',await run('shown.join(", ")'));console.log('errors:',await run('JSON.stringify(said)'));process.exit(0);
})().catch(e=>{console.log('failed',e.message||e);process.exit(1)});
