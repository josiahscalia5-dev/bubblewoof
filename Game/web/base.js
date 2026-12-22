'use strict';
// A few small helpers that everything else uses.
const BW=(()=>{
  const {PI,min,max}=Math,TAU=2*PI,
    clamp=(x,a=0,b=1)=>min(b,max(a,x)),mix=(a,b,k)=>a+(b-a)*k,
    smooth=(lo,hi,x)=>{const t=clamp((x-lo)/(hi-lo));return t*t*(3-2*t)},
    hash=x=>{x=Math.imul(x^x>>>16,0x7feb352d);x=Math.imul(x^x>>>15,0x846ca68b);x=x^x>>>16;return (x>>>0)/4294967296},
    rng=seed=>()=>hash(++seed);
  return {PI,TAU,clamp,mix,smooth,hash,rng};
})();
if(typeof module!=='undefined')module.exports=BW;
