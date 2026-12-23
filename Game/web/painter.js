'use strict';
// The painter of the ride. It gets the ride (where he is, what happened) and draws the drum, the river and everything on it, anew for every picture.
((B)=>{
 const {PI,TAU,clamp,mix,smooth,hash}=B,{sin,cos,min,max,abs,floor,ceil,round,sqrt,hypot,exp,atan2}=Math,C=B.course;
 // where every small picture stands on its sheet: x,y,w,h. The laundry has the left half of the common sheet, the spray the right half.
 const LAUNDRY={yellow168:[4,4,300,248],yellow184:[310,4,300,256],pink232:[616,4,300,214],blue:[4,266,300,248],lilac:[310,266,300,248],mint:[616,266,290,248],rose:[4,520,290,248],sockp:[300,520,119,230],sockb:[425,520,137,230],
   socko:[568,520,158,210],sockr:[732,520,200,160],sockd:[4,774,190,156],stary:[200,774,169,170],starp:[375,774,160,152]};
 const SPRAY={glow:[0,0,128,128],spark:[132,0,128,128],bubble:[264,0,128,128],drop:[396,0,64,64],ripple:[464,0,128,128],mist:[596,0,128,128],star:[728,0,128,128],line:[860,0,128,32],shade:[860,40,128,88],
   cloud0:[4,136,220,130],cloud1:[232,136,220,130],cloud2:[460,136,220,130],cloud3:[688,136,220,130],cloud4:[4,274,220,130],cloud5:[232,274,220,130],crown0:[4,440,330,278],crown1:[340,440,330,278],crown2:[676,440,330,278],crown3:[4,724,330,278],stackA:[340,724,330,183],stackB:[676,724,330,215]};
 const PIC={};for(const k in LAUNDRY)PIC[k]=LAUNDRY[k];for(const k in SPRAY){const [x,y,w,h]=SPRAY[k];PIC[k]=[x+1024,y,w,h]}
 const COUNT=400,BACK=9;                   // the chip knows so many half metres of river at a time, and so many metres of them lie behind the lens
 const LENS=.80,SEAT=.73,AWAY=4.30,OVER=2.36,TALL=1.52;   // lens (heights of the screen), where he sits on the screen, how far the lens is behind and above him, height of his picture in metres
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],times=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],
   cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{const l=hypot(a[0],a[1],a[2])||1;return [a[0]/l,a[1]/l,a[2]/l]},blend=(a,b,k)=>[mix(a[0],b[0],k),mix(a[1],b[1],k),mix(a[2],b[2],k)];

 // ---- shapes ----
 const grid=(n,m,point)=>{const v=[],i=[];for(let y=0;y<=m;y++)for(let x=0;x<=n;x++){v.push(...point(x/n,y/m,x,y));if(x&&y){const k=y*(n+1)+x;i.push(k-n-2,k-n-1,k,k-n-2,k,k-1)}}return {v,i}};
 const join=(...p)=>{const v=[],i=[];let n=0;for(const {v:a,i:b,size} of p){for(const q of a)v.push(q);for(const q of b)i.push(q+n);n+=a.length/size}return {v,i}};
 // a line turned round the z axis: points [radius, z, normal out, normal z, mark]
 function lathe(line,n,part=1){const v=[],i=[],m=line.length;for(let a=0;a<=n;a++){const f=a/n*TAU*part,c=cos(f),s=sin(f);for(let k=0;k<m;k++){const [r,z,nr,nz,t]=line[k];v.push(c*r,s*r,z,c*nr,s*nr,nz,t,a/n);if(a&&k){const q=a*m+k;i.push(q-m-1,q-1,q,q-m-1,q,q-m)}}}return {v,i,size:8}}
 function coinMesh(){
   const e=[[0,.030,0,1,1],[.405,.030,0,1,1],[.405,.030,-.8,.6,2],[.425,.066,-.6,.8,2],[.455,.074,0,1,2],[.485,.062,.6,.8,2],[.5,.030,1,.1,2]];
   return lathe([...e,...e.slice().reverse().map(([r,z,a,b,t])=>[r,-z,a,-b,t])],40);
 }
 // a rolled towel, one metre stands for half its length: V.x -1..1. Round ends with the winding visible.
 function rollMesh(){
   const R=.44,line=[],n=22;for(let k=0;k<=n;k++)line.push(k/n);
   const v=[],i=[],A=30;
   const ring=(x,r,nx,nr,t)=>{for(let a=0;a<=A;a++){const f=a/A*TAU,wob=1+.035*sin(f*2+x*2.1)+.02*sin(f*5+x*5);v.push(x,cos(f)*r*wob,sin(f)*r*wob,nx,cos(f)*nr,sin(f)*nr,x,t<0?2:a/A)}};
   let rows=0;const row=(...q)=>{ring(...q);if(rows)for(let a=1;a<=A;a++){const k=rows*(A+1)+a;i.push(k-A-2,k-A-1,k,k-A-2,k,k-1)}rows++};
   row(-1.02,0,-1,.0,-1);row(-1.02,R*.62,-1,.12,-1);row(-1.0,R*.90,-.75,.66,-1);row(-1.0,R*.90,-.75,.66,0);row(-.965,R,-.2,.98,0);
   for(let k=0;k<=n;k++){const x=-.94+1.88*k/n;row(x,R*(1+.018*sin(x*9)),0,1,0)}
   row(.965,R,.2,.98,0);row(1.0,R*.90,.75,.66,0);row(1.0,R*.90,.75,.66,-1);row(1.02,R*.62,1,.12,-1);row(1.02,0,1,0,-1);
   return {v,i,size:8};
 }
 function puffyStar(R,r,deep,x,y,z,turn){           // a fat five pointed star that looks along -z
   const v=[],i=[],n=40;
   const edge=f=>{const k=((f/TAU*5)%1+1)%1,t=abs(k*2-1);return mix(r,R,Math.pow(t,1.35))};
   for(let q=0;q<=4;q++){const p=q/4,z1=-deep*sqrt(max(0,1-p*p*.98));for(let a=0;a<=n;a++){const f=a/n*TAU+turn,e=edge(a/n*TAU)*p;v.push(x+sin(f)*e,y+cos(f)*e,z+z1,sin(f)*p*.8,cos(f)*p*.8,-sqrt(max(.05,1-p*p*.64)),p,2);if(q&&a){const k=q*(n+1)+a;i.push(k-n-2,k-n-1,k,k-n-2,k,k-1)}}}
   return {v,i,size:8};
 }
 function hoopMesh(){
   const R=1.5,r=.105,t=grid(60,12,(a,b)=>{const f=a*TAU,g=b*TAU;return [cos(f)*(R+r*cos(g)),sin(f)*(R+r*cos(g)),r*sin(g)*1.25,cos(f)*cos(g),sin(f)*cos(g),sin(g),a,b]});t.size=8;
   const s=[];for(let k=0;k<9;k++){const f=PI/2+k/9*TAU,big=k===0?1.75:1;s.push(puffyStar(.27*big,.125*big,.11*big,cos(f)*R,sin(f)*R+(k===0?.12:0),-.05,0))}
   return join(t,...s);
 }
 // a steel ladle: water comes over its lip. x: towards the river, y: up, z: along
 function ladleMesh(){
   const L=1.0,W=.58,D=.66,o=[];
   const body=grid(36,10,(a,b)=>{const f=a*TAU,g=b*PI/2,c=cos(g),d=sin(g),tip=1+.16*max(0,cos(f));return [cos(f)*L*c*tip,-d*D+.10*cos(f)*c,sin(f)*W*c,cos(f)*c/L,-d/D,sin(f)*c/W,a,b*.5]});body.size=8;o.push(body);
   const lip=grid(36,6,(a,b)=>{const f=a*TAU,g=b*TAU,r=.055,tip=1+.16*max(0,cos(f));return [cos(f)*(L*tip+r*cos(g)),.10*cos(f)+r*sin(g),sin(f)*(W+r*cos(g)),cos(f)*cos(g),sin(g),sin(f)*cos(g),a,.6]});lip.size=8;o.push(lip);
   const water=grid(24,3,(a,b)=>{const f=a*TAU,tip=1+.16*max(0,cos(f));return [cos(f)*L*tip*b*.97,.10*cos(f)*b-.05,sin(f)*W*b*.97,0,1,0,a,2+b]});water.size=8;o.push(water);
   return join(...o);
 }
 // a rounded steel paddle with holes, standing out from the wall. x: from the wall inwards 0..1, y: thickness and bend, z: along -.5...5
 function paddleMesh(){
   const o=[];for(const side of [1,-1]){const p=grid(14,10,(a,b)=>{const z=b*2-1,x=a,w=x<.55?1:sqrt(max(0,1-((x-.55)/.45)**2)),q=z*w,edge=min(1,(1-abs(z))*4)*min(1,(1-a)*5),th=.07*sqrt(max(0,1-Math.pow(max(abs(z),a>.55?(a-.55)/.45:0),6)));
     return [x,.24*sin(x*PI*.55)*.7+side*th,q*.5,-.35*cos(x*PI*.55)*side*0,side,q*.22+z*(1-edge)*.7,x,b]});p.size=8;o.push(p)}
   return join(...o);
 }

 class Shape{                                       // corners the chip keeps; with places: drawn many times at once
   constructor(gl,sizes,{v,i},places=0){
     this.gl=gl;this.count=i.length;this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);
     const step=sizes.reduce((a,b)=>a+b)*4;gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);
     let o=0;sizes.forEach((n,k)=>{gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,n,gl.FLOAT,false,step,o);o+=n*4});
     if(places){this.data=new Float32Array(places*16);this.n=0;this.max=places;this.where=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.where);gl.bufferData(gl.ARRAY_BUFFER,this.data.byteLength,gl.DYNAMIC_DRAW);
       for(let k=0;k<4;k++){gl.enableVertexAttribArray(3+k);gl.vertexAttribPointer(3+k,4,gl.FLOAT,false,64,k*16);gl.vertexAttribDivisor(3+k,1)}}
     const big=v.length*4/step>65535;this.type=big?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT;
     gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,big?new Uint32Array(i):new Uint16Array(i),gl.STATIC_DRAW);gl.bindVertexArray(null);
   }
   put(p,a,b,c,s,q=0,z=0,w=0){if(this.n>=this.max)return;this.data.set([p[0],p[1],p[2],s,a[0],a[1],a[2],q,b[0],b[1],b[2],z,c[0],c[1],c[2],w],this.n++*16)}
   draw(){
     const gl=this.gl;gl.bindVertexArray(this.vao);
     if(!this.where){gl.drawElements(gl.TRIANGLES,this.count,this.type,0);return}
     if(!this.n)return;
     gl.bindBuffer(gl.ARRAY_BUFFER,this.where);gl.bufferSubData(gl.ARRAY_BUFFER,0,this.data,0,this.n*16);gl.drawElementsInstanced(gl.TRIANGLES,this.count,this.type,0,this.n);
   }
 }
 class Loose{                                        // corners that are new in every picture
   constructor(gl,sizes,corners){
     this.gl=gl;this.size=sizes.reduce((a,b)=>a+b);this.data=new Float32Array(corners*this.size);this.n=0;this.max=corners;this.index=new Uint16Array(corners*3);this.k=0;
     this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);this.vbo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.vbo);gl.bufferData(gl.ARRAY_BUFFER,this.data.byteLength,gl.DYNAMIC_DRAW);
     let o=0;sizes.forEach((n,k)=>{gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,n,gl.FLOAT,false,this.size*4,o);o+=n*4});
     this.ibo=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,this.ibo);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,this.index.byteLength,gl.DYNAMIC_DRAW);gl.bindVertexArray(null);
   }
   clear(){this.n=this.k=0}
   send(){const gl=this.gl;gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.vbo);gl.bufferSubData(gl.ARRAY_BUFFER,0,this.data,0,this.n*this.size);gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER,0,this.index,0,this.k)}
   draw(from=0,to=this.k){if(to>from){this.gl.bindVertexArray(this.vao);this.gl.drawElements(this.gl.TRIANGLES,to-from,this.gl.UNSIGNED_SHORT,from*2)}}
 }

 class Painter{
   constructor(canvas,art,{samples=4}={}){
     const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
     if(!gl)throw new Error('This phone needs WebGL 2 for the ride.');
     this.canvas=canvas;this.art=art;this.samples=samples;this.calm=false;
     this.deep=!!gl.getExtension('EXT_color_buffer_float')||!!gl.getExtension('EXT_color_buffer_half_float');this.floats=!!gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear');
     this.sharp=gl.getExtension('EXT_texture_filter_anisotropic');
     this.tools={};for(const k in B.shaders)this.tools[k]=this.program(k,...B.shaders[k]);
     this.pictures();this.shapes();this.dress();
     this.width=this.height=2;this.scale=1;this.slow=this.quick=0;this.painted='';this.bits=[];this.clock=0;this.pom=[0,0];this.arms=[0,0,0,0];this.eye=null;this.spin=[0,0,0];this.intro=0;
   }
   program(name,vs,fs){
     const gl=this.gl,p=gl.createProgram();
     for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)&&!gl.isContextLost())throw new Error(name+': '+gl.getShaderInfoLog(s));gl.attachShader(p,s);gl.deleteShader(s)}
     gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS)&&!gl.isContextLost())throw new Error(name+': '+gl.getProgramInfoLog(p));
     const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const a=gl.getActiveUniform(p,i).name;u[a]=gl.getUniformLocation(p,a)}
     gl.useProgram(p);['tWay','tWave','tFoam','tSteel','tNeon','tGoods','tPic','tToy'].forEach((n,i)=>{if(u[n])gl.uniform1i(u[n],i)});
     return {p,u};
   }
   use(name){
     const gl=this.gl,{p,u}=this.tools[name],f=this.frame;gl.useProgram(p);
     if(u.uView)gl.uniformMatrix4fv(u.uView,false,f.view);if(u.uTime)gl.uniform1f(u.uTime,f.time);if(u.uWay)gl.uniform1f(u.uWay,f.way);if(u.uGate)gl.uniform4f(u.uGate,...C.gates,0);
     if(u.uFace)gl.uniform3fv(u.uFace,f.face);if(u.uUp)gl.uniform3fv(u.uUp,f.up);if(u.uSide)gl.uniform3fv(u.uSide,f.side);return u;
   }
   texture(unit,{wrap=false,mips=true,far=1}={}){
     const gl=this.gl,t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);const w=wrap?gl.REPEAT:gl.CLAMP_TO_EDGE;
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mips?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
     if(far>1&&this.sharp)gl.texParameterf(gl.TEXTURE_2D,this.sharp.TEXTURE_MAX_ANISOTROPY_EXT,min(far,gl.getParameter(this.sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
     return t;
   }
   pictures(){
     const gl=this.gl,a=this.art;gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
     this.units=[];
     const way=this.units[0]=this.texture(0,{mips:false});gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
     this.win=new Float32Array(COUNT*12);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,COUNT,3,0,gl.RGBA,gl.FLOAT,this.win);
     // materials with four numbers for every dot: the fourth stands in the lower half of the picture
     const sheet=document.createElement('canvas'),ctx=sheet.getContext('2d',{willReadFrequently:true});
     ['wave','foam','steel','neon'].forEach((n,i)=>{
       const m=a[n],w=m.naturalWidth,h=m.naturalHeight/2;sheet.width=w;sheet.height=h*2;ctx.drawImage(m,0,0);const d=ctx.getImageData(0,0,w,h*2).data,q=new Uint8Array(w*h*4);q.set(d.subarray(0,w*h*4));for(let k=0,e=w*h*4;k<e;k+=4)q[k+3]=d[e+k];
       this.units[1+i]=this.texture(1+i,{wrap:true,far:i===2?8:i===0?8:4});gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,q);gl.generateMipmap(gl.TEXTURE_2D);
     });
     sheet.width=sheet.height=0;
     this.units[5]=this.texture(5);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,a.goods);gl.generateMipmap(gl.TEXTURE_2D);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
     this.units[6]=this.texture(6);gl.texStorage2D(gl.TEXTURE_2D,6,gl.RGBA8,2048,1024);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,a.laundry);gl.texSubImage2D(gl.TEXTURE_2D,0,1024,0,gl.RGBA,gl.UNSIGNED_BYTE,a.spray);gl.generateMipmap(gl.TEXTURE_2D);
     this.units[7]=this.texture(7);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,a.pip);gl.generateMipmap(gl.TEXTURE_2D);
     gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
   }
   shapes(){
     const gl=this.gl;
     this.wall=new Shape(gl,[2],grid(84,120,(a,b)=>[a,b]));
     this.water=new Shape(gl,[2],grid(30,150,(a,b)=>[a*2-1,b]));
     // the trough: inner side, round lip, flat shelf to the wall. [from the river's edge outwards, height, normal out, normal up]; outwards 99 = as far as the wall
     const edge=[[.06,-.20,-.98,.2],[.12,.36,-.98,.2],[.17,.51,-.85,.52],[.27,.60,-.2,.98],[.52,.60,.25,.97],[.64,.52,.5,.86],[.72,.42,0,1],[99,.42,0,1]],v=[],i=[],M=edge.length,L=120;
     for(const side of [-1,1]){const o=v.length/7;for(let y=0;y<=L;y++)for(let k=0;k<M;k++){const e=edge[k];v.push(side,e[0],e[1],e[2],e[3],y/L,k/(M-1));if(y&&k){const q=o+y*M+k;i.push(q-M-1,q-M,q,q-M-1,q,q-1)}}}
     this.rail=new Shape(gl,[3,4],{v,i});
     // the ring with the bulbs: [along, inwards, normal along, normal inwards]
     const p=[[-.5,0,-1,0],[-.5,.93,-1,0],[-.43,1,-.7,.7],[-.30,1.03,0,1],[.30,1.03,0,1],[.43,1,.7,.7],[.5,.93,1,0],[.5,0,1,0]],rv=[],ri=[],K=112;
     for(let a=0;a<=K;a++)for(let k=0;k<p.length;k++){rv.push(a/K,k,...p[k]);if(a&&k){const q=a*p.length+k,n=p.length;ri.push(q-n-1,q-1,q,q-n-1,q,q-n)}}
     this.ring=new Shape(gl,[2,4],{v:rv,i:ri});
     const thing=[3,3,2];this.coin=new Shape(gl,thing,coinMesh(),90);this.roll=new Shape(gl,thing,rollMesh(),12);this.hoop=new Shape(gl,thing,hoopMesh(),6);this.ladle=new Shape(gl,thing,ladleMesh(),24);this.paddle=new Shape(gl,thing,paddleMesh(),24);
     this.ribbon=new Loose(gl,[3,4,4],6000);this.cards=new Loose(gl,[3,3,4],4000);
     // him: a net of points, each with four numbers: how much pompom, left arm, right arm and hat move it
     const X=x=>x/1040,Y=y=>y/1120;
     const net=grid(26,28,(a,b)=>{
       const x=a*1040,y=b*1120,d=hypot(x-518,y-230),pom=1-smooth(150,262,d),hat=1-smooth(600,690,y);
       const arm=(sx,ex,ey)=>{const dir=Math.sign(ex-sx),q=(x-sx)*dir/abs(ex-sx);return smooth(-.10,.42,q)*(1-smooth(745,800,y))*smooth(480,540,y)};
       return [a,b,pom*smooth(330,430,y+0)*0+pom*(y<400?1:1-smooth(400,460,y)),arm(282,104,639),arm(758,939,632),hat*(1-arm(282,104,639))*(1-arm(758,939,632))];
     });
     this.toy=new Shape(gl,[2,4],net);this.empty=gl.createVertexArray();
   }
   // what floats and stands along the way: not part of the game, only there to be beautiful. Every piece: kind, distance, angle or place
   dress(){
     const r=B.rng(91),pick=a=>a[floor(r()*a.length)],d=this.deco={ladles:[],stacks:[],float:[],clouds:[],paddles:[]},[a1,a2,a3]=[0,C.gates[0],C.gates[1]];
     const tight=(s,k)=>C.rings.some(q=>abs(q.s-s)<k)||C.gates.some(q=>abs(q-s)<k+1.5);
     for(let s=8,side=-1;s<a2-26;s+=13+5*r(),side=-side){let q=s;while(tight(q,2.1))q+=.5;if(!C.jets.some(j=>abs(j.s-q)<4))d.ladles.push({s:q,side,wet:true})}
     for(const j of C.jets)d.ladles.push({s:j.s,side:j.side,jet:j,wet:true});
     for(let s=-6;s<C.END;s+=5+7*r()){const w=C.world(s);if(tight(s,1.6)||w===1&&s>a2+230)continue;for(const side of r()<.35?[-1,1]:[r()<.5?-1:1])if(!d.ladles.some(l=>l.side===side&&abs(l.s-s)<1.9))d.stacks.push({s,side,look:r()<.5?'stackA':'stackB',big:.9+.35*r(),n:r()})}
     const towels=['yellow168','yellow184','blue','lilac','mint','rose'],socks=['sockp','sockb','socko','sockr','sockd'];
     for(let s=6;s<C.END+20;s+=2.6+3.4*r()){
       const w=C.world(s),k=r(),kind=w===0?(k<.55?pick(socks):k<.86?pick(['stary','starp']):pick(towels)):w===1?(k<.62?pick(towels):pick(socks)):(k<.45?pick(towels):k<.8?pick(socks):pick(['stary','starp']));
       d.float.push({s,kind,f:.12+.76*r(),deep:.62+.22*r(),big:(towels.includes(kind)?1.35:kind[0]==='s'&&kind[1]==='t'?.78:.95)*(.85+.4*r()),t:r()*TAU,turn:(r()-.5)*1.1,w,q:r()});
     }
     for(let s=-8;s<C.END;s+=.34+.34*r())for(const side of [-1,1])if(r()<.80)d.clouds.push({s:s+r(),side,k:floor(r()*6),big:.60+.70*r()*r(),out:(r()-.5)*.35,flip:r()<.5});
     for(let s=a2+58;s<a3-20;s+=19+6*r())d.paddles.push({s:tight(s,1.9)?s+3.4:s,f:pick([.09,.41,.13,.37])});
   }

   // ---- size of the picture ----
   size(w,h){this.fullW=w;this.fullH=h;this.fit()}
   fit(){
     this.width=max(2,round(this.fullW*this.scale));this.height=max(2,round(this.fullH*this.scale));
     if(this.canvas.width!==this.width)this.canvas.width=this.width;if(this.canvas.height!==this.height)this.canvas.height=this.height;this.painted='';this.sheets=null;
   }
   // If a phone cannot keep up, draw slightly fewer dots, never fewer pictures.
   pace(ms){
     if(ms>120)return;this.slow=mix(this.slow||ms,ms,.06);this.quick++;
     if(this.quick>45&&this.slow>21&&(this.scale>.56||this.samples>0)){if(this.samples>2)this.samples=2;else if(this.scale>.80)this.scale*=.88;else if(this.samples>0)this.samples=0;else this.scale=max(.55,this.scale*.88);this.quick=0;this.slow=0;this.fit()}
   }
   sheet(w,h,kind,type){const gl=this.gl,t=gl.createTexture(),f=gl.createFramebuffer();gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,kind,w,h);
     for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
     gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return {t,f,w,h}}
   prepare(){
     const gl=this.gl,w=this.width,h=this.height;if(this.sheets)return this.sheets;
     for(const o of this.old||[]){gl.deleteTexture(o.t);gl.deleteFramebuffer(o.f)}if(this.bufs)for(const b of this.bufs)gl.deleteRenderbuffer(b);if(this.soft)gl.deleteFramebuffer(this.soft);
     const kind=this.floats?gl.R11F_G11F_B10F:this.deep?gl.RGBA16F:gl.RGBA8,n=min(this.samples,gl.getParameter(gl.MAX_SAMPLES));
     const flat=this.sheet(w,h,kind),glow=[];for(let k=0,a=w,b=h;k<5;k++){a=max(2,ceil(a/2));b=max(2,ceil(b/2));glow.push(this.sheet(a,b,kind))}
     this.old=[flat,...glow];const ink=gl.createRenderbuffer(),deep=gl.createRenderbuffer();this.bufs=[ink,deep];this.soft=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.soft);
     const make=(b,k,at)=>{gl.bindRenderbuffer(gl.RENDERBUFFER,b);if(n>1)gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,k,w,h);else gl.renderbufferStorage(gl.RENDERBUFFER,k,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,at,gl.RENDERBUFFER,b)};
     make(ink,kind,gl.COLOR_ATTACHMENT0);make(deep,gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT);
     const ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER);if(ok!==gl.FRAMEBUFFER_COMPLETE&&!gl.isContextLost()){if(this.floats){this.floats=false;return this.prepare()}if(this.deep){this.deep=false;return this.prepare()}throw new Error('no place to paint: '+ok)}
     return this.sheets={flat,glow};
   }

   // ---- the lens ----
   look(g,aspect){
     const f=this.frame,calm=this.calm?.35:1,up=g.air&&g.air.great?smooth(0,.35,g.air.t/g.air.time)*(1-smooth(.75,1,g.air.t/g.air.time)):0,come=smooth(0,1,this.intro),away=AWAY+1.3*up-.52*come,cs=g.s-away,a=C.at(cs),b=C.at(g.s),c=C.at(g.s+12);
     const jump=g.h*(g.air&&g.air.great?.62:.26),cx=.62*g.x,wave=C.swell(cx,cs,f.time)*.35;
     const eye=add(add(a.p,a.r,cx),a.u,OVER+.5*up+jump+wave-.10*g.squash*calm);
     const seat=add(add(b.p,b.r,mix(cx,g.x,.45)),b.u,jump*.9),d=unit(add(seat,eye,-1));
     let tall=unit(blend(b.u,[0,1,0],this.calm?.75:.12)),side=unit(cross(d,tall));tall=cross(side,d);
     const q=add(add(c.p,c.r,g.x*.3),eye,-1),yaw=clamp(atan2(dot(q,side),dot(q,d))*.42,-.17,.17);            // a little into the bend
     const fw=unit(add(times(d,cos(yaw)),side,sin(yaw)));side=unit(cross(fw,tall));
     const t=Math.atan((SEAT-.03*come-.5)/LENS),fwd=unit(add(times(fw,cos(t)),tall,sin(t)));tall=cross(side,fwd);
     const lens=LENS*(1-.085*(this.calm?.3:1)*smooth(0,1,f.rush)),near=.12,far=260,A=2*lens/aspect,E=2*lens;
     f.eye=eye;f.cam={r:side,u:tall,f:fwd};f.face=b.f;f.up=b.u;f.side=b.r;f.cs=cs;f.here=b;f.lens=lens;
     const z=(far+near)/(near-far),w=2*far*near/(near-far);
     f.view=new Float32Array([A*side[0],E*tall[0],-z*fwd[0],fwd[0],A*side[1],E*tall[1],-z*fwd[1],fwd[1],A*side[2],E*tall[2],-z*fwd[2],fwd[2],0,0,w,0]);
     // the piece of river the chip needs, seen from the lens
     const k0=max(0,floor((cs-BACK+C.BEFORE)/C.STEP)),W=this.win;f.way=k0*C.STEP-C.BEFORE;
     for(let i=0;i<COUNT;i++){const k=min(C.N-1,k0+i),j=k*3,o=i*4,m=o+COUNT*4,n=o+COUNT*8;W[o]=C.P[j]-eye[0];W[o+1]=C.P[j+1]-eye[1];W[o+2]=C.P[j+2]-eye[2];W[o+3]=C.drum[k];W[m]=C.R[j];W[m+1]=C.R[j+1];W[m+2]=C.R[j+2];W[m+3]=C.half[k];W[n]=C.U[j];W[n+1]=C.U[j+1];W[n+2]=C.U[j+2];W[n+3]=C.mid[k]}
     const gl=this.gl;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.units[0]);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,COUNT,3,gl.RGBA,gl.FLOAT,W);
   }
   // a place on the river, seen from the lens; also gives its right and up
   at(s){
     const W=this.win,q=clamp((s-this.frame.way)/C.STEP,0,COUNT-1.001),i=q|0,k=q-i,g=(o,j)=>{const a=W[o+i*4+j];return a+(W[o+i*4+4+j]-a)*k},m=COUNT*4,n=COUNT*8;
     const r=[g(m,0),g(m,1),g(m,2)],u=[g(n,0),g(n,1),g(n,2)];return {p:[g(0,0),g(0,1),g(0,2)],drum:g(0,3),r,u,f:cross(u,r),half:g(m,3),mid:g(n,3)};
   }
   on(o,x,h){return [o.p[0]+o.r[0]*x+o.u[0]*h,o.p[1]+o.r[1]*x+o.u[1]*h,o.p[2]+o.r[2]*x+o.u[2]*h]}
   sees(s,k=0){return s>this.frame.cs-k&&s<this.frame.way+COUNT*C.STEP-3}

   // which place across the river lies under a finger? u from left to right, v from top to bottom, 0..1
   where(u,v){
     const f=this.frame;if(!f||!f.cam)return null;
     const c=f.cam,d=add(add(c.f,c.r,(u-.5)*this.width/this.height/f.lens),c.u,(.5-v)/f.lens);let last=null;
     for(let s=f.cs+2.5;s<f.cs+45;s+=.5){const o=this.at(s),n=dot(d,o.f);if(n<=.01)continue;const q=add(times(d,dot(o.p,o.f)/n),o.p,-1);last=dot(q,o.r);if(dot(q,o.u)<=0)break}
     return last===null?null:clamp(last,-C.reach,C.reach);
   }

   // ---- flat pictures and ribbons ----
   card(pic,p,w,h,turn=0,r=1,g=1,b=1,a=1,near=0){
     const c=this.frame.cam,cs=cos(turn),sn=sin(turn),X=add(times(c.r,cs),c.u,sn),Y=add(times(c.u,cs),c.r,-sn);this.sheetCard(pic,p,times(X,w/2),times(Y,h/2),r,g,b,a,near);
   }
   sheetCard(pic,p,X,Y,r,g,b,a,near=0){
     if(abs(a)<.004)return;const z=dot(p,this.frame.cam.f);if(z<.15)return;this.list.push({z:this.behind?this.behind:z-near,pic,p,X,Y,r,g,b,a,near});
   }
   fill(list){
     const L=this.cards,D=L.data;let n=L.n*L.size;
     for(const q of list){
       if(L.n+4>L.max)break;const [x,y,w,h]=PIC[q.pic],u0=(x+1)/2048,u1=(x+w-1)/2048,v0=(y+1)/1024,v1=(y+h-1)/1024,o=L.n;
       for(const [i,j,u,v] of [[-1,-1,u0,v1],[1,-1,u1,v1],[1,1,u1,v0],[-1,1,u0,v0]]){D[n++]=q.p[0]+q.X[0]*i+q.Y[0]*j;D[n++]=q.p[1]+q.X[1]*i+q.Y[1]*j;D[n++]=q.p[2]+q.X[2]*i+q.Y[2]*j;D[n++]=u;D[n++]=v;D[n++]=q.near;D[n++]=q.r;D[n++]=q.g;D[n++]=q.b;D[n++]=q.a}
       L.index.set([o,o+1,o+2,o,o+2,o+3],L.k);L.k+=6;L.n+=4;
     }
   }
   // points: [place, half width, along, strength]; across: the direction of its width, or none = towards the lens
   strip(points,kind,colour,across=null,columns=1){
     const L=this.ribbon,D=L.data,m=points.length;if(m<2||L.n+m*(columns+1)>L.max)return;const o=L.n;let n=o*L.size;
     for(let i=0;i<m;i++){
       const [p,w,v,e]=points[i],a=points[max(0,i-1)][0],b=points[min(m-1,i+1)][0],x=across?across[i]||across:unit(cross(add(b,a,-1),p));
       for(let k=0;k<=columns;k++){const u=k/columns*2-1;D[n++]=p[0]+x[0]*w*u;D[n++]=p[1]+x[1]*w*u;D[n++]=p[2]+x[2]*w*u;D[n++]=u;D[n++]=v;D[n++]=kind;D[n++]=e;D[n++]=colour[0];D[n++]=colour[1];D[n++]=colour[2];D[n++]=1}
       if(i)for(let k=1;k<=columns;k++){const q=o+i*(columns+1)+k,c=columns+1;L.index.set([q-c-1,q-c,q,q-c-1,q,q-1],L.k);L.k+=6}
     }
     L.n+=m*(columns+1);
   }
 }
 Object.assign(B,{Painter,PIC,painterParts:{COUNT,BACK,LENS,SEAT,AWAY,OVER,TALL,dot,add,times,cross,unit,blend}});
})(BW);
