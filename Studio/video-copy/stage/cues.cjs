// cues.cjs folder [names...] : the game's own sounds, each as a wav (as the game makes them), to measure and to look at (cues.py)
'use strict';const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{
  const [dir,...names]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
  const b=await chromium.launch(),p=await b.newPage();await p.goto('about:blank');
  for(const f of ['base.js','sound.js'])await p.addScriptTag({path:'/home/user/bubblewoof/Game/web/'+f});
  for(const n of names.length?names:['bubbling','surge','pops','bump','button','splash','jump','clear']){
    const r=await p.evaluate(async n=>{
      const C=new OfflineAudioContext(2,2.4*48000,48000),m=new BW.Mix(C);m.cue(.05,n,1);const a=await C.startRendering(),o=new Int16Array(a.length*2);let top=0;
      const L=a.getChannelData(0),R=a.getChannelData(1);for(let i=0;i<a.length;i++){top=Math.max(top,Math.abs(L[i]),Math.abs(R[i]));o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767}
      const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return [btoa(s),top];
    },n);
    const pcm=Buffer.from(r[0],'base64'),h=Buffer.alloc(44);h.write('RIFF',0);h.writeUInt32LE(36+pcm.length,4);h.write('WAVEfmt ',8);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(2,22);h.writeUInt32LE(48000,24);h.writeUInt32LE(192000,28);h.writeUInt16LE(4,32);h.writeUInt16LE(16,34);h.write('data',36);h.writeUInt32LE(pcm.length,40);
    fs.writeFileSync(path.join(dir,n+'.wav'),Buffer.concat([h,pcm]));console.log(n,'peak',r[1].toFixed(2));
  }
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
