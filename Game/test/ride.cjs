// Run via "node test/ride.cjs". No packages, device or browser needed.
'use strict';
const path=require('node:path'),vm=require('node:vm'),fs=require('node:fs');
const assert=require('node:assert/strict');
const BW=require('../web/track.js');
require('../web/play.js');
const js=f=>fs.readFileSync(path.join(__dirname,'../web',f+'.js'),'utf8');
vm.runInNewContext(js('arrival'),{BW});
vm.runInNewContext(js('story'),{BW});
const {Ride,Drag,clamp}=BW;
function testStory(){
 // The movie takes its timing from the player, even across pauses.
 const film={sound:{reset(){}},soundOn:true,video:{src:'',pause(){},play(){return Promise.resolve()}},
    url:name=>name,g:new Ride(),set(mode){this.mode=mode;this.elapsed=0},signal(){}};
 BW.launchStory(film);
 assert.equal(film.mode,'clip');assert.equal(film.video.src,'landing.mp4');
 for(const t of [0,5.5,9.458,9.5,11,15.98]){
   film.video.currentTime=t;film.elapsed=t;BW.advanceStory(film,1/24);
   assert.equal(film.mode,'clip');assert.equal(film.g.time,75);
 }
 film.video.ended=true;BW.advanceStory(film,1/24);assert.equal(film.mode,'orbit');
 film.elapsed=1.87;BW.advanceStory(film,1/60);assert.equal(film.mode,'play');
 const frames=[];
 const app={paint:{arrival:{draw(rd,t,mode){frames.push(mode)}}}};
 assert(BW.TOUCH<BW.RETURN&&BW.RETURN<BW.LIFT&&BW.LIFT+1.02<3);
 assert(BW.resultsAt>3);
 // Inspect the mode handed to the real 3D ending, with no overlapping poses.
 for(let ms=0;ms<=4000;ms++){
   BW.drawLanding(app,ms/1000);
   assert.equal(frames.length,ms+1);
   assert.equal(frames[ms],ms<740?0:ms<1660?1:2);
 }
 assert(fs.existsSync(path.resolve(__dirname,'../web/art/nest.webp')));
 console.log('Video opening, 3D handoff and basket ending passed.');
}
function testFirstFrame(){
 const g=new Ride();
 for(const moving of [false,true]){
   if(moving){g.steer(-1);g.step(.05);g.leap()}
   const before=JSON.stringify(g);
   for(const dt of [0,0,-.01,NaN])g.step(dt);
   assert.equal(JSON.stringify(g),before);
   g.step(1/60);
   const cam=BW.camera(g,9/16);
   assert([g.vx,g.roll,...cam.R,...cam.U,...cam.F].every(Number.isFinite));
 }
 console.log('Start and resume retain a valid camera at zero elapsed time.');
}
function testGestures(){
 const g=new Ride(),p=new Drag(g);
 p.down(1,150,475,360,800,10);p.move(1,109,475,55);p.up(1,109,475,66);
 assert(g.target<-.95);const at=g.target;g.step(.55);assert(Math.abs(g.x-at)<.003);
 p.down(2,59,430,360,800,1100);
 p.move(2,180,430,1160);p.move(2,181,380,1194);p.up(2,181,373,1201);
 assert(g.target>1.7);assert.equal(g.air,0);
 g.step(.71);assert(g.jump>2.27);g.step(.75);assert.equal(g.jump,0);
 g.steer(500);assert.equal(g.target,BW.MAX_X);
 p.down(3,95,430,360,800,1210);p.cancel();p.up(3,95,270,1280);assert.equal(g.air,-1);
 console.log('Swipe, drag, hold, jump, cancel and boundary checks passed.');
}
function ride(hz,steer=true,leap=true){
 let marks=[],g=new Ride((name,n)=>marks.push([name,n,g.t]));
 const hit=new Set();
 let frames=0, apex=0, stageAt=[0],started=0;
 while(g.status==='riding'&&frames<hz*110){
    const ix=g.route.findIndex(b=>b.s>g.s+1.6);
    if(steer&&ix>=0){
      const b=g.route[ix],prev=g.route[ix-1]||{s:2,x:0};
      const x=BW.mix(prev.x,b.x,clamp((g.s+1.6-prev.s)/(b.s-prev.s)));
      g.steer(x-g.target);
    }
    const w=g.waves.find(q=>q.s>g.s);
    if(leap&&w&&!hit.has(w.s)&&w.s-g.s<.704*g.speed){hit.add(w.s);g.leap()}
    const prev=g.stage;
    g.step(1/hz);
    if(g.stage!==prev)stageAt.push(g.t);
    apex=Math.max(apex,g.jump);
    assert(Math.abs(g.x)<=BW.MAX_X+.00001);
    if(g.t<3)assert.equal(g.jump,0);
    frames++;
 }
 assert.equal(marks.filter(m=>m[0]==='button').length,g.score);
 assert.equal(g.buttons.filter(q=>q.taken).length,g.score);
 if(steer&&leap){
   assert.equal(g.status,'home');assert.equal(g.perfect,4);assert.equal(g.boosters,11);assert.equal(g.bumps,0);
   assert(g.score>=348&&g.score<=350&&apex>2.28);assert.equal(g.stage,3);
   stageAt.push(g.t+3); // Include the arrival, stillness and lift.
   const durations=stageAt.slice(1).map((t,i)=>+(t-stageAt[i]).toFixed(2));
   console.log(hz+' Hz',g.status,g.score,'buttons, seconds per room',durations);
   for(let t of durations)assert(t>=14&&t<=15.1);
   assert(Math.abs(g.t+3-60)<.08);
   assert.equal(g.socks.length,4);
   assert.deepEqual(marks.filter(m=>['unlock','threshold','home'].includes(m[0])).map(m=>m[0]),['unlock','threshold','home']);
   assert.deepEqual(g.route.filter(q=>q.shape).map(q=>q.shape),['heart','spiral']);
   assert(g.route.every((q,i)=>!i||q.s>g.route[i-1].s));
 }else if(!steer&&!leap){
    assert(g.socks.some(o=>o.hit));assert.equal(g.status,'late');assert.equal(g.time,0);assert(g.s<BW.DOOR);
    console.log('Idle run times out. Retry resets the whole level.');
 }
 let time=g.time;g.step(1);assert.equal(g.time,time);
 g.reset();assert.equal(g.time,BW.LIMIT);assert.equal(g.score,0);assert.equal(g.nextButton,0);
 assert.equal(g.fx.length,0);assert.equal(g.status,'riding');
}
testStory();testFirstFrame();testGestures();
for(const hz of [24,30,60,90,120])ride(hz);
ride(60,false,false);
