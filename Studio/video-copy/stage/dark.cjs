// dark.cjs : is any picture of the ride really black on the glass? Reads the finished picture from the graphics chip directly after the game has drawn it (chain.cjs reads from outside and sometimes meets an emptied buffer)
'use strict';const {open}=require('./stage.cjs');const C='/tmp/claude-0/s/518830892029/scratchpad/cut/',RIDE=process.env.RIDE||'/tmp/claude-0/s/518830892029/scratchpad/nw/ride_s.webm';
(async()=>{
  const S=await open({w:200,h:434,dpr:1,ride:RIDE,movies:{landing:C+'landing.webm',whirlpool:C+'whirlpool.webm',turn:C+'turn.webm'},real:true}),p=S.page;
  await p.evaluate(()=>{
    window.log=[];const P=BW.app.paint,draw=P.draw.bind(P),gl=P.gl,px=new Uint8Array(4);let n=0;
    P.draw=(...a)=>{const was=P.painted;P.painted='#'+was;const mark=P.painted;P.painted=was;const f=P.scene;let drew=false;P.scene=function(...b){drew=true;return f.apply(this,b)};draw(...a);P.scene=f;
      let s=0;if(drew){gl.bindFramebuffer(gl.FRAMEBUFFER,null);for(const [x,y] of [[.2,.2],[.8,.3],[.5,.6],[.2,.8],[.8,.85],[.5,.95]]){gl.readPixels(x*P.width|0,y*P.height|0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);s+=px[0]+px[1]+px[2]}}
      log.push([+performance.now().toFixed(0),BW.app.mode,+BW.app.g.t.toFixed(3),+BW.app.film.now.time.toFixed(3),drew,Math.round(s/18),BW.app.film.now.v.readyState,gl.getError()])};
  });
  const b=await p.locator('#quick').boundingBox();await p.mouse.click(b.x+b.width/2,b.y+b.height/2);
  await p.waitForFunction(()=>BW.app.mode==='home',undefined,{timeout:60000,polling:50});
  const r=(await p.evaluate(()=>log)).filter(x=>x[1]==='play'),d=r.filter(x=>x[4]);
  console.log('frames',r.length,'of them drawn',d.length,'| darkest really drawn',Math.min(...d.map(x=>x[5])),'| drawn darker than 25:',JSON.stringify(d.filter(x=>x[5]<25).slice(0,10)),'| graphics errors',d.filter(x=>x[7]).length,'| film not ready while drawing',d.filter(x=>x[6]<2).length);
  await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
