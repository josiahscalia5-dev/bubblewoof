'use strict';
// The course: one long river through three worlds, and everything that waits on it. Only numbers, no pictures.
// Distances are metres along the river, places across it are metres from its middle (right is plus).
((B)=>{
 const {PI,TAU,clamp,mix,smooth,rng}=B,{sin,cos,min,max,abs,floor,sqrt,hypot}=Math,RAD=PI/180;
 const STEP=.5,LEVEL=.42;                   // LEVEL: how far the water lies under the drum's middle, in radii
 const SPEED=15;                            // metres a second without any help
 const LEAP={time:.94,high:2.05};           // a jump
 // Pieces of the drum: [length, turn in degrees (right is plus), slope at its end, extra tilt, drum radius, half width of the river, how far the river winds inside the drum, metres for one winding]
 const WAY=[
   [ // World 1, Rainbow Rapids
     [46,0,0,0,7.2,3.2,0,76],[58,16,-2,0,7.2,3.2,2.0,76],[62,-24,-1,0,7.2,3.2,2.1,72],[40,10,0,0,7.2,3.2,1.6,70],[34,0,0,0,7.2,3.2,1.5,68],
     [40,-8,-7,0,9.6,3.3,2.2,72],[62,12,0,0,10,3.3,2.8,72],[46,-16,-5,0,7.2,3.2,1.7,66],[57,16,-1,0,7.2,3.2,1.9,66],[80,0,0,0,7.2,3.2,0,70]],
   [ // World 2, Whirlpool Drop
     [12,0,-3,0,8,3.2,0,70],[26,0,-34,0,8,3.2,0,70],[46,-22,-34,0,7,3.1,0,70],[26,0,-2,0,6.8,3.2,.6,70],
     [52,30,-3,0,6.8,3.1,1.7,66],[54,-34,-4,0,6.8,3.1,1.8,66],[44,20,-3,0,6.8,3.1,.6,66],
     [170,-560,-9,16,13,3,0,66],[95,0,-24,0,6.2,3.1,0,66]],
   [ // World 3, Starlight Spin
     [50,0,0,0,7,3.2,0,70],[58,-18,-2,0,7,3.2,1.8,70],[60,22,-2,0,7,3.2,1.9,68],[56,-14,0,0,8,3.3,2.0,68],[60,16,-3,0,8,3.3,2.2,66],
     [56,-12,0,0,7,3.2,1.8,64],[70,4,-3,0,7,3.2,1.0,64],[115,0,0,0,7,3.2,0,64]]];
 const NAMES=['Rainbow Rapids','Whirlpool Drop','Starlight Spin'];
 const starts=[0];for(const w of WAY)starts.push(starts.at(-1)+w.reduce((n,p)=>n+p[0],0));
 const END=starts[3],BEFORE=30,AFTER=220,N=(BEFORE+END+AFTER)/STEP+1;
 // The river's line, half a metre by half a metre: place, right, up and forward of each point, drum radius, half width, and how far to the right the drum's middle lies.
 const P=new Float64Array(N*3),R=new Float64Array(N*3),U=new Float64Array(N*3),F=new Float64Array(N*3),drum=new Float32Array(N),half=new Float32Array(N),bend=new Float32Array(N),fall=new Float32Array(N),mid=new Float32Array(N);
 (()=>{
   const list=[[BEFORE,0,0,0,WAY[0][0][4],WAY[0][0][5],0,WAY[0][0][7]],...WAY.flat(),[AFTER,0,0,0,WAY[2].at(-1)[4],WAY[2].at(-1)[5],0,64]];
   let k=0,from=0,yaw0=0,[,,pitch0,tilt0,r0,w0,a0,l0]=list[0],x=0,y=0,z=BEFORE,round=0,last=0,turned=0;
   for(let i=0;i<N;i++){
     const s=i*STEP;
     while(k<list.length-1&&s>=from+list[k][0]){const q=list[k];from+=q[0];yaw0+=q[1]*RAD;[,,pitch0,tilt0,r0,w0,a0,l0]=q;k++}
     const [len,turn,pitch1,tilt1,r1,w1,a1,l1]=list[k],t=clamp((s-from)/len),e=t*t*(3-2*t);
     // the river swings from side to side inside the drum
     round+=TAU/mix(l0,l1,e)*STEP;const sway=mix(a0,a1,e)*sin(round),aside=Math.atan(i?(sway-last)/STEP:0);last=sway;
     const yaw=yaw0+turn*RAD*(t-sin(TAU*t)/TAU)+aside,curve=i?(yaw-turned)/STEP:0;turned=yaw;
     const pitch=mix(pitch0,pitch1,e)*RAD,tilt=mix(tilt0,tilt1,e)*RAD*Math.sign(-curve||1)-clamp(curve*SPEED*SPEED/9.8,-1,1)*.26;
     const cy=cos(yaw),sy=sin(yaw),cp=cos(pitch),sp=sin(pitch),f=[sy*cp,sp,-cy*cp],r=[cy,0,sy],u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]],ct=cos(tilt),st=sin(tilt);
     for(let j=0;j<3;j++){R[i*3+j]=r[j]*ct+u[j]*st;U[i*3+j]=u[j]*ct-r[j]*st;F[i*3+j]=f[j]}
     P[i*3]=x;P[i*3+1]=y;P[i*3+2]=z;x+=f[0]*STEP;y+=f[1]*STEP;z+=f[2]*STEP;
     drum[i]=mix(r0,r1,e);half[i]=mix(w0,w1,e);bend[i]=curve;fall[i]=pitch;mid[i]=-sway/cos(aside);
   }
 })();
 const index=s=>clamp((s+BEFORE)/STEP,0,N-1.001);
 // the river's frame at distance s
 function at(s){
   const q=index(s),i=floor(q),k=q-i,o={p:[0,0,0],r:[0,0,0],u:[0,0,0],f:[0,0,0]};
   for(let j=0;j<3;j++){const a=i*3+j,b=a+3;o.p[j]=mix(P[a],P[b],k);o.r[j]=mix(R[a],R[b],k);o.u[j]=mix(U[a],U[b],k);o.f[j]=mix(F[a],F[b],k)}
   o.drum=mix(drum[i],drum[i+1],k);o.half=mix(half[i],half[i+1],k);o.bend=mix(bend[i],bend[i+1],k);o.mid=mix(mid[i],mid[i+1],k);o.fall=mix(fall[i],fall[i+1],k);return o;
 }
 const pick=(a,s)=>{const q=index(s),i=floor(q);return mix(a[i],a[i+1],q-i)};
 // the water's surface: the same soft waves for the picture and for the seat
 const swell=(x,s,t)=>.085*sin(.52*s+.45*x-1.9*t)+.055*sin(1.07*s-.71*x+2.7*t)+.035*sin(1.9*s+1.3*x-3.4*t);

 // ---- what waits on the river ----
 const coins=[],rolls=[],hoops=[],jets=[],currents=[],ramps=[],rings=[];
 const reach=2.5;                           // he can sit this far left and right
 const world=s=>s<starts[1]?0:s<starts[2]?1:2;
 const put=(w,s,x,h=0)=>coins.push({s:starts[w]+s,x:clamp(x,-reach,reach),h,world:w,id:coins.length});
 const line=(w,s,n,gap,x0,x1=x0,h=0)=>{for(let i=0;i<n;i++)put(w,s+i*gap,mix(x0,x1,n>1?i/(n-1):0),h)};
 const wave=(w,s,n,gap,amp,phase,turns)=>{for(let i=0;i<n;i++)put(w,s+i*gap,amp*sin(phase+TAU*turns*i/(n-1)))};
 // coins over a roll lie on the path of a well timed jump
 const arc=(w,s,x,n=7,time=LEAP.time,high=LEAP.high,speed=SPEED)=>{for(let i=0;i<n;i++){const k=.16+.68*i/(n-1);put(w,s+(k-.5)*time*speed,x,4*high*k*(1-k))}};
 const roll=(w,s,x,wide,move=null,look=0)=>rolls.push({s:starts[w]+s,x,wide,move,look,world:w,id:rolls.length});
 const hoop=(w,s,x)=>hoops.push({s:starts[w]+s,x,world:w,id:hoops.length});
 const jet=(w,s,side,x,high=1.5)=>jets.push({s:starts[w]+s,side,x,high,world:w,id:jets.length});
 const current=(w,s,len,push)=>currents.push({s:starts[w]+s,len,push,world:w});

 // World 1: steer, then jump, then both, then the star hoops
 line(0,34,5,4,0);wave(0,58,13,4,1.7,0,1);wave(0,114,13,4,2,PI,1);
 roll(0,182,0,3.1);arc(0,182,0);line(0,196,4,4,0,-1.4);
 jet(0,214,-1,-1.9);jet(0,226,1,1.9);line(0,212,4,4,1.3);line(0,230,4,4,-1.3);
 roll(0,252,-1.5,1.45);line(0,246,4,4,1.6);
 jet(0,264,-1,-2.1,2.4);jet(0,268,1,2.1,2.4);jet(0,284,-1,-2.1,2.4);jet(0,288,1,2.1,2.4);jet(0,304,-1,-2.1,2.4);jet(0,308,1,2.1,2.4);
 hoop(0,276,0);line(0,282,6,4,0,1.4);hoop(0,312,1.2);line(0,318,5,4,1.1,-.8);
 roll(0,350,0,3.1);arc(0,350,0,7,LEAP.time,LEAP.high,17);
 wave(0,368,12,4,2,0,1);roll(0,424,1.5,1.45);line(0,417,4,4,-1.6);
 hoop(0,440,-1.2);roll(0,466,0,3.1);arc(0,466,0,7,LEAP.time,LEAP.high,17);line(0,482,9,4,0);

 // World 2: lean against the current, follow the bending coins
 line(1,18,14,4,0,-1.2);line(1,92,5,4,-.6,1.2);
 current(1,118,26,1);line(1,120,7,4,-1.5);current(1,152,26,-1);line(1,154,7,4,1.5);
 roll(1,192,0,3);arc(1,192,0);line(1,206,5,4,0,1.4);hoop(1,232,1.2);
 current(1,250,34,1);wave(1,246,12,4,1.6,PI,.9);roll(1,300,-1.4,1.4);line(1,294,4,4,1.5);
 current(1,316,34,-1);wave(1,312,12,4,1.6,0,.9);roll(1,366,0,3);arc(1,366,0);hoop(1,384,-1);line(1,392,8,4,-1,0);
 line(1,440,6,4,-1.4,1.4);roll(1,478,1.4,1.4);line(1,472,4,4,-1.5);line(1,494,7,4,0);

 // World 3: moving rolls, wait for the gap; the last great jump
 line(2,24,6,4,0,1.5);roll(2,64,0,1.3,{amp:1.7,time:3.4,phase:0});wave(2,58,8,4,1.7,0,.5);
 roll(2,104,0,1.3,{amp:1.7,time:3.0,phase:2});line(2,112,6,4,-1.6,1.6);
 hoop(2,146,1.2);line(2,152,5,4,1.2,-1.2);roll(2,184,0,3.2);arc(2,184,0,7,LEAP.time,LEAP.high,17);
 roll(2,216,-.4,1.3,{amp:1.8,time:2.7,phase:1});wave(2,206,10,4,1.8,PI,.8);roll(2,250,.4,1.3,{amp:1.8,time:2.5,phase:4});
 hoop(2,272,0);line(2,278,6,4,0,-1.5);roll(2,312,0,1.35,{amp:1.8,time:2.4,phase:3});wave(2,318,9,4,1.8,0,.8);
 ramps.push({s:starts[2]+372,time:1.9,high:4.6,wide:3.4});
 for(let i=0;i<15;i++){const k=.10+.80*i/14;put(2,372+k*1.9*17,0,4*4.6*k*(1-k)+.1)}
 line(2,412,14,4,0);
 for(const a of [coins,rolls,hoops,jets,currents,ramps])a.sort((a,b)=>a.s-b.s);
 // rings with light bulbs: every world has its own distance between them
 const EVERY=[23,21,20];
 for(let w=0;w<3;w++)for(let s=starts[w]+(w?16:9);s<starts[w+1]-9;s+=EVERY[w])rings.push({s,world:w});
 const gates=[starts[1],starts[2],END];
 B.course={STEP,LEVEL,SPEED,LEAP,BEFORE,N,P,R,U,F,drum,half,bend,fall,mid,at,pick,swell,starts,END,NAMES,coins,rolls,hoops,jets,currents,ramps,rings,gates,EVERY,world,reach,
   spot:(r,t)=>r.move?r.x+r.move.amp*sin(TAU*t/r.move.time+r.move.phase):r.x};
 if(typeof module!=='undefined')module.exports=B;
})(typeof BW==='undefined'?require('./base.js'):BW);
