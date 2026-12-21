// Check the projected silhouette of the actual 3D model throughout four rides.
// Run with node Game/test/framing.cjs. No GL context or external modules needed.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const BW=require('../web/track.js');
require('../web/play.js');
for(const name of ['gl','toy']){
 const code=fs.readFileSync(path.join(__dirname,'../web/'+name+'.js'),'utf8');
 vm.runInNewContext(code,{BW});
}
const {dot,sub,clamp,mix}=BW;
const verts=BW.makePip().v;
const raw=[],cells=new Map(),corners=[];
// Bound clusters of points first. When a box comes close to an edge,
// project the original vertices, right down to the ends of the fur.
for(let i=0;i<verts.length;i+=8){
 const v=verts.slice(i,i+3);raw.push(v);
 const k=v.map(x=>Math.floor(x*7)).join(',');
 const box=cells.get(k)||[v.slice(),v.slice()];
 for(let a=0;a<3;a++){
   box[0][a]=Math.min(v[a],box[0][a]);
   box[1][a]=Math.max(v[a],box[1][a]);
 }
 cells.set(k,box);
}
for(const box of cells.values())for(let mask=0;mask<8;mask++){
 corners.push([box[mask&1][0],box[(mask>>1)&1][1],box[mask>>2][2]]);
}
// Read the pose uniforms directly from Toy.draw so that the test includes
// its yaw, jumps, bob and landing recoil.
const pose={};
const renderer={geo:{draw(){}},shader:{
 use(){return this},vec(key,value){pose[key]=value;return this},val(){return this}
}};
function margin(g,points){
 BW.Toy.prototype.draw.call(renderer,{g,time:g.t});
 const {uBase:o,uAhead:z,uUp:y,uSide:x}=pose;
 // This is where the camera's horizontal and vertical fields are tightest.
 const c=BW.camera(g,.55);
 const coeff=r=>[dot(sub(o,c.C),r),dot(x,r),dot(y,r),dot(z,r)];
 const a=coeff(c.R),b=coeff(c.U),d=coeff(c.F);
 let edge=.5;
 for(let i=0;i<points.length;i++){
  const p=points[i],x=p[0],y=p[1],z=p[2];
  const depth=d[0]+d[1]*x+d[2]*y+d[3]*z;
  if(depth<=0)return -1;
  const mag=.5*c.focal/depth;
  const dx=mag*(a[0]+a[1]*x+a[2]*y+a[3]*z)/c.aspect;
  const dy=mag*(b[0]+b[1]*x+b[2]*y+b[3]*z);
  edge=Math.min(edge,.5-Math.abs(dx),.5-Math.abs(dy));
 }
 return edge;
}
function route(g,n){
 const i=g.route.findIndex(b=>b.s>g.s+1.6);
 if(i>=0){
  const b=g.route[i],prev=g.route[i-1]||{s:2,x:0};
  const x=mix(prev.x,b.x,clamp((g.s+1.6-prev.s)/(b.s-prev.s)));
  g.steer(x-g.target);
 }
 const w=g.waves.find(q=>q.s>g.s);
 if(w&&g.air<0&&w.s-g.s<.704*g.speed)g.leap();
}
const cases={
 route,
 left:g=>g.steer(-BW.MAX_X),
 right:g=>g.steer(BW.MAX_X),
 swipes(g,n){
   if(n%49===0)g.steer(n%98?9:-9);
   if(n%124===50)g.leap();
 }
};
for(const [name,drive] of Object.entries(cases)){
 const g=new BW.Ride();
 let low=.5,n=0;
 for(;g.status==='riding'&&n<6100;n++){
  let gap=margin(g,corners);
  if(gap<.04)gap=margin(g,raw);
  assert(gap>.01,name+' clipped at frame '+n);
  low=Math.min(low,gap);drive(g,n);g.step(1/60);
 }
 assert.notEqual(g.status,'riding');
 if(name==='route')assert.equal(g.score,348);
 console.log(name,n,'frames, minimum visible margin',(100*low).toFixed(2)+'%');
}
