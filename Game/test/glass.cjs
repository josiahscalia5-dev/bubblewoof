// Check the moving camera and the seated model against the actual glass mesh.
// No GPU is needed. Use stub uploads to retain the channel vertices in memory.
'use strict';
const assert=require('node:assert/strict');
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const B=require('../web/track.js');
require('../web/play.js');
function read(module){
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../web/'+module+'.js'),'utf8'),{BW:B});
}
read('gl');read('toy');
B.Geometry=class{constructor(gl,mesh){this.v=mesh.v}};
B.Program=class{};
read('channel');
const {frame,camera,sub,dot,pos,starts}=B;
const {tube}=new B.Channel(null),mesh=tube.geo.v,segments=tube.n/6;
const row=8*(segments+1);
assert(mesh[7]<starts[2]-5&&mesh.at(-1)>starts[3]);
const point=i=>[mesh[i],mesh[i+1],mesh[i+2]];
const dist=(a,b)=>Math.hypot(...sub(a,b));
const origin=B.blend(point(0),point(segments*4),.5);
const height=dot(sub(origin,frame(mesh[7]).C),frame(mesh[7]).U);
const radius=dist(point(0),origin);
for(let j=0;j<=tube.count;j++){
  const start=j*row;
  const c=pos(frame(mesh[start+7]),0,height);
  assert(dist(point(start),point(start+row-8))<1e-6,'Open seam on tube');
  for(let i=start;i<start+row;i+=8)
    assert(Math.abs(dist(point(i),c)-radius)<1e-6);
}
// The largest possible steering yaw cannot increase the model's horizontal
// radius. A bound over all vertices includes the paws and fine knitted fur.
const pip=B.makePip().v;
let width=0,top=0,bottom=Infinity;
for(let i=0;i<pip.length;i+=8){
  width=Math.max(width,Math.hypot(pip[i],pip[i+2]));
  top=Math.max(top,pip[i+1]);bottom=Math.min(bottom,pip[i+1]);
}
const clearance=radius*Math.cos(Math.PI/segments);
const toyReach=Math.hypot(B.MAX_X+width,Math.max(height-bottom+.18,B.HEIGHT+top-height+.18));
assert(toyReach<clearance-.08);
// Find the tube section under the eye, which trails the rider by 4.08 m.
function reach(p){
  let s=p[2];
  for(let i=0;i<6;i++){
    const w=frame(s);
    s-=dot(sub(w.C,p),w.F)*w.F[2];
  }
  assert(s>mesh[7]&&s<mesh.at(-1));
  return dist(p,pos(frame(s),0,height));
}
let min=Infinity,max=0,outer=0,cases=0;
for(let s=starts[1];s<=starts[3];s+=.25){
  const w=frame(s);
  for(const x of [-B.MAX_X,0,B.MAX_X])for(const jump of [0,B.HEIGHT/2,B.HEIGHT]){
    const g={x,s,follow:x-.5,jump,roll:.14,boost:1,orbit:0};
    const cam=camera(g,9/16),seat=pos(w,x,jump);
    const d=dist(cam.C,seat);
    min=Math.min(min,d);max=Math.max(max,d);
    const normal=camera({...g,boost:0},9/16);
    assert(dist(cam.C,normal.C)<1e-6&&Math.abs(cam.focal-normal.focal)<1e-6);
    if(s>=starts[2])outer=Math.max(outer,reach(cam.C));
    cases++;
  }
}
assert(max-min<1e-6,'Changing camera distance');
assert(outer<clearance-.025,'Eye outside the glass');
console.log(cases,'positions. Camera distance',min.toFixed(3),'m, lens unchanged during boosts.');
console.log('Glass radius',radius.toFixed(3),'m, model bound',toyReach.toFixed(3),'m, camera extent',outer.toFixed(3),'m.');
