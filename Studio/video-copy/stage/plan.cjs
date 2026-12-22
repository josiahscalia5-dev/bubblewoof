// plan.cjs : the finger plan for the recording (plan-play.json): one swipe for each row of golden buttons of the first ride, Suds' trails too. Made from the game's own list, so it always fits.
'use strict';const fs=require('fs'),path=require('path'),vm=require('vm');const web=process.env.WEB||'/home/user/bubblewoof/Game/web',BW=require(web+'/base.js');require(web+'/swipe.js');
for(const f of ['suds','room'])vm.runInNewContext(fs.readFileSync(`${web}/${f}.js`,'utf8'),{BW,performance:{now:()=>0},console,setTimeout,clearTimeout});
const info=f=>{const t=fs.readFileSync(`${web}/art/${f}`).toString('latin1'),a=t.indexOf('BWROOM{');return JSON.parse(t.slice(a+6,t.indexOf('}BWROOM')+1))};
class Tape{constructor(){this.currentTime=0;this.paused=true;this.readyState=4;this.volume=1;this.playbackRate=1;this.src='x'}addEventListener(){}removeAttribute(){}load(){}play(){return Promise.resolve()}pause(){}}
(async()=>{
  const films=['tunnel.mp4','tube.mp4'].map((n,i)=>{const f=new BW.Film(new Tape(),'room'+i),q=info(n);f.read=async()=>{f.info=q};return f});
  const g=new BW.FilmRide(()=>{},await new BW.Journey(films).load()),L=g.buttons.map(b=>({t:b.t,x:b.x*.62,h:b.high})).sort((a,b)=>a.t-b.t),rows=[];
  if(process.argv[2])for(const b of L)console.log(b.t.toFixed(2),b.x.toFixed(0),b.h);
  for(const q of L){const r=rows[rows.length-1];if(r&&Math.abs(r.x-q.x)<9&&!!r.h===!!q.h&&q.t-r.b<.45)r.b=q.t;else rows.push({a:q.t,b:q.t,x:q.x,h:q.h})}
  const P=[],two=v=>Math.round(v*100)/100;let at=0,free=.45;                                                    // where he is steered to, and when the finger is free again
  rows.forEach((r,i)=>{
    if(r.h){
      let t=r.a-.265;
      if(Math.abs(at)>40){const s=Math.max(free,t-.30),to=at>0?8:-8;P.push({t:two(s),to,n:.15});at=to;free=s+.17}       // first a little towards the middle, then up
      t=Math.max(t,free);P.push({t:two(t),up:1,x:[.40,.60,.52][i%3]});free=t+.17;
    }else{
      const to=Math.max(-80,Math.min(80,Math.round(r.x)+(i*7%5-2)));if(Math.abs(to-at)<7)return;
      const s=Math.max(free,r.a-(Math.abs(at-to)>90?.46:.40));P.push({t:two(s),to,n:.19});at=to;free=s+.21;
    }
  });
  fs.writeFileSync(path.join(__dirname,'plan-play.json'),JSON.stringify(P));console.log(rows.length,'rows',P.length,'swipes',L.length,'small buttons; Suds:',g.foes.map(e=>`${e.t.toFixed(2)} ${e.side>0?'right':'left'}`).join(', '));
})();
