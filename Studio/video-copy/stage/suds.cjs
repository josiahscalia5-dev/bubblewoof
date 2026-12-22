// suds.cjs out.jpg encounter x taus... : one of Suds' encounters (0..3) as the game shows it, tau seconds before they meet (less than 0: after). x: where the toy is steered to (film pixels).
// SIDE=1|-1: from the right|left. HIT=1: the toy bumps into him. W=400 H=867 DPR=1 COLS=5 CROP=top,bottom (parts of the height). The ride really runs up to each moment, 1/60 s at a time
'use strict';const {open}=require('./stage.cjs'),fs=require('fs'),cp=require('child_process');
const B0='/tmp/claude-0/s/518830892029/scratchpad/';
(async()=>{
  const [out,n,x,...taus]=process.argv.slice(2),w=+(process.env.W||400),h=+(process.env.H||867),OW=+(process.env.OW||w);
  const S=await open({w,h,dpr:+(process.env.DPR||1),tunnel:process.env.TUNNEL||B0+'r1/stage/tunnel.webm',tube:process.env.TUBE||B0+'r2/stage/tube.webm',stills:process.env.STILLS||`tunnel=${B0}r1/stage/sn_new,tube=${B0}r2/stage/sn_new`});
  await S.page.evaluate(()=>{BW.app.ride(0)});const files=[],L=taus.map(Number).sort((a,b)=>b-a);
  await S.page.evaluate(async([n,x,side,t0])=>{
    const a=BW.app,g=a.g;const d=Math.random;Math.random=()=>side>0?.9:.1;g.met=side?1:0;if(side)g.foes=[{burst:0}];g.reset();g.met=side?1:0;Math.random=d;a.set('play');
    const e=g.foes[n];window.foe=e;window.sx=x*(Math.sign(x)||1)*1;const t=e.t-t0-.4;
    await reel(0,t);g.t=t;g.time=g.limit-t;g.real=t;g.x=g.target=x;g.past=[{t:0,x,on:1},{t,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;
    for(const b of g.buttons)if(b.t<t)b.gone=true;for(const q of g.foes)if(q.t<t)q.burst=0;for(const q of [...g.giants,...g.rings])if(q.t<t)q.taken=true;
    for(const c of cards)c.on=c===cards[a.film.at];
    window.run=async T=>{while(g.t<T-1e-4){const dt=Math.min(1/60,Math.max(.001,T-g.t));for(const c of cards)if(c.on)c.t=Math.min(c.t+dt*(a.film.now.v.playbackRate||1),99);g.target=x;a.film.step(dt);g.step(dt)}await cards[a.film.at].load()};
  },[+n,+x,+(process.env.SIDE||0),L[0]]);
  for(const tau of L){
    const r=await S.page.evaluate(async tau=>{await run(foe.t-tau);const g=BW.app.g,o=BW.suds.now(foe,g);return [g.t.toFixed(2),foe.side,foe.tip.toFixed(0),foe.hit,o&&o.k.toFixed(2),o&&o.tip.toFixed(0)].join(' ')},tau);
    const f=`${__dirname}/s_${process.pid}_${files.length}.png`;await S.grab(f,[OW,Math.round(OW*h/w)],`k.font='${OW*.045|0}px sans-serif';k.fillStyle='#000';k.fillText('${tau}  ${r}',${OW*.02+1},${OW*.30+1});k.fillStyle='#ff0';k.fillText('${tau}  ${r}',${OW*.02},${OW*.30})`);files.push(f);
  }
  const e=await S.page.evaluate(()=>BW.app.paint.gl.getError());if(e||S.said.length)console.log('gl',e,S.said.slice(0,5));
  await S.close();const [c0,c1]=(process.env.CROP||'0,1').split(',').map(Number),H=Math.round(OW*h/w);
  cp.execFileSync('montage',[...files.flatMap(f=>['(',f,'-crop',`${OW}x${Math.round(H*(c1-c0))}+0+${Math.round(H*c0)}`,'+repage',')']),'-tile',(process.env.COLS||5)+'x','-geometry','+3+3','-background','black','-quality','88',out]);files.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
