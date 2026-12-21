// Run via "node test/quality.cjs". Checks the automatic resolution steps.
'use strict';
const assert=require('node:assert/strict');
const BW=require('../web/track.js');require('../web/quality.js');
// A phone whose frame cost has a fixed part and a part that follows the pixels.
function run(fixed,pixels,refresh,frames=2000,saved=0){
 const q=new BW.Quality(saved);let changes=0,ms;
 for(let i=0;i<frames;i++){
   ms=Math.max(1,Math.ceil((fixed+pixels*q.scale**2)/refresh-1e-6))*refresh;
   if(q.frame(ms))changes++;
 }
 return {q,changes,ms};
}
let r=run(4,8,1000/60);assert.equal(r.q.scale,1);assert.equal(r.changes,0);
r=run(4,24,1000/60);assert(r.q.level>0&&r.ms<17,'A slow GPU reaches 60 fps');
r=run(2,5,1000/30);assert.equal(r.q.level,0);assert.equal(r.changes,5,'30 Hz display returns to full sharpness');
r=run(60,1,1);assert.equal(r.q.level,0,'A slow processor keeps the sharp picture');
r=run(1,300,1);assert.equal(r.q.scale,.48);assert.equal(new BW.Quality(r.q.level).level,r.q.level-1);
const q=new BW.Quality();
for(const ms of [0,-1,NaN,9000])for(let i=0;i<200;i++)assert(!q.frame(ms));
assert.equal(q.level,0);
for(const bad of [NaN,-3,99])assert(new BW.Quality(bad).scale>0);
console.log('Automatic resolution checks passed.');
