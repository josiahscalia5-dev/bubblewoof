// pilot.js : somebody who plays: steers to the coins, round the short rolls, through the hoops, jumps over the long rolls. For looking at the ride and for tests.
function pilot(g,{jump=true,steer=true,speed=.09}={}){
  const C=BW.course;
  if(steer){let best=null;for(const c of C.coins)if(!g.got[c.id]&&c.s>g.s+2&&c.s<g.s+14&&c.h<.3){best=c;break}
    let x=best?best.x:g.aim*.98;
    for(const r of C.rolls){const d=r.s-g.s;if(d>0&&d<13&&r.wide<2&&!g.met[r.id]){const t=g.clock+d/g.v,c=C.spot(r,t);if(Math.abs(x-c)<r.wide+.7)x=c>0?Math.max(-2.5,c-r.wide-.85):Math.min(2.5,c+r.wide+.85)}}
    for(const o of C.hoops){const d=o.s-g.s;if(d>0&&d<11)x=o.x}
    const d=x-g.aim;g.steer(Math.max(-speed,Math.min(speed,d)))}
  if(jump)for(const r of C.rolls){const d=r.s-g.s;if(r.wide>2&&d>0&&d<g.v*.47&&!g.air&&!g.met[r.id])g.leap()}
}
if(typeof module!=='undefined')module.exports=pilot;
