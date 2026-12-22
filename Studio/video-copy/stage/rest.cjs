// rest.cjs folder part parts : every picture of the game with nobody steering (the ride itself, without the glass on top)
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const [out,part,parts]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
  const S=await open({w:400,h:867,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS}),p=S.page;
  await p.evaluate(()=>{window.STILL='jpg';BW.app.ride(0)});
  for(let f=+part;f<+(process.env.LAST||361);f+=+parts){
    const d=await p.evaluate(async([f,room])=>{
      const a=BW.app,g=a.g;g.reset();a.set('play');g.buttons=[];await reel(0,roomStart(room)+(f+.5)/24);g.t=roomStart(room)+(f+.5)/24;g.time=9;g.real=10;g.past=[{t:0,x:0,on:1},{t:10,x:0,on:1}];
      const e=window.sheet=window.sheet||document.createElement('canvas'),c=document.getElementById('water');e.width=480;e.height=1040;const k=e.getContext('2d',{willReadFrequently:true});k.imageSmoothingQuality='high';
      a.paint.painted='';a.paint.draw(g,0,480/1040);k.drawImage(c,0,0,480,1040);return e.toDataURL('image/png').split(',')[1]},[f,process.env.ROOM||'']);
    fs.writeFileSync(`${out}/${String(f).padStart(3,'0')}.png`,Buffer.from(d,'base64'));
  }
  console.log(part,await p.evaluate(()=>[BW.app.paint.width,BW.app.paint.height,BW.app.paint.gl.getError()]),S.said.slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
