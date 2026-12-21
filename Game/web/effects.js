'use strict';
((B)=>{
 const {PI,TAU,EDGE,frame,pos,turn,shift,sub,add,blend,mul,sum,dot,cross,norm,rng,hash,clamp,smooth,mix,
   GOLD,MINT,WHITE,LEMON,PINK,ICE,VIOLET,ARCH_H,OFFSET,SPACING,SECTION,FINISH}=B;
 const {sin,cos,min,max,abs,floor,ceil,sqrt,exp,pow}=Math;
 const FOAM=[.688,.94,1],SURF=[.254,.808,1],TRAIL=[.019,.825,1],NOVA=[1,.622,.084];
 // The wake uses history of actual lateral travel. It remains on the water
 // through a turn, and breaks into two trails of droplets at takeoff.
 const wakeV=`
 uniform vec2 track[17];
 uniform vec3 aC,aR,aU,aF;
 uniform float onWater;
 out vec2 st;
 out float alpha,side;
 void main(){
   int i=int(V.y*16.+.5);
   vec2 q=track[i];
   float d=V.y*4.3;
   float jet=V.x;
   float p=V.z;
   float x=(.449+.156*d+.049*sin(d*5.3+uTime*6.+p)+jet*(.105+.086*d))*p;
   float y=.027+(.13+.061*sin(uTime*12.+d*3.+p))*(1.-abs(jet))*exp(-d*.48);
   vec3 w=aC+aR*(q.x+x)+aU*y-aF*d;
   st=vec2(jet,d);
   alpha=(.87-.61*V.y)*q.y*smoothstep(-.08,.29,d)*onWater;
   side=p;
   gl_Position=project(w);
 }
 `;
 const wakeF=`
 in vec2 st;
 in float alpha,side;
 out vec4 outputColor;
 void main(){
   vec3 n=texture(tNoise,vec2(st.x*.193+.37*side,st.y*.228-uTime*.787)).rgb;
   vec3 b=texture(tNoise,vec2(st.x*.595,st.y*.656-uTime*1.34)).rgb;
   float x=abs(st.x+.35*(n.x-.5)+.18*(b.y-.5));
   float veil=(1.-smoothstep(.19,.96,x))*sat(n.x*1.17+b.y*.62+.32);
   float spray=sat(.20+b.x*.75+1.2*n.b);
   vec3 c=mix(vec3(.15,.72,.99),vec3(1.,.995,1.),spray);
   float a=alpha*(.48*veil+.32*sat(1.-x)+.58*exp(-24.*x*x));
   c=mix(c,vec3(1.,.646,.132)+.46*spray,smoothstep(1130.,1178.,uS));
   outputColor=vec4(c,a*(.75+.47*b.g));
 }
 `;
 // A radial sheet grows from the contact patch. The raised lobes
 // break up at the rim and the fine particles continue ballistically.
 const crownV=`
 uniform vec3 baseC,baseR,baseU,baseF;
 uniform float age;
 out vec2 st;
 out float opacity;
 void main(){
   float angle=V.x*T;
   float x=cos(angle), z=sin(angle),v=V.y;
   float a=age;
   float rim=.15*cos(13.*angle+1.)+.28*pow(sat(cos(7.*angle-.5)),4.)+.103*sin(23.*angle);
   float wings=pow(abs(x),1.82);
   float height=max(0.,a*(10.8+rim*4.8)-14.72*a*a);
   float r=.37+1.87*a+v*v*(.25+1.5*a)*(1.+rim*.45);
   float y=.012+height*(.058+1.19*wings)*v;
   vec3 w=baseC+baseR*(x*r)+baseU*y+baseF*(z*r*.79-.12);
   st=vec2(V.x,v);
   opacity=smoothstep(.003,.101,a)*(1.-smoothstep(.34,.735,a))*(.2+.8*wings);
   gl_Position=project(w);
 }
 `;
 const crownF=`
 in vec2 st;
 in float opacity;
 out vec4 outputColor;
 void main(){
   vec3 film=texture(tNoise,vec2(12.*st.x,st.y*.57-uTime*.41)).rgb;
   vec3 foam=texture(tNoise,vec2(41.*st.x,st.y*2.13-uTime*.79)).rgb;
   float edge=smoothstep(.74,.995,st.y+.18*foam.g);
   float plume=pow(sat(film.g*.71+foam.r*.41),3.);
   vec3 c=mix(vec3(.16,.733,.902),vec3(1.),sat(.24+plume+.81*edge+.29*film.b));
   float a=opacity*(.47+.56*edge+.44*plume);
   a*=1.-smoothstep(.946,1.17,st.y+.32*(foam.r-.49));
   outputColor=vec4(c,sat(a));
 }
 `;
 class Crown {
   constructor(gl){
     this.pr=new B.Program(gl,crownV,crownF);
     this.mesh=new B.Geometry(gl,new B.Mesh().grid(128,12,(a,u,v)=>a.vertex([u,v,0],B.Y,u,v)));
   }
   draw(rd,o){
     const g=rd.g,a=g.t-o.t,w=frame(o.s+(g.s-o.s)*.954);
     this.pr.use(rd).vec('baseC',pos(w,o.x)).vec('baseR',w.R).vec('baseU',w.U).vec('baseF',w.F).val('age',a);
     this.mesh.draw();
   }
 }
 class Wakes{
   constructor(gl){
     this.pr=new B.Program(gl,wakeV,wakeF);this.crown=new Crown(gl);
     const m=new B.Mesh();
     for(let k of [-1,1]){
       m.grid(8,16,(a,u,v)=>a.vertex([u*2-1,v,k],B.Y,u,v));
     }
     this.mesh=new B.Geometry(gl,m);this.path=new Float32Array(34);
   }
   draw(rd){
     const g=rd.g,w=B.frame(g.s),p=this.pr.use(rd);
     p.vec('aC',w.C).vec('aR',w.R).vec('aU',w.U).vec('aF',w.F).val('onWater',(1-smooth(0,.38,g.orbit))*(1-.67*smooth(1136,1170,g.s)));
     for(let i=0;i<17;i++){
       let dz=i/16*4.3;
       this.path[i*2]=g.atTail(dz);
       let u=g.air<0?0:clamp((g.air-dz/g.speed)/.183);
       this.path[i*2+1]=1-u;
     }
     rd.gl.uniform2fv(p.loc('track[0]'),this.path);
     this.mesh.draw();
     for(const o of g.fx)if(o.type==='plunge'&&g.t-o.t<.74)this.crown.draw(rd,o);
   }
 }
 function wake(rd){
   const {g,time:t}=rd;
   const power=1+g.boost*.45,sit=(1-.49*smooth(336,351,g.s)*smooth(618,594,g.s))*(1-.93*smooth(1131,1179,g.s))*(1-smooth(.03,.35,g.jump))*(1-smooth(.0,.52,g.orbit));
   const w=frame(g.s),{F,R,U}=w;
   const land=g.t-g.lastLand;
   const splash=land<.65?sin(pow(land/.65,.65)*PI)*exp(-land*1.75):0;
   if(sit>0){
     const size=1+.5*splash;
     const turnPush=clamp(g.vx*.068,-.39,.39);
     for(let k of [-1,1]){
       const energy=power-turnPush*k+.29*splash;
       for(let j=0;j<64;j++){
         let h=hash(j*17+103),v=hash(j*13+461);
         const a=(v+t*(1.13+.99*h))%1;
         const p=pow(a,.89),q=hash(j*17+70),swell=sin(PI*p);
         const z=-p*(.61+1.19*h+.6*g.boost);
         const x=k*(.582+(p*(.457+.51*v))*(1+.33*splash)) +g.atTail(-z);
         const y=.055+swell*(.089+.394*q*q)*energy*size+.042*q;
         const c=pos(w,x,y,z);
         const r=(.012+.039*hash(j*5599+34))*(1.34-.57*p)*sit;
         if(y>.055&&j%4===0)rd.bubble(c,r*.96,j*.82,sit);
         rd.haloAt(c,r*(1.03+.22*swell),j%3?FOAM:WHITE,(.18+.29*h)*sit*(1.-a*a),3,0,r*.91);
         if(j%7===0)rd.haloAt(c,r*3.06,FOAM,sit*.49*(1-a),5);
       }
       // Water jets are curved streams in the local tangent plane.
       for(let j=0;j<8;j++){
         const rand=hash(j*91+k*81);
         let prev;
         const age=(t*(1.22+rand*.74)+j*.491)%1;
         const h=(.113+rand*.23+.086*sin(t*6.+j*5.37))*energy*size;
         for(let i=0;i<=9;i++){
           const p=i/9,a=p*.82,q=pos(w,g.atTail(p*.612)+k*(.558+p*(.472+.221*rand)),.024+h*a*(2.01-a)+.019*sin(t*9+p*7.4),-.11-p*(.286+rand*.68));
           if(prev)rd.glowLine(blend(q,prev,.5),mul(sub(q,prev),.716),(.046+.063*rand)*(1-p*.81),j%2?FOAM:SURF,(.164+.070*cos(j*1.94+t*7.))*sit);
           prev=q;
         }
         rd.haloAt(prev,.041,FOAM,.41*sit,3);
       }
     }
     for(let i=0;i<38;i++){
       let n=hash(i*119),v=hash(i*63);
       const d=.49+((v+t*(2.1+.37*n))%1)*3.8;
       const x=g.atTail(d)+(n-.5)*(.314+d*.18);
       let c=pos(w,x,.063+.116*v,-d);
       rd.haloAt(c,(.035+.09*v)*power,ICE,.56*sit,5);
       if(!(i%4))rd.haloAt(c,.073*power,WHITE,.90*sit,1,.16);
     }
   } else if(g.air>=0){
     for(let i=0;i<33;i++){
       const a=(t*2.85+i*.617)%1;
       const k=i%2?1:-1;
       const d=a*(1.31+hash(i)*2.37);
       const y=g.jump+.162-a*(.59+1.47*a);
       if(y<.07)continue;
       const p=pos(w,g.atTail(d)+k*(.38+.196*a+.12*hash(i*41)),y,-d);
       rd.haloAt(p,.012+.04*hash(i*5),FOAM,(1-a)*.92,2);
       if(i%4===1)rd.haloAt(p,.072,ICE,.7*(1-a),1);
     }
   }
 }
 function goldPop(rd,o,age,t){
   // The burst stays in world space while the rider passes it.
   const w=frame(o.s),r=rng(o.seed*91),a=1-(1-t)**3,alpha=(1-t)**1.36;
   const q=pos(w,o.x,o.y+.09);
   rd.haloAt(q,.76,[1,.62,.08],.49*exp(-t*9),5);
   const pip=rd.cam.project(pos(frame(rd.g.s),rd.g.x,.63+rd.g.jump));
   for(let j=0;j<16;j++){
     const theta=TAU*(j+r()*.68)/16,reach=(.58+.62*r())*a;
     const p=pos(w,o.x+cos(theta)*reach,max(.05,o.y+(.48+.92*r()+sin(theta)*.72)*a-.49*t*t),(.65-r())*a);
     const radius=(.086+.17*r())*(1-.64*t);
     // Keep the rear silhouette clean after passing a pickup.
     const screen=rd.cam.project(p);
     if(o.s<rd.g.s-.31&&Math.abs(screen[0]-pip[0])<.134&&Math.abs(screen[1]-pip[1])<.13)continue;
     rd.haloAt(p,radius,j%4?NOVA:WHITE,alpha*1.64,1,theta+t*2.2);
     if(j%3===0)rd.haloAt(p,radius*2,[1,.47,.055],alpha*.51,5);
   }
 }
 function plunge(rd,o,age,t){
   const r=rng(o.seed),w=frame(o.s),alpha=1-smooth(.09,.72,age);
   // Ballistic spray crests above the rider, leaving the centreline open.
   // Droplets retain some downstream momentum after hitting the pool.
   for(let k of [-1,1])for(let i=0;i<85;i++){
     const v=r(),h=r(),a=age-r()*.087;
     if(a<0)continue;
     const y=a*(6.1+6.2*h)-15*a*a;
     if(y<=0)continue;
     const x=o.x+k*(.36+a*(1.64+v*4.8)),z=(r()-.5)*2;
     const q=pos(frame(o.s+(rd.g.s-o.s)*(.89+.14*r())),x,y,z);
     const rad=(.028+.091*r())*alpha;
     rd.haloAt(q,rad*1.18,[.43,.84,1],alpha*.52,3);
     if(i%2===0)rd.bubble(q,rad*1.28,h,alpha);
     if(i%5===0)rd.haloAt(q,rad*2.24,WHITE,alpha*.81,1,age*3);
     if(i%4===1){
       const vel=sum(w.R,k*(1.64+v*4.8),w.U,6.1+6.2*h-30*a);
       rd.glowLine(q,mul(vel,.038),rad*.53,FOAM,.53*alpha);
     }
   }
 }
 function splash(rd,o,age,t){
   const g=rd.g,landing=o.type==='land',launch=o.type==='launch';
   const amp=landing?1.44:launch?1:.67;
   const r=rng(o.seed*197);
   const d=min(3.85,g.s-o.s),s=mix(o.s,g.s,.91-.21*t);
   let w=frame(s);
   for(let j=0;j<104;j++){
     const k=j%2?1:-1;
     const a=age*(1.54+r()*1.34),v=r(),h=r(),x=r(),y=r();
     if(a>1)continue;
     const b=4*a*(1-a);
     const sy=(.142+h**1.6*.87)*b*amp;
     const sx=k*(.593+(.694+1.35*v)*a);
     const c=pos(w,o.x+sx,sy,(x-.47)*a*2.-d*.06);
     const radius=(.016+.105*y*y)*(.86+.262*b);
     rd.haloAt(c,radius,FOAM,.681*(1-a*.84),3);
     if(j%5===0)rd.bubble(c,radius*.816,h,.8);
     if(j%3===1)rd.haloAt(c,radius*2.22,TRAIL,.412*(1-a),5);
   }
   const c=pos(w,o.x,.029);
   if(age<.45){
     for(let k=0;k<36;k++){
       const v=turn(w.R,w.F,k*TAU/36),r=.57+age*4.12;
       rd.haloAt(shift(c,v,r),.22,ICE,.4*(1-age/.45));
     }
   }
 }
 function streaks(rd){
   const {g,cam}=rd;
   if(g.orbit>.01||g.s>1147)return;
   const t=g.s/13.2;
   let amount=1.06+.71*g.boost,accel=(1-smooth(.07,.86,g.t-g.lastRing));
   let van=cam.project(pos(frame(g.s+12),g.x*.5,1.352)),vX=clamp(van[0],.33,.67),vY=clamp(van[1],.29,.55);
   const C=shift(cam.C,cam.F,.454);
   const point=(x,y)=>shift(shift(C,cam.R,(x-.5)*.908*cam.aspect/cam.focal),cam.U,(.5-y)*.908/cam.focal);
   const r=rng(4861);
   for(let i=0;i<77;i++){
     const h=r(),k=i%2?1:-1,u=r(),v=r(),z=r(),a=(v+t*(.67+h*.482))%1;
     if(i>42&&g.boost<.011)break;
     const dir=(u*1.52-.63),dist=.208+.61*a*a;
     let x=.5+k*dist,y=.486+dir*dist*1.27;
     if(y>.99||y<.030||x<-.116||x>1.116)continue;
     const dx=x-vX,dy=y-vY;
     const length=(.112+.286*z)*amount*(.69+.5*g.boost+accel);
     const p=point(x,y),q=point(x+length*dx,y+length*dy);
     const b=(.28+.53*h+accel*.17)*smooth(.253,.455,dist)*(i>42?g.boost:1);
     rd.glowLine(blend(p,q,.5),mul(sub(q,p),.5),(.000606+.000813*z)*amount,i%3?WHITE:ICE,b);
   }
 }
 function effects(rd){
   const {g}=rd;
   if(!rd.wakes)rd.wakes=new Wakes(rd.gl);
   wake(rd);streaks(rd);
   for(const o of g.fx){
     const a=g.t-o.t,t=a/o.duration;if(t<0||t>=1)continue;
     if(o.type==='gold')goldPop(rd,o,a,t);
     else if(o.type==='plunge')plunge(rd,o,a,t);
     else if(o.type==='boost'){
       const r=rng(771);
       for(let i=0;i<42;i++){
         const k=i%2?1:-1,q=pos(frame(g.s),g.x+k*(.57+1.5*r()),.41+1.87*r(),.464+r()*3.-t*6.);
         rd.haloAt(q,(.071+.18*r())*(1-t),[ICE,PINK,NOVA][i%3],1.32*(1-t),1,r()*2.);
       }
     }else splash(rd,o,a,t);
   }
 }
 Object.assign(B,{effects,Wakes});
})(BW);
