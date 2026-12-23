// Plays the game's rules without a browser: node Game/test/ride.cjs. No packages needed.
// The numbers of the ride come from the ride's own file.
'use strict';
const path=require('node:path'),vm=require('node:vm'),fs=require('node:fs');
const assert=require('node:assert/strict');
const web=path.join(__dirname,'../web'),BW=require('../web/base.js');
require('../web/swipe.js');
let now=0;
for(const f of ['room','arrival','story'])
  vm.runInNewContext(fs.readFileSync(path.join(web,f+'.js'),'utf8'),{BW,performance:{now:()=>now},console,setTimeout,clearTimeout});
const {Film,Journey,FilmRide,Drag}=BW;

function numbers(file){
  const text=fs.readFileSync(path.join(web,'art',file)).toString('latin1'),a=text.indexOf('BWROOM{'),b=text.indexOf('}BWROOM');
  assert(a>0&&b>a&&b<524288,file+' carries its numbers near its front');
  return JSON.parse(text.slice(a+6,b+1));
}
// A video that runs when it is told to, and needs a moment to start, like on a phone.
class Tape{
  constructor(length,delay=.05){Object.assign(this,{length,delay,currentTime:0,paused:true,ended:false,volume:1,muted:false,readyState:4,src:'x',wait:0})}
  addEventListener(){}
  removeAttribute(){this.src=''}
  load(){if(!this.src)Object.assign(this,{currentTime:0,paused:true,ended:false,error:null})}
  play(){if(this.paused)this.wait=this.delay;this.paused=false;return Promise.resolve()}
  pause(){this.paused=true}
  run(dt){
    if(this.paused||this.ended)return;
    const d=Math.max(0,dt-this.wait);this.wait=Math.max(0,this.wait-dt);
    this.currentTime=Math.min(this.length,this.currentTime+d);this.ended=this.currentTime>=this.length;
  }
}
async function journey(delay){
  const films=['ride.mp4'].map(name=>{
    const info=numbers(name),f=new Film(new Tape(info.frames/info.fps,delay),name);
    f.read=async()=>{f.info=info};return f;
  });
  return new Journey(films).load();
}
const list=async()=>(await journey()).list('buttons',([t,x,high],r)=>({t:r.from+t,x,high}));

async function testRooms(){
  const trip=await journey(),f=trip.films[0],fps=f.info.fps,g=new FilmRide(null,trip);
  assert.equal(trip.films.length,1);assert.equal(f.from,0);
  assert(g.limit>g.end+3,'The clock gives enough time for the whole ride');
  for(const key of ['buttons','giants','magic']){
    assert(g[key].length>0);
    g[key].forEach((q,i)=>assert(q.t>0&&q.t<g.end&&(!i||q.t>g[key][i-1].t),key+' in order'));
  }
  // Three worlds: rainbow, blue, purple. In each there are coins on the left, on the right and up high, and never a long wait.
  // Only the smash through the golden swirl belongs to the film: there he is held in the middle, and no coin lies there.
  const [smash,door]=g.holds;let gap=0,last=0;
  assert.equal(g.holds.length,2);assert(smash.t<g.giants[0].t&&g.giants[0].t<smash.until,'The big coins of the film come in the smash');
  assert(g.buttons.every(b=>b.t<smash.t-.2||b.t>smash.until),'No coin during the smash');assert(g.buttons.every(b=>b.t<door.by),'No coin in the last door');
  for(const q of [...g.buttons,...g.giants].map(q=>q.t).sort((x,y)=>x-y)){if(!(last<smash.until&&q>smash.until))gap=Math.max(gap,q-last);last=q}
  assert(gap<1.8,'Longest wait '+gap);assert(smash.until-g.giants[0].t<2.6,'The smash is not long');
  for(const [name,from,to] of [['rainbow',0,127],['blue',127,255],['purple',308,563]]){
    const l=g.buttons.filter(q=>q.t*fps>=from&&q.t*fps<to);assert(l.some(q=>q.x<0)&&l.some(q=>q.x>0)&&l.some(q=>q.high),'Left, right and up high in the '+name+' world');
  }
  // The coins lie on their way long before he comes, and they come nearer all the time.
  for(const b of g.buttons){
    const [first,way]=b.way,n=way.length/5,near=[...Array(n)].map((_,i)=>way[i*5+2]),seen=b.t*fps-first,new_=first<1||Math.abs(first-300)<1;   // 0 and 300: a world begins
    assert(seen>59.9||new_&&seen>(Math.abs(b.x)>50?28:17),'A coin is seen two seconds before he reaches it, or as soon as a world begins');
    assert(near.every((v,i)=>!i||v>=near[i-1]),'It only comes nearer');
  }
  console.log('Ride',(f.frames/fps).toFixed(2),'s, clock',g.limit,'s,',g.buttons.length,'coins and',g.giants.reduce((s,q)=>s+q.worth,0),'more in the smash, longest wait',gap.toFixed(2),'s');
}
async function testHold(){
  // In the smash the film shows what he does: he comes back to the middle softly, cannot be steered or jump, and is free again right after it.
  const g=new FilmRide(null,await journey()),[smash]=g.holds,at=t=>{g.t=t;for(let i=0;i<24;i++){g.steer(.5);g.move(1/120)}};
  at(smash.t-.5);assert(g.x>60);assert.equal(g.free,1);
  at((smash.t+smash.by)/2);assert(g.x>5&&g.x<=80*g.free+.001,'On his way to the middle');
  at(smash.by);assert(Math.abs(g.x)<.01,'He sits in the middle');g.leap();assert.equal(g.air,-1,'No jump in the smash');
  at(smash.until-.05);assert(Math.abs(g.x)<.01);at(smash.until+.01);assert(g.x>5,'Free again at once');g.leap();assert.equal(g.air,0);
  console.log('Smash: he is held in the middle and free again right after it.');
}
async function testGestures(){
  const g=new FilmRide(null,await journey()),p=new Drag(g),run=s=>{for(let i=0;i<s*120;i++)g.move(1/120)};
  p.down(1,150,475,360,800,10);p.move(1,109,475,55);p.up(1,109,475,66);
  assert(g.target<-40);const at=g.target;run(.55);assert(Math.abs(g.x-at)<.2,'He stays where the finger put him');
  p.down(2,59,430,360,800,1100);p.move(2,300,430,1160);p.move(2,301,370,1194);p.up(2,301,363,1201);
  assert.equal(g.target,80,'Not further than the edge');assert.equal(g.air,0,'A flick up in the same swipe jumps');
  run(BW.LEAP/2);assert(g.jump>110);run(BW.LEAP/2+.02);assert.equal(g.jump,0);assert.equal(g.air,-1);
  p.down(3,95,430,360,800,1210);p.cancel();p.up(3,95,270,1280);assert.equal(g.air,-1,'A finger that is taken over does nothing');
  g.leap();run(BW.LEAP-.1);g.leap();run(.12);assert(g.air>=0,'A jump asked for just before landing follows at once');
  console.log('Swipe, hold, jump, cancel and edge checks passed.');
}
// Someone who steers to every button, at the display speeds phones have, with a video that needs time to start.
async function ride(hz,{play=true,delay=.05,hang=0}={}){
  const trip=await journey(delay),marks=[],g=new FilmRide((name,n)=>marks.push([name,n]),trip),dt=1/hz;
  BW.waits.on=[.22];                                         // a new phone: the game does not know it yet
  trip.play(true);let old=0,step=0,changes=0,was=0,n=0;const jumps=new Set();
  while(g.status==='riding'&&n++<hz*60){
    now+=dt*1000;await null;                                // let the players answer
    const stuck=hang&&g.t>5&&g.t<5.02&&hang-->0;            // the phone is busy: nothing moves
    if(!stuck)for(const f of trip.films)f.v.run(dt);
    if(trip.at===0&&trip.now.v.start.new)trip.now.moves;     // like the opening: it looks how long this phone takes to start a film
    trip.step(dt);g.step(dt);
    assert(g.t>=old,'The clock never runs back');if(!stuck)step=Math.max(step,g.t-old);old=g.t;
    if(trip.at!==was){changes++;was=trip.at}
    if(play){
      const q=g.buttons.find(b=>!b.taken&&!b.gone&&b.t>g.t-.03);
      if(q&&q.t-g.t<.42)g.steer((q.x*.62-g.target)/80*1.72);       // those up high hang in the middle
      if(q&&q.high&&q.t-g.t<.27&&!jumps.has(q)){jumps.add(q);g.leap()}
    }
    assert(Math.abs(g.x)<=80.001);
  }
  assert.equal(g.status,'home');assert.equal(changes,0);assert(step<dt+.05,'Largest step '+step);
  const small=g.buttons.filter(b=>b.taken).length;
  assert.equal(g.score,small+g.giants.reduce((s,b)=>s+b.worth,0));
  if(play)assert.equal(small,g.buttons.length,'Every button can be reached');
  console.log(hz+' Hz,',play?'steering':'hands off','- score',g.score,'('+small+' of '+g.buttons.length+' small ones), time left',g.time.toFixed(1),'s, largest step of the clock',Math.round(step*1000),'ms');
  g.reset();trip.rewind();assert.equal(g.score,0);assert.equal(g.time,g.limit);assert(g.buttons.every(b=>!b.taken&&!b.gone));assert.equal(trip.at,0);
  return g;
}
async function testLate(){
  // The clock runs out only if the ride does not get to its end in time.
  const trip=await journey(),g=new FilmRide(null,trip);trip.limit=10;g.reset();trip.play(true);
  for(let i=0;i<60*40&&g.status==='riding';i++){for(const f of trip.films)f.v.run(1/60);trip.step(1/60);g.step(1/60)}
  assert.equal(g.status,'late');assert.equal(g.time,0);const t=g.t;g.step(1);assert.equal(g.t,t);
  // While the video waits, the clock waits too.
  const h=new FilmRide(null,await journey());for(let i=0;i<120;i++)h.step(1/60);assert(h.t<.2,'No time is lost while the video is not moving');
  for(const dt of [0,0,-.01,NaN]){const before=h.t;h.step(dt);assert.equal(h.t,before)}
  console.log('Clock checks passed.');
}
async function testStory(){
  const {launchStory,advanceStory,SITS}=BW,trip=await journey();let modes=[],rides=[];
  const app={sound:{reset(){}},soundOn:true,mode:'title',front:{last:()=>null},g:{reset(){}},film:trip,url:n=>n,
    movies:[9.5,170/24,62/24].map(n=>Object.assign(new Tape(n),{duration:n,src:''})),
    set(mode){this.mode=mode;this.elapsed=0;modes.push(mode+(mode==='clip'?this.reel:''))},ride(blend){rides.push(blend);this.mode='play'}};
  launchStory(app);
  assert.deepEqual(modes,['clip0']);assert.equal(app.video.src,'landing.mp4');assert.equal(app.movies[1].src,'whirlpool.mp4','The next film is already being opened');
  const lasted=[0,0,0];let open=0;
  for(let i=0;i<60*30&&app.mode==='clip';i++){
    app.video.run(1/60);if(app.rolling)trip.now.v.run(1/60);
    if(i>300&&i<420)app.video.paused=true;else if(i===420)app.video.paused=false;       // two seconds of waiting change nothing
    lasted[app.reel]+=app.video.paused?0:1/60;advanceStory(app,1/60);
    open=Math.max(open,app.movies.filter(v=>v.src).length);assert(app.video.src,'The film that plays is open');
  }
  assert.deepEqual(app.movies.map(v=>v.src),['','','turn.mp4'],'Films that are over are closed');assert(open<=3);
  assert.deepEqual(modes,['clip0','clip1','clip2']);assert.equal(app.reel,SITS);assert.deepEqual(rides,[1],'The camera goes over into the rainbow world');
  assert(Math.abs(lasted[0]-9.5)<.15&&Math.abs(lasted[1]-170/24)<.12&&lasted[2]>2.08&&lasted[2]<2.43,lasted.join());
  assert(trip.now.time>.02&&trip.now.time<.1,'The ride runs already when it takes over');
  assert(app.video.currentTime+.001<62/24,'and the camera film still has pictures then');
  BW.closeStory(app);assert(app.movies.every(v=>!v.src),'None of them is open during the ride');
  BW.rewindStory(app);assert.deepEqual(app.movies.map(v=>v.src),['','','turn.mp4'],'Ready for Play again');
  BW.rewindStory(app,true);assert.deepEqual(app.movies.map(v=>v.src),['landing.mp4','','turn.mp4'],'Ready for the start screen');
  // A film that cannot be played is passed over.
  modes=[];launchStory(app);app.video.error={};advanceStory(app,1/60);assert.deepEqual(modes,['clip0','clip1']);
  modes=[];launchStory(app,SITS);assert.deepEqual(modes,['clip2'],'Quick play starts with the camera');
  console.log('Opening films: order, waiting, change into the ride and Quick play passed.');
}
function testEnding(){
  const frames=[],app={paint:{stage:()=>app.st,present(){}},st:{arrival:{draw(t,mode){frames.push(mode)}}}};
  assert(BW.TOUCH<BW.RETURN&&BW.RETURN<BW.LIFT&&BW.LIFT+1.02<3&&BW.resultsAt>3);
  for(let ms=0;ms<=4000;ms++){BW.drawLanding(app,ms/1000);assert.equal(frames[ms],ms<740?0:ms<1660?1:2)}
  console.log('Ending: one pose at a time.');
}
(async()=>{
  await testRooms();await testHold();await testGestures();await testStory();
  for(const hz of [24,30,60,90,120])await ride(hz);
  await ride(60,{delay:.18});await ride(60,{hang:40});await ride(60,{play:false});
  await testLate();testEnding();
})().catch(e=>{console.error(e);process.exit(1)});
