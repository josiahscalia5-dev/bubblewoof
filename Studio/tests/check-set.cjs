// Compare every decoded room frame to the continuous ride at its matching
// timestamp. Check the AAC tracks against the original stereo production mix.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const out=path.resolve(process.argv[2]||path.join(__dirname,'../work'));
const mix=fs.readFileSync(process.argv[3]||path.join(__dirname,'../work/Rooms/game.f32le'));
const asFloats=b=>new Float32Array(b.buffer,b.byteOffset,b.length/4);
const master=asFloats(mix);
const sampleRate=48000;
assert.equal(master.length,60*sampleRate*2);
const decode=(file,options)=>execFileSync('ffmpeg',[
  '-nostdin','-v','error','-xerror','-threads','3','-i',file,...options,'-'
],{maxBuffer:32*1024*1024});
function video(file,frames) {
  const raw=decode(file,['-an','-pix_fmt','yuv420p','-f','framehash','-hash','sha256']);
  const values=raw.toString().split('\n').filter(s=>/^\d+,/.test(s)).map(s=>s.split(',').at(-1).trim());
  assert.equal(values.length,frames,file);
  assert(values.every(s=>s.length===64));
  return values;
}
function audio(file,seconds,offset) {
  const pcm=asFloats(decode(file,['-vn','-ac','2','-ar','48000','-f','f32le']));
  assert(pcm.length>=seconds*sampleRate*2);
  // Check left and right independently, in half-second windows. Ignore the
  // introductory and final tapers, which intentionally differ between copies.
  let minCorrelation=1;
  for(let k=0;k<seconds*2;k++)for(let c=0;c<2;c++){
    let xy=0,xx=0,yy=0;
    const first=Math.max(k*sampleRate/2,Math.round(.035*sampleRate));
    const last=Math.min((k+1)*sampleRate/2,(seconds-.12)*sampleRate);
    for(let n=first;n<last;n++){
      const a=master[(offset*sampleRate+n)*2+c],b=pcm[n*2+c];
      xy+=a*b;xx+=a*a;yy+=b*b;
    }
    const corr=xy/Math.sqrt(xx*yy);
    assert(corr>.94,file+' soundtrack mismatch at '+k/2+' s on channel '+c+' ('+corr+')');
    minCorrelation=Math.min(minCorrelation,corr);
  }
  console.log(path.basename(file),'lowest audio correlation',minCorrelation.toFixed(5));
}
const rooms=['Wash','Rinse','Spin','Done'];
for(const [continuous,folder,fps] of [['Full-HD.mp4',out,60],['Full.mp4',path.join(out,'compact'),30]]){
  const source=path.join(out,continuous);
  const whole=video(source,60*fps);
  audio(source,60,0);
  let n=0;
  for(const [index,room] of rooms.entries()){
    const file=path.join(folder,room+'.mp4');
    const hashes=video(file,15*fps);
    for(const hash of hashes){
      assert.equal(hash,whole[n],'Decoded frame mismatch at '+n+' in '+continuous);
      n++;
    }
    audio(file,15,index*15);
  }
  assert.equal(n,whole.length);
  console.log(continuous,'matches all',n,'decoded frames in order.');
}
