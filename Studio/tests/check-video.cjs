'use strict';
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const file=process.argv[2];assert(file,'Supply an MP4 file.');
const editions={room:[720,1280,60,15],small:[540,960,30,15],full:[540,960,30,60],hd:[720,1280,60,60]};
const edition=process.argv[3]||'room';assert(edition in editions,'Unknown recording format');
const [width,height,fps,seconds]=editions[edition];
const frames=fps*seconds;
const info=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-show_format','-of','json',file]));
const [v,a]=info.streams;
assert.equal(info.streams.length,2);assert.equal(v.codec_name,'h264');assert.equal(a.codec_name,'aac');
assert.equal(v.width,width);assert.equal(v.height,height);assert.equal(v.pix_fmt,'yuv420p');
assert.equal(v.color_space,'bt709');assert.equal(v.color_transfer,'bt709');assert.equal(v.color_primaries,'bt709');
assert.equal(v.avg_frame_rate,fps+'/1');assert.equal(+v.nb_frames,frames);
assert.equal(a.channels,2);assert.equal(+a.sample_rate,48000);
for(const stream of [v,a,info.format]){
 assert.equal(+stream.start_time,0);assert.equal(+stream.duration,seconds);
}
const timestamps=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','json',file]))
 .packets.map(p=>+p.pts_time).sort((a,b)=>a-b);
assert.equal(timestamps.length,frames);
for(const [i,t] of timestamps.entries())assert(Math.abs(t-i/fps)<.000001);
const decode=opts=>execFileSync('ffmpeg',['-nostdin','-v','error','-xerror','-i',file,...opts,'-'],{maxBuffer:1024*1024*32});
const pixels=decode(['-an','-vf','scale=54:96:flags=area,format=gray','-f','rawvideo']);
const size=54*96;
assert.equal(pixels.length,frames*size);
let leastChange=255,mostChange=0,leastContrast=255;
for(let i=0;i<frames;i++){
 let mean=0,power=0,change=0;
 for(let j=i*size;j<(i+1)*size;j++){
  const b=pixels[j];mean+=b;power+=b*b;
  if(i)change+=Math.abs(b-pixels[j-size]);
 }
 const contrast=Math.sqrt(power/size-(mean/size)**2);
 leastContrast=Math.min(leastContrast,contrast);
 assert(contrast>15,'Flat picture at '+i);
 if(i){
  leastChange=Math.min(leastChange,change/size);
  mostChange=Math.max(mostChange,change/size);
  assert(change>size*.25,'Frozen picture at '+i);
 }
}
const audio=decode(['-vn','-ac','2','-ar','48000','-f','f32le']);
const pcm=new Float32Array(audio.buffer,audio.byteOffset,audio.byteLength/4);
assert(pcm.length>=2*48000*seconds&&pcm.length<2*(48000*seconds+1024));
let peak=0,minRms=1;
for(let c=0;c<2;c++)for(let s=0;s<seconds;s++){
 let power=0;
 for(let n=s*48000;n<(s+1)*48000;n++){
  const v=pcm[n*2+c];peak=Math.max(peak,Math.abs(v));power+=v*v;
 }
 minRms=Math.min(minRms,Math.sqrt(power/48000));
}
assert(peak<1&&minRms>.001);
console.log('Decoded all '+frames+' frames and both audio channels.',{seconds,fps,leastContrast,leastChange,mostChange,peak,minRms});
