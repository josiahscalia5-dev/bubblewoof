// cost.cjs : what Suds costs. Milliseconds for one picture of the ride with him and without him, and whether his very first picture takes longer (then it would hang in the ride). This computer paints without a graphics chip: only compare.
'use strict';const {open}=require('./stage.cjs'),B0='/tmp/claude-0/s/518830892029/scratchpad/';
(async()=>{
  const S=await open({w:400,h:867,dpr:1.5,tunnel:B0+'r1/stage/tunnel.webm',tube:B0+'r2/stage/tube.webm',stills:`tunnel=${B0}r1/stage/sn_new,tube=${B0}r2/stage/sn_new`});
  const r=await S.page.evaluate(async()=>{
    const a=BW.app,g=a.g,gl=a.paint.gl,px=new Uint8Array(4),med=x=>x.slice().sort((p,q)=>p-q)[x.length>>1],o=[];a.ride(0);g.steered=9;g.x=g.target=-40;g.past=[{t:0,x:-40,on:1},{t:9,x:-40,on:1}];
    const paint=()=>{const t=Date.now();a.paint.draw(g,a.motion,a.W/a.H);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);return Date.now()-t};
    for(const t of (window.TT||[2.2,2.4,2.9,3.4,4.0,4.6,5.0,5.3,6.4,15.0,16.0])){
      const e=g.foes.find(e=>Math.abs(e.t-t)<3)||g.foes[0];await reel(0,t);await cards[a.film.at].load();g.t=t;g.real=t;for(const f of g.foes)f.burst=t>f.t?t-(t-f.t)*1:-1;
      const list=g.foes,first=paint(),w=[],n=[];for(let i=0;i<7;i++)w.push(paint());g.foes=[];for(let i=0;i<7;i++)n.push(paint());g.foes=list;o.push([t,first,med(w),med(n),BW.suds.active(g)]);
    }
    return o;
  });
  console.log('second  first  with him  without  there');for(const q of r)console.log(q.join('\t'));console.log(S.said.slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
