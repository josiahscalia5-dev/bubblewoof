// drive.cjs : a first quick check of the ride: somebody who steers to the coins and jumps, somebody who does nothing, somebody who only steers
const B=require('/home/user/bubblewoof/Game/web/ride.js'),C=B.course;
const wave=(g,h)=>{};
function pilot(g,jump=true,steer=true){
  if(steer){let best=null;for(const c of C.coins)if(!g.got[c.id]&&c.s>g.s+2&&c.s<g.s+14&&c.h<.3){best=c;break}
    let x=best?best.x:g.aim;
    for(const r of C.rolls){const d=r.s-g.s;if(d>0&&d<13&&r.wide<2&&!g.met[r.id]){const t=g.clock+d/g.v,c=C.spot(r,t);if(Math.abs(x-c)<r.wide+.7)x=c>0?Math.max(-2.5,c-r.wide-.85):Math.min(2.5,c+r.wide+.85)}}
    for(const o of C.hoops){const d=o.s-g.s;if(d>0&&d<11)x=o.x}
    const d=x-g.aim;g.steer(Math.max(-.09,Math.min(.09,d)))}
  if(jump)for(const r of C.rolls){const d=r.s-g.s;if(r.wide>2&&d>0&&d<g.v*.47&&!g.air&&!g.met[r.id])g.leap()}
}
for(const [name,j,s] of [['plays well',true,true],['only steers',false,true],['does nothing',false,false]]){
  for(const w of [0]){const log={};const g=new B.Ride((n)=>{log[n]=(log[n]||0)+1});g.reset(w);const marks=[];let last=0;
    while(g.status==='riding'&&g.t<200){pilot(g,j,s);g.step(1/60);if(g.world!==last){marks.push(g.t.toFixed(1));last=g.world}}
    console.log(name,'|',g.status,'after',g.t.toFixed(1),'s, worlds change at',marks.join(' '),'| coins',g.keep.join('+'),'of',g.total.join('+'),'stars',g.stars.map(Number).join(''),'time left',g.time.toFixed(1),JSON.stringify(log))}
}
