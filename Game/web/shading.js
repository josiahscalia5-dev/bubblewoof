'use strict';
((B)=>{
 const solidV=`
 out vec3 p,world,n;
 out vec2 uv;
 flat out vec4 dye,info;
 void main(){
   p=V;uv=UV;n=normal(N);world=transform(V);
   dye=iColor;info=vec4(iR.w,iU.w,iF.w,iC.w);
   gl_Position=project(world);
 }
 `;
 const gold=`
 vec3 polished(vec3 n,vec3 view,vec3 albedo){
   vec3 r=reflect(-view,n);
   vec3 l=normalize(vec3(-.42,.78,-.44));
   float noV=abs(dot(view,n));
   float rim=pow(1.-min(1.,noV),3.);
   float sky=r.y*.64+r.x*.31+sin(5.*r.z+2.*r.x)*.10;
   float a=.23+.55*abs(.46+sky)+.13*cos(17.*sky)+.071*sin(72.*sky);
   a+=.47*smoothstep(.44,.52,r.y)+.138*sat(dot(n,l));
   a+=.44*pow(1.-sat(abs(sky+.45)),9.);
   float flashes=pow(sat(dot(r,l)),24.)+pow(sat(dot(r,normalize(vec3(.8,.3,-.39)))),33.);
   float line=pow(sat(1.-abs(sky-.17)),29.)+.63*pow(sat(1.-abs(sky+.61)),32.);
   float sheen=pow(sat(abs(r.z)),30.);
   vec3 c=albedo*(vec3(.27,.129,.067)+vec3(.823,.746,.72)*a);
   c+=vec3(.29,.11,.25)*rim+vec3(.10,.063,.16)*sheen;
   c+=vec3(1.,.88,.63)*(flashes*1.1+line*.77);
   return c;
 }
 vec3 spectrum(float t){return .54+.46*cos(T*(t+vec3(0.,.66667,.33333)));}
 vec3 porcelain(vec3 n,vec3 v,vec3 tint){
   float fresnel=pow(1.-sat(abs(dot(n,v))),2.5);
   float b=dot(n,vec3(-.38,.77,-.50));
   vec3 c=mix(vec3(.51,.361,.783),vec3(.927,.827,1.),sat(.53+n.y*.55));
   c+=vec3(.18,.151,.176)*sat(b);
   float spec=pow(sat(dot(reflect(-v,n),vec3(-.44,.69,-.56))),16.);
   return c*tint+vec3(.34,.3,.4)*spec+vec3(.2,.29,.3)*fresnel;
 }
 `;
 const solidF=gold+`
 in vec3 p,world,n;
 in vec2 uv;
 flat in vec4 dye,info;
 out vec4 outputColor;
 void main(){
   float z=1./gl_FragCoord.w;
   vec3 v=normalize(uEye-world),m=normalize(n);
   int kind=int(info.x+.5);
   vec3 c=dye.rgb;
   if(kind==0){
     c=polished(m,v,c);
   }else if(kind==1){
     // Frosted warm globe. Bright centre to amber glass rim.
     float f=abs(dot(v,m));
     c=mix(c,vec3(1.,1.,.94),smoothstep(.03,.66,f));
     c+=vec3(.21,.1,.02);
   }else if(kind==2){
     c=porcelain(m,v,c);
     c+=.014*texture(tNoise,p.xy*.41+p.z*.17).rgb;
     c*=.72+.28*smoothstep(-.94,.31,p.y);
   }else if(kind==3){
     float h=abs(dot(v,m));
     c=mix(c,vec3(1.),.98*smoothstep(.28,.98,h));
   }else if(kind==4){
     c*=.7+.38*dot(m,vec3(-.32,.75,-.52));
     c+=.23*polished(m,v,dye.rgb)+.11;
   }else if(kind==5){
     // Thick rainbow enamel; the inner lip is an uninterrupted light source.
     float f=sin(uv.y*T);
     float r=cos(uv.y*T);
     c=pow(spectrum(uv.x+.067),vec3(1.91));
     c+=.026+.084*abs(f)+.035*cos(uv.x*T*26.);
     c=mix(c,vec3(1.),smoothstep(.61,.93,-r)*.98);
     c+=.149*pow(sat(abs(f)),28.);
     c+=vec3(.13,.14,.19)*pow(1.-abs(dot(v,m)),2.);
   }else if(kind==14){
     // Concentric enamel, from a yellow inner lip to a violet outer band.
     float k=sat(.5+.5*cos(uv.y*T));
     c=mix(vec3(1.,.078,.23),vec3(1.,.49,.016),smoothstep(.025,.15,k));
     c=mix(c,vec3(1.,.94,.023),smoothstep(.15,.28,k));
     c=mix(c,vec3(.04,1.,.33),smoothstep(.30,.43,k));
     c=mix(c,vec3(.015,.79,1.),smoothstep(.43,.59,k));
     c=mix(c,vec3(.16,.13,1.),smoothstep(.60,.77,k));
     c=mix(c,vec3(.76,.023,1.),smoothstep(.76,.92,k));
     c+=.042+.07*pow(1.-abs(dot(m,v)),4.);
   }else if(kind==15){
     // A bronze-edged pair of dark convex glass leaves. Each moves
     // laterally behind the collar. No pane remains in the aperture.
     float open=info.y;
     float r=length(p.xy);
     if(r>1.||abs(p.x)<open)discard;
     vec2 q=vec2(abs(p.x)-open,p.y);
     float rr=min(.999,length(q));
     vec3 t=texture(tKnit,q*.83+vec2(.31,.01)).rgb;
     vec3 room=texture(tRoom,vec2(.81,.22)+.122*vec2(sign(p.x)*q.x,-q.y)).rgb;
     c=mix(vec3(.083,.036,.104),vec3(.138,.096,.208),q.y*.55+.61);
     c+=room*(.085+.118*pow(rr,3.))+.033*t;
     c+=vec3(.46,.172,.046)*pow(rr,6.);
     c+=vec3(.29,.146,.06)*exp(-2360.*square(rr-.832));
     c+=vec3(.81,.48,.19)*exp(-987.*square(rr-.966));
     float spec=pow(sat(1.-abs(dot(q,vec2(.36,.67))-.57)),28.);
     c+=vec3(.48,.39,.27)*spec;
     float arc=atan(q.y,q.x);
     c+=vec3(.69,.35,.068)*exp(-640.*square(rr-.76))*pow(sat(cos(17.*arc)),4.);
     c+=vec3(.49,.27,.09)*exp(-222.*square(q.x-.13))*smoothstep(.49,.73,q.y);
     c*=.56+.44*smoothstep(.002,.011,q.x);
     c+=vec3(.89,.512,.113)*exp(-37201.*square(q.x-.014));
     c+=vec3(1.,.66,.193)*exp(-6.*q.x)*smoothstep(.0,.11,open);
   }else if(kind==16){
     float r=length(p.xy)*6.2;
     if(r<3.135)discard;
     vec3 plush=texture(tKnit,vec2(atan(p.y,p.x)*2.1,r*.53)).rgb;
     c=vec3(.425,.16,.475)*(.4+.83*plush.r)*(.763+.192*cos(11.*r));
     c+=vec3(.64,.21,.031)*exp(-3.21*abs(r-4.05));
     c+=vec3(.39,.166,.028)*pow(sat(dot(normalize(p.xy),vec2(-.34,.95))),6.);
   }else if(kind==17){
     vec2 u=p.xy;
     float shaft=atan(u.x,1.22-u.y);
     c=mix(vec3(.937,.458,.063),vec3(1.,.689,.241),1.-sat(length(u)));
     c+=vec3(1.,.594,.28)*(.04+.224*pow(sat(cos(shaft*31.+.49*sin(.8*uTime))),5.));
     c+=vec3(.65,.636,.47)*exp(-3.5*length(u-vec2(0.,.64)));
   }else if(kind==6){
     float rad=length(p.xz);
     vec3 metal=polished(m,v,vec3(1.,.62,.075));
     c=.74*metal+vec3(.61,.219,.012)*sat(m.y*.71+.41);
     if(p.y>.02 && rad<.815){
       float d=length(abs(p.xz)-.228);
       // Recessed, bevelled four-hole button face.
       vec3 face=mix(vec3(1.,.94,.16),vec3(1.,.56,.016),smoothstep(.36,.84,rad));
       face+=.16*sin(3.4*p.x+2.2*p.z+uTime*3.);
       float aa=min(.056,.5*fwidth(d));
       vec3 hole=mix(vec3(.242,.053,.025),vec3(.837,.23,.021),sat(4.3*d));
       face=mix(hole,face,smoothstep(.136-aa,.163+aa,d));
       face+=vec3(.6,.54,.19)*falloff(.822,.764,rad)*pow(sat(1.-abs(d-.17)),72.);
       c=mix(face,c,smoothstep(.76,.814,rad));
     }
     c+=.47*vec3(1.,.74,.16)*pow(1.-abs(dot(v,m)),4.);
     c+=vec3(1.,.88,.49)*.71*exp(-55.*abs(rad-.947))*step(.02,p.y);
   }else if(kind==7||kind==9){
     vec2 local=vec2(p.x,-p.y);
     float r=length(local);
     if(r>1.)discard;
     // The warm laundry room is always on the other side of the glass.
     vec3 home=texture(tBasket,(vec2(281.,330.)+local*55.)/vec2(512.,1024.)).rgb;
     vec3 nursery=texture(tRoom,vec2(.291,.101)+local*vec2(.083,.082)).rgb;
     c=kind==9?home:mix(nursery,home,info.y);
     c+=vec3(.47,.29,.076)*(.24+pow(r,3.));
     c+=vec3(.69,.56,.51)*pow(sat(1.-abs(r-.945)),30.);
     c+=vec3(.35,.21,.108)*smoothstep(.64,.88,-p.x*.88+p.y*.41);
     c+=.14*pow(sat(abs(dot(v,m))),3.);
   }else if(kind==8){
     float fr=abs(dot(m,v));
     float edge=smoothstep(.89,1.,1.-fr);
     vec3 g=texture(tNoise,vec2(uv.x*3.,uv.y*.7-uTime*.12)).rgb;
     c*=.53+.63*g.r+.26*g.b;
     c+=vec3(.40,.22,.35)*(1.-fr*fr)+.16*edge;
     c+=vec3(.46,.48,.34)*pow(sat(1.-abs(fr-.72)),38.);
     c+=vec3(.22,.16,.12)*smoothstep(.75,.95,p.y);
   }else if(kind==10){
     c=mix(c,vec3(1.,.77,.21),.32+.57*abs(dot(m,v)));
     c+=.29*polished(m,v,dye.rgb);
   }else if(kind==11){
     // Foamy crest with narrow, falling veins and refracted caustics.
     vec3 flow=texture(tNoise,p.xz*vec2(1.41,.38)+vec2(.026,.61)*uTime).rgb;
     vec3 f=texture(tNoise,p.xz*vec2(3.47,.74)+.051*flow.xy+vec2(0.,.47)*uTime).rgb;
     float edge=smoothstep(.0,.96,p.y+.17*flow.y);
     float gloss=pow(sat(1.-abs(dot(v,m))),2.);
     c=mix(vec3(.026,.43,.71),vec3(.02,.82,.91),.72*edge+.25*flow.y);
     c+=vec3(.15,.28,.32)*flow.b+vec3(.068,.20,.23)*f.b;
     c+=vec3(.16,.32,.4)*gloss;
     c=mix(c,vec3(.92,.99,1.),smoothstep(.73,1.32,p.y+.25*f.g+.14*flow.r));
     c+=.13*pow(f.r+.11,4.);
   }else if(kind==12){
     // Sky-blue ribbons and fine silver threads run down each sheet.
     float top=uv.y;
     vec2 st=vec2(uv.x*4.+info.y,top*.73+uTime*1.114);
     vec3 stream=texture(tNoise,st).rgb;
     float vein=texture(tNoise,st*vec2(4.75,1.45)+stream.rg*.102).b;
     float hair=texture(tNoise,st*vec2(10.67,.88)).g;
     float ray=pow(sat(.44+.5*cos(25.*uv.x+.21*stream.r+info.y)),4.);
     if(abs(p.x)>.926+.115*stream.r)discard;
     c=mix(vec3(.179,.312,.608),vec3(.264,.746,.871),.18+.65*stream.g+.14*ray);
     c+=vec3(.35,.28,.19)*(vein+.63*stream.b+.28*hair);
     c+=vec3(.155,.182,.12)*ray+vec3(.46,.42,.39)*pow(hair,4.);
     c=mix(c,vec3(.93,.957,1.),(1.-smoothstep(.0,.19,top+.06*stream.g))+.44*smoothstep(.77,1.,top));
     c+=vec3(.9,.907,.786)*pow(sat(vein*.23+.65*stream.g+.38*hair),12.);
   }else if(kind==13){
     vec3 yarn=texture(tKnit,uv*vec2(4.,1.7)).rgb;
     c*=.46+.38*sat(m.y*.7+.55)+.47*yarn.g;
     c+=vec3(.13,.07,.14)*pow(1.-abs(dot(v,m)),2.);

   }
   outputColor=vec4(mist(c,z),1.);
 }
 `;
 const bubbleF=gold+`
 in vec3 p,world,n;
 in vec2 uv;
 flat in vec4 dye,info;
 out vec4 outputColor;
 void main(){
   vec3 m=normalize(n), v=normalize(uEye-world);
   float d=dot(v,m);
   if(d<0.)discard;
   vec3 r=reflect(-v,m);
   float f=pow(sat(1.-d),1.42);
   float phase=dot(r,vec3(.24,.29,.16))+.52*m.y+.13*sin(6.*m.x+uTime*.55+info.y);
   vec3 g=spectrum(phase+1.15*f+.18*info.y);
   vec3 c=vec3(.29,.15,.44)+.76*g;
   float sp1=pow(sat(dot(r,vec3(-.54,.76,-.36))),21.);
   float sp2=pow(sat(dot(r,vec3(.45,.86,.2))),56.);
   float ring=pow(sat(1.-abs(d-.34)),20.);
   float glint=pow(.5+.5*sin(atan(r.x,r.y)*11.+uTime),9.)*pow(sat(1.-abs(r.z-.42)),5.);
   float a=.12+.84*f+.42*ring+glint*.64+sp1+sp2;
   c+=vec3(.82,.84,.7)*(sp1*2.+sp2*1.68+glint*.45+ring*.34+f*.44);
   c+=vec3(.19,.16,.17)*pow(1.-d,2.);
   if(info.x>.5){
     c=mix(dye.rgb,vec3(1.,.92,1.),sat(a));a=.38+.45*a;
   }
   outputColor=vec4(mist(c,1./gl_FragCoord.w),min(1.,a)*info.w);
 }
 `;
 // Screen-facing, soft edged sprites with depth-tested additive bloom.
 const fxV=`
 out vec2 q;
 flat out vec4 dye;
 flat out float kind;
 void main(){
   q=V.xy;dye=vec4(iColor.xyz,iC.w);kind=iR.w;
   gl_Position=project(transform(V));
 }
 `;
 const fxF=`
 in vec2 q;
 flat in vec4 dye;
 flat in float kind;
 out vec4 outputColor;
 void main(){
   float d=dot(q,q),z=1./gl_FragCoord.w,b=max(0.,1.-d);
   float a=b*b*b;
   int k=int(kind+.5);
   if(k==1){ // Four pointed twinkle
     vec2 t=abs(q);
     a=1.7*exp(-28.*d)+exp(-54.*t.x)*b*b+exp(-54.*t.y)*b*b;
     a+=.64*exp(-32.*abs(t.x-t.y))*pow(b,7.);
   }else if(k==2){ // Metallic stardust
     a=falloff(1.,.13,d)+.26*exp(-6.*d);
   }else if(k==3){ // Lit spray
     a=.23*b+.77*falloff(.86,.28,d);
   }else if(k==4){ // Thin, white-hot filament
     a=exp(-6.*q.y*q.y)*falloff(1.,.57,abs(q.x));
   }else if(k==5){ // Lamp halo with pronounced core
     a=.38*a+.62*exp(-12.*d);
   }
   outputColor=vec4(dye.rgb,dye.a*a*(1.-smoothstep(30.,76.,z)));
 }
 `;
 Object.assign(B,{solidV,solidF,bubbleF,fxV,fxF,gold});
})(BW);
