'use strict';
((B)=>{
 const {sphere,lathe,torus,rectangle,star,Program,Batch,mul,shift,sum,cross,sub,norm,add,turn,X,Y,Z,O,PI,TAU,clamp}=B;
 const {abs,sin,cos,sqrt,exp,min,max}=Math;
 const WHITE=[1,1,1],GOLD=[1,.575,.092],MINT=[.43,.91,.817],
   LEMON=[1,.59,.014],PINK=[1,.044,.52],ICE=[.018,.975,1.],VIOLET=[.48,.16,1];
 class Paint {
   constructor(canvas,art){
     this.canvas=canvas;
     const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:true,depth:true,stencil:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
     if(!gl)throw Error('This ride needs WebGL 2. Please update Android System WebView or open the game in Chrome.');
     gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);
     gl.depthFunc(gl.LEQUAL);gl.clearColor(.953,.652,.854,1);
     B.setTexture(gl,0,art.yarn,0,true);B.setTexture(gl,1,art.ripples,0,true);
     B.setTexture(gl,2,art.plush);B.setTexture(gl,3,art.basket||art.cover);B.setTexture(gl,4,art.door);B.setTexture(gl,5,art.smile);
     B.setTexture(gl,6,art.return||art.cover);B.setTexture(gl,7,art.nest||art.basket);
     this.material=new Program(gl,B.solidV,B.solidF);
     this.glass=new Program(gl,B.solidV,B.bubbleF);
     this.halo=new Program(gl,B.fxV,B.fxF);
     this.channel=new B.Channel(gl);
     this.batches=[];
     const make=(m,n)=>{let b=new Batch(gl,m,n);this.batches.push(b);return b};
     this.ball=make(sphere(16,11),96);this.dot=make(sphere(9,6),256);
     this.small=make(sphere(7,4),640);this.arc=make(torus(63,12,.084,-.213,PI+.213,.716));
     this.arcLip=make(torus(60,6,.010,-.213,PI+.213));
     this.ring=make(torus(88,18,.114));
     this.rim=make(torus(40,10,.12));
     this.line=make(torus(52,7,.029));
     this.spark=make(star());
     this.cylinder=make(lathe([[0,-1],[.94,-1],[.992,-.963],[1,-.90],[1,.9],[.995,.969],[.94,1],[0,1]],28));
     this.rod=make(lathe([[1,-1],[1,1]],7),256);
     this.prize=make(lathe([[0,-.27],[.843,-.27],[.962,-.236],[1,-.155],[1,.094],[.984,.17],[.93,.228],[.86,.228],[.804,.16],[.782,.092],[.724,.085],[.0,.085]],36),32);
     this.port=make(rectangle());this.wave=make(B.surfMesh());
     this.soap=new Batch(gl,sphere(14,10),224);
     this.orbs=new Batch(gl,sphere(32,22),32);
     this.glows=new Batch(gl,rectangle(),1536);
     this.toy=new B.Toy(gl);
   }
   size(w,h){
     if(w===this.canvas.width&&h===this.canvas.height)return;
     this.canvas.width=w;this.canvas.height=h;this.gl.viewport(0,0,w,h);
   }
   beam(a,b,r,col,k=0){
     let d=sub(b,a),y=norm(d),x=norm(cross(abs(y[0])>.85?Y:X,y)),z=cross(x,y);
     this.rod.put(mul(add(a,b),.5),mul(x,r),mul(d,.5),mul(z,r),col,k);
   }
   sphere(c,r,col,kind=2,detail=0,seed=0,alpha=1){
     let t=detail===-1?this.small:detail===0?this.dot:detail===1?this.ball:detail===2?this.soap:this.orbs;
     t.put(c,[r,0,0],[0,r,0],[0,0,r],col,kind,seed,0,alpha);
   }
   visible(c,size=.2){
     let q=sub(c,this.cam.C),z=B.dot(q,this.cam.F)+size;
     if(z<.16)return false;
     return abs(B.dot(q,this.cam.R))<size+z*this.cam.aspect/this.cam.focal&&abs(B.dot(q,this.cam.U))<size+z/this.cam.focal;
   }
   haloAt(c,r,col,alpha=1,style=0,rot=0,ry=r){
     const cam=this.cam;
     if(alpha<=.001||!this.visible(c,max(r,ry)))return;
     let R=rot?turn(cam.R,cam.U,rot):cam.R,U=rot?turn(cam.U,cam.R,-rot):cam.U;
     this.glows.put(c,mul(R,r),mul(U,ry),Z,col,style,0,0,alpha);
   }
   glowLine(c,d,r,col,alpha=1){
     const f=norm(d),u=norm(cross(f,sub(c,this.cam.C)));
     this.glows.put(c,d,mul(u,r),Z,col,4,0,0,alpha);
   }
   bubble(c,r,seed,al=1,soapy=false){
     if(!this.visible(c,r))return;
     this.sphere(c,r,soapy?[1,.36,.76]:WHITE,soapy?1:0,r>.35?3:2,seed,al);
   }
   draw(g,time,ratio){
     const gl=this.gl;
     this.g=g;this.time=time;
     this.cam=B.camera(g,ratio||gl.drawingBufferWidth/gl.drawingBufferHeight);
     gl.depthMask(true);gl.disable(gl.BLEND);
     if(g.s>539&&g.s<1112)gl.clearColor(.32,.27,.44,1);
     else gl.clearColor(.953,.652,.854,1);
     gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
     this.channel.draw(this);
     B.furnish(this);B.prizes(this);
     if(B.effects)B.effects(this);
     this.material.use(this);for(let m of this.batches)m.draw();
     this.toy.draw(this);
     gl.depthMask(false);gl.enable(gl.BLEND);
     gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
     this.channel.drawGlass(this);
     if(this.wakes)this.wakes.draw(this);
     this.glass.use(this);this.soap.draw();this.orbs.draw();
     gl.blendFunc(gl.SRC_ALPHA,gl.ONE);
     this.halo.use(this);this.glows.draw();
     if(B.wind)B.wind(this);
     gl.depthMask(true);gl.disable(gl.BLEND);
   }
 }
 Object.assign(B,{Paint,WHITE,GOLD,MINT,LEMON,PINK,ICE,VIOLET});
})(BW);
