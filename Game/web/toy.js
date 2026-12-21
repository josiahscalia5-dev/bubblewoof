'use strict';
((B)=>{
 const {PI,TAU,add,mul,sub,sum,shift,norm,cross,turn,frame,pos,rng,clamp,smooth,hash,Mesh,Geometry,Program}=B;
 const {cos,sin,exp,pow,min,max,abs,sqrt,sign}=Math;
 // Pip is a volume, assembled in a seated rest pose. The approved painting
 // is the albedo reference for his back. UVs are authored in its pixel space.
 // Bind once in model space, never in screen space or to a camera-facing quad.
 const lens=.84,step=.000576/lens,tan=.187,c=cos(tan),s=sin(tan);
 const yp=y=>(.5-.842)/lens+(1392-y)*step;
 const depth=(y,z)=>(4.08+z)/(c+yp(y)*s);
 function point(x,y,d){
   return [(x-470)*step*d,2.54+d*(yp(y)*c-s),-4.08+d*(c+yp(y)*s)];
 }
 function makePip(){
   const mesh=new Mesh(),rand=rng(392867);
   let verts=0;
   const place=(p,n,x,y,part)=>mesh.vertex(p,n,part+x/941,y/1672);
   // The spherical pieces have separate depth radii. The knitted fibres on
   // the outline are small 3D tufts, individually rooted in the plush.
   function piece(part,x,y,w,h,deep,z=0,angle=0,fuzz=0,n=32,m=21,flat=1){
     const ca=cos(angle),sa=sin(angle),d0=depth(y,z);
     const at=(a,b)=>{
       let rx=cos(a)*sin(b),ry=cos(b),rz=sin(a)*sin(b);
       const round=v=>sign(v)*pow(abs(v),flat);
       const u=round(rx)*w,v=round(ry)*h,qx=u*ca-v*sa,qy=u*sa+v*ca;
       const px=x+qx,py=y+qy;
       const p=point(px,py,d0+rz*deep*.00291);
       const normal=norm([rx*ca/w-ry*sa/h,-rx*sa/w-ry*ca/h,rz/deep]);
       return {p,normal,px,py};
     };
     mesh.grid(n,m,(a,u,v)=>{
       let {p,normal,px,py}=at(u*TAU,v*PI);
       place(p,normal,px,py,part);
     });
     if(!fuzz)return;
     for(let j=0;j<fuzz;j++){
       const a=TAU*rand(),b=Math.acos(rand()*2-1);
       let {p,normal,px,py}=at(a,b);
       const k=part===2?.036:part===1?.022:.031,lon=k*(.37+rand()*.8);
       let ac=norm([normal[2],rand()-.5,-normal[0]]),ac2=cross(normal,ac);
       let t=turn(ac,ac2,TAU*rand()),bright=rand();
       const tip=add(shift(p,normal,lon),[.009*(rand()-.5),-.007*rand(),.01*(rand()-.5)]);
       const dist=(.10+rand()*.18)*k;
       const i=place(shift(shift(p,t,-dist),normal,-.007),normal,px,py,part);
       place(shift(shift(p,t,dist),normal,-.007),normal,px,py,part);
       place(tip,normal,px+(bright-.5)*3,py-2,part);
       mesh.i.push(i,i+1,i+2);
     }
   }
   // Pink body, outstretched plush arms, short heels and embroidered soles.
   piece(0,470,1256,157,132,143,0,0,2300,40,26,.966);
   for(const k of [-1,1]){
     piece(1,470+k*181,1211,48.6,29.8,31,-.006,-.225*k,560,24,15,.87);
     piece(3,470+k*134.2,1336,43.4,52.3,64,-.129,.592*k,240,26,16,.979);
     piece(4,470+k*144.7,1337,40.9,50.6,33,-.19,.61*k,0,29,16);
   }
   const rings=[
     [1181,13,20],[1185,86,15],[1181,121,17],[1175,141,18],
     [1161,146,23],[1138,144,19],[1121,142,11],
     [1118,136,8],[1115,127,9],[1108,128,7],[1092,123,7],
     [1076,113,6],[1061,96,7],[1046,76,9],[1030,55,9],[1023,32,8],[1022,0,3]
   ];
   mesh.grid(84,rings.length-1,(m,u,v,i,j)=>{
     const [height,width,offset]=rings[j],a=u*TAU,back=sin(a);
     const rr=width+cos(a*34)*min(1,width/92)*(j<9?1.432:.766);
     const x=470+cos(a)*rr, y=height+offset*back*back;
     const z=rr*.00293*back;
     const p=point(x,y,depth(y,-abs(z)));p[2]=z;
     const contact=point(x,y,depth(y,-.00293*rr))[1];
     let g=Math.abs(back);
     p[1]=contact+(p[1]-contact)*(.355+.645*smooth(0,.67,g));
     p[0]=x===470?0:Math.sign(x-470)*Math.abs(x-470)*step*depth(y,-.052);
     let up=j<4?-.91:j<7?.10:j===7?.42:j<10?.086:(j-9)*.27;
     place(p,norm([cos(a),up,sin(a)]),x,y,5)
   });
   piece(2,470,994,90.1,68.95,76,-.016,0,3240,36,26,.987);

   return mesh;
 }
 const toyV=`
 uniform vec3 uBase,uSide,uUp,uAhead;
 out vec3 nn,wp,lp;
 out vec2 uv;
 flat out float part;
 void main(){
    wp=uBase+uSide*V.x+uUp*V.y+uAhead*V.z;
    lp=V;nn=N;part=floor(UV.x);uv=vec2(fract(UV.x),UV.y);
    gl_Position=project(wp);
 }
 `;
 const toyF=`
 in vec2 uv;
 flat in float part;
 in vec3 nn,wp,lp;
 uniform vec3 uSide,uUp,uAhead;
 uniform float uTwinkle;
 out vec4 outputColor;
 float oval(vec2 v,vec2 radius){return length(v/radius)-1.;}
 float line(vec2 p,float x,float y,float w,float arc){
   float a=(p.x-x)/w;
   return length(vec2(max(abs(a)-1.,0.)*w,p.y-y-arc*(1.-min(1.,a*a))));
 }
 void main(){
    int id=int(part+.5);
    vec3 n=normalize(nn),v=normalize(uEye-wp);
    vec3 worldN=n.x*uSide+n.y*uUp+n.z*uAhead;
    float face=dot(v,uAhead);
    float front=smoothstep(-.64,.27,face);
    vec3 art=texture(tPlush,uv).rgb;
    if(id==2)art=mix(art,vec3(.302,.049,.443),.44*sat(n.x*n.x)*sat(art.b+.36*art.g));
    vec3 fur=texture(tKnit,lp.xy*vec2(5.7,4.62)+lp.z*.47).rgb;
    float lamp=.55+.45*cos((uS-9.)*.5325);
    float lit=sat(dot(n,normalize(vec3(.4,.72,.48))));
    float silk=pow(1.-sat(abs(dot(worldN,v))),3.2);
    vec3 fleece=texture(tPlush,(vec2(470.,1257.)+vec2(clamp(lp.x*172.,-102.,102.),clamp((.4-lp.y)*106.,-49.,56.)))/vec2(941.,1672.)).rgb;
    vec3 body=mix(vec3(.99,.326,.521),fleece,.295)*(.641+.302*lit+.128*fur.r+.056*fur.b);
    body+=vec3(.28,.138,.149)*smoothstep(-.66,.93,n.y)+.12*vec3(.92,.49,.275)*smoothstep(.31,.84,n.z);
    body+=vec3(.48,.23,.31)*silk;
    if(id==0){
      float shade=smoothstep(.525,.872,lp.y);
      body*=1.-.36*shade;
      vec2 p=vec2(abs(lp.x),lp.y);
      float blush=1.-smoothstep(.0,.135,distance(p,vec2(.243,.424)));
      body=mix(body,vec3(1.,.267,.409),blush*.82);
      float aa=max(.0026,fwidth(p.y)*.75);
      vec3 plum=vec3(.206,.026,.10);
      float eye=line(p,.168,.493,.078,.026);
      float brow=line(p,.168,.602,.052,.011);
      float nose=oval(p-vec2(.008,.446),vec2(.015,.009));
      vec2 q=vec2(p.x,p.y-.402);
      float t=min(1.,p.x/.116);
      float smile=max(q.y-(.006+t*t*.038),-q.y-(.062-t*t*.106));
      float tongue=oval(q-vec2(0.,-.067),vec2(.082,.041));
      vec3 mouth=mix(plum,vec3(1.,.398,.484),1.-smoothstep(-.035,.035,tongue));
      float mask=smoothstep(.047,.19,lp.z);
      body=mix(body,mouth,(1.-smoothstep(-aa,aa,smile))*mask*step(t,.999));
      body=mix(body,plum,mask*(1.-smoothstep(-aa,aa,min(eye-.009,brow-.006))));
      body=mix(body,plum,mask*(1.-smoothstep(-.13,.13,nose)));
      body+=.36*mask*exp(-66000.*dot(p-vec2(.008,.45),p-vec2(.008,.45)));
      vec2 smileUv=vec2(273.-lp.x*220.-16.*smoothstep(.22,.378,-lp.x),547.-(lp.y-.444)*244.);
      vec3 smileArt=texture(tSmile,smileUv/vec2(480.,848.)).rgb;
      float weight=(1.-smoothstep(.247,.377,p.x))*smoothstep(.20,.305,p.y)*(1.-smoothstep(.656,.736,p.y))*mask;
      body=mix(body,smileArt,weight);
    }else if(id==2||id==5){
      vec2 tex=vec2(atan(lp.x,lp.z)*.96,lp.y*3.52);
      vec3 k=texture(tKnit,tex).rgb;
      float rib=pow(.5+.5*cos(atan(lp.x,lp.z)*34.),.7);
      body=mix(vec3(.224,.033,.371),vec3(.641,.188,.818),.31*lit+.64*k.r+.18*rib);
      body+=vec3(.18,.099,.21)*silk;
      if(id==2)body=mix(art,body,.175);
      if(id==5){
        float cuff=smoothstep(.83,.908,lp.y);
        vec2 q0=vec2(470.+lp.x*213.,1157.+(lp.y-.851)*-319.);
        vec2 q1=vec2(470.+lp.x*179.,1089.+(lp.y-1.051)*-197.);
        vec2 woolUv=mix(vec2(q0.x,clamp(q0.y,1135.,1182.)),vec2(q1.x,clamp(q1.y,1065.,1109.)),cuff);
        vec3 textile=texture(tPlush,woolUv/vec2(941.,1672.)).rgb;
        body=mix(body,textile,.51)+.057*silk;
        vec2 q=vec2(lp.x+.278,lp.y-.821);
        float button=oval(q,vec2(.064,.079));
        float hole=length(abs(q)-vec2(.017,.023));
        vec3 coin=mix(vec3(.94,.492,.027),vec3(1.,.784,.062),.6+.32*sin(q.y*39.))+.37*smoothstep(-.18,0.,button);
        vec3 ochre=mix(vec3(.38,.069,.012),coin,smoothstep(.010,.015,hole));
        body=mix(body,ochre,step(.109,lp.z)*(1.-smoothstep(-.06,.01,button))*(1.-smoothstep(.0,.21,lp.z)));
        vec2 cap=vec2(237.-lp.x*346.,475.-(lp.y-.755)*318.);
        vec3 capArt=texture(tSmile,cap/vec2(480.,848.)).rgb;
        float a=smoothstep(.017,.15,lp.z)*(1.-smoothstep(.922,1.12,length((cap-vec2(245.,445.))/vec2(125.,116.))));
        body=mix(body,capArt,a*smoothstep(.737,.803,lp.y));
      }
    }else if(id==4)body=mix(body,art,smoothstep(.6,1.,-n.z));
    float weight=smoothstep(-.41,.06,n.z)*front;
    if(id==2)weight=max(weight,smoothstep(.24,.96,abs(n.x))*.62);
    if(id==5&&max(art.g,art.b)>art.r*1.85&&art.g>.58)art=mix(art,vec3(.671,.24,.756),.64);
    
    vec3 col=mix(art,body,max(weight,front*.93));
    float side=smoothstep(.42,.86,abs(n.x))*(1.-smoothstep(.12,.66,abs(face)));
    if(id==0||id==1||id==3||id==4){
       vec3 fluff=vec3(1.,.335,.576)*(.72+.295*lit+.24*fur.r+.06*fur.b)+vec3(.082,.052,.069)*silk;
       col=mix(col,fluff,side);
    }
    if(id==5){
       vec3 k=texture(tKnit,vec2(atan(lp.x,lp.z)*.94,lp.y*4.21)).rgb;
       float rib=.5+.5*cos(atan(lp.x,lp.z)*34.);
       vec3 wool=mix(vec3(.16,.01,.27),vec3(.66,.224,.887),.04+.27*lit+.49*k.r+.23*rib);
       col=mix(col,wool,side);
    }
    if(id==2)col=mix(col,texture(tPlush,vec2(470.+127.*lp.z,995.-134.*(lp.y-1.34))/vec2(941.,1672.)).rgb,side*.956);
    if(id==5)col+=.064*silk;
    // A warm travelling rim, with cool light under the fur reflected by the pool.
    col=col*(.91+.081*lamp)+vec3(.066,.032,.121)*silk;
    col+=vec3(.125,.048,.043)*(lamp*silk+.29*uTwinkle);
    col+=vec3(.008,.142,.208)*falloff(.26,-.012,lp.y);
    outputColor=vec4(col,1.);
 }
 `;
 class Toy{
   constructor(gl){this.geo=new Geometry(gl,makePip());this.shader=new Program(gl,toyV,toyF)}
   draw(rd){
     const g=rd.g,t=rd.time,w=frame(g.s), {R,U,F}=w;
     const land=g.t-g.lastLand;
     const rest=1-smooth(0,.11,g.jump),bounce=.029*sin(t*6.83)+.011*sin(t*13.71);
     const recoil=land<.55?-.104*sin(land*17.1)*exp(-6.4*land):0;
     const rise=rest*(bounce+recoil-.026);
     const C=pos(w,g.x,g.jump+rise-.062*g.orbit,0);
     const yaw=clamp(.025*g.vx,-.13,.13);
     const r=turn(R,F,-yaw),forward=turn(F,R,yaw);
     this.shader.use(rd).vec('uBase',C).vec('uSide',r).vec('uUp',U)
       .vec('uAhead',forward).val('uTwinkle',1-smooth(.0,.21,g.t-g.lastButton));
     this.geo.draw();
   }
 }
 Object.assign(B,{Toy,makePip});
})(BW);
