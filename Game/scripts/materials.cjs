'use strict';
console.error('This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.');process.exit(1);
// Deterministic, dependency-free textile and caustic texture baker.
// Rebuild with "node scripts/materials.cjs" (Node 22 or newer).
const fs=require('node:fs'),zlib=require('node:zlib'),path=require('node:path');
const {rng,clamp,hash}=require('../web/track.js'),{sqrt,sin,cos,hypot,exp,min,max,pow,floor,abs,PI}=Math;
const r=rng(4083),T=PI*2,fract=t=>t-floor(t),byte=n=>Math.round(255*clamp(n));
function save(file,S,p){
 const word=i=>{const b=Buffer.alloc(4);b.writeUInt32BE(i);return b};
 function chunk(k,a){const s=Buffer.concat([Buffer.from(k),a]);return Buffer.concat([word(a.length),s,word(zlib.crc32(s))])}
 const lines=Buffer.alloc((3*S+1)*S);
 for(let i=0;i<S;i++)lines.set(p.subarray(i*3*S,(i+1)*3*S),i*(3*S+1)+1);
 fs.writeFileSync(path.join(__dirname,'../web/art/'+file+'.png'),Buffer.concat([
 Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',Buffer.concat([word(S),word(S),Buffer.from([8,2,0,0,0])])),
 chunk('IDAT',zlib.deflateSync(lines,{level:9})),chunk('IEND',Buffer.alloc(0))]));
}
function knit(){
 const S=512,D=S/6, p=new Uint8Array(S*S*3),z=new Float32Array(S*S).fill(-100),twist=z.slice(),dye=z.slice();
 const ix=(x,y)=>(y&(S-1))*S+(x&(S-1));
 for(let i=0;i<6;i++)for(let j=0;j<6;j++){
   let x0=i+.5+(r()-.5)*.05,y0=j+.02+(r()-.5)*.083;
   for(const k of [-1,1]){
     // Interleaved loops: a thread is an overlapping sweep of twisted fibres.
     const hue=.936+r()*.12,ph=r()*6,stretch=.991+.045*r(),pad=.229+.019*r();
     for(let l=0;l<=150;l++){
       let t=l/150,w=sin(PI*t),x=x0+k*(.294-.202*(t-.13)+.035*sin(T*t)),
         y=y0+(t-.115)*stretch*1.19,h=.051+.086*w-.19*pow(1-t,4)-.11*pow(t,7),
         rad=(.132+.104*sqrt(w))*pad/.235;
       let a=x*D,b=y*D,R=rad*D;
       for(let v=floor(b-R);v<=b+R;v++)for(let u=floor(a-R);u<=a+R;u++){
         const dx=(u-a)/R,dy=(v-b)/R,q=1-dx*dx-dy*dy;
         if(q<0)continue;
         const n=ix(u,v),phase=sin(k*dx*8.3+t*14+ph),hh=(h+rad*sqrt(q)+phase*.003)*D;
         if(hh<=z[n])continue;
         z[n]=hh;twist[n]=.52*phase+.19*sin(dx*63+t*17)+.13*sin(dx*93-t*20+2*phase);
         dye[n]=hue;
       }
     }
   }
 }
 // Secondary fibres just above the body of the yarn.
 const hair=new Float32Array(S*S);
 for(let i=0;i<31000;i++){
   let x=r()*S,y=r()*S,len=3+25*r(),v=(r()-.42)*.24,angle=1.58+(.5-r())*.69,da=(r()-.5)*.067;
   for(let j=0;j<len;j++){
     x+=cos(angle);y+=sin(angle);angle+=da;
     hair[ix(floor(x),floor(y))]+=v*sin(PI*j/len);
   }
 }
 for(let j=0;j<S;j++)for(let i=0;i<S;i++){
   const k=ix(i,j),dx=clamp(z[ix(i+1,j)]-z[ix(i-1,j)],-2,2)/2,dy=clamp(z[ix(i,j+1)]-z[ix(i,j-1)],-2,2)/2,
    n=1/hypot(dx,dy,1),height=clamp((z[k]+5)/40),
    shade=(.47+.59*height)*(.58+.33*n+.24*dy*n+.16*dx*n)*max(.38,dye[k])+twist[k]*.078+hair[k]+(r()-.5)*.112;
   p[3*k]=byte(shade*.92);p[3*k+1]=byte(height);p[3*k+2]=byte(.5+.22*dy+.18*dx+twist[k]*.09+hair[k]*.35);
 }
 save('yarn',S,p);
}
function water(){
 const S=512,p=new Uint8Array(S*S*3),fade=t=>t*t*(3-2*t);
 function noise(x,y,n,seed){
   x*=n;y*=n;
   const a=floor(x),b=floor(y),u=fade(x-a),v=fade(y-b),m=n-1;
   const f=(i,j)=>hash((i&m)+(j&m)*n+seed);
   return (f(a,b)*(1-u)+u*f(a+1,b))*(1-v)+(f(a,b+1)*(1-u)+u*f(a+1,b+1))*v;
 }
 function fbm(x,y,id){
   let t=0,s=0,w=1;
   for(let n=8;n<=256;n*=2){s+=w;t+=noise(x,y,n,id+n*n)*w;w*=.632}
   return t/s;
 }
 for(let j=0;j<S;j++)for(let i=0;i<S;i++){
   const x=i/S,y=j/S,n=fbm(x,y,431),m=fbm(x,y,82193);
   const u=(x+.101*(n-.5))*11,v=(y+.138*(m-.5))*11;
   let a=10,b=10;
   for(let l=floor(v)-1;l<floor(v)+2;l++)for(let k=floor(u)-1;k<floor(u)+2;k++){
     const id=(k+11)%11+(l+11)%11*11;
     let d=hypot(k+.15+.7*hash(800+id)-u,l+.15+.7*hash(42+id)-v);
     if(d<a){b=a;a=d}else if(d<b)b=d;
   }
   const q=(j*S+i)*3;
   p[q]=byte(.5+1.58*(n-.5));p[q+1]=byte(.5+1.62*(m-.5));
   p[q+2]=byte(.71*exp(-9.2*(b-a))+.29*exp(-3.1*(b-a)));
 }
 save('ripples',S,p)
}
knit();water();
