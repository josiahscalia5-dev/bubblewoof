// Render the live game's score and all recorded sound events with Web Audio.
// No microphone, prerecorded music, or real-time audio device is needed.
'use strict';
const {chromium}=require('playwright');
const {createHash}=require('node:crypto');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../Game/web');
const take=path.resolve(process.env.TAKE||path.join(__dirname,'../work/Take'));
const rooms=Number(process.env.ROOM_COUNT||1);
assert(Number.isInteger(rooms)&&rooms>=1&&rooms<=4);
const sampleRate=48000, fps=60, seconds=15*rooms, length=seconds*sampleRate;
const saved=path.join(take,'events.jsonl');
const previous=fs.existsSync(saved)?fs.readFileSync(saved,'utf8').trim().split('\n'):[];
// Explicit soundtrack-only mode is useful to recover or audition the mix
// from a compact backup. Video exports continue to require the actual frames.
const logOnly=process.env.LOG_ONLY==='yes';
if(logOnly)assert(previous.length>=fps*seconds,'Run replay-log.cjs to complete the event log first.');
const log=Array.from({length:fps*seconds},(_,i)=>{
 const base=path.join(take,String(i).padStart(4,'0'));
 const fromEarlierRoom=i<(rooms-1)*fps*15;
 const json=base+'.json';
 const entry=JSON.parse(logOnly||(fromEarlierRoom&&!fs.existsSync(json))?previous[i]:fs.readFileSync(json,'utf8'));
 if(!logOnly&&previous[i])assert.deepEqual(entry,JSON.parse(previous[i]),'Timeline drift at '+i);
 const file=base+(process.env.FORMAT==='png'?'.png':'.jpg');
 // Earlier rooms only need their event logs to reconstruct the score. A
 // portable checkpoint can leave their multi-gigabyte frame files behind.
 if(!logOnly&&(!fromEarlierRoom||fs.existsSync(file)))assert(fs.statSync(file).size>9000);
 assert.equal(entry.frame,i);assert.equal(entry.mode,i<3420?'play':'home');
 assert.equal(entry.stage,Math.floor(i/900));
 assert(Math.abs(entry.time-(i<3420?i/fps:57-1/120))<1e-5);
 assert(Number.isFinite(entry.s)&&Number.isFinite(entry.x)&&Number.isFinite(entry.h));
 assert.equal(entry.width,720);assert.equal(entry.height,1280);
 return entry;
});
const events=log.flatMap(r=>r.events);
const times=name=>events.filter(e=>e[1]===name).map(e=>+(e[0]/fps+.01).toFixed(3));
for(let i=1;i<log.length;i++){
 const a=log[i-1],b=log[i];assert((b.s>a.s||b.mode==='home')&&b.score>=a.score);
 assert(b.events.every(e=>e[0]===i-1));
}
const counts={button:[87,194,304,350],jump:[2,3,5,5],boost:[2,3,11,11],
  clear:[2,3,6,6],splash:[2,5,8,9],room:[0,1,2,3],unlock:[0,0,0,1],threshold:[0,0,0,1],
  home:[0,0,0,1],freeze:[0,0,0,1],carry:[0,0,0,1]};
for(const [name,values] of Object.entries(counts))assert.equal(times(name).length,values[rooms-1],name);
assert.equal(log.at(-1).score,[87,194,304,350][rooms-1]);
assert.equal(times('bump').length,0);
assert.equal(times('ride').length,1);
console.log('Frames',log.length,'buttons',log.at(-1).score);
for(const name of ['boost','jump','clear','splash'])console.log(name,times(name));
// A full performance costs much more than an encode. Retain it in the
// work folder and check the audio, timeline and instruments before reusing.
const output=path.resolve(process.env.MIX_OUT||path.join(take,'game.f32le'));
const cache=path.join(take,'soundtrack-60.f32le');
const digest=data=>createHash('sha256').update(data).digest('hex');
const key=previous.length===3600 ? digest([
  ...[__filename,path.join(root,'track.js'),path.join(root,'sound.js')].map(f=>digest(fs.readFileSync(f))),
  digest(previous.join('\n'))
].join('|')) : null;
function save(file,data){
  fs.writeFileSync(file+'.part',data);
  fs.renameSync(file+'.part',file);
}
(async()=>{
 if(key&&process.env.REMIX!=='yes'&&fs.existsSync(cache)&&fs.existsSync(cache+'.sha256')){
   const master=fs.readFileSync(cache);
   if(master.length===60*sampleRate*8&&fs.readFileSync(cache+'.sha256','utf8')===key+' '+digest(master)){
     save(output,master.subarray(0,length*8));
     console.log('Reused the verified stereo mix for',seconds,'seconds.');
     return;
   }
 }
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});
 try{
  const p=await browser.newPage({offline:true});
  await p.addScriptTag({path:path.join(root,'track.js')});
  await p.addScriptTag({path:path.join(root,'sound.js')});
  const stats=await p.evaluate(async({sampleRate,length,log})=>{
    const ctx=new OfflineAudioContext(2,length,sampleRate);
    BW.replaySound(ctx,log);
    const pcm=await ctx.startRendering(),l=pcm.getChannelData(0),r=pcm.getChannelData(1);
    const f=new Float32Array(length*2);
    let peak=0,power=0;
    for(let i=0;i<length;i++){
      f[2*i]=l[i];f[2*i+1]=r[i];
      peak=Math.max(peak,Math.abs(l[i]),Math.abs(r[i]));power+=l[i]*l[i]+r[i]*r[i];
    }
    window.pcmBytes=new Uint8Array(f.buffer);
    return {samples:pcm.length,channels:pcm.numberOfChannels,peak,rms:Math.sqrt(power/f.length)};
  },{sampleRate,length,log});
  console.log('Audio',stats);assert(stats.peak<1&&stats.rms>.003&&stats.samples===length);
  const parts=[];
  for(let offset=0;offset<length*8;offset+=262144){
    const block=await p.evaluate(o=>{
      const a=window.pcmBytes.subarray(o,o+262144);let raw='';
      for(let n=0;n<a.length;n+=16384)raw+=String.fromCharCode(...a.subarray(n,n+16384));
      return btoa(raw);
    },offset);parts.push(Buffer.from(block,'base64'));
  }
  const data=Buffer.concat(parts);assert.equal(data.length,length*8);
  // Apply one gain to both channels. Keep the original balance of music
  // and effects, with headroom for the AAC encoder and a 3 dB gain limit.
  const gain=Math.min(10**(3/20),.82/stats.peak);
  const pcm=new Float32Array(data.buffer,data.byteOffset,data.length/4);
  for(let i=0;i<pcm.length;i++)pcm[i]*=gain;
  console.log('Output gain',(20*Math.log10(gain)).toFixed(2),'dB');
  save(output,data);
  if(key&&rooms===4){
    save(cache,data);
    save(cache+'.sha256',key+' '+digest(data));
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
