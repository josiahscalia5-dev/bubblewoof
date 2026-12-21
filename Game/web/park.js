'use strict';
((B)=>{
 const {PI,TAU,EDGE,frame,pos,turn,shift,sub,add,blend,mul,sum,dot,cross,norm,rng,hash,clamp,smooth,mix,
   GOLD,MINT,WHITE,LEMON,PINK,ICE,VIOLET,ARCH_H,OFFSET,SPACING,starts,FINISH}=B;
 const {sin,cos,min,max,abs,floor,ceil,sqrt,exp}=Math;
 const LAMP=[1,.465,.032],PEONY=[1,.84,.997],SHELL=[1,.97,1],THISTLE=[.91,.917,1],PLUM=[.46,.165,.51];
 const archRadius=4.42;
 function marquee(rd,w,d,i){
   const {R,U}=w, F=w.s<0?mul(w.F,-1):w.F,C=pos(w,0,ARCH_H);
   const emit=(a,r,h,c)=>a.put(shift(C,F,h),mul(R,r),mul(U,r),mul(F,r),c);
   emit(rd.arc,archRadius,.0,[1,.539,.067]);
   if(d<42){
     for(let k of [-1,1])emit(rd.arcLip,archRadius+k*.292,-.163,[1,.725,.249]);
   }
   if(d>65)return;
   const count=23;
   for(let k=0;k<=count;k++){
     let a=-.137+k/count*(PI+.274),dir=turn(R,U,a),q=shift(shift(C,dir,archRadius),F,-.301);
     if(!rd.visible(q,1.04))continue;
     let size=.16;
     if(d<27)rd.sphere(shift(q,F,.078),.191,[1,.485,.04],0,0);
     rd.sphere(q,size,[1,.763,.062],1,d<17?0:-1);
     let glow=shift(q,F,-.157);
     rd.haloAt(glow,.871,LAMP,.65,5);
     rd.haloAt(shift(glow,F,-.027),.355,[1,.72,.13],.58,0);
     if(k%3===1&&d<36)rd.haloAt(glow,1.61,LAMP,.17);
   }
 }
 function sign(rd,w,a,r,color,angle=0,comet=false){
   const {R,U,F}=w,dir=turn(R,U,a),c=shift(pos(w,0,ARCH_H),dir,4.477);
   if(!rd.visible(c,r*4.7))return;
   const around=turn(U,R,-a),toward=norm(sum(F,.66,dir,.75));
   const x=norm(cross(U,toward)),y=cross(toward,x),X=turn(x,y,angle),Y=turn(y,x,-angle);
   const z=mul(toward,r),p=shift(c,dir,-r*.181);
   const size=mul(X,r),up=mul(Y,r);
   rd.spark.put(p,size,up,z,color,3);
   rd.haloAt(shift(p,F,-.12),r*1.98,color,.37);
   if(abs(w.s-rd.g.s)<33){
     let last;
     for(let k=0;k<=10;k++){
       const l=k%2?.543:1,t=k*TAU/10,v=shift(shift(p,size,l*sin(t)),up,l*cos(t));
       if(last){
         let glow=shift(blend(last,v,.5),F,-r*.07);
         rd.glowLine(glow,mul(sub(v,last),.68),r*.308,color,.94);
       }
       last=v;
     }
   }
   if(comet&&Math.abs(w.s-rd.g.s)<33){
     // Three tapering arcs follow the curvature of the wool overhead.
     for(let k=-1;k<=1;k++){
       let prev;
       for(let j=0;j<=10;j++){
         const t=j/10;
         const h=.86+(2.43-.19*k)*t;
         const an=a-r*h*.211;
         const out=turn(R,U,an),dist=4.365+r*(k*(.16+.21*t)+.28*sin(t*2.58)-t*.19);
         const q=shift(pos(w,0,ARCH_H,.09*h),out,dist);
         if(prev){
           rd.beam(prev,q,.029*r,color,3);
           rd.glowLine(shift(blend(prev,q,.5),F,-.03),mul(sub(prev,q),.76),.183*r,color,.94);
         }
         prev=q;
       }
     }
   }
 }
 function windowLight(rd,s,k,seed){
   const w=frame(s),{R,U,F}=w,C=pos(w,k*4.19,1.906);
   if(!rd.visible(C,1.88))return;
   const f=norm(sum(R,k*.963,F,.29)),x=cross(U,f),y=U,r=.900;
   rd.port.put(C,mul(x,r),mul(y,r),f,WHITE,7,seed%2?1:.16);
   rd.rim.put(C,mul(x,r),mul(y,r),mul(f,r*1.32),GOLD);
   rd.line.put(shift(C,f,-.06),mul(x,r*.855),mul(y,r*.855),mul(f,r),LEMON,3);
   if(abs(s-rd.g.s)<24)for(let j=0;j<12;j++){
     const ang=TAU*j/12;
     rd.sphere(shift(shift(C,f,-.151),turn(x,y,ang),r),.056,GOLD,0,-1);
   }
   rd.haloAt(shift(C,f,-.27),1.65,[1,.51,.20],.52);
 }
 function perfume(rd,s,k,seed,n=0,kind=0){
   const w=frame(s),{R,U,F}=w;
   const C=pos(w,k*4.05,0),r=.44+n*.113,h=2.99+n*.76;
   if(!rd.visible(pos(w,k*4,1.86),2.07))return;
   const tint=[PINK,[.448,.155,.97],[.028,.715,.98],[1,.216,.54]][kind%4];
   function body(y,radius,b,c,m=0){
     rd.cylinder.put(shift(C,U,y),mul(R,radius),mul(U,b),mul(F,radius),c,m);
   }
   const at=(y,f=0,x=0)=>shift(shift(shift(C,U,y),F,f),R,x);
   body((h+.58)*.5,r,(h-.58)*.5,tint,8);
   for(let j=0;j<2;j++){
     let y=j?h:.56;
     body(y,r*1.16,.15,GOLD);
     for(let d of [-1,1])rd.line.put(at(y+.14*d),mul(R,r*1.14),mul(F,r*1.14),mul(U,r),GOLD);
     for(let l=0;l<8;l++){
       let a=l/8*TAU;
       rd.sphere(shift(at(y),turn(F,R,a),r*1.16),.060,GOLD,0,-1);
     }
   }
   body(h+.362,r*.493,.24,[.78,.372,.129]);
   let prev=at(h+.54);
   for(let j=1;j<=8;j++){
     let ang=j/8*PI*.5;
     let q=at(h+.54+.53*sin(ang),0,k*.675*(1-cos(ang)));
     rd.beam(prev,q,.179,GOLD);prev=q;
   }
   for(let j=0;j<2;j++){
     let d=at((h+.54)*.5,-.416*r,(j?.86:-.86)*r);
     rd.glowLine(d,mul(U,(h-.49)*.62),.080,WHITE,.66);
     rd.glowLine(d,mul(U,(h-.49)*.62),.21,tint,.5);
   }
   if(abs(s-rd.g.s)<31){
     let seed2=rng(71+seed*1591);
     for(let i=0;i<22;i++){
       let a=TAU*(.19+seed2()*.61)+k*.7,rad=.013+r*seed2()**2*.26;
       let y=.857+((seed2()+rd.time*.123)%1)*(h-.998);
       rd.bubble(shift(at(y),turn(F,R,a),r+.016),rad,seed2(),.89,true);
     }
     for(let j=0;j<4;j++)rd.haloAt(at(.763+j*.53,-r),.97,tint,.31,5);
   }
 }
 function hem(rd,lo,hi){
   // Two irregular ridges of whipped foam stay outside the steering area.
   for(let i=floor(lo/.56);i*.56<hi;i++){
     const s=i*.56,d=abs(s-rd.g.s);
     if(d>49&&i%2)continue;
     if(s>B.CAVERN&&s<starts[3])continue;
     let w=frame(s),r=rng(69442+i*131);
     for(let k of [-1,1]){
       let h=.14+.115*sin(s*1.49+k)+.043*cos(s*.714+k);
       const C=pos(w,k*(4.289+r()*.211),h+.116,0);
       if(!rd.visible(C,1.04))continue;
       let radius=.343+.23*r();
       rd.sphere(C,radius,r()>.38?PEONY:THISTLE,2,d<14?0:-1);
       if(d<23){
         const small=pos(w,k*(3.966+r()*.14),.266+r()*.096,.05+r()*.37);
         rd.sphere(small,.127+.13*r(),SHELL,2,-1);
         if(r()>.42)rd.sphere(pos(w,k*4.14,h+radius*.6,.22),r()*.163+.082,THISTLE,2,-1);
       }
     }
   }
 }
 function bubbles(rd,lo,hi){
   const g=rd.g;
   for(let i=ceil(hi);i>=floor(lo);i--){
     const s=i*1.0,d=abs(s-g.s),r=rng(38733+i*173);
     if(d>43)continue;
     const w=frame(s),k=r()>.5?1:-1, cave=s>B.CAVERN&&s<starts[2],
       giant=(cave&&i%3===1)||(!cave&&i%7===1&&((s>=118&&s<185)));
     const size=giant?(cave?1.11+r()*.83:.53+r()*.71):.048+r()**2*.21;
     let x=k*(giant?2.72+r()*.72:1.87+r()*2.21),y=giant?1.02+r()*2.68:.19+r()**1.6*3.2;
     if(giant&&cave){x=k*(3.79+r()*.68);y=1.88+r()*2.42}
     else if(giant&&i%2===0){x*=.67;y+=1.445}
     let q=pos(w,x+sin(rd.time*.68+i)*.136,y+cos(i+rd.time*.983)*.184,.3*r());
     let v=smooth(.08,1.23,s-g.s+3.4);
     if(B.roomAt(s)===2)v*=smooth(0,5,s-g.s);
     if(g.orbit>0)v=smooth(2.,5.2,abs(s));
     rd.bubble(q,size,r()*5,v);
     if(giant&&d<21){
       rd.haloAt(shift(shift(q,w.U,size*.66),w.R,-.41*size),size*1.17,[.89,.39,1],.39,5);
     }
     if(d<13&&i%3===0&&B.roomAt(s)!==2){
       let q=pos(w,-k*(.36+r()*2.818),.15+r()*1.13,.04);
       rd.bubble(q,.042+r()*.063,r(),v);
     }
   }
 }
 function curtain(rd){
   const {g}=rd,d=g.s-B.CAVERN;
   if(d< -51||d>8)return;
   const w=frame(B.CAVERN),r=rng(9490),p=smooth(-1,6,d);
   // Stagger the film across three layers, then scatter it from the
   // actual impact point towards the edge of the frame.
   for(let j=0;j<8;j++){
     for(let i=0;i<12;i++){
       const x=(i-5.5)*.79+(j%2?.34:0)+.15*r(), y=.16+.76*j+.18*r();
       if(x*x+(y-1)**2>24)continue;
       const h=r(),z=(r()-.5)*1.9;
       const C=pos(w,x+(x-g.x)*p*1.72,y+(y-.86)*p*1.53,z+p*(1+h*4));
       const radius=(.39+.33*h)*(1-p*.7);
       rd.bubble(C,radius,i*8+j,1-p);
       if(j%2&&i%3===0)rd.haloAt(shift(C,w.F,-radius),.51,WHITE,.72*(1-p),1,.5);
     }
   }
 }
 function foamBanks(rd,lo,hi){
   // Clusters have a white crest, lavender half-shadows and smaller
   // suspended bubbles. The outer layers rise well above the waterline.
   for(let i=ceil(max(lo,B.CAVERN)/.81);i*.81<min(hi,starts[2]);i++){
     const s=i*.81,w=frame(s),d=s-rd.g.s,r=rng(5119+i*47);
     for(const k of [-1,1]){
       const height=1.62+.51*sin(s*.35+k)+.32*sin(s*1.52);
       if(!rd.visible(pos(w,k*4.13,height*.56),1.83))continue;
       const n=d<19?8:4;
       for(let j=0;j<n;j++){
         const x=j===0?3.99:j<4?4.61+r()*.49:3.72+.87*r();
         const y=j===0?.22:j<4?(j-1)*height*.53+.32:r()*height;
         const radius=j===0?.39+r()*.15:j<4?.53+.34*r():.12+.22*r();
         const q=pos(w,k*x,y,r()*.56);
         rd.sphere(q,radius,j%3===1?[.92,.943,1]:[1,.973,1],2,d<13&&j<4?1:0);
         if(j===3&&i%3===0)rd.bubble(shift(q,w.U,radius*1.24),.21+.23*r(),i);
       }
       if(d<16){
         for(let j=0;j<6;j++)rd.sphere(pos(w,k*(3.46+.49*r()),.06+.16*r(),r()*.69),.053+.104*r(),WHITE,2,0);
       }
     }
   }
 }
 function cascades(rd,lo,hi){
   const g=rd.g;
   // Several ribbons frame the plunge. A wider curtain parts ahead
   // of the rider, revealing the long drop into the pool behind it.
   for(const s of [360,389,417,438,459,482,512,553,586,610]){
     if(s>hi+4||s<lo-3)continue;
     const w=frame(s),{R,U,F}=w,d=s-g.s,r=rng(345+s*88);
     const main=s===389||s===417||s===459||s===512||s===610;
     const part=main?smooth(6,21,d):0;
     const skew=main?.09:.86;
     const width=main?2.08+1.10*part:1.4;
     const height=main?8.68:5.67;
     for(const k of [-1,1]){
       const x=k*(main?5.36-part*2.23:4.98);
       const X=turn(R,F,-k*skew),Z=cross(X,U);
       const base=pos(w,x,.035);
       if(!rd.visible(shift(base,U,height*.5),height*.67))continue;
       for(let j=0;j<2;j++){
         const q=shift(shift(base,U,height*.5),F,-j*.22);
         const radius=width*(1-j*.131);
         rd.port.put(q,mul(X,radius),mul(U,height*.5),Z,ICE,12,s+15*j,k);
       }
       const floor=shift(base,Z,-.74);
       rd.haloAt(shift(floor,U,.44),2.56,[.643,.904,1],.80,5);
       rd.haloAt(shift(floor,U,height*.48),width*1.8,[.518,.647,1],.195,0,0,height*.63);
       for(let j=0;j<(d<22?35:18);j++){
         const off=(r()-.5)*width*2;
         const bed=shift(floor,X,off),phase=(r()+rd.time*(.584+.267*r()))%1;
         const q=shift(bed,U,height*(1-phase));
         rd.haloAt(q,.045+.304*r(),j%3?WHITE:[1,.76,.62],.93*sin(PI*phase),1,j);
         if(j%3===0)rd.glowLine(q,mul(U,.25+r()*.72),.018+r()*.063,WHITE,.46);
         const a=r(),size=.11+r()*.323;
         rd.sphere(shift(bed,U,a*.28),size,j%3?THISTLE:WHITE,2,-1);
         rd.bubble(shift(shift(bed,U,1.17*4*phase*(1-phase)),R,-k*phase*.68),.04+.13*r(),j,1-phase);
       }
     }
   }
 }
 function cavern(rd,lo,hi){
   const s=rd.g.s;
   curtain(rd);foamBanks(rd,lo,hi);cascades(rd,lo,hi);
   for(let z=345;z<630;z+=6){
     if(z<lo||z>hi)continue;
     const w=frame(z),r=rng(z),d=z-s;
     for(const k of [-1,1]){
       // Small rainbow bubbles over larger clusters of lather. Leave
       // a skylight down the centre of the cavern.
       for(let j=0;j<6;j++){
         const y=2.8+r()*4.16, x=5.276+r()*.654-.54*(y-4);
         const q=pos(w,x*k,y,r()*5.52);
         if(!rd.visible(q,1.6))continue;
         const radius=.74+.68*r();
         rd.sphere(q,radius,j%3?[.658,.573,.89]:[.888,.704,.974],2,d<10?1:0);
         rd.bubble(shift(q,w.R,-k*radius*.66),radius*(.69+.49*r()),r()*2,.86);
       }
       if(z%12===9){
         const q=pos(w,k*(2.82+.74*r()),5.33+.21*sin(rd.time+z),1.13);
         rd.bubble(q,1.35+.61*r(),z,1);
       }
       for(let j=0;j<9;j++){
         const v=(rd.time*.27+r())%1;
         const pt=pos(w,k*(.75+r()*3.71),.4+v*6,r()*8-4);
         rd.haloAt(pt,.077+.27*r(),j%3?WHITE:[1,.799,.725],.88*sin(v*PI),1,v);
         if(j%3===0)rd.bubble(pt,.06+.19*r(),j,.729);
       }
     }
   }
   // Iridescent arches make a second passage beyond the heart.
   for(const z of [548,569,591]){
     if(z<lo||z>hi)continue;
     const w=frame(z),r=rng(z*79);
     for(let i=0;i<=13;i++){
       const a=PI*(i/13),q=pos(w,3.32*cos(a),.34+4.24*sin(a),r()*.24);
       rd.bubble(q,.612+.334*r(),i*.48,smooth(-3,1,z-s));
       rd.haloAt(shift(q,w.U,.48),.42,[1,.783,.887],.56,1,.51);
     }
   }
   for(const lip of B.falls){
     if(lip<lo-21||lip>hi)continue;
     for(const z of [lip-6,lip+15]){
       const w=frame(z),r=rng(z*59);
       for(let j=0;j<57;j++){
         const x=(j/56-.5)*7.52,p=(rd.time*.93+r())%1;
         const h=(z>lip?.68:.29)*4*p*(1-p);
         const pt=pos(w,x,h,p*1.7+r());
         rd.haloAt(pt,.14+.21*r(),WHITE,.96*sin(PI*p),1,p);
         rd.bubble(pt,.04+r()*.15,j,1-p);
         if(j%2===0)rd.sphere(pos(w,x,.055,r()),.07+r()*.116,WHITE,2,0);
       }
     }
   }
 }
 function couplings(rd,lo,hi){
   // Fine, paired polished hoops catch light on the clear outer wall.
   for(let s=634;s<1095;s+=14){
     if(s<lo||s>hi)continue;
     const w=frame(s),C=pos(w,0,1.85),{R,U,F}=w;
     for(const k of [-1,1]){
       const a=shift(C,F,.185*k);
       rd.line.put(a,mul(R,4.37),mul(U,4.37),mul(F,.96),[.54,.62,.88],0);
     }
     for(let i=0;i<6;i++){
       const ang=TAU*(i+.5)/6,dir=turn(R,U,ang),q=shift(C,dir,4.13);
       if(sin(ang)<-.39)continue;
       if(rd.visible(q,.48)){
         rd.sphere(q,.066,WHITE,1,0);
         rd.haloAt(shift(q,dir,-.09),.46,i%2?ICE:[1,.59,.88],.62,5);
       }
     }
   }
 }
 function finish(rd){
   const g=rd.g,s=B.DOOR,w=frame(s),{R,U,F}=w,C=pos(w,0,2.08);
   const open=B.aperture(g.s),age=rd.time;
   // Both half-panes retract inside a deep annular brass housing. The
   // opening in the centre is empty geometry, so the water and button
   // line are visible right through it and the camera can follow Pip in.
   const at=(x,y,z)=>pos(w,x,y+2.08,z);
   const bezel=(batch,r,z,depth,c,kind=0)=>{
     batch.put(at(0,0,z),mul(R,r),mul(U,r),mul(F,depth),c,kind);
   };
   rd.port.put(C,mul(R,3.16),mul(U,3.16),F,WHITE,15,open);
   rd.port.put(at(0,0,.37),mul(R,6.2),mul(U,6.2),F,WHITE,16,open);
   rd.port.put(at(0,0,17.6),mul(R,8.6),mul(U,8.6),F,WHITE,17,open);
   bezel(rd.rim,3.62,.19,3.7,[.84,.374,.056]);
   bezel(rd.line,4.04,-.12,3.4,[1,.63,.136]);
   bezel(rd.line,3.90,-.26,2.6,[1,.61,.107]);
   bezel(rd.line,3.26,-.306,2.8,[1,.62,.125]);
   bezel(rd.line,3.136,-.305,2.25,[1,.59,.086],0);
   bezel(rd.line,3.05,.013,2.18,[1,.734,.32],open>.83?1:0);
   const lit=smooth(0,.51,open);
   for(let j=0;j<26;j++){
     const a=(j*TAU/26)+PI*.5,dir=turn(R,U,a);
     if(sin(a)<-.54||j===0)continue;
     const p=shift(shift(C,dir,3.614),F,-.31);
     const amp=.79+.15*sin(2*age+j)+.25*lit;
     rd.sphere(shift(p,F,.072),.238,[.82,.341,.049],0,1);
     rd.sphere(p,.164,[1,.66,.07],1,1);
     const glow=shift(p,F,-.222);
     rd.haloAt(glow,1.03,LAMP,.57*amp,5);
     rd.haloAt(glow,.447,[1,.748,.167],.76*amp);
     rd.haloAt(glow,.244,[1,.95,.65],.94,5);
   }
   // Raised five-point finial, enamelled border and lit centre.
   const star=at(0,3.74,-.66);
   for(const [r,d,c,kind] of [[.816,0,[1,.48,.04],0],[.731,-.10,[1,.67,.038],1],[.57,-.20,[1,.914,.36],1]]){
     rd.spark.put(shift(star,F,d),mul(R,r),mul(U,r),mul(F,.087),c,kind);
   }
   const pulse=smooth(0,.14,open)*(1-smooth(.14,.45,open));
   const jewel=shift(star,F,-.25);
   rd.haloAt(jewel,1.08+.826*pulse,[1,.53,.027],.76,5);
   rd.haloAt(jewel,1.314+1.41*pulse,[1,.76,.28],.45+.3*pulse,1,.062);
   rd.haloAt(jewel,2.4,[1,.432,.058],.34+.19*pulse);
   if(open>0){
     // Warm rays spread across the water from the widening slit.
     const energy=smooth(0,.09,open);
     const center=at(0,.33,-.48);
     rd.haloAt(center,.233+3.14*open,[1,.368,.018],.235*energy,0,0,4.1);
     rd.haloAt(center,.12+3.72*open,[1,.701,.26],.214*energy,5,0,3.46);
     for(const side of [-1,1]){
       const x=3.14*open*side;
       const p=at(x,0,-.07);
       const h=3.13*sqrt(max(0,1-open*open));
       if(h>.04){
         rd.glowLine(p,mul(U,h),.34,[1,.713,.14],.81*energy);
         rd.glowLine(p,mul(U,h),.063,[1,.953,.56],.96*energy);
       }
     }
     for(let j=0;j<19;j++){
       const f=hash(14*j+19),q=f*2-1;
       const a=at(.85*q,2.9,-.52);
       const b=at((2.1+.56*hash(j))*q*open,-1.69,-.74-3.8*hash(j*7+274));
       const strength=(.077+.061*sin(age*1.23+161*j))*open;
       rd.glowLine(blend(a,b,.5),mul(sub(b,a),.68),.09+.33*hash(j+292),[1,.633,.168],strength);
     }
     for(let j=0;j<143;j++){
       const p=(hash(503+j*11)+age*(.147+.14*hash(j*9+27)))%1;
       const rad=(.24+2.78*sqrt(hash(j*7+41)))*(1+p*.4);
       const ang=TAU*hash(j*11+78)+p*.46;
       const pt=at(cos(ang)*rad*open,sin(ang)*rad+1.1*p-.45,2.6-8.8*p);
       const m=.05+.20*hash(j*3)**3;
       const amount=sin(p*PI)*energy;
       rd.haloAt(pt,m,[1,.92,.509],amount,1,.17+.66*p);
       if(j%4===0)rd.haloAt(pt,3.9*m,[1,.67,.11],amount*.38,5);
     }
   }
 }
 function furnish(rd){
   const g=rd.g,s=g.s,lo=s-(g.orbit>0?70:5),hi=min(FINISH,s+72);
   const j0=floor((lo-OFFSET)/SPACING);
   for(let i=j0;i<ceil((hi-OFFSET)/SPACING)+1;i++){
     const p=i*SPACING+OFFSET,d=abs(p-s),stage=p<=B.CAVERN+.05?0:B.roomAt(p);
     if(p>FINISH-5)break;
     if(stage===1||stage===2)continue;
     if(p>lo&&p<hi&&i!==-1&&(stage===0||p<B.DOOR-21))marquee(rd,frame(p),d,i);
     if(d>53||i===-1)continue;
     let k=i%2?-1:1;
     if(stage===0){
       if(i%3===0){perfume(rd,p-5.45,-1,i,1);windowLight(rd,p-3.64,1,i)}
       if(i%3===2)windowLight(rd,p-6.26,-1,i);
     }else{
       if(p<B.DOOR-22){
         if(i%3===0&&p<1162)perfume(rd,p-5.25,-1,i,1);
         sign(rd,frame(p-4.3),k>0?.74:2.4,.851,i%2?ICE:PINK,k*.09);
         sign(rd,frame(p-6.0),k<0?.57:2.64,.662,[1,.47,.028],-k*.11);
       }
       continue;
     }
     const palette=[PINK,ICE,LEMON];
     let flag=abs(i);
     const long=flag%3===0;
     const a=flag===0?1.713:1.55+.4*sin(2.016*i+.32);
     sign(rd,frame(p-3.73),a,long?.69:.629,palette[(flag+2)%3],.17*k,long);
     sign(rd,frame(p-2.77),k>0?.64:2.49,.918,palette[flag%3],k*.132);
     if(!long)sign(rd,frame(p-7.63),k>0?2.838:.36,.625,palette[(flag+1)%3],-.235*k);
   }
   if(hi>starts[1]&&lo<starts[2])cavern(rd,lo,min(hi,s+52));
   if(hi>starts[2]&&lo<starts[3])couplings(rd,lo,hi);
   hem(rd,lo,min(hi,s+55,B.DOOR-1));bubbles(rd,lo,min(hi,s+44,B.DOOR-.5));
   if(s>FINISH-72)finish(rd);
 }
 Object.assign(B,{furnish,marquee});
})(BW);
