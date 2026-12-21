'use strict';
const assert=require('node:assert/strict');
const B=require('../web/track.js');
require('../web/play.js');
const run=new B.Ride();
// Invert the easing curve in the last room to test its slowest drift.
function doneTime(s){
 let a=0,b=B.ARRIVAL;
 for(let i=0;i<44;i++){
   const t=(a+b)/2;
   if(B.starts[3]+B.homeDistance(t)<s)a=t;else b=t;
 }
 return (a+b)/2;
}
assert.equal(run.buttons.length,602);
for(let i=0;i<4;i++){
 const list=run.buttons.filter(q=>B.roomAt(q.s)===i);
 const checkpoints=[B.starts[i],...list.map(b=>b.s),B.starts[i+1]];
 const times=checkpoints.map(s=>i===3?doneTime(s):s/(B.pace[i]*.5));
 const largest=Math.max(...times.slice(1).map((t,k)=>t-times[k]));
 assert(largest<1);
 assert(list.some(q=>q.kind==='edge'&&Math.abs(q.x)>2.1));
 assert(list.some(q=>q.kind==='high'&&q.y>2));
 const lanes=list.filter(b=>Math.abs(b.x)<.8&&!b.y);
 assert(lanes.length>30);
 console.log(B.stages[i],list.length,'buttons, maximum gap in seconds',largest.toFixed(3));
}
for(const kind of ['heart','spiral']){
 const events=[];
 const g=new B.Ride(name=>events.push(name)),outline=g.buttons.filter(b=>b.kind===kind);
 assert.equal(outline.length,16);
 const center=outline[0].s;
 g.s=center-5.3;g.stage=B.roomAt(g.s);
 while(g.s<center){
   const before=g.score;
   g.step(1/120);
   assert(g.score-before<=1);
   assert.equal(g.score,events.filter(e=>e==='button').length);
   for(const b of outline.filter(b=>b.taken)){
     const pt=B.shapePoint(b,g.t);
     assert(Number.isFinite(pt.x)&&Number.isFinite(pt.y));
   }
 }
 assert.equal(outline.filter(b=>b.taken).length,16);
 const pops=g.fx.filter(f=>Math.abs(f.s-center)<3.9&&f.type==='gold');
 assert.equal(pops.length,16);
 for(const pop of pops){
   assert(outline.some(b=>{
     const p=B.shapePoint(b,pop.t);
     return pop.s===b.s+(p.z||0)&&pop.x===b.x+p.x&&pop.y===p.y;
   }));
 }
 const burstPositions=pops.map(e=>[e.s,e.x,e.y]);
 g.steer(2);g.step(.25);
 assert.deepEqual(pops.map(e=>[e.s,e.x,e.y]),burstPositions);
 g.step(1.3);assert(!g.fx.some(f=>pops.includes(f)));
 console.log(kind,'16 separate chimes and stationary pickup bursts');
}
