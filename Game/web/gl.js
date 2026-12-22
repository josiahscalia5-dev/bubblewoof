'use strict';
((B)=>{
 // The little bit of 3D the ending is made of: shapes, programs, pictures.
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
 function rectangle(){
   return new Mesh().grid(1,1,(a,u,v)=>a.vertex([u*2-1,v*2-1,0],[0,0,-1],u,v))
 }
 const base=`#version 300 es
 precision highp float;
 precision highp int;
 uniform vec2 uSize;
 uniform sampler2D tKnit,tReturn,tNest;
 const float PI=3.14159265358979;
 float sat(float x){return clamp(x,0.,1.);}
 `;
 const vertex=base+`
 layout(location=0) in vec3 V;
 layout(location=1) in vec3 N;
 layout(location=2) in vec2 UV;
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
     ['tKnit','tReturn','tNest'].forEach((n,i)=>gl.uniform1i(this.loc(n),i));
   }
   loc(name){return name in this.locs?this.locs[name]:(this.locs[name]=this.gl.getUniformLocation(this.p,name))}
   use(){
     const gl=this.gl;
     gl.useProgram(this.p);gl.uniform2f(this.loc('uSize'),gl.drawingBufferWidth,gl.drawingBufferHeight);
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
 Object.assign(B,{Mesh,rectangle,Program,Geometry,setTexture});
})(BW);
