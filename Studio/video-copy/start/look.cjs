// look.cjs out seconds WxH[xTOPxBOTTOM]... : the start screen on phones of different shapes, as the browser really shows it
'use strict';const {open}=require('../r2/stage/stage.cjs'),fs=require('fs');
(async()=>{
  const [out,sec,...sizes]=process.argv.slice(2);
  for(const z of sizes){
    const [w,h,t=0,b=0]=z.split('x').map(Number),dpr=+(process.env.DPR||2);
    const S=await open({w,h,dpr,tube:process.env.TUBE}),p=S.page;
    await p.evaluate(([t,b,dpr])=>window.safeFrame(t*dpr,0,b*dpr,0),[t,b,dpr]);
    await p.evaluate(sec=>{for(let i=0;i<Math.max(1,sec*30);i++)turn(sec?1000/30:0)},+sec);
    const r=await p.evaluate(()=>{const a=BW.app,f=a.front,q=e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height].map(v=>+v.toFixed(1))};
      return {mode:a.mode,at:Object.fromEntries(Object.entries(f.at).map(([k,v])=>[k,+v.toFixed(3)])),W:a.W,H:+a.H.toFixed(1),safe:a.safe,play:q(f.play),quick:q(f.quick),hear:q(f.hear),lagoon:f.lagoon&&f.lagoon.ok}});
    await p.screenshot({path:`${out}-${z}.png`});console.log(z,JSON.stringify(r),S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();
  }
})().catch(e=>{console.error(e);process.exit(1)});
