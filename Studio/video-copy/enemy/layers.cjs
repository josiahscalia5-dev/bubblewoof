// layers.cjs name frame [frame ...] : one moment of a room taken apart, 1080 x 2403: name_F_bg.png (no toy, no rainbow), _wake.png (no toy), _black/_white.png (only the toy), _hud.png (everything with counter and pause, no clock). ROOM=tunnel for Room 1
'use strict';const {open}=require('/tmp/claude-0/s/518830892029/scratchpad/r2/stage/stage.cjs'),B='/tmp/claude-0/s/518830892029/scratchpad/bl/',fs=require('fs');
(async()=>{
  const [name,...frames]=process.argv.slice(2),R='/tmp/claude-0/s/518830892029/scratchpad/';
  const S=await open({w:400,h:890,dpr:2.7,tube:R+'r2/stage/tube.webm',tunnel:R+'r1/stage/quick.webm',stills:'tunnel='+R+'r1/stage/sn,tube='+R+'r2/stage/sn'});
  await S.page.evaluate(()=>{
    BW.app.ride(0);BW.dial=()=>{};
    const P=window.P=BW.app.paint||Object.values(BW.app).find(o=>o&&o.gl&&o.scene),gl=P.gl,d=gl.drawArrays.bind(gl);window.mode='all';
    gl.drawArrays=(m,f,c)=>{
      const him=m===gl.TRIANGLE_STRIP&&c===4,world=m===gl.TRIANGLES&&c===3;
      if(him&&(mode==='bg'||mode==='wake'))return;
      if(world&&(mode==='black'||mode==='white')){const v=mode==='white'?1:0;gl.clearColor(v,v,v,1);gl.clear(gl.COLOR_BUFFER_BIT);return}
      d(m,f,c);
    };
  });
  for(const F of frames)for(const m of ['bg','wake','black','white','all']){
    const url=await S.page.evaluate(async([f,m,room,env])=>{
      const a=BW.app,g=a.g,gl=P.gl;window.mode=m;g.reset();a.set('play');await reel(0,roomStart(room)+(f+.5)/24);
      g.t=roomStart(room)+(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.steered=9;g.leapt=1;g.lastButton=-9;g.score=48;
      const X=+env.X||0,on=m==='bg'?0:1,x=X||(m==='all'?0:.001);g.x=g.target=x;g.tilt=+env.TILT||0;g.past=[{t:0,x:X?0:x,on}];for(let i=0;i<=40;i++){const q=i/40,k=q*q*(3-2*q);g.past.push({t:8.75+1.2*q,x:X?X*k:x,on})}g.past.push({t:10,x,on});
      for(const b of g.buttons)if(b.t<g.t)b.gone=true;if(m!=='all'){P.behind=()=>{};P.front=()=>{}}else{delete P.behind;delete P.front}
      P.painted='';
      if(m!=='all'){const s=P.scene.bind(P);P.scene=(g,r,o,t)=>s(g,r,{...o,rest:0},t);a.draw();delete P.scene}else a.draw();
      const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight,p=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,p);
      const k=document.createElement('canvas');k.width=w;k.height=h;const c=k.getContext('2d'),i=c.createImageData(w,h);
      for(let y=0;y<h;y++)i.data.set(p.subarray((h-1-y)*w*4,(h-y)*w*4),y*w*4);
      c.putImageData(i,0,0);return k.toDataURL('image/png');
    },[+F,m,process.env.ROOM||'tube',{X:process.env.X,TILT:process.env.TILT}]);
    fs.writeFileSync(`${B}${name}_${F}_${m}.png`,Buffer.from(url.split(',')[1],'base64'));
    if(m==='all')await S.page.screenshot({path:`${B}${name}_${F}_hud.png`});
  }
  console.log('done');await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
