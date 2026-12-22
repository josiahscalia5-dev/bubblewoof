// Is Suds, the foam enemy, fair? Plays his attacks without a browser: node Game/test/suds.cjs. No packages needed.
// The numbers come from the two room files themselves, the rules from the game's own code.
'use strict';
const path=require('node:path'),vm=require('node:vm'),fs=require('node:fs');
const assert=require('node:assert/strict');
const web=path.join(__dirname,'../web'),BW=require('../web/base.js');
require('../web/swipe.js');
let now=0;
for(const f of ['suds','room'])
  vm.runInNewContext(fs.readFileSync(path.join(web,f+'.js'),'utf8'),{BW,performance:{now:()=>now},console,setTimeout,clearTimeout});
const {Film,Journey,FilmRide,REACH,suds}=BW,{TUNE}=suds,ROOM=TUNE.body-TUNE.inset;     // ROOM: how far from his nose the toy's middle has to be

function numbers(file){
  const text=fs.readFileSync(path.join(web,'art',file)).toString('latin1'),a=text.indexOf('BWROOM{'),b=text.indexOf('}BWROOM');
  assert(a>0&&b>a,file+' carries its numbers');return JSON.parse(text.slice(a+6,b+1));
}
const INFO=['tunnel.mp4','tube.mp4'].map(numbers);
class Tape{                                                    // a video that runs when it is told to, and says when it has been wound
  constructor(length){Object.assign(this,{length,on:{},at:0,paused:true,ended:false,volume:1,playbackRate:1,muted:false,readyState:4,src:'x'})}
  get currentTime(){return this.at}
  set currentTime(t){this.at=t;this.ended=false;Promise.resolve().then(()=>this.on.seeked?.())}
  addEventListener(name,fn){this.on[name]=fn} removeAttribute(){this.src=''}
  load(){if(!this.src)Object.assign(this,{at:0,paused:true,ended:false,error:null})}
  play(){this.paused=false;return Promise.resolve()} pause(){this.paused=true}
  run(dt){if(this.paused||this.ended)return;this.at=Math.min(this.length,this.at+dt*this.playbackRate);this.ended=this.at>=this.length}
}
// A ride. sides: where he comes from, one after the other (none: as the game chooses). met: so many rides before this one.
async function start({sides,met=0}={}){
  const films=INFO.map((info,i)=>{const f=new Film(new Tape(info.frames/info.fps),'room'+i);f.read=async()=>{f.info=structuredClone(info)};return f});
  const trip=await new Journey(films).load(),said=[],g=new FilmRide((name,n)=>said.push([name,n,g.t]),trip);
  g.met=met;
  if(sides){g.foes=[];g.met=met;const list=suds.foes;                 // choose the sides for him
    g.reset=((old)=>function(){old.call(g)})(g.reset);
    BW.suds.foes=(h,f)=>{const way=[...sides];const first=h.met;h.met=Math.max(1,met);const r=force(h,f,list,way);h.met=first;return r};
    g.reset();BW.suds.foes=list}
  trip.play(true);
  return {g,trip,said};
}
// The same list the game makes, only with the sides chosen here.
function force(h,f,list,way){
  const old=f.list.bind(f);let i=0;
  const film={list:(k,fn)=>old(k,(e,r)=>fn({...e,side:way[i++%way.length]},r))},real=h.met;
  h.met=0;const r=list(h,film,()=>.5);h.met=real;
  const more=Math.min(real-1,TUNE.rides)/TUNE.rides;
  for(const e of r){e.warn=Math.max(TUNE.least,e.warn-TUNE.sooner*more);e.tip=Math.max(e.tip-TUNE.harder*more,ROOM-REACH+TUNE.room)}
  return r;
}
async function play(R,{hz=60,player=()=>{},each=()=>{},until=99}={}){
  const {g,trip}=R,dt=1/hz;let n=0;
  while(g.status==='riding'&&g.t<until&&n++<hz*60){
    now+=dt*1000;await null;for(const f of trip.films)f.v.run(dt);trip.step(dt);g.step(dt);player(g,dt);each(g,dt);
  }
  return R;
}
// Someone who goes for every button, at a hand's speed.
const seeker=()=>{const jumps=new Set();return g=>{
  const q=g.buttons.find(b=>!b.taken&&!b.gone&&b.t>g.t-.03);
  if(q&&q.t-g.t<.42)g.steer((q.x*.62-g.target)/REACH*1.72);
  if(q&&q.high&&q.t-g.t<.27&&!jumps.has(q)){jumps.add(q);g.leap()}
}};
const free=e=>-e.side*(ROOM-e.tip+1),caught=e=>-e.side*(ROOM-e.tip-2);     // just past his foam, and just in it
const bumps=R=>R.said.filter(m=>m[0]==='bump'),pops=R=>R.said.filter(m=>m[0]==='pops');
// Every order of sides the game can choose: never three times in a row from one side.
const orders=n=>[...Array(1<<n)].map((_,i)=>[...Array(n)].map((_,j)=>i>>j&1?1:-1)).filter(o=>!o.some((s,j)=>j>1&&s===o[j-1]&&s===o[j-2]));
const turns=(n,i,side)=>[...Array(n)].map((_,j)=>(i-j)%2?-side:side);          // in turn, attack i from this side

(async()=>{
  // ---- when he comes, how long he warns, how much room there is ----------
  const first=(await start()).g.foes;
  assert.equal(first.length,INFO[0].foes.length+INFO[1].foes.length,'None of his attacks is left out');
  assert.equal(first[0].side,1,'The very first time he comes from the right');
  assert(first.some(e=>e.side<0),'and later from the left too');
  assert(first[0].t-first[0].warn>=2,'Clear water at the start');
  for(let i=1;i<first.length;i++){
    assert(first[i].t-first[i].warn-first[i-1].t>TUNE.gone+.5,'Never between two waves: the one before is gone when the next one begins to bubble');
    assert(first[i].tip<=first[i-1].tip,'He dares a little more each time');
  }
  let least=9,narrow=99,warn=9;
  for(const met of [0,1,2,3,9])for(const sides of orders(first.length)){
    const {g}=await start({sides,met});assert.equal(g.foes.map(e=>e.side).join(),sides.join());
    for(const e of g.foes){
      least=Math.min(least,e.warn);narrow=Math.min(narrow,REACH-(ROOM-e.tip));
      assert(e.warn>=2.2,'2.2 seconds of warning');assert(REACH-(ROOM-e.tip)>=TUNE.room-1e-9,'Room to pass and to spare');
      assert(TUNE.bubbling+TUNE.look+TUNE.slide<e.warn-.7,'He has stopped sliding well before they meet');
      const near=g.buttons.filter(b=>b.trail===e&&Math.abs(b.t-e.t)<.25);
      assert(near.length>=2,'Golden buttons lead through the gap');
      for(const b of near)assert(-e.side*b.x>=ROOM-e.tip&&-e.side*b.x+e.tip>60,'and they lie clear of his foam');
    }
    for(const [i,b] of g.buttons.entries())for(const c of g.buttons.slice(i+1))assert(Math.abs(b.t-c.t)>.08||Math.abs(b.x-c.x)>60,'No two buttons in one place '+b.t);
    for(const f of g.foes)for(const b of g.buttons)if(b.trail!==f&&!b.high)assert(Math.abs(b.t-f.t)>.12||-f.side*b.x>=ROOM-f.tip,'No button inside his foam '+b.t);
  }
  console.log('He comes',first.length,'times a ride, at',first.map(e=>e.t.toFixed(1)).join(', '),'s. Shortest warning',least.toFixed(2),'s; the narrowest gap still leaves',narrow.toFixed(0),'of',2*REACH,'steps more than needed.');

  // ---- he keeps to what he showed -----------------------------------------
  {
    const R=await start(),plan=R.g.foes.map(e=>[e.side,e.tip,e.warn,e.t].join()),seen=new Map();
    await play(R,{player:seeker(),each(g){
      assert.deepEqual(g.foes.map(e=>[e.side,e.tip,e.warn,e.t].join()),plan,'Side and reach never change during a ride');
      for(const e of g.foes){
        const o=g.t<e.t?suds.now(e,g):null;if(!o)continue;
        const s=o.s;if(!seen.has(e))seen.set(e,{s,k:0});const q=seen.get(e);
        assert(o.k>=q.k-1e-3,'He comes nearer evenly');q.k=o.k;
        if(s>TUNE.bubbling+TUNE.look+TUNE.slide+.01)assert(Math.abs(o.tip-e.tip)<1e-6,'His nose stays where it is');
      }
    }});
    for(const [e,q] of seen)assert(q.s<.06,'He is there from the first bubble on');
  }

  // ---- a clean dodge costs nothing, a bump costs a moment, once ------------
  const lone=async(e,i,x,hz)=>{                                // only attack i, the toy stays at x
    const R=await start({sides:turns(first.length,i,e)});const foe=R.g.foes[i];let slow=0,late=0;
    await play(R,{hz,until:foe.t+2.5,player(g){g.target=g.x=typeof x==='function'?x(foe,g):x;},each(g,dt){
      for(const q of g.foes)if(q.t<foe.t)q.burst=0;                           // the ones before him stay out of this
      if(g.t>foe.t-.2){const r=R.trip.now.v.playbackRate;if(r<1)slow+=dt;late=g.lost}}});
    return {R,foe,slow,late,hit:foe.hit,bumps:bumps(R).length,pops:pops(R).filter(m=>Math.abs(m[2]-foe.t)<.3).length};
  };
  let costs=0,rides=0;
  for(let i=0;i<first.length;i++)for(const side of [1,-1])for(const hz of [24,30,60,120]){
    const a=await lone(side,i,free,hz);assert.equal(a.foe.side,side);
    assert.equal(a.bumps,0,'Past his nose is past him: '+[i,side,hz,a.foe.t,a.foe.tip,a.R.g.x,JSON.stringify(bumps(a.R))]);assert.equal(a.slow,0);assert.equal(a.late,0,'and costs nothing');assert.equal(a.pops,1,'He bursts behind the toy');
    const b=await lone(side,i,caught,hz);
    assert.equal(b.bumps,1,'Bumped into him: once');assert(b.hit);assert.equal(b.pops,0);
    assert(b.slow>.4&&b.slow<TUNE.slowFor+TUNE.back+.1,'The ride is slow for a moment only: '+b.slow);assert.equal(b.R.trip.now.v.playbackRate,1,'and then as fast as before');
    const c=await lone(side,i,()=>side*REACH,hz);assert.equal(c.bumps,1,'Deep in the foam: once, too');
    assert.equal(c.R.g.score,c.R.g.buttons.filter(q=>q.taken).length+c.R.g.giants.filter(q=>q.taken).reduce((s,q)=>s+q.worth,0),'Nobody loses buttons');
    costs=Math.max(costs,b.late,c.late);rides+=3;
  }
  console.log(rides,'attacks from both sides at 24, 30, 60 and 120 pictures a second: a clean dodge costs nothing, a bump '+costs.toFixed(2)+' s, once.');

  // ---- somebody slow, at the worst place ----------------------------------
  let latest=9;
  for(let i=0;i<first.length;i++)for(const side of [1,-1]){
    let wait=2.2;for(;wait>0;wait-=.05){
      const R=await start({sides:turns(first.length,i,side)}),foe=R.g.foes[i];
      await play(R,{until:foe.t+.2,player(g){const s=g.t-(foe.t-foe.warn);
        for(const q of g.foes)if(q.t<foe.t)q.burst=0;
        g.target=s<wait?side*REACH:Math.max(-REACH,Math.min(REACH,g.target-side*4))}});     // 240 steps a second: an easy finger
      if(!foe.hit)break;
    }
    latest=Math.min(latest,wait);
  }
  assert(latest>1.4,'Time to look first and steer then: '+latest);
  console.log('Whoever stands at his side of the water can watch for',latest.toFixed(2),'s before steering away, slowly.');

  // ---- every golden button can be reached, wherever he comes from -----------
  let all=0,worst='';
  for(const met of [1,4])for(const sides of orders(first.length)){
    const R=await start({sides,met});await play(R,{player:seeker()});
    const missed=R.g.buttons.filter(b=>!b.taken);all++;
    assert.equal(R.g.status,'home');assert.equal(bumps(R).length,0,'Following the buttons leads past him: '+sides);
    if(missed.length)worst+=` [${sides}] ${missed.map(b=>b.t.toFixed(2)+'/'+b.x).join(' ')}`;
  }
  assert.equal(worst,'','Every button can be reached');
  console.log(all,'rides with every order of sides: whoever follows the golden buttons gets all of them and never touches him.');

  // ---- hands off, and right through all of them -----------------------------
  {
    const R=await play(await start());assert.equal(R.g.status,'home','Bumping into every one still gets home');
    assert(bumps(R).length<=first.length&&new Set(R.g.foes.filter(e=>e.hit)).size===bumps(R).length);
    console.log('Hands off:',bumps(R).length,'bumps, home with',R.g.time.toFixed(1),'s left.');
  }

  // ---- a jump over his low nose, loose bubbles, a phone that hangs ----------
  {
    const e=(await start()).g.foes[0];
    assert.equal(suds.foam(-1),0);assert(suds.foam(40)>suds.foam(1),'His nose is lower than his back');
    const hang=await start(),foe=hang.g.foes[0];
    await play(hang,{until:foe.t-.06});for(const f of hang.trip.films)f.v.run(.4);hang.trip.step(.4);hang.g.step(.4);
    await play(hang,{until:foe.t+1.5});assert(bumps(hang).length<=1);assert(foe.burst>=0,'He bursts even if the phone was busy just then');
  }

  // ---- pause while he warns, start again while he slides in, the next ride ---
  {
    const R=await start(),{g,trip}=R,e=g.foes[0];await play(R,{until:e.t-e.warn+.7});
    const o=JSON.stringify(suds.now(e,g)),t=g.t;now+=60000;await null;assert.equal(JSON.stringify(suds.now(e,g)),o,'A pause stops him');assert.equal(g.t,t);
    let n=0;await play(R,{until:e.t,each:()=>n++});assert(Math.abs(n/60-(e.t-t))<.04,'and takes nothing off the warning');
    const S=await start(),h=S.g,f=h.foes[0];await play(S,{until:f.t-f.warn+1.1});assert(suds.there(f,h));
    const count=h.buttons.length;h.reset();S.trip.rewind();
    assert.equal(h.buttons.length,count,'No button twice');assert(!suds.active(h)&&!h.foes.some(q=>suds.there(q,h)),'Nothing of him is left');
    assert.equal(h.met,0,'That one does not count');assert(h.foes.every(q=>!q.hit&&q.burst<0&&!q.told));assert.equal(h.lost,0);assert.equal(h.film.now.v.playbackRate,1);
    S.trip.play(true);S.said.length=0;await play(S,{player:seeker()});assert.equal(bumps(S).length,0);assert.equal(pops(S).length,first.length);
    // bumped into the last one, straight into the next ride
    const T=await play(await start());T.g.reset();T.trip.rewind();assert.equal(T.g.met,1);assert.equal(suds.pace(T.g),1);assert.equal(suds.shake(T.g),0);assert(T.g.foes.every(q=>q.burst<0));
    let left=0,right=0;for(let i=0;i<200;i++){T.g.reset();for(const q of T.g.foes)q.side<0?left++:right++;
      for(let j=2;j<T.g.foes.length;j++)assert(!(T.g.foes[j].side===T.g.foes[j-1].side&&T.g.foes[j].side===T.g.foes[j-2].side),'Never three times from one side')}
    assert(left>200&&right>200,'Later he comes from either side');
  }

  // ---- without sound --------------------------------------------------------
  {
    const R=await start(),names=[];await play(R,{player:seeker()});for(const m of R.said)names.push(m[0]);
    for(const e of first)for(const [name,at] of [['bubbling',0],['surge',TUNE.bubbling+TUNE.look]])
      assert(R.said.some(m=>m[0]===name&&m[1]===e.side&&Math.abs(m[2]-(e.t-e.warn+at))<.05),name+' is heard from his side, at the right moment');
    const S=await start();S.g.emit=()=>{};await play(S,{player:seeker()});assert.equal(S.g.score,R.g.score,'Without sound the same ride');
  }
  console.log('Pause, start again, next ride, sound and no sound: passed.');
})().catch(e=>{console.error(e);process.exit(1)});
