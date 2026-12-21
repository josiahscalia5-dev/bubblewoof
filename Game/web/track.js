'use strict';
// World units are metres. Positive z is down the watercourse, +y is up.
// Everything, including the camera, asks the same spline for its coordinates.
const BW = (() => {
  const {sin, cos, hypot, PI, floor, sqrt, max, min, abs, exp} = Math;
  const TAU=2*PI, clamp=(x,a=0,b=1)=>min(b,max(a,x)), mix=(a,b,k)=>a+(b-a)*k,
    smooth=(lo,hi,x)=>{const t=clamp((x-lo)/(hi-lo));return t*t*(3-2*t)},
    ease=(dt,speed)=>1-exp(-dt*speed),
    hash=x=>{x=Math.imul(x^x>>>16,0x7feb352d);x=Math.imul(x^x>>>15,0x846ca68b);x=x^x>>>16;return (x>>>0)/4294967296;},
    rng=seed=>()=>hash(++seed);
  const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],O=[0,0,0],
    add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],
    sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],
    dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],
    cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],
    mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],
    sum=(a,k,b,j)=>[a[0]*k+b[0]*j,a[1]*k+b[1]*j,a[2]*k+b[2]*j],
    norm=a=>mul(a,1/(hypot(...a)||1)), blend=(a,b,k)=>sum(a,1-k,b,k),
    shift=(a,b,t)=>[a[0]+b[0]*t,a[1]+b[1]*t,a[2]+b[2]*t],
    pos=(w,x=0,y=0,z=0)=>[0,1,2].map(i=>w.C[i]+w.R[i]*x+w.U[i]*y+w.F[i]*z),
    turn=(r,u,a)=>sum(r,cos(a),u,sin(a));
  const starts=[0,315,630,1095,1208], FINISH=starts[4], LIMIT=75, MAX_X=2.57;
  const stages=['Wash','Rinse','Spin','Done'];
  const roomAt=s=>s<starts[1]?0:s<starts[2]?1:s<starts[3]?2:3;
  // Rinse has two steep terraces. The path and water mesh descend together.
  const falls=[428],CAVERN=339.4;
  // Cubic B-spline. A continuous second derivative keeps the camera bank calm
  // even on a steep drop. The first pool is flat for the landing orbit.
  const xKnots=[-6,-3,6,5,0,0,-1,-7,-9,0,6,6,1,-3,-4,3,12,6,-6,-13,-4,6,8,4,0,-10,-5,4,11,7,-2,-7,-8,0,9,12,4,-5,-6,-4,3,8,6,-4,-13,-9,3,11,8,0,-4,-5,0,9,12,6,-6,-10,-4,2,6,9,1,-6,-8,3,13,9,0,-8,-14,-6,3,6,4,1,-5,-9,1,9,6,0,-8,-12,-3,7,14,7,-3,-6,-2,5,8,1,-8,-10,1,9,3,0,0,0,0,0,0];
  const yKnots=[0,2,0,-1,0,0,-.4,-2,-1,2,3,1,1,4,6,-4,-13,-10,-1,3,1,-6,-8,0,6,4,-5,-11,-6,-3,4,5,-5,-9,-2,1,3,-1,-4,-2,5,7,-3,-11,-4,6,3,-4,0,5,-2,-6,0,4,-2,-4,-5,0,1,-5,0,6,2,-7,-5,0,2,-4,-8,-5,1,6,5,-1,-7,-5,0,5,8,-4,-16,-13,-1,2,-4,-11,-8,0,5,8,-3,-16,-18,-9,-3,-4,-7,-10,-8,-7,-7,-7,-7,-7];
  const STEP=15;
  // Control points run at 15 m intervals, with five lead-in knots.
  // Wide head pools, two plunges with a recovery ramp, then a corkscrew.
  yKnots.splice(26,22, -2,-1,0,1,2,2,-13,-17,-16,-11,-5,0,2,3,2,-14,-18,-15,-8,-3,0,1);
  xKnots.splice(26,22, 6,8,6,2,-1,-2,-2,-1,4,10,9,2,-5,-8,-8,-8,-5,1,6,7,6,3);
  // A high glassy pool spills over the main lip into the quieter
  // basin. Soft bends keep the falling water visible ahead of the rider.
  xKnots.splice(28,18,6,3,1,-.3,-.9,-.65,.4,1.18,2,1,-1.4,-2.2,-1.4,.7,2.62,3.2,2.21,1.4);
  yKnots.splice(28,18,0,.1,.3,.4,.63,1.02,-20,-23,-23,-23,-22.9,-22,-22,-21,-21,-18,-11,-5);
  for(let i=48;i<78;i++){
    const a=(i-47)*TAU/9;
    xKnots[i]=8.3*sin(a);yKnots[i]=6.7*cos(a)-4;
  }
  // Long sightlines through the last six gates after the tight twist.
  xKnots.splice(67,11, 6,8,7,5,3,2,1,1,2,3,5);
  yKnots.splice(67,11, -5,-6,-6,-6,-6,-7,-8,-9,-9,-8,-6);
  xKnots.splice(78,22, 5,1,-6,-10,-6,1,8,9,3,-4,-6,-4,2,6,5,1,0,0,0,0,0,0);
  yKnots.splice(78,22, -5,-7,-5,1,5,1,-6,-9,-8,-3,2,3,-3,-9,-9,-7,-7,-7,-7,-7,-7,-7);
  // A last left-hand bend reveals the washer. The final pool runs
  // straight and level through the jamb and out into the sunlight.
  xKnots.fill(1.4,83);yKnots.fill(-7,83);
  xKnots.splice(80,3,-4.8,-6.2,-2.4);
  yKnots.splice(80,3,-6.5,-6.2,-7.1);
  const DOOR=FINISH-5.5, ARRIVAL=12;
  // Integrate the eased velocity, including the slow drift while the
  // glass opens. Driving this from local time makes recording repeatable.
  function integral(t,a,b){
    const x=clamp((t-a)/(b-a));
    return (b-a)*x*x*x*(1-.5*x)+max(t-b,0);
  }
  function current(t){
    return 25*t-11*integral(t,0,3.5)-11.2*integral(t,3.5,5.65)+6.6*integral(t,9.6,11.8);
  }
  const homeDistance=t=>current(clamp(t,0,ARRIVAL))*(FINISH-starts[3])/current(ARRIVAL);
  const aperture=s=>smooth(DOOR-19.35,DOOR-9.12,s);
  function spline(arr,s) {
    const q=s/STEP+5,i=floor(q),t=q-i,r=1-t;
    const a=arr[clamp(i-1,0,arr.length-1)],b=arr[clamp(i,0,arr.length-1)],
      c=arr[clamp(i+1,0,arr.length-1)],d=arr[clamp(i+2,0,arr.length-1)];
    return [(r*r*r*a+(4-6*t*t+3*t*t*t)*b+(1+3*t+3*t*t-3*t*t*t)*c+t*t*t*d)/6,
      ((b-a)*r*r*.5+(c-b)*(.5+t-t*t)+(d-c)*t*t*.5)/STEP,
      ((c-2*b+a)*r+(d-2*c+b)*t)/(STEP*STEP)];
  }
  function frame(s) {
    const [x,dx,ddx]=spline(xKnots,s),[y,dy]=spline(yKnots,s);
    const F=norm([dx,dy,1]),r=norm([1,0,-dx]),u=cross(F,r),bank=clamp(-ddx*3,-.15,.15)+.22*sin((s-630)*TAU/135)*smooth(630,668,s)*smooth(1095,1057,s),
      R=turn(r,u,bank),U=cross(F,R);
    return {C:[x,y,s],R,U,F,bank,s};
  }
  // The trail and camera use the actual path taken, including free steering.
  function camera(g,aspect) {
    const s=g.s,w=frame(s),boost=g.boost, h=g.jump;
    const length=4.08+.67*boost, lift=2.54+.24*boost;
    const cx=clamp(.79*g.follow+(g.x-g.follow)*.34,g.x-.97,g.x+.97);
    const C=pos(w,cx,lift+h*.29,-length);
    const pitch=.187-.01*boost-.027*h;
    const f=norm(blend(w.F,frame(s+4.5).F,.16));
    const a=.74*w.bank+g.roll;
    const r=norm(cross(Y,f)), u=cross(f,r);
    const F=turn(f,u,-pitch), R=turn(r,cross(F,r),a), U=cross(F,R);
    const focal=(1.68-.19*boost)*min(1,aspect/.55);
    const cam={C,R,U,F,focal,aspect};
    if(!g.orbit) {
      // Include the outstretched paws while the camera catches up after
      // a wide swipe. Measure in camera space so banked bends count too.
      const anchor=sub(pos(w,g.x,h+.5),C), lateral=dot(anchor,R);
      const halfWidth=dot(anchor,F)*aspect/focal;
      const excess=abs(lateral)+.85-halfWidth;
      // Ease into the limit across fourteen centimetres. Inside the safe
      // part of the channel the original follow motion is unchanged.
      if(excess>-.07) {
        const correction=excess>=.07?excess:(excess+.07)**2/.28;
        cam.C=shift(C,R,Math.sign(lateral)*correction);
      }
    }
    // The two middle rooms use a rigid chase rig. A boost changes
    // the scenery speed without changing the lens or rider scale.
    const lock=smooth(starts[1]-12,starts[1],s)*smooth(starts[3]+14,starts[3],s);
    if(lock>0){
      const pitch=.187+.045*h;
      const fixed=pos(w,g.x,2.54+h,-4.08);
      cam.C=blend(cam.C,fixed,lock);
      cam.F=norm(blend(cam.F,turn(w.F,w.U,-pitch),lock));
      cam.R=norm(blend(cam.R,w.R,lock));
      cam.U=norm(cross(cam.F,cam.R));cam.R=cross(cam.U,cam.F);
      cam.focal=mix(cam.focal,1.68*min(1,aspect/.55),lock);
    }
    if(g.orbit>0) {
      const t=smooth(0,1,g.orbit), ang=PI*t,
        dd=mix(length,2.981,t)+.031*sin(ang),
        pull=turn(w.F,w.R,ang),
        front=pos(w,g.x,.53);
      const c=shift(shift(front,pull,-dd),w.U,mix(2.01,.647,t));
      const rr=turn(w.R,w.F,-ang);
      const ff=turn(pull,w.U,-mix(pitch,.144,t)-.109*sin(ang));
      cam.C=blend(C,c,smooth(0,.18,g.orbit));
      cam.F=norm(blend(F,ff,smooth(0,.18,g.orbit)));
      cam.R=norm(blend(R,rr,smooth(0,.18,g.orbit)));
      cam.U=norm(cross(cam.F,cam.R));cam.R=cross(cam.U,cam.F);
    }
    cam.project=p=>{
      let q=sub(p,cam.C),z=dot(q,cam.F),k=cam.focal/(z*2);
      return [.5+k*dot(q,cam.R)/aspect,.5-k*dot(q,cam.U),z,k];
    };
    return cam;
  }
  return {PI,TAU,clamp,mix,smooth,ease,hash,rng,X,Y,Z,O,add,sub,dot,cross,mul,sum,norm,blend,shift,pos,turn,starts,roomAt,falls,CAVERN,FINISH,LIMIT,MAX_X,stages,frame,camera,DOOR,ARRIVAL,homeDistance,aperture};
})();
if(typeof module!=='undefined') module.exports=BW;
