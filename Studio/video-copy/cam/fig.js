'use strict';
const load=n=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(n);i.src='tex/'+n});
const mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)},D2R=Math.PI/180;
let gl,M,T={},P={},buf,W,H,VR=[-48,-104,576,1120];
const HEAD=`#version 300 es
precision highp float;precision highp sampler2D;
uniform float uTh,uD,uH,uHy,uF,uS,uPose,uTime;uniform vec4 uVR;uniform vec2 uJ;
vec4 proj(vec3 P){float s=sin(uTh),c=cos(uTh),xr=P.x*c-P.z*s,Z=uD-(P.x*s+P.z*c);vec2 q=vec2(240.+uF*xr/Z,uHy+uF*(uH-P.y)/Z);
 vec2 n=vec2((q.x-uVR.x)/uVR.z*2.-1.,1.-(q.y-uVR.y)/uVR.w*2.)+uJ;float zn=(Z-60.)/3940.*2.-1.;return vec4(n*Z,zn*Z,Z);}
vec3 eye(){return vec3(uD*sin(uTh),uH,uD*cos(uTh));}
float ss(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}
`;
const LOOK=`uniform sampler2D uLA,uLB;
vec3 lit(vec3 n,vec3 d){vec3 r=vec3(cos(uTh),0.,-sin(uTh));vec2 q=vec2(dot(n,r),-n.y);float m=max(length(q),1e-4);vec3 l=mix(texture(uLA,q*min(1.,.80/m)*.5+.5).rgb,texture(uLB,q*min(1.,.88/m)*.5+.5).rgb,uS);return (l+.02)*d-.02;}
`;
function prog(vs,fs,name){
  const p=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(t);gl.shaderSource(o,HEAD+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(name+' '+gl.getShaderInfoLog(o));gl.attachShader(p,o)}
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(name+' '+gl.getProgramInfoLog(p));
  const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const a=gl.getActiveUniform(p,i);u[a.name]=gl.getUniformLocation(p,a.name)}
  return {p,u};
}
function tex(img,rep=false,mip=true){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,img);if(mip)gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const w=rep?gl.REPEAT:gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w);return t}
function target(w,h,fmt,depth){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,fmt,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
  if(depth){const d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d)}
  const s=gl.checkFramebufferStatus(gl.FRAMEBUFFER);if(s!==gl.FRAMEBUFFER_COMPLETE)throw new Error('target '+s);return {t,f}}
function grid(nv,az){const i=[];for(let y=0;y<nv;y++)for(let x=0;x<az;x++){const a=y*(az+1)+x;i.push(a,a+1,a+az+1,a+1,a+az+2,a+az+1)}const b=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,b);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(i),gl.STATIC_DRAW);return {b,n:i.length}}
function vao(list,idx){const v=gl.createVertexArray();gl.bindVertexArray(v);list.forEach(([a,n],k)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,n,gl.FLOAT,false,0,0)});gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,idx.b);gl.bindVertexArray(null);return {v,n:idx.n}}
window.setup=async(w,h)=>{
  W=w;H=h;const c=document.getElementById('c');c.width=w;c.height=h;gl=c.getContext('webgl2',{antialias:false,alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true});if(!gl)throw new Error('no webgl2');if(!gl.getExtension('EXT_color_buffer_float'))throw new Error('no float');
  M=await (await fetch('tex/meta.json')).json();const f=new Float32Array(await (await fetch('tex/mesh.f32')).arrayBuffer());
  const names=['body_A','body_B','brim','crown','arm_l_A','arm_l_B','arm_r_A','arm_r_B','foot_l_A','foot_l_B','foot_r_A','foot_r_B','btnA','btnB','look_bodyA','look_bodyB','look_hatA','look_hatB','pom_A','pom_B','pomx_A','pomx_B','strand','plateA','plateE','trail','spriteA','spriteE','fullE','rawA'];
  await Promise.all(names.map(async n=>{T[n]=tex(await load(n+'.png'),false,!/look|pom|strand/.test(n))}));T.fur=tex(await load('fur.png'),true);
  gl.bindTexture(gl.TEXTURE_2D,T.strand);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  const nv=M.nv,az=M.az,n=(nv+1)*(az+1)*3,idx=grid(nv,az),uv=new Float32Array((nv+1)*(az+1)*2),sp=new Float32Array(n);
  for(let y=0;y<=nv;y++)for(let x=0;x<=az;x++){const k=y*(az+1)+x;uv[k*2]=x/az;uv[k*2+1]=y/nv;const t=Math.PI*y/nv,p=-Math.PI+2*Math.PI*x/az;sp[k*3]=Math.sin(t)*Math.cos(p);sp[k*3+1]=Math.sin(t)*Math.sin(p);sp[k*3+2]=Math.cos(t)}
  ['body','brim','crown'].forEach((q,i)=>{const o=i*4*n;P[q]=vao([[f.subarray(o,o+n),3],[f.subarray(o+n,o+2*n),3],[f.subarray(o+2*n,o+3*n),3],[f.subarray(o+3*n,o+4*n),3],[uv,2]],idx)});
  P.ball=vao([[sp,3],[uv,2]],idx);P.quad=vao([[new Float32Array([-1,-1,1,-1,-1,1,1,1]),2]],{b:(()=>{const b=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,b);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array([0,1,2,1,3,2]),gl.STATIC_DRAW);return b})(),n:6});
  const EDGE=`vec3 V=normalize(eye()-vP);float f=abs(dot(normalize(vN),V));`;
  P.skin=prog(`layout(location=0)in vec3 aA;layout(location=1)in vec3 nA;layout(location=2)in vec3 aB;layout(location=3)in vec3 nB;layout(location=4)in vec2 aU;uniform float uShell,uLen;out vec3 vP,vN;out vec2 vU;
   void main(){vec3 n=normalize(mix(nA,nB,uPose)+1e-5),p=mix(aA,aB,uPose);p+=n*uShell*uLen+vec3(0.,-.45,0.)*uShell*uShell*uLen;vP=p;vN=n;vU=aU;gl_Position=proj(p);}`,
   `in vec3 vP,vN;in vec2 vU;uniform sampler2D uDet,uDet2,uFur;uniform float uShell,uLen,uRng,uWater;uniform vec2 uTile;out vec4 o;${LOOK}
   void main(){if(vP.y<uWater)discard;vec3 n=normalize(vN);${EDGE}float e=1.;
    if(uShell>0.){float k=texture(uFur,vU*uTile+vec2(0.,uShell*.012)).r,k2=texture(uFur,vU*uTile*.37+.3).r;float reach=ss(.60,.10,f)*(.45+.55*k2);if(uShell>reach||k<uShell/reach*.92)discard;e=.90+.20*uShell;}
    vec3 d=mix(texture(uDet,vU).rgb,texture(uDet2,vU).rgb,ss(.22,.62,uS));d=d*d*uRng;o=vec4(lit(n,d)*e,1.);}`,'skin');
  P.limb=prog(`layout(location=0)in vec3 aQ;layout(location=1)in vec2 aU;uniform vec3 uC,uX,uY,uN,uR;uniform float uShell,uLen;out vec3 vP,vN,vQ;out vec2 vU;
   void main(){vec3 n=normalize(uX*aQ.x/uR.x+uY*aQ.y/uR.y+uN*aQ.z/uR.z),p=uC+uX*aQ.x*uR.x+uY*aQ.y*uR.y+uN*aQ.z*uR.z;p+=n*uShell*uLen;vP=p;vN=n;vQ=aQ;vU=aU;gl_Position=proj(p);}`,
   `in vec3 vP,vN,vQ;in vec2 vU;uniform sampler2D uTA,uTB,uFur;uniform float uShell,uFoot,uRng;out vec4 o;${LOOK}
   void main(){if(vP.y<0.)discard;vec3 n=normalize(vN);${EDGE}float r=length(vQ.xy),sole=vQ.z>0.?ss(.93,.87,r):0.;
    if(uShell>0.){float k=texture(uFur,vU*vec2(1.1,.42)).r;float reach=ss(.60,.10,f)*(1.-.75*uFoot);if(uShell>reach||k<uShell/reach*.92||uFoot*sole>.3)discard;}
    float fz=texture(uFur,vec2(vU.x*1.6,vU.y*.30)).r,fy=texture(uFur,vec2(vU.x*.8,vU.y*.17)+.37).r;float hair=.90+.13*fz+.09*fy;vec3 c;if(uFoot>.5){c=lit(n,vec3(hair));vec2 q=vec2(vQ.x,-vQ.y)*.5+.5;vec3 w=mix(texture(uTA,q).rgb,texture(uTB,q).rgb,ss(.18,.62,uS));c=mix(c,w,sole);}
    else{vec3 a=texture(uTA,vU).rgb,b=texture(uTB,vU).rgb;a=mix(a*a,b*b,uS)*uRng;c=lit(n,mix(vec3(1.),a,.6)*hair);}
    o=vec4(c,1.);}`,'limb');
  P.pomp=prog(`layout(location=0)in vec3 aQ;layout(location=1)in vec2 aU;uniform vec3 uC;uniform float uRad,uShell;out vec3 vP,vN;void main(){vN=aQ;vP=uC+aQ*uRad*(.60+.47*uShell);gl_Position=proj(vP);}`,
   `in vec3 vP,vN;uniform sampler2D uStrand,uXA,uXB;uniform float uShell;out vec4 o;${LOOK}
   void main(){vec3 n=normalize(vN);vec2 q=vec2(atan(n.x,n.z)/6.2831853+.5,acos(clamp(n.y,-1.,1.))/3.14159265);vec3 s=texture(uStrand,q).rgb;float d=s.b*1.3,tip=.82+.18*s.g,h=uShell/tip;if(h>1.)discard;
    float w=h<.72?mix(1.3,.66,ss(.02,.34,h)):.66*sqrt(max(0.,1.-pow((h-.72)/.28,2.)));if(d>w)discard;float up=(s.r-.5)*2.;
    vec3 rr=vec3(cos(uTh),0.,-sin(uTh));vec2 k=vec2(dot(n,rr),-n.y)*.5*(.62+.40*h)+.5;vec3 x=mix(texture(uXA,k).rgb,texture(uXB,k).rgb,ss(.3,.7,uS));float g=4.*uS*(1.-uS);
    o=vec4(mix(x,lit(n,vec3((.30+.82*h)*(1.12-.45*d*d)*(1.+.16*up*min(1.,d*1.6))*(.94+.12*s.g))),.75*g),1.);}`,'pomp');
  P.disc=prog(`layout(location=0)in vec2 aQ;uniform vec3 uC,uX,uY;uniform float uRad;out vec2 vQ;void main(){vQ=aQ;gl_Position=proj(uC+(uX*aQ.x+uY*aQ.y)*uRad);}`,
   `in vec2 vQ;uniform sampler2D uTex;uniform float uTop;uniform vec2 uCrop;out vec4 o;void main(){float r=length(vQ);if(r>uCrop.x)discard;vec2 q=vec2(vQ.x,-vQ.y)*.5+.5;vec3 c=texture(uTex,q).rgb;if(uTop<.5)c=vec3(.80,.47,.05)*(.8+.35*vQ.y);o=vec4(c,1.);}`,'disc');
  P.world=prog(`layout(location=0)in vec2 aQ;out vec2 vS;void main(){vS=uVR.xy+uVR.zw*(vec2(aQ.x,-aQ.y)*.5+.5);gl_Position=vec4(aQ+uJ,.99999,1.);}`,
   `in vec2 vS;uniform sampler2D uA,uE,uTrail;uniform float uZoom,uRun,uDth;uniform vec3 uCamA,uCamB;out vec4 o;const float R=2200.;
   float mir(float x,float w){return w-abs(mod(x,2.*w)-w);}
   vec3 cam(vec3 P,vec3 k,float s){float Z=k.x-s*P.z;return vec3(240.+uF*s*P.x/Z,k.z+uF*(k.y-P.y)/Z,Z);}
   float off(vec2 a,vec2 b,vec2 p){vec2 d=max(max(a-p,p-b),0.);return length(d);}
   vec3 pa(vec2 p){return textureLod(uA,vec2(mir(p.x,480.)/480.,mir(p.y,846.)/848.),0.).rgb;}
   vec3 pe(vec2 p){return textureLod(uE,vec2(mir(p.x+48.,576.)/576.,mir(p.y+104.,1118.)/1120.),0.).rgb;}
   vec3 world(float th){float s=sin(th),c=cos(th);vec3 rt=vec3(c,0.,-s),fw=vec3(-s,0.,-c),E=vec3(uD*s,uH,uD*c);vec3 d=rt*(vS.x-240.)/uF+vec3(0.,1.,0.)*(uHy-vS.y)/uF+fw;
    float t;vec3 X;bool wet=false;if(d.y<0.){t=-E.y/d.y;X=E+d*t;wet=length(X.xz)<R;}
    if(!wet){float a=dot(d.xz,d.xz),b=dot(E.xz,d.xz),q=dot(E.xz,E.xz)-R*R;t=(-b+sqrt(b*b-a*q))/a;X=E+d*t;}
    vec3 Y=X;if(wet&&Y.z>240.)Y.z=480.-Y.z;vec3 a=cam(Y,uCamA,1.),b=cam(X,uCamB,-1.);vec2 t0=b.xy;b.xy=vec2(240.,310.)+(b.xy-vec2(240.,310.))*uZoom;vec3 col;
    if(wet){                                        // the water turns with him: first the whirlpool's, at the end the ride's
      vec3 ca=a.z<150.?vec3(.05,.60,.68):pa(a.xy);float in_=b.z<150.?0.:1.-ss(0.,90.,off(vec2(-48.,-104.),vec2(528.,1016.),b.xy));
      vec3 cb=b.z<150.?ca:pe(b.xy);float m=ss(1.75,2.95,uTh);vec3 blue=ca*vec3(1.,.86,1.02);ca=mix(ca,blue,m);col=mix(ca,cb,m*in_);
      float r=length(X.xz*vec2(1.,.96));float k=exp(-pow(max(r-104.,0.)/34.,2.));col*=1.-.20*k*ss(0.,.5,uTh);
      if(uRun>0.&&b.z>120.){vec2 q=(t0-vec2(-48.,-104.))/vec2(576.,1120.);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 w=texture(uTrail,q);float l=-X.z;float al=w.a*ss(uRun,uRun*.72-30.,l)*ss(-190.,-60.,l);col=mix(col,w.rgb,al);}}
    }else{                                          // the wall: his whirlpool tunnel goes on until the ride's golden doorway comes round
      float az=atan(-X.x+(abs(X.x)<.01?.01:0.),-X.z),ed=.4695,lim=.5385;float ya,yb;vec3 ca,cb;       // az 0 = behind him in the whirlpool picture, pi = the way he rides
      float aa=abs(az);if(aa<ed)ca=pa(vec2(a.x,a.y<0.?mir(-a.y,64.):a.y));else{vec3 e=cam(vec3(-sin(ed)*R,X.y,-cos(ed)*R),uCamA,1.);float u=(aa-ed)*R*uF/e.z*.915;float x=u<480.?u:(u<805.?960.-u:min(u-650.,480.));if(az<0.)x=480.-x;ca=pa(vec2(x,e.y<0.?mir(-e.y,64.):e.y));}
      float bb=3.14159265-aa;float w=ss(lim+.10,lim-.05,bb);cb=b.z<150.?ca:pe(b.xy);col=mix(ca,cb,w);
    }
    return col;}
   void main(){vec3 k=vec3(0.);int n=uDth>.0004?5:1;for(int i=0;i<n;i++)k+=pow(world(uTh+uDth*(float(i)+.5-.5*float(n))/float(n)),vec3(2.2));o=vec4(pow(k/float(n),vec3(1./2.2)),1.);}`,'world');
  P.card=prog(`layout(location=0)in vec2 aQ;uniform vec4 uBox;uniform vec3 uCam;out vec2 vQ;void main(){vQ=vec2(aQ.x,-aQ.y)*.5+.5;vec2 p=uBox.xy+uBox.zw*vQ;float k=uCam.x/uF,x=(p.x-240.)*k,y=uCam.y-(p.y-uCam.z)*k;gl_Position=proj(vec3(x*cos(uTh),y,-x*sin(uTh)));}`,
   `in vec2 vQ;uniform sampler2D uTex;out vec4 o;void main(){vec4 c=texture(uTex,vQ);o=vec4(c.rgb,c.a);}`,'card');
  P.flat=prog(`layout(location=0)in vec2 aQ;out vec2 vS;void main(){vS=uVR.xy+uVR.zw*(vec2(aQ.x,-aQ.y)*.5+.5);gl_Position=vec4(aQ+uJ,0.,1.);}`,`in vec2 vS;uniform sampler2D uTex;uniform float uA;uniform vec4 uBox;out vec4 o;void main(){vec2 q=(vS-uBox.xy)/uBox.zw;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)discard;vec4 c=texture(uTex,q);o=vec4(c.rgb,c.a*uA);}`,'flat');
  P.add=prog(`layout(location=0)in vec2 aQ;void main(){gl_Position=vec4(aQ,0.,1.);}`,`uniform sampler2D uT;uniform float uW,uOut;out vec4 o;void main(){vec4 c=texelFetch(uT,ivec2(gl_FragCoord.xy),0);o=uOut>.5?vec4(c.a>0.?pow(max(c.rgb/c.a,0.),vec3(1./2.2)):vec3(0.),min(c.a,1.)):vec4(pow(c.rgb,vec3(2.2))*c.a*uW,c.a*uW);}`,'add');
  buf={one:target(w,h,gl.RGBA8,true),sum:target(w,h,gl.RGBA16F,false)};return Object.keys(T).length;
};
const lerp3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),norm=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function polar(a,b,t){let x=Math.atan2(a[0],a[2]),y=Math.atan2(b[0],b[2]);if(y-x>Math.PI)y-=2*Math.PI;if(x-y>Math.PI)y+=2*Math.PI;const z=mix(x,y,t),r=mix(Math.hypot(a[0],a[2]),Math.hypot(b[0],b[2]),t);return [r*Math.sin(z),mix(a[1],b[1],t),r*Math.cos(z)]}
function limb(n,t){const a=M.limbs[n].A,b=M.limbs[n].B,foot=/foot/.test(n);const c=foot?polar(a.c,b.c,t):lerp3(a.c,b.c,t),N=norm(foot?polar(a.n,b.n,t):lerp3(a.n,b.n,t)),up=lerp3(a.up,b.up,t),X=norm(cross(up,N)),Y=cross(N,X);return {c,N,X,Y,r:lerp3(a.r,b.r,t)}}
function state(t){                              // t 0..1 through the move
  const F=window.PATH||{};const e=F.ease?F.ease(t):ss(0,1,t),a=M.CA,b=M.CB;
  return {th:Math.PI*e,d:a.d*Math.pow(b.d/a.d,e),h:a.h*Math.pow(b.h/a.h,e),hy:mix(a.hy,b.hy,e),s:e,pose:ss(.08,.92,t),zoom:F.zoom?F.zoom(t):1,run:F.run?F.run(t):ss(.55,1,t)*1200,t};
}
function use(p,s,j,more={}){gl.useProgram(p.p);const u=p.u,set=(k,v)=>{if(!u[k])return;if(Array.isArray(v))gl['uniform'+v.length+'f'](u[k],...v);else gl.uniform1f(u[k],v)};
  set('uTh',s.th);set('uD',s.d);set('uH',s.h);set('uHy',s.hy);set('uF',M.F);set('uS',s.s);set('uPose',s.pose);set('uVR',VR);set('uJ',j);set('uRng',M.RNG);
  let i=0;for(const k in more){const v=more[k];if(v instanceof WebGLTexture){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,v);gl.uniform1i(u[k],i++)}else set(k,v)}return set}
const draw=v=>{gl.bindVertexArray(v.v);gl.drawElements(gl.TRIANGLES,v.n,gl.UNSIGNED_SHORT,0)};
function one(s,j,opt){
  gl.bindFramebuffer(gl.FRAMEBUFFER,buf.one.f);gl.viewport(0,0,W,H);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(!opt.bare){use(P.world,s,j,{uA:T.plateA,uE:T.plateE,uTrail:T.trail,uZoom:s.zoom,uRun:s.run,uDth:opt.dth||0,uCamA:[M.CA.d,M.CA.h,M.CA.hy],uCamB:[M.CB.d,M.CB.h,M.CB.hy]});draw(P.quad)}
  if(opt.empty)return;
  if(s.card){gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.disable(gl.DEPTH_TEST);const e=s.card==='E',k=e?M.CB:M.CA;use(P.card,s,j,{uTex:T['sprite'+s.card],uBox:e?[80,350,320,320]:[36,262,410,410],uCam:[k.d,k.h,k.hy]});draw(P.quad);
    if(s.full){use(P.flat,s,j,{uTex:T.fullE,uA:s.full,uBox:[-48,-104,576,1120]});draw(P.quad)}if(s.raw){use(P.flat,s,j,{uTex:T.rawA,uA:s.raw,uBox:[0,0,480,848]});draw(P.quad)}gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);return}
  for(const [n,la,lb,len,k,tile] of [['body','look_bodyA','look_bodyB',mix(11,14,s.s),16,[2.6,1.3]],['crown','look_hatA','look_hatB',2.2,3,[9,3]],['brim','look_hatA','look_hatB',2.2,3,[9,3]]]){
    const set=use(P.skin,s,j,{uDet:T[n==='body'?'body_A':n],uDet2:T[n==='body'?'body_B':n],uFur:T.fur,uLA:T[la],uLB:T[lb],uTile:tile,uLen:len,uWater:mix(15,46,s.pose)});for(let i=0;i<=k;i++){set('uShell',i/k);draw(P[n])}}
  for(const n of ['arm_l','arm_r','foot_l','foot_r']){const l=limb(n,s.pose),foot=/foot/.test(n)?1:0;const set=use(P.limb,s,j,{uTA:T[n+'_A'],uTB:T[n+'_B'],uFur:T.fur,uLA:T.look_bodyA,uLB:T.look_bodyB,uC:l.c,uX:l.X,uY:l.Y,uN:l.N,uR:l.r,uLen:foot?4:8,uFoot:foot});for(let i=0;i<=8;i++){set('uShell',i/8);draw(P.ball)}}
  {const a=M.pom.A,b=M.pom.B,set=use(P.pomp,s,j,{uStrand:T.strand,uLA:T.pom_A,uLB:T.pom_B,uXA:T.pomx_A,uXB:T.pomx_B,uC:lerp3(a.c,b.c,s.pose),uRad:mix(a.r,b.r,s.pose)});for(let i=0;i<=26;i++){set('uShell',i/26);draw(P.ball)}}
  for(const [n,o] of [['btnA',M.btnA],['btnB',M.btnB]]){const deg=Math.abs(s.th/D2R),sink=n==='btnA'?ss(52,66,deg):1-ss(50,68,deg);if(sink>.99)continue;const set=use(P.disc,s,j,{uTex:T[n],uX:o.x,uY:o.y,uRad:o.r,uCrop:[.98,0]});for(let i=0;i<=5;i++){set('uTop',i===5?1:0);set('uC',o.c.map((v,k)=>v+o.n[k]*((i-3)*1.1+(n==='btnA'?7:2)-20*sink)));draw(P.quad)}}
}
window.shot=(t,o={})=>{                         // one picture: t = moment, dt = how long the shutter is open, n = steps
  const n=o.n||1,dt=o.dt||0,F=window.PATH||{};gl.bindFramebuffer(gl.FRAMEBUFFER,buf.sum.f);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  for(let i=0;i<n;i++){const k=(i+.5)/n-.5,s=o.state?{...state(.5),...o.state}:state(Math.min(1,Math.max(0,t+k*dt)));const J=n>1?[(((i*.7548776662)%1)-.5)*2/W,(((i*.5698402910)%1)-.5)*2/H]:[0,0];const parts=[];const ka=F.a?F.a(s.t):1,ke=F.e?F.e(s.t):0;if(ka<1)parts.push([1-ka,{...s,card:'A',raw:F.raw?F.raw(s.t):0}]);if(ka*(1-ke)>0)parts.push([ka*(1-ke),s]);if(ke>0)parts.push([ke,{...s,card:'E',full:F.full?F.full(s.t):0}]);
    const dth=Math.abs(state(Math.min(1,t+dt/n)).th-state(Math.max(0,t-dt/n)).th)/2;for(const [w,q] of parts){one(q,J,{...o,dth});gl.bindFramebuffer(gl.FRAMEBUFFER,buf.sum.f);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);use(P.add,s,[0,0],{uT:buf.one.t,uW:w/n,uOut:0});draw(P.quad)}}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.BLEND);use(P.add,state(0),[0,0],{uT:buf.sum.t,uOut:1});draw(P.quad);const e=gl.getError();if(e)throw new Error('gl '+e);
  return document.getElementById('c').toDataURL('image/png').slice(22);
};
window.view=v=>{VR=v};

// fig([[th,d,h,hy,s,pose] at the moments the shutter is open]) : him alone, with alpha
window.fig=(L)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,buf.sum.f);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);const n=L.length;
  L.forEach((q,i)=>{const s={...state(.5),th:q[0]*D2R,d:q[1],h:q[2],hy:q[3],s:q[4],pose:q[5]},J=[(((i*.7548776662)%1)-.5)*2/W,(((i*.5698402910)%1)-.5)*2/H];one(s,J,{bare:true});gl.bindFramebuffer(gl.FRAMEBUFFER,buf.sum.f);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);use(P.add,s,[0,0],{uT:buf.one.t,uW:1/n,uOut:0});draw(P.quad)});
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.BLEND);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);use(P.add,state(0),[0,0],{uT:buf.sum.t,uOut:1});draw(P.quad);const e=gl.getError();if(e)throw new Error('gl '+e);return document.getElementById('c').toDataURL('image/png').slice(22)};
