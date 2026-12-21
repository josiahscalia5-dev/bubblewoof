// Validate course spacing and the exact frame boundaries used by rooms.cjs.
'use strict';
const assert=require('node:assert/strict');
const B=require('../web/track.js');require('../web/play.js');
const g=new B.Ride();
assert.equal(g.time,75);
const marks=[...g.rings,...g.waves,...g.socks,...g.route.filter(b=>b.shape),
  ...B.falls.map(s=>({s})),...B.starts.slice(1).map(s=>({s})),
  ...[B.CAVERN,B.falls[0]+15,B.starts[3]+B.homeDistance(3.5),
      B.DOOR-19.35,B.DOOR-9.12,B.DOOR].map(s=>({s}))].sort((a,b)=>a.s-b.s);
let previous=0,longest=0;
const speeds=[0,0,0,0],expected=[0,87,192,302,348];
for(let i=0;i<=3420;i++){
  if(i%900===0||i===3420){
    assert.equal(g.score,expected[Math.ceil(i/900)]);
    console.log(i,g.status,g.stage,g.score,g.time.toFixed(2));
  }
  assert.equal(g.stage,Math.floor(i/900));
  if(i===3420){assert.equal(g.status,'home');break}
  assert.equal(g.status,'riding');
  speeds[g.stage]=Math.max(speeds[g.stage],g.speed);
  const index=g.route.findIndex(q=>q.s>g.s+1.6);
  if(index>=0){
    const b=g.route[index],a=g.route[index-1]||{s:2,x:0};
    g.steer(B.mix(a.x,b.x,B.clamp((g.s+1.6-a.s)/(b.s-a.s)))-g.target);
  }
  const wave=g.waves.find(q=>q.s>g.s);
  if(wave&&g.air<0&&wave.s-g.s<.704*g.speed)g.leap();
  g.step(1/60);
  while(marks.length&&marks[0].s<=g.s){
    const e=marks.shift();
    if(g.socks.includes(e))assert(!e.hit);
    longest=Math.max(longest,g.t-previous);
    previous=g.t;
  }
}
assert.equal(marks.length,0);
assert(longest<=5);
assert.equal(Math.max(...speeds),speeds[2]);
assert.equal(g.boosters,11);assert.equal(g.bumps,0);
assert.equal(g.score,348);assert.equal(g.perfect,4);
console.log('Longest gap between course events',longest.toFixed(2),'seconds. Peak speeds',speeds.map(n=>n.toFixed(2)));
for(const sock of g.socks){
  // The render and hit test use the same lateral sway.
  const test=new B.Ride();
  test.s=sock.s-.01;test.stage=B.roomAt(test.s);
  test.target=test.x=B.sockX(sock,0);
  test.step(1/120);
  assert(test.slow>0);assert.equal(test.bumps,1);
  test.step(.1);assert.equal(test.bumps,1);
}
console.log('All four socks penalize contact once.');
// Check slowing water, a genuine gradual opening and the button lane through it.
assert.equal(B.aperture(B.DOOR-20),0);
assert.equal(B.aperture(B.DOOR-8),1);
let last=0,first=0,open=0,through=0;
for(let i=1;i<=B.ARRIVAL*120;i++){
 const t=i/120,s=B.starts[3]+B.homeDistance(t),p=B.aperture(s);
 assert(p>=last&&p-last<.01);last=p;
 if(!first&&p>0)first=t;
 if(!open&&p===1)open=t;
 if(!through&&s>B.DOOR)through=t;
}
assert(open-first>3&&open<through&&through<B.ARRIVAL);
assert(B.homeDistance(1)>3*(B.homeDistance(8)-B.homeDistance(7)));
const line=g.buttons.filter(b=>b.s>B.DOOR-20&&b.kind==='path');
assert(g.buttons.filter(b=>b.s>B.DOOR-11).every(q=>q.kind==='path'));
assert(line.length===16&&line.every(q=>q.x===0&&q.y===0));
assert(line.at(-1).s>B.DOOR);
console.log('Door opens from',first.toFixed(2),'to',open.toFixed(2),'and rider crosses at',through.toFixed(2));
