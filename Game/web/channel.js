'use strict';
((B)=>{
 const {PI,TAU,frame,pos,turn,shift,sum,Geometry,Mesh,Program,starts,FINISH}=B;
 const {sin,cos,floor,min,max}=Math;
 const EDGE=3.78,ARC=4.86,HEIGHT=.96,SPACING=11.8,OFFSET=9;
 const trackV=`
 out vec3 n,world;
 out vec2 uv;
 out float nx;
 void main(){
   world=V;uv=UV;n=N;
   gl_Position=project(V);
   #ifdef OUTER_DRUM
   // Far steel stays behind the glass, even down the axis of the drum.
   gl_Position.z=min(gl_Position.z,.99998*gl_Position.w);
   #endif
 }
 `;
 // The outside drum has a straight world axis, independent of the tube.
 // Perforated steel, pressed ribs and two reflected bands of pastel light.
 const steelF=`
 in vec3 n,world;
 in vec2 uv;
 out vec4 outputColor;
 void main(){
   float z=1./gl_FragCoord.w;
   vec3 v=normalize(uEye-world),m=normalize(n);
   float a=uv.x+.128*uTime,s=uv.y;
   // Large luminous ports set in the pressed, brushed steel drum.
   vec2 lattice=vec2(a*27./T,s/6.0);
   vec2 cell=fract(lattice)-.5;
   float r=length(cell),ring=abs(fract(s/24.)-.5)*24.;
   float rib=abs(sin(3.*a));
   float aa=clamp(fwidth(r),.006,.085);
   float cavity=1.-smoothstep(.155-aa,.155+aa,r);
   float rim=exp(-480.*square(r-.202));
   float brush=texture(tNoise,vec2(s*.25,a*.84)).r;
   float stripe=cos(9.*a+s*.026+sin(.34*s)*.14);
   float glow=sin(3.*a-s*.016+sin(a*6.)*.17);
   float light=.61+.19*stripe+.15*sin(17.*a)+.1*brush;
   vec3 tint=mix(vec3(.52,.25,.98),vec3(1.,.36,.67),.5+.5*glow);
   vec3 steel=vec3(.206,.271,.375)*light+tint*(.101+.107*pow(abs(glow),4.));
   float sky=dot(reflect(-v,m),vec3(.32,.79,-.56));
   steel+=vec3(.23,.25,.31)*pow(sat(.5+.5*cos(17.*sky+.18*stripe)),6.);
   steel+=.22*vec3(.88,.78,.98)*pow(sat(stripe),8.);
   steel+=.17*tint*exp(-50.*rib*rib);
   steel+=rim*(.076+.21*cell.y+.12*cell.x);
   steel*=1.-.6*exp(-17.*square(ring-.35));
   steel+=vec3(.64,.72,.85)*.73*exp(-39.*ring*ring);
   steel+=tint*.53*exp(-1.6*ring);
   float mask=smoothstep(.43,1.17,ring);
   vec3 bulb=vec3(.9,.96,1.)+.27*tint;
   steel+=mask*bulb*(1.15*cavity+.38*exp(-30.*r*r)+.1*exp(-9.*r*r));
   outputColor=vec4(mix(steel,vec3(.32,.27,.44),smoothstep(61.,252.,z)*.93),1.);
 }
 `;
 const tubeF=`
 in vec3 n,world;
 in vec2 uv;
 out vec4 outputColor;
 void main(){
   float z=1./gl_FragCoord.w;
   vec3 v=normalize(uEye-world),m=normalize(n);
   float s=uv.y,theta=uv.x;
   float facing=dot(m,v);
   float fr=pow(1.-abs(facing),2.4);
   vec3 r=reflect(-v,m);
   float d=cos(theta*2.-.2*sin(s*.12));
   float stroke=.5+.5*cos(6.*theta+.17*sin(s*.11)+.4*r.z);
   float windows=pow(stroke,26.)*(.57+.43*cos(.355*s));
   float line=abs(sin(2.*theta+.48+.09*r.y));
   float gleam=exp(-1520.*line*line)+.32*exp(-110.*line*line);
   float reflection=pow(sat(dot(r,normalize(vec3(-.33,.82,-.39)))),14.);
   float film=pow(sat(1.-abs(d-.45)),27.);
   float joint=abs(fract((s-627.)/14.)-.5)*14.;
   float band=exp(-31.*joint*joint);
   float lip=exp(-650.*square(joint-.115));
   float rail=abs(sin(theta)+.432);
   float shoulder=abs(sin(theta)+.185);
   float lipGlass=smoothstep(.13,.19,-sin(theta))*falloff(.42,.32,-sin(theta));
   float rim=exp(-9900.*square(shoulder-.009))+.46*exp(-1150.*shoulder*shoulder);
   float waterline=exp(-1100.*rail*rail);
   vec3 tint=mix(vec3(.116,.77,.97),vec3(.954,.32,.78),.5+.5*r.x);
   vec3 c=mix(vec3(.52,.86,1.),tint,.57);
   c=mix(c,vec3(.55,.49,.73),band);
   float highlight=.36*film+.73*windows+.48*gleam+.79*reflection+.52*fr;
   c+=vec3(.75,.91,1.)*highlight+vec3(.61,.94,.97)*lip;
   c+=vec3(.21,.5,.81)*waterline+vec3(.58,.64,.72)*rim;
   c+=vec3(.22,.31,.42)*exp(-5400.*square(shoulder-.045));
   c+=vec3(.24,.38,.64)*smoothstep(.05,.42,-sin(theta));
   c=mix(c,vec3(.24,.57,.87)+.33*reflection,.5*lipGlass);
   float alpha=.035+.27*lipGlass+.19*fr+.14*band+.34*lip+.48*highlight+.49*waterline+.55*rim;
   alpha*=facing>0.?1.:.48;
   alpha*=smoothstep(619.,631.,s)*(1.-smoothstep(1093.,1105.,s));
   outputColor=vec4(mist(c,z),sat(alpha));
 }
 `;
 const tunnelF=B.gold+`
 in vec3 n,world;
 in vec2 uv;
 out vec4 outputColor;
 void main(){
   float z=1./gl_FragCoord.w;
   float s=uv.y;
   if(s>627.&&s<1098.)discard;
   float phase=T*(s-9.)/11.8;
   vec2 st=vec2(s,uv.x)+vec2(.033*cos(uv.x*2.3),.065*sin(s*1.8));
   vec3 wool=texture(tKnit,st*vec2(.433,.50)).rgb;
   float braid=cos(st.x*3.19484+.31*sin(st.y*.47));
   float band=.5+.46*cos(st.x*1.065+.15*cos(st.y*1.92));
   vec3 base=mix(vec3(.48,.174,.63),vec3(.96,.42,.69),band);
   float arch=pow(.5+.5*cos(phase),4.);
   float fleck=.73+.38*wool.r+.27*(wool.b-.45);
   float shade=.343+wool.r*.603+wool.g*.159+.043*braid;
   vec3 c=base*shade*fleck;
   c*=.825+.09*abs(n.y)+.105*cos(uv.x*.33+s*.24);
   c+=vec3(.12,.044,.167)*pow(1.-abs(dot(n,normalize(uEye-world))),3.);
   c+=vec3(.306,.144,.023)*arch*shade;
   c+=vec3(.02,.09,.16)*smoothstep(.75,1.,abs(n.x));
   c+=.039*vec3(.45,.14,1.)*pow(sat(wool.b),3.);
   vec3 room=rooms(s);
   float theta=uv.x/4.86;
   if(room.x>.0){
     // A canopy of pearly lilac foam catches a soft peach skylight.
     float crown=pow(sat(sin(theta)),3.);
     vec2 st=vec2(uv.x*.124,s*.082);
     vec3 a=texture(tNoise,st+vec2(0.,.008*uTime)).rgb;
     vec3 b=texture(tNoise,st*.5+.087*a.rb-.02*uTime).rgb;
     float sky=.5+.5*cos(s*.14+sin(theta*3.)*.28);
     vec3 rock=mix(vec3(.216,.151,.498),vec3(.605,.474,.829),.18+.52*a.r+.4*sky);
     rock+=vec3(.41,.303,.274)*a.b*(.51+.49*b.r);
     rock=mix(rock,mix(vec3(.584,.776,1.),vec3(.99,.879,.92),sky),crown*.93);
     rock+=vec3(.32,.153,.064)*pow(sat(sin(theta)),7.)*sky;
     rock+=vec3(.183,.232,.34)*pow(sat(.92*a.g+.37*b.b),7.);
     c=mix(c,rock,room.x);
   }
   if(room.z>.0){
     // The last alcove is knitted violet like the collar of the washer.
     // Its ribs catch returning warm light as the two leaves separate.
     float zDoor=${B.DOOR}-s;
     float weave=texture(tKnit,vec2(uv.x*.54,s*.43)).r;
     vec3 yarn=mix(vec3(.125,.031,.228),vec3(.415,.131,.397),.44+.31*band);
     yarn*=.48+.84*weave+.23*braid;
     yarn+=vec3(.26,.073,.079)*arch*shade;
     float warm=smoothstep(${B.DOOR-19.35},${B.DOOR-9.12},uS);
     yarn+=vec3(.86,.341,.04)*exp(-.115*abs(zDoor))*(.137+.49*warm)*weave;
     float gleam=pow(sat(cos(theta*18.+.132*sin(s*.42+uTime*.42))),7.);
     vec3 beam=vec3(.944,.508,.164)+vec3(.16,.099,.122)*gleam+.075*weave;
     beam+=vec3(.17,.235,.244)*pow(sat(n.y*-.58+.48),3.);
     yarn=mix(yarn,beam,smoothstep(-.12,.39,-zDoor));
     c=mix(c,yarn,room.z);
   }
   outputColor=vec4(mist(c,z),1.);
 }
 `;
 const edgeF=B.gold+`
 in vec3 n,world;
 in vec2 uv;
 out vec4 outputColor;
 void main(){
   float z=1./gl_FragCoord.w;
   vec3 v=normalize(uEye-world),m=normalize(n);
   if((uv.y>627.&&uv.y<1098.)||uv.y>${B.DOOR}-.27)discard;
   float phase=cos((uv.y-9.)*.53247332);
   vec3 c=polished(m,v,vec3(1.,.58,.154))+.12;
   c+=.16*phase*vec3(1.,.8,.44);
   c+=.11*cos(uv.y*5.)*vec3(1.,.64,.25);
   vec3 zones=rooms(uv.y);
   float pearl=texture(tNoise,vec2(uv.y*.125-uTime*.17,uv.x*2.)).b;
   c=mix(c,vec3(.035,.37,.61)+vec3(.21,.51,.39)*pearl+.12*phase+vec3(.19,.44,.38)*exp(-16.*abs(uv.x-.86)),zones.x);
   c=mix(c,vec3(.15,.026,.37)+vec3(.06,.34,.57)*pearl+vec3(.52,.69,1.)*exp(-36.*abs(uv.x-.85)),zones.y);
   if(uv.x<.64) {
     c=mix(vec3(.07,.323,.51),vec3(.52,.83,.828),smoothstep(-.10,.52,uv.x));
     c*=.73+.09*phase+.13*cos(uv.y*.92);
     c+=.16*texture(tNoise,vec2(.23*uv.y,uv.x-uTime*.23)).b;
     c*=1.-.16*smoothstep(.456,.498,abs(fract(uv.y*.65)-.5));
   }
   outputColor=vec4(mist(c,z),1.);
 }
 `;
 const waterF=`
 in vec3 n,world;
 in vec2 uv;
 uniform vec2 uTail[17];
 uniform float uX,uLanding,uLaunch,uIn,uShock,uOrbit,uRainbow;
 uniform vec3 uGate;
 uniform vec3 uCrest;
 uniform vec4 uTokens[9];
 out vec4 outputColor;
 vec2 tail(float d){
   float x=clamp(d*2.,0.,15.99);
   int i=int(x);
   return mix(uTail[i],uTail[i+1],fract(x));
 }
 float bell(float x){return exp(-x*x);}
 void main(){
   float z=1./gl_FragCoord.w;
   float x=uv.x,s=uv.y,t=uTime,d=uS-s;
   float deep=smoothstep(1.,44.,z);
   vec3 v=normalize(uEye-world);
   vec2 st=vec2(x,s);
   vec3 w0=texture(tNoise,st*vec2(.175,.339)+vec2(.056,-.13)*t).rgb;
   vec3 w1=texture(tNoise,st*vec2(.38,.95)+vec2(-.078,-.41)*t+.036*w0.rg).rgb;
   vec3 w2=texture(tNoise,st*vec2(.96,1.81)+vec2(.062,-.19)*t).rgb;
   float ripple=((w0.r-.50)*.97+(w1.g-.5)*.66+(w2.r-.5)*.35);
   float chop=(w0.g-.5)*.93+(w1.r-.5)*.72+(w2.g-.5)*.3;
   float wall=abs(x)/3.78;
   float xx=x+.51*ripple+.19*chop;
   float turn=(s-9.)*.53247332;
   float ar=.55+.45*cos(turn+.42+ripple*.79);
   float fr=pow(1.-sat(dot(v,n)),2.1);
   vec3 turquoise=vec3(.01,.537,.67);
   vec3 c=mix(vec3(.008,.168,.372),turquoise,sat(.58+.194*sin(s*.37+x*.85)+ripple*.35+chop*.24));
   float cst=texture(tNoise,st*vec2(.153,.17)+vec2(.01,-.044)*t+.034*w0.rg).b;
   c+=vec3(.062,.354,.32)*pow(cst,2.42)*(.34+1.46*w0.b);
   c+=vec3(.008,.092,.115)*w0.b+vec3(.126,.08,.22)*fr;
   c+=vec3(.0,.089,.125)*bell(xx*.89);
   // Amber, cyan, and raspberry light columns break up into ripples.
   float gold=bell((abs(xx)-2.66)*2.35)+.33*bell((xx+.32)*3.6);
   float turquoiseGlow=bell((xx-.79)*3.32)+.63*bell((xx+1.91)*4.21);
   float pink=bell((xx+1.29)*3.11)+.68*bell((xx-1.55)*3.);
   float shard=sat(-.054+3.71*ripple+1.9*chop);
   float flecks=pow(sat(.64+ripple*.93+chop*.88),5.);
   c=mix(c,vec3(1.,.64,.62),sat(wall*wall*wall*wall*wall)*(.42+.31*chop));
   c+=vec3(.044,.099,.156)*pow(ar,5.);
   c+=vec3(.78,.083,.63)*pink*(.135+.713*shard+.33*flecks);
   c+=vec3(.026,.62,.63)*turquoiseGlow*(.091+.58*shard);
   float gl=.74*gold*(.26+.74*ar)*(.283+.72*shard+1.31*flecks);
   c=mix(c,vec3(1.,.731,.181),sat(gl));
   c+=vec3(.66,.48,.23)*gl*gl;
   float sparkle=smoothstep(.86,.965,.33+ripple+.39*chop);
   c+=sparkle*(.12+.57*shard)*vec3(.75,1.,1.);
   c*=1.-.53*smoothstep(3.55,3.79,abs(x));
   c+=vec3(.18,.59,.63)*smoothstep(3.69,3.81,abs(xx));
   vec3 room=rooms(s);
   if(room.x>0.){
     // Deep, translucent turquoise with slow caustics below the surface.
     vec2 bed=st*vec2(.20,.14)+vec2(.012,-.053)*t+.036*vec2(chop,ripple);
     float ca=texture(tNoise,bed).b;
     float ca2=texture(tNoise,bed*1.46+vec2(.04*t,.42)).b;
     float lace=pow(sat(ca+.345*ca2),4.);
     float depth=sat(.46+.33*cos(xx*1.35+.6*sin(s*.122))+.12*ripple);
     vec3 glass=mix(vec3(.006,.387,.493),vec3(.01,.654,.705),depth);
     glass+=vec3(.028,.284,.22)*lace+vec3(.016,.146,.118)*ca2;
     glass+=vec3(.105,.151,.158)*pow(w1.b,4.);
     float mirror=sat(pow(wall,2.7)+.58*fr+.12*chop);
     glass=mix(glass,vec3(.794,.683,.972),mirror*(.36+.18*shard));
     glass+=vec3(1.,.842,.762)*(.16*flecks+.47*sparkle+.052*shard);
     glass+=vec3(.18,.16,.28)*fr*shard;
     float rapids=0.;
     ${B.falls.map(f=>'rapids+=exp(-square((s-'+f+'.)/12.));').join(' ')}
     float jet=texture(tNoise,vec2(x*1.73+.087*ripple,s*.046-uTime*.98)).b;
     float spray=pow(sat(.92*jet+.36*flecks),2.);
     glass=mix(glass,vec3(.025,.51,.73)+vec3(.91,.61,.44)*spray,.74*rapids);
     glass+=rapids*(.22+.48*spray)*vec3(.83,.86,.89)*pow(w1.b,2.);
     float beam=pow(sat(.42+.47*cos(4.*xx+.035*s+1.92*ripple)),3.);
     glass+=vec3(.70,.67,.66)*pow(fr,1.8)*beam*(.49+.82*shard);
     c=mix(c,glass,room.x);
   }
   if(room.y>0.){
     // Light from the drum scatters under the transparent channel.
     vec3 glassWater=mix(vec3(.026,.11,.29),vec3(.023,.38,.58),.49+.38*cos(xx*1.1-s*.14)+.13*chop);
     glassWater+=vec3(.19,.25,.30)*pow(cst,1.85);
     glassWater+=vec3(.63,.24,.78)*(.22+shard*.43)*pow(sat(.5+.5*cos(3.*xx+.16*s)),2.);
     glassWater+=vec3(.12,.27,.38)*fr+vec3(.27,.41,.65)*flecks;
     glassWater+=vec3(.47,.65,.64)*smoothstep(3.39,3.87,abs(xx));
     float surf=pow(texture(tNoise,vec2(x*.68+ripple*.23,s*.085-.86*t)).b,2.);
     glassWater+=vec3(.119,.41,.49)*surf;
     glassWater=mix(glassWater,vec3(.17,.28,.49)+.41*vec3(.33,.56,.77)*surf,smoothstep(2.7,3.91,abs(xx)));
     c=mix(c,glassWater,room.y);
   }
   if(room.z>0.){
     float left=${B.DOOR}-s;
     float width=smoothstep(${B.DOOR-19.35},${B.DOOR-9.12},uS);
     float evening=smoothstep(1121.,1185.,s);
     float reflection=pow(sat(.52+.48*cos(4.5*xx+chop*4.+s*.084)),5.);
     float streak=pow(sat(.44+ripple*1.12+chop*.94),3.);
     // Warm ripples keep a deep blue undertone beside the pink wool.
     vec3 dusk=mix(c*.77,vec3(.053,.114,.248)+vec3(.13,.236,.213)*cst,.26+.68*evening);
     dusk+=vec3(1.,.367,.125)*(.14+.42*evening)*(1.+.36*chop)*(.5+reflection);
     dusk+=vec3(.67,.145,.62)*streak*(.79-.54*evening);
     dusk+=vec3(1.,.64,.082)*(.16+.53*evening)*(streak+.395*shard)*(.124+reflection);
     float shaft=bell((xx+.13*chop)/(.25+width*3.26));
     float path=width*(.16+.62*shaft)*(.34+.43*shard+.21*cst+.17*reflection);
     dusk+=vec3(1.,.66,.178)*path;
     dusk+=vec3(.58,.316,.114)*streak*smoothstep(16.,42.,35.-left);
     vec3 honey=vec3(.82,.398,.103)+vec3(.12,.267,.35)*(.78*shard+.74*cst);
     honey+=vec3(.27,.34,.29)*bell(.8*xx)*(.7+.3*reflection);
     dusk=mix(dusk,honey,smoothstep(-2.1,1.8,-left));
     c=mix(c,dusk,room.z);
   }
   float gs=s-uGate.x;
   if(abs(gs)<5.){
     float gg=bell(gs*.42);
     vec3 rgb=.52+.48*cos(T*vec3(.02,.68,.37)+1.84*(xx-uGate.y));
     c+=rgb*gg*(.66+.91*shard)*(1.-room.y*.81);
   }
   float waveDist=s-uCrest.x;
   if(abs(waveDist)<4.){
     float a=falloff(3.54,.26,abs(waveDist+chop*.55));
     c=mix(c,vec3(.11,.96,1.),a*(.32+.6*shard));
     c+=vec3(.57,.76,1.)*a*smoothstep(.21,.52,w0.r*w1.g);
   }
   if(d<1.5&&d>-26.){
     for(int i=0;i<9;i++){
       vec4 b=uTokens[i];
       if(abs(b.y-s)>2.2)continue;
       vec2 delta=vec2(x-b.x,s-b.y);
       float radius=length(delta)+chop*.067;
       c*=1.-.42*bell(radius*2.35)*b.w;
       float shine=bell(radius*1.74)*.62;
       shine+=bell((radius-.555)*25.)*(.48+.32*chop)+bell((radius-.74)*31.)*.17;
       shine+=.61*bell((delta.x+ripple*.33)*3.6)*bell((delta.y+.55)*1.44)*shard;
       c+=vec3(1.,.578,.052)*shine*b.w*(1.-.65*smoothstep(1160.,1180.,uS));
     }
   }
   if(abs(d)<9.){
     vec2 wake=tail(d);
     float gap=max(0.,d),side=x-wake.x;
     float radius=length(vec2((x-uX)*.84,d));
     float shadow=.793*bell(radius*1.89/(1.+.22*uHeight));
     c*=1.-shadow*(1.-.25*uHeight);
     float plume=smoothstep(-.1,.4,d)*falloff(7.9,5.2,gap)*wake.y*uIn;
     float p=abs(side+.056*chop+.12*ripple*gap);
     float haze=bell(p/(.39+.14*gap));
     float split=.421+.115*gap+.071*chop;
     float crest=bell((p-split)/(.047+.038*gap));
     vec3 hot=mix(vec3(.09,.90,1.),vec3(.37,1.,1.),uShock);
     c+=hot*(.253+.168*uBoost+.25*chop)*haze*plume;
     c+=vec3(.51,.63,1.)*(.40+.412*shard)*crest*plume;
     c+=vec3(.35,.247,.59)*bell((p-split*.71)*16.)*plume;
     c+=vec3(.07,.68,.94)*(.62+.16*shard)*bell(p*(6.8-.52*gap))*plume;
     c+=vec3(.7,.83,1.)*bell((radius-.53)*9.)*(.452+.35*ripple)*(1.-smoothstep(0.,.55,uHeight));
     float impact=bell((radius+.16*chop-.43-uLanding*3.28)*6.2)*falloff(.76,.01,uLanding);
     c+=vec3(.34,.73,.90)*max(0.,impact);
     // A fresh spectrum fans out from the seat after each ring.
     if(uRainbow>0.&&d>0.){
       float spread=.274+.090*d;
       float stripe=(side+.054*ripple+.026*sin(d*7.-uTime*11.))/spread;
       float v=sat((stripe+1.)*.5);
       vec3 band=.55+.45*cos(T*(v*.81+vec3(.0,.667,.333)));
       band=pow(band,vec3(1.93));
       float strength=(.94+.06*sin(d*11.+stripe*1.8))*smoothstep(.04,.32,d)*falloff(1.08,.89,abs(stripe))*uRainbow;
       c=mix(c,band*1.2+.081+.21*flecks,.94*strength);
       c+=vec3(.28,.23,.38)*exp(-100.*square(abs(stripe)-.98))*uRainbow;
     }
     if(uOrbit>.0)c+=vec3(.07,.35,.394)*bell(radius*.85)*uOrbit;
   }
   // The cool bow wave fades to gold in the reflected door light.
   float amber=smoothstep(1138.,1194.,uS);
   if(amber>.001){
     c=mix(c,c*vec3(1.04,.94,.73),amber);
     float p=abs(x-uX);
     c+=vec3(.51,.297,.038)*bell((p-.544)*12.)*bell((d-.81)*.98)*amber;
   }
   c+=vec3(.23,.65,.96)*uShock*mix(.28,.095,room.y);
   c-=.17*max(c-vec3(.77),vec3(0.));
   c=mix(c,vec3(.44,.821,.929),deep*.28);
   outputColor=vec4(mist(c,z),1.);
 }
 `;
 // Static strip meshes are shared by all four rooms. Submit only the arc
 // around the player. This keeps both draw count and fill cost bounded.
 class Channel {
   constructor(gl){
     this.gl=gl;this.start=-84;this.step=.75;this.count=Math.ceil((FINISH+112)/this.step);
     const paths=Array.from({length:this.count+1},(_,j)=>frame(this.start+j*this.step));
     const strip=(shader,n,vertex)=>{
       let mesh=new Mesh().grid(n,this.count,(a,u,v,i,j)=>vertex(a,paths[j],u,i));
       return {pr:new Program(gl,trackV,shader),geo:new Geometry(gl,mesh),n:n*6};
     };
     this.wall=strip(tunnelF,48,(a,w,t)=>{
       const ang=-.34+(PI+.68)*t,cave=B.smooth(B.CAVERN-6,B.CAVERN+13,w.s)*B.smooth(starts[2]+6,starts[2]-16,w.s),
         r=ARC+.061*cos(w.s*3.19+sin(ang*3.1)*.31)+cave*(2.02+.64*sin(w.s*.21+ang*3)+.4*cos(ang*11+w.s*.29)+.18*cos(ang*19-w.s*.43));
       a.vertex(pos(w,r*cos(ang),HEIGHT+r*sin(ang)+.88*B.smooth(B.DOOR-27,B.DOOR-6,w.s)*max(0,sin(ang))),sum(w.R,-cos(ang),w.U,-sin(ang)),ARC*ang,w.s);
     });
     this.water=strip(waterF,12,(a,w,t)=>{
       const x=(t*2-1)*(EDGE+.11);
       const meniscus=B.smooth(627,642,w.s)*B.smooth(1098,1083,w.s)*B.smooth(2.78,3.92,Math.abs(x));
       a.vertex(pos(w,x,.19*meniscus),w.U,x,w.s);
     });
     const shape=[[.04,-.33,0,-1,0],[0,.12,0,-1,.60],[-.017,.13,.1,-1,.65],[-.026,.197,.12,-1,.77],[.01,.234,.89,-.36,.82],[.088,.235,1,.15,.88],[.143,.18,.53,.74,1],[5,.18,1,0,1]];
     this.edge=[1,-1].map(k=>strip(edgeF,shape.length-1,(a,w,t,i)=>{
       const [x,y,u,r,h]=shape[i];
       a.vertex(pos(w,k*(EDGE+x),y),sum(w.R,r*k,w.U,u),h,w.s);
     }));
     // An enclosed 360-degree tube follows the same spline and bank as
     // the water. Its lower arc sits below the waterline.
     const shell=(shader,count,n,vertex)=>{
       const mesh=new Mesh().grid(n,count,(a,u,v,i,j)=>vertex(a,u,v,j));
       const vertexShader=shader===steelF?'#define OUTER_DRUM\n'+trackV:trackV;
       return {geo:new Geometry(gl,mesh),pr:new Program(gl,vertexShader,shader),n:n*6,count};
     };
     this.tube=shell(tubeF,652,64,(a,u,v,j)=>{
       const w=frame(618+j*.75),theta=TAU*u;
       const radius=4.28;
       a.vertex(pos(w,radius*cos(theta),1.85+radius*sin(theta)),
         sum(w.R,-cos(theta),w.U,-sin(theta)),theta,w.s);
     });
     this.drum=shell(steelF,54,112,(a,u,v)=>{
       const ang=TAU*u,s=562+v*852;
       a.vertex([22*cos(ang),22*sin(ang)-1,s],[-cos(ang),-sin(ang),0],ang,s);
     });
     this.profile=new Float32Array(34);this.bright=new Float32Array(36);
   }
   drawGlass(rd){
     const s=rd.g.s;
     if(s<539||s>1112)return;
     const lo=max(0,floor((s-627)/.75)),hi=min(this.tube.count,Math.ceil((s+80-618)/.75));
     this.tube.pr.use(rd);
     this.tube.geo.draw(lo*this.tube.n,(hi-lo)*this.tube.n);
   }
   draw(rd){
     const {gl}=this,g=rd.g,s=g.s;
     const lo=max(0,floor((s-(g.orbit>0?82:7)-this.start)/this.step)),
       hi=min(this.count,Math.ceil((s+83-this.start)/this.step));
     const draw=a=>a.geo.draw(lo*a.n,(hi-lo)*a.n);
     if(s>539&&s<1112){
       this.drum.pr.use(rd);this.drum.geo.draw();
     }
     this.wall.pr.use(rd);draw(this.wall);
     for(let a of this.edge){a.pr.use(rd);draw(a)}
     let p=this.water.pr.use(rd),buf=this.profile;
     for(let i=0;i<17;i++){
       let l=i*.5;
       buf[i*2]=g.atTail(l);buf[i*2+1]=(1-B.smooth(.03,.71,g.jump-Math.max(0,l*.043)))*(1-.86*B.smooth(1133,1178,g.s))*(1-.73*B.smooth(335,354,s)*B.smooth(630,612,s));
     }
     gl.uniform2fv(p.loc('uTail[0]'),buf);
     p.val('uX',g.x).val('uLanding',g.t-g.lastLand).val('uLaunch',g.t-g.lastLaunch)
      .val('uIn',1-g.orbit).val('uOrbit',g.orbit)
      .val('uRainbow',g.stage===2?(1-B.smooth(1.68,2.64,g.t-g.lastRing)):0)
      .val('uShock',1-B.smooth(0,.65,g.t-g.lastRing));
     let r=g.rings.find(a=>a.s>s-6),w=g.waves.find(a=>a.s>s-4);
     p.vec('uGate',r?[r.s,r.x,0]:[-100,0,0]).vec('uCrest',w?[w.s,w.x,0]:[-100,0,0]);
     for(let i=0;i<9;i++){
       const b=g.buttons[i+g.nextButton];
       this.bright[4*i]=b?.x??0;this.bright[4*i+1]=b?.s??-100;
       this.bright[4*i+2]=0;this.bright[4*i+3]=b&&!b.taken&&b.kind!=='heart'&&b.kind!=='spiral'?(b.y?.22:1):0;
     }
     gl.uniform4fv(p.loc('uTokens[0]'),this.bright);draw(this.water);
   }
 }
 Object.assign(B,{Channel,EDGE,ARC,ARCH_H:HEIGHT,SPACING,OFFSET});
})(BW);
