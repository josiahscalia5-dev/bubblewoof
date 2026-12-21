'use strict';
((B)=>{
 const {PI,TAU,EDGE,frame,pos,turn,shift,sub,add,blend,mul,sum,dot,cross,norm,rng,hash,clamp,smooth,mix,
   GOLD,MINT,WHITE,LEMON,PINK,ICE,VIOLET,ARCH_H,OFFSET,SPACING,SECTION,FINISH}=B;
 const {sin,cos,min,max,abs,floor,ceil,sqrt,exp}=Math;
 const ROSE=[1,.46,.27],SEA=[.026,.576,.83];
 function surfMesh(){
   return new B.Mesh().grid(56,23,(a,u,v)=>{
     let x=u*2-1,z=v*2-1,y=exp(-3.2*z*z)*(.93+.13*sin(17*x)+.067*sin(9*x))-.053;
     a.vertex([x,y,z],norm([-.22*cos(17*x),1,6.4*z*y]),u,v);
   });
 }
 function surf(rd,w,d,mode=0){
   const h=mode||smooth(-1.18,.03,d)*(.56+.44*smooth(35,14,d));
   if(h<.01)return;
   const scale=(mode||1),r=rng(3101+floor(w.s));
   const {R,U,F}=w,C=pos(w,0,0);
   rd.wave.put(C,mul(R,EDGE+.06),mul(U,h*.90),mul(F,1.97),SEA,11);
   for(let i=0;i<=20;i++){
     const x=(i/20*2-1)*EDGE, y=.79+.098*sin(17*x/EDGE)+.09*sin(9*x/EDGE)
       +.068*sin(rd.time*3.85+x*2.5),z=-.09+.095*sin(i*.26+rd.time*4);
     let radius=.202+r()*.14;
     rd.sphere(pos(w,x,y*h,z),radius*h,[.92,.981,1],2,d<17?1:0);
     if(d<27){
       rd.sphere(pos(w,x+.115,(y-.037+r()*.117)*h,z-.238),h*(.122+r()*.08),[.91,.96,1],2,0);
       rd.sphere(pos(w,x-.084,(y+.13+r()*.14)*h,z-.09),h*(.081+r()*.139),[1,.92,1],2,0);
       rd.sphere(pos(w,x+.21,(y-.161)*h,z-.28),h*(.095+r()*.082),WHITE,2,-1);
       let t=(rd.time*1.29+r())%1;
       rd.bubble(pos(w,x,(y+.16+.58*4*t*(1-t))*h,z-t*.474),r()*.098+.015,i,h);
       if(i%3===0)rd.haloAt(pos(w,x,h*.58,-.43),.996*h,ICE,.31);
     }
   }
 }
 function prism(rd,r,d){
   if(d< -3.3)return;
   if(B.roomAt(r.s)===1){
     const w=frame(r.s),C=pos(w,r.x,1.87);
     // A giant film bubble gives the ride its push into the heart pool.
     const a=smooth(-2,1,d);
     rd.bubble(C,2.47,r.s,.86*a);
     for(let i=0;i<14;i++){
       const dir=turn(w.R,w.U,TAU*i/14);
       rd.haloAt(shift(C,dir,2.41),.42,i%3?ICE:WHITE,.66*a,1,rd.time*.18+.19*i);
     }
     return;
   }
   const spin=B.roomAt(r.s)===2;
   const w=frame(r.s),{F,R,U}=w,cy=spin?1.82:1.695,radius=spin?2.54:2.23;
   const C=pos(w,r.x,cy);
   rd.ring.put(C,mul(R,radius),mul(U,radius),mul(F,radius),WHITE,spin?14:5);
   if(!spin)for(let k of [-1,1]){
     const rad=radius*(1+k*.119);
     rd.line.put(shift(C,F,.062),mul(R,rad),mul(U,rad),mul(F,rad),k>0?GOLD:ICE,k>0?0:3);
     let foot=pos(w,r.x+k*1.614,.063);
     rd.ball.put(foot,mul(R,.493),mul(U,.316),mul(F,.535),GOLD);
     rd.rim.put(foot,mul(R,.46),mul(F,.51),mul(U,.446),GOLD);
   }
   let count=40;
   for(let i=0;i<count;i++){
     const a=i/count*TAU;
     const dir=turn(R,U,a),p=shift(shift(C,dir,radius),F,-.31);
     if(i>24&&i<36)continue;
     let col=spin?[.77,.24,.98]:[0,1,2].map(k=>.53+.47*cos(a-k*TAU/3+.42));
     rd.haloAt(p,spin?1.25:.84,col,spin?.21:.51,5);
     rd.haloAt(shift(p,dir,-.231),.51,spin?[1,.66,.22]:col,spin?.087:.48);
     if(d<29&&i%2===0){
       let t=(rd.time*.79+i*.21)%1,q=shift(shift(p,dir,.62*t),F,-.51*t);
       rd.haloAt(q,.116+.112*t,WHITE,sin(t*PI),1,rd.time*.2+i*.17);
     }
   }
 }
 function formation(rd,b,d){
   const point=B.shapePoint(b,rd.time),w=frame(b.s+(point.z||0)),{R,U,F}=w;
   const p=pos(w,b.x+point.x,point.y),r=(b.kind==='heart'?.40:.264)*smooth(-.22,.35,d);
   if(r<.01)return;
   if(b.kind==='heart'){
     const up=turn(U,F,-.243),z=cross(R,up);
     rd.prize.put(p,mul(R,r),mul(up,r),mul(z,r),GOLD,6);
     rd.haloAt(shift(p,F,-.19),.91,[1,.589,.064],.38,5);
   }else rd.prize.put(p,mul(R,r),mul(F,-r),mul(U,r),GOLD,6);
   rd.haloAt(shift(p,F,-.12),r*2.24,LEMON,.42,5);
   if(b.index%3===1)rd.haloAt(shift(p,U,r),r*.93,WHITE,.89,1,b.index);
 }
 function laundry(rd,sock){
   const d=sock.s-rd.g.s;
   if(d>47||d<-.58)return;
   const w=frame(sock.s),t=rd.time*2.6+sock.s,k=sock.s%2?1:-1;
   const x=B.sockX(sock,rd.time),C=pos(w,x,.94+.12*sin(t*1.48));
   const tilt=k*.29+.21*sin(t),R=turn(w.R,w.U,tilt),U=turn(w.U,w.R,-tilt),F=w.F;
   const red=[1,.042,.135],milk=[1,.973,.86],scale=smooth(-.58,.0,d);
   const at=(x,y)=>shift(shift(C,R,x*scale),U,y*scale);
   const part=(x,y,rx,ry,c,batch=rd.ball)=>batch.put(at(x,y),mul(R,rx*scale),mul(U,ry*scale),mul(F,.252*scale),c,13);
   part(0,-.44,.288,.26,red);
   part(.31*k,-.45,.418,.25,milk);
   part(.638*k,-.45,.232,.226,red);
   for(let i=0;i<6;i++)part(0,-.293+.166*i,.27,.088,i%2?red:milk,rd.cylinder);
   part(0,.682,.316,.125,milk,rd.cylinder);
   for(let j=0;j<3;j++)part(0,.59+j*.09,.326,.031,milk,rd.cylinder);
   rd.haloAt(shift(C,F,.34),1.26,red,.52);
   const q=pos(w,x,.085);
   rd.line.put(q,mul(w.R,.73*scale),mul(F,.51*scale),mul(w.U,.89*scale),red,3);
   rd.haloAt(q,1.01,red,.56);
 }
 function coins(rd){
   const g=rd.g;
   for(let i=g.nextButton;i<g.buttons.length;i++){
     let b=g.buttons[i],d=b.s-g.s;
     if(d>52)break;
     if(b.taken||d<-.5)continue;
     if(b.kind==='heart'||b.kind==='spiral'){formation(rd,b,d);continue}
     const w=frame(b.s),{R,U,F}=w,a=b.y?-1.22:-.136-.062*sin(i*.5+rd.time*2.88);
     const C=pos(w,b.x,.168+.023*sin(4*rd.time+i)+b.y);
     const tilt=turn(U,F,a),fwd=cross(R,tilt);
     let spin=rd.time*.512+b.s*.157;
     let x=turn(R,fwd,spin),z=turn(fwd,R,-spin);
     const r=(B.roomAt(b.s)===2?.8:1)*(b.kind==='edge'?.337:b.y?.371:b.s>1169?.504:.422)*smooth(-.55,.19,d);
     if(r<.001)continue;
     rd.prize.put(C,mul(x,r),mul(tilt,r),mul(z,r),GOLD,6);
     const top=shift(C,tilt,r*.31);
     rd.haloAt(shift(C,F,-r*.79),r*2.19,[1,.52,.06],.28,5);
     if(d<26){
       let t=rd.time*4.2+i*11,gleam=.5+.5*sin(t),q=shift(top,turn(R,fwd,t*.29),r*.92);
       rd.haloAt(q,r*.89,[1,.808,.34],.48*gleam+.2,5);
       rd.haloAt(q,r*.676,[1,.92,.712],.69+.79*gleam,1,.17);
       if(d<15){
         for(let k=0;k<3;k++){
           const j=(.532*rd.time+hash(5432*i+41*k))%1;
           const p=shift(shift(top,turn(R,fwd,i*2+11*k),r*.96),U,.043+j*.465);
           rd.haloAt(p,.086+.102*(1-j),LEMON,sin(j*PI),1,.28);
         }
       }
     }
   }
 }
 function prizes(rd){
   const g=rd.g;
   coins(rd);
   for(const sock of g.socks)laundry(rd,sock);
   for(let r of g.rings){
     const d=r.s-g.s;
     if(d>76)break;
     if(d> -4.9)prism(rd,r,d);
   }
   for(let w of g.waves){
     const d=w.s-g.s;if(d>46)break;
     if(d> -2)surf(rd,frame(w.s),d);
   }
 }
 Object.assign(B,{prizes,surfMesh,surf});
})(BW);
