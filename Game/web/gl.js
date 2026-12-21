'use strict';
((B)=>{
 const {PI,TAU,mul,add,norm,sub,cross}=B;
 const {cos,sin,sqrt,max,min}=Math;
 // Separate per-vertex and per-instance data. Local-space meshes can be
 // repeated hundreds of times (lamps, suds, drops) in one GPU command.
 class Mesh {
   constructor(){this.v=[];this.i=[]}
   vertex(p,n,u=0,v=0){this.v.push(...p,...n,u,v);return this.v.length/8-1}
   quad(a,b,c,d){this.i.push(a,b,c,a,c,d)}
   grid(n,m,point){
     const start=this.v.length/8;
     for(let j=0;j<=m;j++){
       for(let i=0;i<=n;i++){
         point(this,i/n,j/m,i,j);
         if(i&&j){let k=start+j*(n+1)+i;this.quad(k-n-2,k-n-1,k,k-1)}
       }
     }
     return this;
   }
 }
 function sphere(n=16,m=10){
   return new Mesh().grid(n,m,(a,u,v)=>{
     const t=u*TAU,b=v*PI,p=[cos(t)*sin(b),cos(b),sin(t)*sin(b)];
     a.vertex(p,p,u,v);
   });
 }
 function torus(n=64,m=8,thick=.09,start=0,end=TAU,depth=1){
   return new Mesh().grid(n,m,(a,u,v)=>{
     const t=start+(end-start)*u,b=TAU*v,c=cos(t),s=sin(t),r=1+cos(b)*thick;
     a.vertex([c*r,s*r,sin(b)*thick*depth],norm([c*cos(b),s*cos(b),sin(b)/depth]),u,v);
   });
 }
 function lathe(curve,n=36){
   return new Mesh().grid(n,curve.length-1,(a,u,v,i,j)=>{
     const t=TAU*u,[r,h]=curve[j],p=curve[max(0,j-1)],q=curve[min(curve.length-1,j+1)];
     let dr=q[0]-p[0],dh=q[1]-p[1];
     a.vertex([r*cos(t),h,r*sin(t)],norm([dh*cos(t),-dr,dh*sin(t)]),u,h);
   });
 }
 function rectangle(){
   return new Mesh().grid(1,1,(a,u,v)=>a.vertex([u*2-1,v*2-1,0],[0,0,-1],u,v))
 }
 function star(){
   const mesh=new Mesh(), path=[],N=7;
   for(let i=0;i<10;i++){
     let t=TAU*i/10,r=i%2?.543:1;
     path.push([sin(t)*r,cos(t)*r,0]);
   }
   for(let i=0;i<10;i++){
     let p=path[i],q=path[(i+1)%10],r=path[(i+2)%10];
     const mid=mul(add(p,q),.5), end=mul(add(q,r),.5);
     for(let j=0;j<=N;j++){
       const t=j/N, k=t<=.33?t*1.425:t>=.67?1-(1-t)*1.425:.47+(t-.33)*.17;
       const h= Math.max(0, Math.min(1,(k-.344)/.312));
       const p0=B.blend(mid,q,k*2),p1=B.blend(q,end,(k-.5)*2);
       const center=B.blend(p0,p1,h*h*(3-2*h));
       const tangent=norm(B.blend(sub(q,mid),sub(end,q),h)), normal=[-tangent[1],tangent[0],0];
       for(let l=0;l<=6;l++){
         let phi=l/6*TAU,n=[normal[0]*cos(phi),normal[1]*cos(phi),sin(phi)];
         let a=mesh.vertex(B.shift(center,n,.049),n,k,l/6);
         if(l&&j)mesh.quad(a-8,a-7,a,a-1);
       }
     }
   }
   return mesh;
 }
 const base=`#version 300 es
 precision highp float;
 precision highp int;
 float falloff(float a,float b,float x){return 1.-smoothstep(b,a,x);}
 uniform vec3 uEye,uR,uU,uF;
 uniform vec2 uLens;
 uniform float uTime,uS,uBoost,uHeight;
 uniform vec2 uSize;
 uniform sampler2D tKnit,tNoise,tPlush,tRoom,tBasket,tSmile,tReturn,tNest;
 const float PI=3.14159265358979;
 const float T=6.28318530717958;
 float sat(float x){return clamp(x,0.,1.);}
 float square(float x){return x*x;}
 vec4 project(vec3 w){
   vec3 d=w-uEye;
   vec3 p=vec3(dot(d,uR),dot(d,uU),dot(d,uF));
   return vec4(p.xy*uLens,1.0015*p.z-.140105,p.z);
 }
 // Continuous material weights across the shared channel mesh.
 vec3 rooms(float s){
   vec3 k=smoothstep(vec3(${B.CAVERN},${B.starts[2]}.,${B.starts[3]}.)-8.,
                       vec3(${B.CAVERN},${B.starts[2]}.,${B.starts[3]}.)+8.,vec3(s));
   return vec3(k.x-k.y,k.y-k.z,k.z);
 }
 vec3 mist(vec3 color,float z) {
   float m=smoothstep(3.,74.,z);
   vec3 amb=mix(vec3(.785,.39,.76),vec3(1.,.72,.84),smoothstep(24.,80.,z));
   vec3 room=rooms(uS+z*.46);
   amb=mix(amb,vec3(.829,.788,.964),room.x);
   amb=mix(amb,vec3(.42,.38,.64),room.y);
   amb=mix(amb,vec3(1.,.74,.39),room.z);
   return mix(color,amb,m*.97);
 }
 `;
 const vertex=base+`
 layout(location=0) in vec3 V;
 layout(location=1) in vec3 N;
 layout(location=2) in vec2 UV;
 layout(location=3) in vec4 iR;
 layout(location=4) in vec4 iU;
 layout(location=5) in vec4 iF;
 layout(location=6) in vec4 iC;
 layout(location=7) in vec4 iColor;
 vec3 transform(vec3 p){return iC.xyz+p.x*iR.xyz+p.y*iU.xyz+p.z*iF.xyz;}
 vec3 normal(vec3 n){
   return normalize(iR.xyz*(n.x/max(.000001,dot(iR.xyz,iR.xyz)))+
                    iU.xyz*(n.y/max(.000001,dot(iU.xyz,iU.xyz)))+
                    iF.xyz*(n.z/max(.000001,dot(iF.xyz,iF.xyz))));
 }
 `;
 class Program {
   constructor(gl,vs,fs){
     let p=this.p=gl.createProgram();this.gl=gl;this.locs={};
     for(let [k,src] of [[gl.VERTEX_SHADER,vertex+vs],[gl.FRAGMENT_SHADER,base+fs]]){
       const sh=gl.createShader(k);gl.shaderSource(sh,src);gl.compileShader(sh);
       if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh)+'\n'+src.split('\n').map((s,i)=>(i+1)+' '+s).join('\n'));
       gl.attachShader(p,sh);gl.deleteShader(sh);
     }
     gl.linkProgram(p);
     if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
     gl.useProgram(p);
     ['tKnit','tNoise','tPlush','tRoom','tBasket','tSmile','tReturn','tNest'].forEach((n,i)=>gl.uniform1i(this.loc(n),i));
   }
   loc(name){return name in this.locs?this.locs[name]:(this.locs[name]=this.gl.getUniformLocation(this.p,name))}
   use(rd){
     const gl=this.gl,c=rd.cam;
     gl.useProgram(this.p);
     gl.uniform3fv(this.loc('uEye'),c.C);gl.uniform3fv(this.loc('uR'),c.R);
     gl.uniform3fv(this.loc('uU'),c.U);gl.uniform3fv(this.loc('uF'),c.F);
     gl.uniform2f(this.loc('uLens'),c.focal/c.aspect,c.focal);
     gl.uniform1f(this.loc('uTime'),rd.time);gl.uniform1f(this.loc('uS'),rd.g.s);
     gl.uniform1f(this.loc('uBoost'),rd.g.boost);gl.uniform1f(this.loc('uHeight'),rd.g.jump);
     gl.uniform2f(this.loc('uSize'),gl.drawingBufferWidth,gl.drawingBufferHeight);
     return this;
   }
   vec(name,v){this.gl.uniform3fv(this.loc(name),v);return this}
   val(name,v){this.gl.uniform1f(this.loc(name),v);return this}
 }
 class Geometry {
   constructor(gl,mesh){
     this.gl=gl;this.count=mesh.i.length;
     this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);
     this.vbo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.vbo);
     gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(mesh.v),gl.STATIC_DRAW);
     for(let k=0;k<3;k++){
       gl.enableVertexAttribArray(k);
       gl.vertexAttribPointer(k,k===2?2:3,gl.FLOAT,false,32,k*12);
     }
     this.ibo=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,this.ibo);
     const full=mesh.v.length/8>=65536;
     this.type=full?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT;this.bytes=full?4:2;
     gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,full?new Uint32Array(mesh.i):new Uint16Array(mesh.i),gl.STATIC_DRAW);
     gl.bindVertexArray(null);
   }
   draw(start=0,count=this.count){
     if(count<=0)return;
     const gl=this.gl;gl.bindVertexArray(this.vao);
     gl.drawElements(gl.TRIANGLES,count,this.type,start*this.bytes);
   }
   free(){const g=this.gl;g.deleteBuffer(this.vbo);g.deleteBuffer(this.ibo);g.deleteVertexArray(this.vao)}
 }
 class Batch extends Geometry {
   constructor(gl,mesh,n=128){
     super(gl,mesh);
     gl.bindVertexArray(this.vao);
     this.inst=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.inst);
     this.data=new Float32Array(n*20);this.used=0;
     for(let k=0;k<5;k++){
       gl.enableVertexAttribArray(k+3);
       gl.vertexAttribPointer(k+3,4,gl.FLOAT,false,80,k*16);
       gl.vertexAttribDivisor(k+3,1);
     }
     gl.bindVertexArray(null);
   }
   put(c,r,u,f,col,kind=0,k=0,h=0,opacity=1){
     const i=this.used*20;
     if(i>=this.data.length){const a=new Float32Array(this.data.length*2);a.set(this.data);this.data=a}
     const a=this.data;
     a[i]=r[0];a[i+1]=r[1];a[i+2]=r[2];a[i+3]=kind;
     a[i+4]=u[0];a[i+5]=u[1];a[i+6]=u[2];a[i+7]=k;
     a[i+8]=f[0];a[i+9]=f[1];a[i+10]=f[2];a[i+11]=h;
     a[i+12]=c[0];a[i+13]=c[1];a[i+14]=c[2];a[i+15]=opacity;
     a[i+16]=col[0];a[i+17]=col[1];a[i+18]=col[2];a[i+19]=col[3]??1;
     this.used++;
   }
   draw(){
     if(!this.used)return;
     const g=this.gl;
     g.bindVertexArray(this.vao);g.bindBuffer(g.ARRAY_BUFFER,this.inst);
     g.bufferData(g.ARRAY_BUFFER,this.data,g.DYNAMIC_DRAW,0,this.used*20);
     g.drawElementsInstanced(g.TRIANGLES,this.count,this.type,0,this.used);
     this.used=0;
   }
 }
 function setTexture(gl,unit,source,size=0,repeat=false){
   const tex=gl.createTexture();
   gl.activeTexture(gl.TEXTURE0+unit);
   gl.bindTexture(gl.TEXTURE_2D,tex);
   gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
   gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
   if(size)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,size,size,0,gl.RGBA,gl.UNSIGNED_BYTE,source);
   else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,source);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.generateMipmap(gl.TEXTURE_2D);
   return tex;
 }
 Object.assign(B,{Mesh,sphere,torus,lathe,rectangle,star,Program,Geometry,Batch,setTexture});
})(BW);
