'use strict';
// A short playable-to-cinematic handoff. The seat, soles, arms, hat and
// pom-pom have separate volumes textured in the original artwork's UVs.
((B)=>{
 const {Mesh,Geometry,Program,clamp,mix,smooth,TAU,PI}=B;
 const {sin,cos,sqrt,pow,hypot,abs}=Math;
 const TOUCH=.74,RETURN=1.66,LIFT=1.88;
 // World centres are measured on the reference plane. Calibrate each
 // projected surface there before applying perspective and animation.
 function volume(mesh,outline,centre,front,depth,fuzz=0){
   const loop=[],n=outline.length/2;
   const rand=B.rng(3211+Math.floor(centre[0]*129+front));
   const value=(k,j)=>outline[(k+n)%n*2+j];
   for(let k=0;k<n;k++)for(let i=0;i<7;i++){
     const t=i/7;
     loop.push([0,1].map(j=>{
       const a=value(k-1,j),b=value(k,j),c=value(k+1,j),d=value(k+2,j);
       return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));
     }));
   }
   mesh.grid(loop.length,24,(m,u,v,i)=>{
     const q=loop[i%loop.length],angle=PI*v;
     const amount=sin(angle);
     const dx=q[0]-centre[0],dy=q[1]-centre[1];
     const z=front-depth*cos(angle);
     const len=hypot(dx,dy)||1;
     const tuft=fuzz*(rand()-.54)*amount**8;
     const x=centre[0]+dx*(amount+tuft/len),y=centre[1]+dy*(amount+tuft/len);
     m.vertex([x,y,z],[amount*dx/len,amount*dy/len,-cos(angle)],centre[0]+dx*amount,centre[1]+dy*amount);
   });
 }
 function toyMesh(asleep){
   const m=new Mesh();
   const part=(...a)=>volume(m,...a);
   if(!asleep){
     // From the first reference pose, feet nearer the lens than the seat.
     part([170,445,202,391,325,374,392,422,407,512,382,572,348,605,295,613,231,605,194,588,165,541],[287,501],8,112,3.05);
     part([154,457,161,413,193,364,233,331,288,328,338,352,384,398,399,437,368,422,309,418,227,436,167,474],[270,393],1,106,1.45);
     part([179,337,169,303,187,264,225,242,265,241,303,268,316,305,303,332,264,349,217,352],[239,294],3,66,9.6);
     part([197,493,169,476,135,479,114,504,125,526,158,538,192,527],[157,507],-13,49,2.14);
     part([381,473,412,452,440,456,451,474,443,492,397,510],[418,478],-18,38,2.11);
     part([203,574,219,554,250,549,275,571,281,604,269,627,245,632,215,617,202,596],[241,591],-96,45,1.73);
     part([337,567,363,538,393,535,409,553,409,585,392,609,363,621,340,606],[374,578],-98,43,1.6);
   }else{
     // The still pose is a separate rest mesh with embroidered closed eyes.
     part([127,467,196,416,257,404,319,435,352,513,316,563,283,591,188,589,122,561,101,508],[239,508],2,112,3.11);
     part([204,411,237,378,287,359,343,359,413,390,439,427,420,481,380,530,356,537,329,509,297,473,247,435],[330,416],0,91,2.6);
     part([365,370,391,348,432,345,473,363,490,405,474,451,435,475,421,427,393,399],[436,396],13,65,8.4);
     part([115,484,139,449,166,446,185,465,172,503,144,521,119,515],[148,485],-66,38,3.76);
     part([274,579,295,560,317,562,329,584,319,612,298,621,271,605],[299,589],-72,38,2.4);
     part([63,527,85,499,117,495,143,523,134,564,110,587,73,578],[99,543],-68,41,2.21);
     part([117,555,144,529,176,520,206,537,218,574,193,601,165,610,131,599],[169,568],-102,48,2.28);
   }
   return m;
 }
 function liftMesh(){
   const m=new Mesh();
   // The wicker bowl and its tucked blanket move rigidly together. The
   // two handles meet the hands at their own depth, behind the front rim.
   volume(m,[84,553,101,529,139,518,188,509,231,503,301,498,351,509,388,519,408,526,424,552,418,586,405,651,391,713,376,739,333,755,268,766,198,764,151,749,132,726,119,686,110,641,99,598],[251,615],0,137,1.4);
   volume(m,[90,503,99,491,112,492,120,516,119,537,112,553,94,555],[109,523],10,23);
   volume(m,[391,510,401,485,412,482,420,504,419,544,400,555],[410,526],10,23);
   volume(m,[168,535,192,518,213,500,231,496,254,479,285,471,306,473,333,469,355,475,367,492,365,517,338,548,303,564,235,564,192,560],[271,523],-42,51,1.7);
   return m;
 }
 function sleeve(left){
   const m=new Mesh();
   if(left)volume(m,[166,350,191,347,201,367,194,402,179,430,159,463,138,482,125,490,116,499,92,502,89,515,80,519,73,509,75,493,86,476,89,451,106,437,125,415,143,393],[131,438],6,30,.65);
   else volume(m,[312,355,330,361,346,382,367,405,395,426,414,440,425,461,439,482,438,504,429,514,423,509,417,491,398,489,391,500,381,480,364,476,347,460,320,427,312,407],[374,429],6,30,.65);
   return m;
 }
 const stageV=`
 uniform float uPart;
 uniform vec3 uView,uPlace,uPose,uMove;
 out vec2 uv;
 out vec3 nn;
 out float rim;
 mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
 void main(){
   vec2 px=max(uSize.x/512.,uSize.y/1024.)*vec2(2.,-2.)/uSize;
   vec2 ref=vec2(256.,512.);
   if(uPart<.5){
     uv=ref+V.xy/(px*uView.x)+uView.yz;
     nn=vec3(0.,0.,-1.);rim=0.;
     gl_Position=vec4(V.xy,.944,1.);
     return;
   }
   int part=int(uPart+.5);
   bool toy=part<=2;
   vec2 pivot=part==1?vec2(283.,496.):part==2?vec2(254.,505.):vec2(257.,586.);
   float lens=1260.;
   vec3 p=vec3((V.xy-pivot)*(1.+V.z/lens),V.z);
   vec3 n=N;
   if(toy){
     p.xz=rot(uPose.y)*p.xz;n.xz=rot(uPose.y)*n.xz;
     p.yz=rot(uPose.x)*p.yz;n.yz=rot(uPose.x)*n.yz;
     p.xy=rot(uPose.z)*p.xy;n.xy=rot(uPose.z)*n.xy;
   }else if(part==3){
     // Camera-facing at rest, with a little pitch as the handles tighten.
     p.yz=rot(.026*uMove.y)*p.yz;
     p.y+=uMove.y*59.;
   }else{
     float w=smoothstep(360.,464.,V.y);
     p.y+=uMove.y*59.*w;
     p.x+=(part==4?1.:-1.)*6.*sin(w*PI)*uMove.y;
     p.z-=w*(12.+14.*uMove.y);
   }
   float d=1.+p.z/lens;
   vec2 xy=uPlace.xy-ref-uView.yz;
   vec2 clip=px*uView.x*(p.xy*uPlace.z+xy*d);
   gl_Position=vec4(clip,p.z*.0025*d,d);
   uv=UV;nn=n;rim=1.-abs(n.z);
 }
 `;
 const stageF=`
 uniform float uPart;
 uniform vec3 uView,uPlace,uPose,uMove;
 in vec2 uv;
 in vec3 nn;
 in float rim;
 out vec4 outputColor;
 vec3 samplePanel(float k,vec2 q){
   return texture(tReturn,(vec2(512.*k,0.)+clamp(q,vec2(1.),vec2(511.,1023.)))/vec2(1536.,1024.)).rgb;
 }
 void main(){
   int part=int(uPart+.5);
   vec3 color;
   if(part==0&&uMove.z<.5){
     vec2 q=uv/vec2(512.,1024.);
     vec2 pos=(uv-vec2(225.,562.))/vec2(164.,49.);
     float contact=exp(-dot(pos,pos));
     float glow=smoothstep(.10,.74,uMove.x);
     // The towels absorb the landing, with a contact shadow that
     // contracts as the seated toy approaches the surface.
     color=texture(tNest,q).rgb;
     color*=1.-(.11+.53*pow(glow,3.))*contact;
     if(uMove.x>.739){
       vec2 arm=(uv-vec2(288.,591.))/vec2(40.,13.);
       vec2 paw=(uv-vec2(161.,576.))/vec2(95.,16.);
       color*=1.-.36*exp(-dot(arm,arm))-.33*exp(-dot(paw,paw));
     }
     color+=vec3(.061,.024,.003)*(1.-glow)*sat(1.-length(q-.5));
   }else if(part==0){
     color=samplePanel(2.,uv);
     // Recess behind the moving hands and bowl. Continue the knit of
     // each sleeve and the star jumper under the foreground geometry.
     float x=uv.x,y=uv.y;
     float c=254.-3.*smoothstep(375.,509.,y);
     float side=abs(x-c);
     float sleeve=smoothstep(349.,380.,y)*smoothstep(44.,57.,side);
     float hem=smoothstep(444.,461.,y);
     float mask=max(sleeve,hem)*(1.-smoothstep(588.,621.,y));
     float waist=smoothstep(392.,503.,y);
     float halfWidth=57.+21.*waist;
     float body=1.-smoothstep(halfWidth-2.,halfWidth+1.,side);
     float sy=y-1.82*max(0.,y-459.);
     float sx=254.+(x-c)*(51.+6.*waist)/halfWidth;
     vec3 cloth=samplePanel(2.,vec2(sx,sy));
     float falloff=.74+.26*(1.-smoothstep(.74,1.,side/halfWidth));
     cloth*=falloff;
     float rx=x<256.?56.+(x-131.)*.17:464.+(x-358.)*.177;
     vec3 room=textureLod(tReturn,(vec2(1024.+rx,y))/vec2(1536.,1024.),2.3).rgb;
     vec3 under=mix(room,cloth,body);
     float outline=mix(111.,192.,smoothstep(340.,455.,y));
     float edge=1.-smoothstep(outline-3.,outline+6.,side);
     color=mix(color,under,mask*edge);
   }else{
     float panel=part==1?0.:part==2?1.:2.;
     color=samplePanel(panel,uv);
     vec3 n=normalize(nn);
     float warm=sat(dot(n,normalize(vec3(-.69,-.36,-.58))));
     float edge=pow(sat(rim),2.1);
     float fuzz=texture(tKnit,uv*.048).r;
     if(part<=2){
       color*=.965+.048*warm+.034*(fuzz-.5);
       color+=vec3(.197,.134,.056)*edge*(.36+.66*warm);
     }
     if(part==3)color*=1.-.041*uMove.y+.046*warm;
   }
   outputColor=vec4(color,1.);
 }
 `;
 class Arrival {
   constructor(gl){
     this.gl=gl;
     this.stage=new Program(gl,stageV,stageF);
     this.geo=[B.rectangle(),toyMesh(false),toyMesh(true),liftMesh(),sleeve(true),sleeve(false)].map(m=>new Geometry(gl,m));
   }
   draw(t,mode){
     const gl=this.gl;
     gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.depthMask(true);
     gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
     const fall=clamp(t/TOUCH),lift=1-smooth(LIFT,LIFT+1.02,t),wide=mode===2;
     // Ease the basket in the girl's hands but keep the lens moving
     // through her entrance and the last beat of the lift.
     const pull=clamp((t-RETURN)/1.55);
     const zoom=wide?1.096-.059*pull:1.006+.033*t;
     const travel=wide?21*lift-7+11*(.5-pull):-23*(1-fall)+12*clamp(t/RETURN);
     const pan=wide?8*(pull-.5):0;
     const p=this.stage.use().vec('uView',[zoom,pan,travel]).vec('uMove',[t,lift,wide?1:0]);
     const draw=(part,x=0,y=0,k=1,pitch=0,yaw=0,tilt=0)=>{
       p.val('uPart',part).vec('uPlace',[x,y,k]).vec('uPose',[pitch,yaw,tilt]);
       this.geo[part].draw();
     };
     draw(0);
     if(!wide){
       if(!mode){
         const height=1-fall*fall;
         draw(1,254-23*height,448-467*height,.897-.136*height,.106*height,-.32*height,.083*height);
       }else{
         draw(2,242,484,.902);
       }
     }else{
       draw(4,257,586);draw(5,257,586);draw(3,257,586);
     }
   }
 }
 // The ending is painted in a frame of its own, with depth and soft edges, on the ride's canvas.
 const COPY=['#version 300 es\nout vec2 q;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);q=p;gl_Position=vec4(p*2.-1.,0.,1.);}','#version 300 es\nprecision mediump float;uniform sampler2D P;in vec2 q;out vec4 o;void main(){o=vec4(texture(P,q).rgb,1.);}'];
 Object.assign(B.Painter.prototype,{
   stage(){
     const gl=this.gl,w=this.width,h=this.height;let s=this.show;
     if(!s){
       const a=this.art,pic=(unit,image,wrap)=>[unit,B.setTexture(gl,unit,image,0,wrap)];
       s=this.show={gl,pics:[pic(0,a.yarn,true),pic(1,a.return),pic(2,a.nest)],soft:gl.createFramebuffer(),flat:gl.createFramebuffer(),ink:gl.createRenderbuffer(),deep:gl.createRenderbuffer(),copy:this.program('copy',...COPY)};
     }
     if(s.w!==w||s.h!==h){
       s.w=w;s.h=h;const n=Math.min(4,gl.getParameter(gl.MAX_SAMPLES));
       gl.bindRenderbuffer(gl.RENDERBUFFER,s.ink);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,gl.RGBA8,w,h);
       gl.bindRenderbuffer(gl.RENDERBUFFER,s.deep);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,gl.DEPTH_COMPONENT24,w,h);gl.bindRenderbuffer(gl.RENDERBUFFER,null);
       gl.bindFramebuffer(gl.FRAMEBUFFER,s.soft);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,s.ink);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,s.deep);
       if(s.page)gl.deleteTexture(s.page);s.page=this.texture(8,{mips:false});gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,w,h);
       gl.bindFramebuffer(gl.FRAMEBUFFER,s.flat);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,s.page,0);
     }
     for(const [unit,t] of s.pics){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t)}
     gl.bindFramebuffer(gl.FRAMEBUFFER,s.soft);gl.viewport(0,0,w,h);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.clearColor(.953,.652,.854,1);
     return s;
   },
   present(){
     const gl=this.gl,s=this.show,w=s.w,h=s.h;
     gl.bindFramebuffer(gl.READ_FRAMEBUFFER,s.soft);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,s.flat);gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST);
     gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER,[gl.COLOR_ATTACHMENT0,gl.DEPTH_ATTACHMENT]);
     gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
     gl.useProgram(s.copy.p);gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,s.page);gl.uniform1i(s.copy.u.P,8);
     gl.bindVertexArray(this.empty);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(null);
   }});
 B.drawLanding=(app,t)=>{
    const rd=app.paint.stage();
    if(!rd.arrival)rd.arrival=new Arrival(rd.gl);
    if(t===undefined){rd.gl.bindFramebuffer(rd.gl.FRAMEBUFFER,null);return}   // only getting ready
    rd.arrival.draw(t,t<TOUCH?0:t<RETURN?1:2);
    app.paint.present();
 };
 Object.assign(B,{TOUCH,RETURN,LIFT});
})(BW);
