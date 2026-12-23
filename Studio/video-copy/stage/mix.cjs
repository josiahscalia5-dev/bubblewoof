// mix.cjs folder pictures out.wav : the sound that belongs to a recording: the films' own sound where they ran and as loud as the game had them, and the game's cues where they happened
'use strict';const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{
  const [dir,count,out]=process.argv.slice(2),FPS=60,total=+count/FPS,seen=new Set(),log=[];
  for(const f of fs.readdirSync(dir).filter(f=>/^log-\d+\.json$/.test(f)).sort((a,b)=>+a.match(/\d+/)[0]-+b.match(/\d+/)[0]))
    for(const e of JSON.parse(fs.readFileSync(path.join(dir,f)))[0]){const k=e.join();if(!seen.has(k)){seen.add(k);log.push(e)}}
  log.sort((a,b)=>a[0]-b[0]);
  const b=await chromium.launch(),p=await b.newPage();await p.goto('about:blank');
  for(const f of ['base.js','sound.js'])await p.addScriptTag({path:'/home/user/bubblewoof/Game/web/'+f});
  const wav={};for(const n of ['landing','whirlpool','turn','ride'])wav[n]=fs.readFileSync(path.join(process.env.AUD||path.join(__dirname,'aud'),n+'.wav')).toString('base64');
  const r=await p.evaluate(async([log,wav,total,FPS])=>{
    const C=new OfflineAudioContext(2,Math.ceil(total*48000),48000),mix=new BW.Mix(C),used=[];
    for(const [n,name,v] of log){
      const t=n/FPS;
      if(name[0]==='%'||name.startsWith('@stop'))continue;
      if(name[0]!=='@'){mix.cue(t+.01,name,v??undefined);used.push([+t.toFixed(2),name]);continue}
      const what=name.slice(1),d=await C.decodeAudioData(Uint8Array.from(atob(wav[what]),c=>c.charCodeAt(0)).buffer),s=C.createBufferSource(),g=C.createGain();
      const stop=log.find(e=>e[1]==='@stop '+what&&e[0]>n),end=stop?stop[0]/FPS:1e9,before=log.filter(e=>e[1]==='%'+what&&e[0]<=n).pop();
      s.buffer=d;s.connect(g);g.connect(C.destination);s.start(t,v||0);
      g.gain.setValueAtTime(before?before[2]:1,0);let now=before?before[2]:1;      // the volume the game gave it, step by step
      for(const e of log)if(e[1]==='%'+what&&e[0]>n&&e[0]/FPS<end){const q=e[0]/FPS;g.gain.setValueAtTime(now,Math.max(t,q-1/FPS));g.gain.linearRampToValueAtTime(now=e[2],q)}
      if(stop){g.gain.setValueAtTime(now,Math.max(t,end-.03));g.gain.linearRampToValueAtTime(0,end);s.stop(end)}
      used.push([+t.toFixed(2),name,+d.duration.toFixed(2),stop?+end.toFixed(2):null]);
    }
    const a=await C.startRendering(),L=a.getChannelData(0),R=a.getChannelData(1),o=new Int16Array(L.length*2);let top=0;
    for(let i=0;i<L.length;i++){top=Math.max(top,Math.abs(L[i]),Math.abs(R[i]))}
    const q=top>.98?.98/top:1;for(let i=0;i<L.length;i++){o[2*i]=L[i]*q*32767;o[2*i+1]=R[i]*q*32767}
    const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return [btoa(s),top,used];
  },[log,wav,total,FPS]);
  const pcm=Buffer.from(r[0],'base64'),h=Buffer.alloc(44);h.write('RIFF',0);h.writeUInt32LE(36+pcm.length,4);h.write('WAVEfmt ',8);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(2,22);h.writeUInt32LE(48000,24);h.writeUInt32LE(192000,28);h.writeUInt16LE(4,32);h.writeUInt16LE(16,34);h.write('data',36);h.writeUInt32LE(pcm.length,40);
  fs.writeFileSync(out,Buffer.concat([h,pcm]));console.log('loudest',r[1].toFixed(2),JSON.stringify(r[2]));await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
