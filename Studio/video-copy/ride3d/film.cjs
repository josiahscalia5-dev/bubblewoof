// film.cjs OUT.mp4 FROM TO [FPS] [W H DPR] : a silent film of the finished game being played by the pilot, from river metre FROM to river metre TO, with everything that stands on the glass.
'use strict';const {spawn}=require('child_process'),{open}=require('./app.cjs'),[out,from,to,fps='24',w='400',h='867',dpr='1.2']=process.argv.slice(2);
(async()=>{
  const o=await open({w:+w,h:+h,dpr:+dpr}),W=2*Math.round(w*dpr/2),H=2*Math.round(h*dpr/2),ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  try{
    await o.page.evaluate(([W,H,fps,from])=>{const a=BW.app,g=a.g;a.begin(0,false);const e=document.createElement('canvas');e.width=W;e.height=H;const k=e.getContext('2d');
      const go=draw=>{for(let i=0;i<2;i++){pilot(g);a.advance(.5/fps)}if(draw){a.hudKey='';a.draw()}};
      while(g.s<from-14&&g.status==='riding')go(false);g.news.length=0;a.paint.clock=a.motion;while(g.s<from)go(true);
      window.next=()=>{go(true);k.drawImage(document.getElementById('water'),0,0,W,H);k.drawImage(document.getElementById('menu'),0,0,W,H);return [g.s,e.toDataURL('image/jpeg',.95).split(',')[1],g.status]}},[W,H,+fps,+from]);
    let n=0;for(;;){const [s,d,st]=await o.page.evaluate(()=>next());ff.stdin.write(Buffer.from(d,'base64'));n++;if(s>=+to||st!=='riding')break}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(out,n,'pictures',(n/fps).toFixed(1)+' s','said:',o.said.slice(0,3).join(' | ')||'nothing');
  }finally{await o.close()}
})().catch(e=>{console.error(String(e).slice(0,2000));process.exit(1)});
