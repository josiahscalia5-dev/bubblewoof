'use strict';
((B)=>{
 const {TAU,PI,smooth,clamp,mix,LIMIT}=B;
 const {sin,cos,min,max,abs,floor,ceil,exp}=Math;
 const ink='#421138',cream='#ffefcb',gold='#ffd275',white='#fffdf4';
 const font='Pillow, "Arial Rounded MT Bold", system-ui,sans-serif';
 const stops=(g,a)=>{a.forEach((k,i)=>g.addColorStop(i/(a.length-1),k));return g};
 const gradient=(c,x,y,x2,y2,colors)=>stops(c.createLinearGradient(x,y,x2,y2),colors);
 const shine=(c,x,y,w,h)=>gradient(c,x-w*.41,y-h*.43,x+w*.48,y+h*.76,['#ffda72','#fffcc4','#ffb72c','#ba4c0c','#ffb72d','#ffef93','#b54d0c']);
 const dark=(c,x,y,w,h)=>gradient(c,x,y-h*.48,x,y+h*.63,['#79264c','#4a1439','#260c32']);
 const clockText=t=>{const n=Math.max(0,Math.ceil(t-.00001));return Math.floor(n/60)+':'+String(n%60).padStart(2,'0')};
 function circle(c,x,y,r,fill,edge,line=1) {
   if(r<=0)return;
   c.beginPath();c.arc(x,y,r,0,TAU);
   if(fill){c.fillStyle=fill;c.fill()}
   if(edge){c.lineWidth=line;c.strokeStyle=edge;c.stroke()}
 }
 function rect(c,x,y,w,h,r,fill,edge,line=1){
   const a=x-w/2,b=y-h/2;
   r=min(r,h/2,w/2);
   c.beginPath();c.moveTo(a+r,b);c.arcTo(a+w,b,a+w,b+h,r);c.arcTo(a+w,b+h,a,b+h,r);
   c.arcTo(a,b+h,a,b,r);c.arcTo(a,b,a+w,b,r);c.closePath();
   if(fill){c.fillStyle=fill;c.fill()}
   if(edge){c.lineWidth=line;c.strokeStyle=edge;c.stroke()}
 }
 function text(c,x,y,str,size,color=white,edge=0,border='#4c1134'){
   c.font='900 '+size+'px '+font;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
   if(edge>0){c.strokeStyle=border;c.lineWidth=edge;c.strokeText(str,x,y)}
   c.fillStyle=color;c.fillText(str,x,y)
 }
 function shadow(c,blur=5,y=2,color='#25042b88'){c.shadowColor=color;c.shadowBlur=blur*c.getTransform().a;c.shadowOffsetY=y*c.getTransform().a}
 function clearShadow(c){c.shadowColor='transparent';c.shadowBlur=0;c.shadowOffsetY=0}
 function felt(c,x,y,w,h,r=h/2,col=dark(c,x,y,w,h)){
   shadow(c,4,2.7,'#22071fbf');
   rect(c,x,y+1.18,w,h,r,'#311126','#3e1234',1.5);clearShadow(c);
   rect(c,x,y,w,h,r,col,'#882f50',1.1);
   c.setLineDash([2.56,2.32]);c.lineCap='round';
   rect(c,x,y,w-6,h-6,r-2,null,'#ffdb9a',.9);c.setLineDash([]);
 }
 function coin(c,x,y,r,twist){
   c.save();c.translate(x,y);c.rotate(twist||0);c.scale(r/12,r/12);
   shadow(c,2,1.7);
   circle(c,0,.96,12,'#c56509','#762612',.88);clearShadow(c);
   circle(c,0,0,12,shine(c,0,0,15,19),'#ffdf59',.8);
   circle(c,0,0,9.55,gradient(c,0,-9,0,10,['#de6c04','#fff549','#faaf0a']),'#b3430b',.85);
   circle(c,0,.5,8.77,null,'#fff595',.79);
   for(let k of [-1,1])for(let j of [-1,1]){
     circle(c,2.92*k,2.9*j+.59,2.26,'#fff6a1');circle(c,2.92*k,2.90*j,2.02,'#73260b','#ad3c04',.44);
     circle(c,2.92*k,2.90*j-.49,1.41,'#491e11');
   }
   circle(c,-7.4,-7.84,1.14,'#ffffee');c.restore();
 }
 function dial(c,x,y,r,g){
   const fraction=clamp(g.time/(g.limit||LIMIT)),urgent=g.time<(g.limit?3.5:16);
   c.save();c.translate(x,y);c.scale(r/41,r/41);
   shadow(c,6,2.6,'#3d1128ac');circle(c,0,1.19,41,'#812c0d','#6b1d0d',1.2);clearShadow(c);
   circle(c,0,0,41,shine(c,0,0,62,69),'#ffd277',.82);
   circle(c,0,0,37.72,null,'#a43e0b',.7);
   circle(c,0,0,34.65,'#38102b','#ffdb76',1.13);
   for(let i=0;i<6;i++) {
     let x=37.81*sin(i*PI/3),y=-37.81*cos(i*PI/3);
     circle(c,x,y,1.94,'#a44c0f','#ffdb68',.61);circle(c,x-.24,y-.53,1.03,'#ffe99b');
   }
   const color=urgent?'#ff6687':'#34ffda';
   circle(c,0,0,31.34,dark(c,0,0,64,64),'#110c26',3.84);
   c.beginPath();c.arc(0,0,31.4,-PI/2,-PI/2+TAU*fraction);
   c.strokeStyle=color;c.lineWidth=2.86;c.lineCap='round';
   shadow(c,3,0,color);c.stroke();clearShadow(c);
   c.strokeStyle='#ffd39d';c.lineWidth=.66;
   for(let i=0;i<60;i++){
     const a=i*TAU/60,k=i%5===0?25.5:27;
     c.beginPath();c.moveTo(sin(a)*k,cos(a)*k);c.lineTo(sin(a)*28.23,cos(a)*28.23);c.stroke();
   }
   c.save();c.translate(0,-4.42);c.rotate(-.92+1.89*(1.-fraction));
   shadow(c,2,1);rect(c,0,-10.32,2.42,24,1.21,cream);clearShadow(c);
   circle(c,0,0,4.38,shine(c,0,0,7,7),'#8c440e',.61);circle(c,0,0,1.68,ink);c.restore();
   text(c,0,11.74,clockText(g.time),17.55,urgent?'#ffacb4':white,1.84);
   c.restore();
 }
 function hand(c,x,y,vertical,t){
   c.save();c.translate(x+(vertical?0:sin(t*5.8)*4),y+(vertical?sin(t*7.4)*2.6:0));
   c.rotate(vertical?0:-.28);
   c.beginPath();c.moveTo(-3.5,5.5);c.lineTo(-9,-.76);c.bezierCurveTo(-11,-4.1,-8.72,-5.7,-6.31,-3.4);c.lineTo(-4.18,-1.39);
   c.lineTo(-4.18,-10.25);c.bezierCurveTo(-4.16,-13.44,-.4,-13.4,-.34,-10.28);c.lineTo(-.27,-4.66);
   c.bezierCurveTo(1.32,-6.13,3,-4.95,3.21,-3.77);c.bezierCurveTo(5.18,-5.39,6.24,-2.96,6.33,-2.5);
   c.bezierCurveTo(8.96,-3.6,9.64,-.73,9.02,1.15);c.lineTo(6.16,7.64);c.lineTo(-1.21,7.64);c.closePath();
   c.fillStyle=white;c.fill();c.strokeStyle='#742049';c.lineWidth=.81;c.stroke();
   rect(c,2.22,7.82,10,3.34,1.62,'#ffd466');c.restore();
 }
 function hint(c,x,y,caption,alpha,up,t){
   if(alpha<=0)return;
   c.save();c.globalAlpha*=alpha;
   const w=up?(caption.length>12?194:153):175;
   felt(c,x,y,w,34);
   hand(c,x-w*.364,y+1,up,t);
   text(c,x+15,y+.95,caption,15.1,white);
   c.restore();
 }
 // One expanding fan of golden light, shared by the two sides of the door.
 // Its clock crosses zero exactly as the camera clears the jamb.
 function sunburst(c,w,h,p,opacity){
   if(opacity<=0)return;
   const x=w*.5,y=h*(.40+.055*p),r=Math.hypot(w*.5,h*.64);
   c.save();
   c.globalAlpha=opacity;
   const g=c.createRadialGradient(x,y,0,x,y,r*(1.025+.06*sin(p*8)));
   g.addColorStop(0,'#fffef4');g.addColorStop(.24,'#fffbc2');
   g.addColorStop(.51,'#ffce55');g.addColorStop(.78,'#fb8033');g.addColorStop(1,'#d7493b');
   c.fillStyle=g;c.fillRect(0,0,w,h);
   c.translate(x,y);
   const beam=c.createRadialGradient(0,0,0,0,0,r);
   beam.addColorStop(0,'#fffefd00');beam.addColorStop(.22,'#fffef0');beam.addColorStop(1,'#fff1a311');
   c.fillStyle=beam;
   for(let i=0;i<38;i++){
     const q=B.hash(533*i+79),a=TAU*(i+.35*q)/38+.13*p,b=(.012+.06*q)*(.81+.19*sin(8*p+i));
     c.globalAlpha=opacity*(.11+.43*q);
     c.beginPath();c.moveTo(0,0);
     c.lineTo(r*cos(a-b),r*sin(a-b));c.lineTo(r*cos(a+b),r*sin(a+b));c.closePath();c.fill();
   }
   c.fillStyle=white;
   for(let i=0;i<92;i++){
     const seed=B.hash(i*31+7),a=B.hash(i*71+2)*TAU+.20*p,k=(seed+(p+1)*(.44+.32*seed))%1;
     const d=(.075+k*k*.98)*r,f=sin(PI*k),l=(1.2+9*B.hash(53*i+8)**3)*f*(.75+.25*sin(15*p+7*i));
     c.globalAlpha=opacity*f;c.save();c.translate(cos(a)*d,sin(a)*d);c.rotate(.26*sin(i+3*p));
     c.beginPath();c.moveTo(0,-l);c.quadraticCurveTo(.09*l,-.09*l,.69*l,0);
     c.quadraticCurveTo(.09*l,.09*l,0,l);c.quadraticCurveTo(-.09*l,.09*l,-.69*l,0);
     c.quadraticCurveTo(-.09*l,-.09*l,0,-l);c.fill();c.restore();
   }
   c.restore();
 }
 // A sheet of bubbles flows past the camera on both sides of each seam.
 // Its position follows distance, so pausing also freezes the transition.
 function burst(c,g,W,H){
   const boundary=[B.CAVERN,B.starts[2],B.starts[3]].find(s=>Math.abs(s-g.s)<13);
   if(g.s>B.DOOR-2.5){
     const sun=smooth(B.DOOR-2.5,B.FINISH,g.s),whiteout=smooth(B.DOOR+.7,B.FINISH,g.s);
     c.save();c.globalAlpha=sun;
     B.glints(c,W,H,g.t,0,95,'#fff0a5');
     c.restore();
     B.flash(c,W*.5,H*.38,H*1.14,sun*.81,'#ffe391');
     sunburst(c,W,H,g.arrival-B.ARRIVAL,whiteout);
   }
   if(!boundary)return;
   const q=(g.s-boundary)/13,amount=1-smooth(.03,1,Math.abs(q));
   const tint=boundary===B.starts[3]?'#fff4ca':boundary===B.CAVERN?'#ffe6d3':'#cdfbff';
   if(boundary===B.CAVERN)B.flash(c,W*.49,H*.39,H*.89,amount*.62,'#ffdf9c');
   c.save();c.globalAlpha=.55*amount;
   c.fillStyle=tint;c.fillRect(0,0,W,H);
   for(let i=0;i<46;i++){
     const seed=B.hash(i*17+4),speed=.28+.31*seed;
     const x=W*(B.hash(41*i+11)*1.4-.2+.07*sin(q*5+i));
     const y=H*(B.hash(i*67+12)*1.36-.18-speed*q);
     const r=W*(.048+.27*seed*seed)*(.24+.86*amount);
     c.globalAlpha=amount*.89;
     const pearl=c.createRadialGradient(x,y,0,x,y,r);
     pearl.addColorStop(0,'#f2feff65');pearl.addColorStop(.62,'#97f7ff77');
     pearl.addColorStop(.85,i%2?'#a4daffbd':'#f8b8fadd');pearl.addColorStop(1,tint);
     circle(c,x,y,r,pearl,white,1.5);
     c.beginPath();c.arc(x,y,r*.79,3.53,4.54);
     c.lineCap='round';c.lineWidth=r*.092;c.strokeStyle=white;c.stroke();
     circle(c,x+r*.48,y+r*.56,r*.093,white);
   }
   c.restore();
 }
 function hud(c,g,W,H,inset){
   burst(c,g,W,H);
   // Leave the timer up for a player still racing the last seconds.
   const urgent=g.stage===3&&g.time<=B.ARRIVAL-g.arrival+1;
   c.save();c.globalAlpha=urgent?1:1-smooth(B.DOOR-3,B.DOOR+.02,g.s);
   const cx=W/2,y=inset.top+26;
   const x1=inset.left+14,x2=W-38-inset.right;
   const bump=g.t-g.lastButton;
   const w=g.score>99?90:80;
   c.save();
   felt(c,x1+w/2,y+4,w,37);
   coin(c,x1+22,y+4,11.61+3.29*exp(-9.41*bump),-.035+.41*exp(-8*bump));
   text(c,x1+40+(w-44)*.5,y+5.1,String(g.score),18.93,cream,1.3);
   dial(c,cx,inset.top+47-(urgent?0:124*smooth(B.DOOR-16,B.DOOR-11,g.s)),40.6,g);
   felt(c,x2,y+4,39,39);
   for(const k of [-1,1])rect(c,x2+k*4.35,y+4,4.72,16.44,2.28,cream);
   const next=g.waves.find(w=>w.s>g.s);
   const eta=next?(next.s-g.s)/g.speed:1000;
   const line=H-inset.bottom-41;
   hint(c,cx,line,'Swipe to swim!',smooth(.08,.39,g.t)*(1-smooth(2.66,3.03,g.t)),false,g.t);
   if(g.air<0&&g.perfect<2)hint(c,cx,line,'Swipe up!',smooth(1.91,1.43,eta)*smooth(.13,.41,eta),true,g.t);
   const sock=g.socks.find(s=>s.s>g.s);
   if(sock&&sock===g.socks[0]){
     const left=(sock.s-g.s)/g.speed;
     hint(c,cx,line,'Dodge the sock!',smooth(1.86,1.48,left)*smooth(.07,.38,left),false,g.t);
   }
   c.restore();c.restore();
 }
 function testHUD(el,rd){
   const c=el.getContext('2d');let w=el.width,h=el.height,k=w/400;
   c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,w,h);
   c.setTransform(k,0,0,k,0,0);
   if(!rd.g.orbit)hud(c,rd.g,400,h/k,{top:5,left:0,right:0,bottom:0});
 }
 Object.assign(B,{sunburst,ink,white,cream,clockText,stops,gradient,shine,dark,circle,rect,text,shadow,clearShadow,felt,coin,dial,hint,hud,testHUD});
})(BW);
