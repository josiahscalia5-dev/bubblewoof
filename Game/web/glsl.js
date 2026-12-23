'use strict';
// What every surface of the ride looks like, written for the graphics chip. Colours are worked out as light (squared) and turned back at the very end.
((B)=>{
 const head=`#version 300 es
 precision highp float;precision highp int;precision highp sampler2D;
 #define PI 3.14159265
 #define TAU 6.2831853
 uniform mat4 uView;uniform float uTime,uMid,uWay;uniform vec4 uGate;uniform vec3 uFace,uUp,uSide;
 uniform sampler2D tWay,tWave,tFoam,tSteel,tNeon,tGoods;
 float sat(float x){return clamp(x,0.,1.);}
 vec3 lin(vec3 c){return c*c;}
 vec3 hue(float t){return .5+.5*cos(TAU*(t+vec3(0.,.33,.67)));}
 float world(float s){return s<uGate.x?0.:s<uGate.y?1.:2.;}
 vec3 of(float w,vec3 a,vec3 b,vec3 c){return w<.5?a:w<1.5?b:c;}
 float of1(float w,float a,float b,float c){return w<.5?a:w<1.5?b:c;}
 // the river's line: middle of the water and drum radius, right and half width, up and spare
 const float STEP=.5;const int COUNT=400;
 void way(float s,out vec4 a,out vec4 b,out vec4 c){
   float q=clamp((s-uWay)/STEP,0.,float(COUNT)-1.001);int i=int(q);float k=q-float(i);
   a=mix(texelFetch(tWay,ivec2(i,0),0),texelFetch(tWay,ivec2(i+1,0),0),k);
   b=mix(texelFetch(tWay,ivec2(i,1),0),texelFetch(tWay,ivec2(i+1,1),0),k);
   c=mix(texelFetch(tWay,ivec2(i,2),0),texelFetch(tWay,ivec2(i+1,2),0),k);
 }
 // seven colours of the river, as in the film: pink, coral, yellow, green, turquoise, blue, violet
 vec3 rainbow(float u){
   u=clamp(u,0.,1.)*6.;
   vec3 c=vec3(.93,.36,.77);
   c=mix(c,vec3(1.,.49,.41),smoothstep(0.,1.1,u));c=mix(c,vec3(1.,.87,.36),smoothstep(1.,2.05,u));
   c=mix(c,vec3(.40,.87,.54),smoothstep(2.05,3.,u));c=mix(c,vec3(.05,.71,.97),smoothstep(3.,4.,u));
   c=mix(c,vec3(.12,.42,.98),smoothstep(4.,5.,u));c=mix(c,vec3(.56,.33,.96),smoothstep(5.,6.,u));return lin(c);
 }
 // the light that comes from far away, so that nothing ever ends in the dark; near a gate the colour of the next world shines into this one
 vec3 haze(float s){float w=world(s);return of(w,vec3(.050,.045,.235),vec3(.006,.105,.255),vec3(.150,.035,.215));}
 vec3 gleam(float s){
   vec3 l=vec3(0.);float a=uGate.x-s,b=uGate.y-s,c=uGate.z-s;
   if(a>-6.)l+=vec3(.02,.42,.72)*exp(-max(a,0.)*.052);if(b>-6.)l+=vec3(.95,.42,.12)*exp(-max(b,0.)*.055);if(c>-6.)l+=vec3(1.,.58,.22)*exp(-max(c,0.)*.030);return l;
 }
 vec3 far(vec3 c,float d,float s){float k=1.-exp(-max(d-9.,0.)*.0115),w=world(s);vec3 h=mix(haze(s),of(w,vec3(.03,.50,.98),vec3(.05,.62,.95),vec3(1.,.42,.55)),smoothstep(38.,120.,d)*.8);return mix(c,h+gleam(s)*.45,max(k*k*(3.-2.*k)*.92,smoothstep(105.,150.,d)));}
 // what shiny steel mirrors: the river's colours from below, the lamps and the light of the world from above and ahead
 vec3 mirror(vec3 r,float w){
   float up=dot(r,uUp),go=dot(r,uFace),side=dot(r,uSide);
   vec3 low=of(w,mix(vec3(.20,.16,.42),rainbow(.5+side*.6),.45)*.8,vec3(.02,.30,.58),mix(vec3(.62,.16,.40),vec3(.85,.42,.22),sat(side+.5)))*.85;
   vec3 high=of(w,vec3(.115,.085,.30),vec3(.012,.13,.30),vec3(.27,.06,.30));
   vec3 c=mix(low,high,smoothstep(-.40,.20,up));
   c+=of(w,vec3(.12,.42,.80),vec3(.10,.58,.82),vec3(.90,.42,.62))*pow(sat(go),9.)*.9;
   float lamp=pow(sat(1.-abs(go-.28)*3.6),3.)+.7*pow(sat(1.-abs(go+.35)*3.8),3.);
   c+=vec3(1.,.62,.36)*lamp*smoothstep(-.2,.35,up)*.75+vec3(.8,.78,1.)*pow(sat(1.-abs(side-.42)*5.),3.)*smoothstep(.0,.6,up)*.35;return c;
 }
 `;
 // what a mirror on the river shows of the drum: where the ray meets the wall, its steel, holes, streaks and lamps. o: place seen from the drum's axis, r: right, up, along
 const drum=`uniform vec3 uSpin,uEvery;
 vec3 drumAt(vec2 o,vec3 r,float s,float R,float w,float d){
   float a=max(dot(r.xy,r.xy),.03),b=dot(o,r.xy),t=min((-b+sqrt(max(b*b-a*(dot(o,o)-R*R),0.)))/a,45.);
   vec2 h=o+r.xy*t;float f=atan(h.y,h.x)/TAU,z=s+r.z*t,l=clamp(log2((d+t)*.22),0.,5.),turn=f+of1(w,uSpin.x,uSpin.y,uSpin.z);
   vec4 st=textureLod(tSteel,vec2(turn*8.,z/4.2),l+1.),ne=textureLod(tNeon,vec2(turn-uTime*.012,z/52.-uTime*.016),l);
   float every=of1(w,uEvery.x,uEvery.y,uEvery.z),base=of1(w,9.,uGate.x+16.,uGate.y+16.),e=(z-base)/every;e=abs(e-floor(e+.5))*every;
   vec3 c=of(w,vec3(.115,.085,.34),vec3(.006,.095,.25),vec3(.25,.05,.28))*(.5+.8*st.b)*(.6+.8*ne.a)*(1.-.85*st.r);
   c+=of(w,vec3(.03,.62,1.),vec3(.12,.72,.95),vec3(1.,.34,.70))*ne.r*2.6*of1(w,1.,.34,1.15)+of(w,vec3(.70,.14,1.),vec3(.35,.80,1.),vec3(1.,.66,.24))*ne.g*2.4*of1(w,1.,.34,1.15);
   c+=vec3(1.,.55,.24)*(exp(-e*.8)*.30+smoothstep(.42,.30,e)*(.25+2.2*pow(.5+.5*cos(f*TAU*28.),6.)));return c;
 }
 `;
 const paint=`layout(location=0) out vec4 colour;
 `;
 // ---- the drum ----
 const wallV=head+`layout(location=0) in vec2 V;uniform vec2 uRows;out vec3 vP;out vec3 vN;out vec3 vT;out vec2 vQ;out float vR;
 void main(){
   float s=uRows.x+uRows.y*pow(V.y,1.75),f=V.x*TAU;vec4 a,b,c;way(s,a,b,c);
   vec3 o=cos(f)*b.xyz+sin(f)*c.xyz;float R=a.w;vec3 p=a.xyz+c.xyz*R*.42+o*R;
   vP=p;vN=-o;vT=-sin(f)*b.xyz+cos(f)*c.xyz;vQ=vec2(V.x,s);vR=R;gl_Position=uView*vec4(p,1.);
 }`;
 const wallF=head+paint+`in vec3 vP;in vec3 vN;in vec3 vT;in vec2 vQ;in float vR;uniform vec3 uSpin;uniform vec3 uEvery;
 void main(){
   float s=vQ.y,w=world(s),d=length(vP);vec3 V=vP/d,T=normalize(vT),n0=normalize(vN),L=normalize(cross(n0,T));
   float turn=vQ.x+of1(w,uSpin.x,uSpin.y,uSpin.z);
   vec4 st=texture(tSteel,vec2(turn*8.,s/4.2));
   vec4 ne=texture(tNeon,vec2(turn-uTime*.012,s/52.-uTime*.016)),n2=texture(tNeon,vec2(-turn+.37+uTime*.02,s/37.+.31));
   float hole=st.r,rough=st.b;
   vec3 n=normalize(n0+L*(st.a-.5)*1.5+L*(rough-.5)*.12+T*(ne.a-.5)*.30);
   vec3 r=reflect(V,n);
   // distance to the lamps of this world's rings
   float every=of1(w,uEvery.x,uEvery.y,uEvery.z),base=of1(w,9.,uGate.x+16.,uGate.y+16.),e=(s-base)/every;e=abs(e-floor(e+.5))*every;
   float warm=exp(-e*.36),beads=pow(.5+.5*cos(vQ.x*TAU*13.),9.);
   vec3 steel=of(w,vec3(.098,.072,.300),vec3(.005,.078,.215),vec3(.215,.042,.245));
   float cloud=ne.a,grain=.62+.76*rough;
   vec3 c=steel*grain*(.40+1.05*cloud);
   c+=mirror(r,w)*(.05+.26*rough*rough+.22*cloud*cloud)*(.45+.55*pow(1.-sat(-dot(V,n)),2.));
   c+=vec3(1.,.55,.25)*warm*(.045+.62*beads*(.25+.9*rough))*of1(w,.85,.62,.8);
   // light of the river on the lower walls
   float low=sat(1.-(sin(vQ.x*TAU)+.42)*1.35),side=cos(vQ.x*TAU);
   c+=of(w,rainbow(.5+.5*side)*.26,vec3(.01,.20,.36),vec3(.52,.16,.26))*low*low*(.4+.7*rough);
   // holes: deep and dark, a fine bright lip
   vec3 deep=of(w,vec3(.006,.005,.030),vec3(.001,.012,.045),vec3(.028,.004,.036));
   if(w>1.5){ // the starlight world: some of the holes twinkle
     vec2 id=floor(vec2(turn*32.+.5*mod(floor(s/1.05),2.),s/1.05));float k=fract(sin(dot(id,vec2(12.99,78.23)))*43758.5),tw=pow(.5+.5*sin(uTime*(1.2+3.*k)+k*40.),6.);
     deep+=mix(vec3(1.4,.75,.95),vec3(1.5,1.15,.6),fract(k*7.))*step(.62,k)*(.25+1.6*tw);
   }
   c=mix(c,deep,hole*.95);
   c+=of(w,vec3(.46,.36,.78),vec3(.16,.52,.78),vec3(.95,.45,.72))*st.g*(.13+.42*warm+.30*cloud);
   // long streaks of light, two colours, and small warm lights
   float dim=1.-.62*hole;
   vec3 one=of(w,vec3(.03,.62,1.),vec3(.12,.72,.95),vec3(1.,.34,.70)),two=of(w,vec3(.70,.14,1.),vec3(.35,.80,1.),vec3(1.,.66,.24));
   float amount=of1(w,1.,.34,1.15);
   c+=(one*(ne.r*2.2+ne.r*ne.r*2.)+two*(ne.g*2.0+n2.g*1.2+ne.g*ne.g*2.))*dim*amount;
   c+=vec3(1.,.62,.24)*ne.b*of1(w,2.2,.35,1.8);
   c+=gleam(s)*(.10+.34*rough+.5*st.g);
   colour=vec4(far(c,d,s),1.);
 }`;
 // ---- the river ----
 const swell=`float swell(float x,float s,float t){return .085*sin(.52*s+.45*x-1.9*t)+.055*sin(1.07*s-.71*x+2.7*t)+.035*sin(1.9*s+1.3*x-3.4*t);}
 `;
 const waterV=head+swell+`layout(location=0) in vec2 V;uniform vec2 uRows;out vec3 vP;out vec2 vQ;out vec3 vW;out vec3 vR;out vec3 vU;
 void main(){
   float s=uRows.x+uRows.y*pow(V.y,1.75);vec4 a,b,c;way(s,a,b,c);float wide=a.w*.915,x=V.x*wide;
   float h=swell(x,s,uTime)+.34*smoothstep(b.w-.2,wide,abs(x));
   vec3 p=a.xyz+b.xyz*x+c.xyz*h;vP=p;vQ=vec2(x,s);vW=vec3(b.w,wide,a.w);vR=b.xyz;vU=c.xyz;gl_Position=uView*vec4(p,1.);
 }`;
 const waterF=head+drum+paint+`in vec3 vP;in vec2 vQ;in vec3 vW;in vec3 vR;in vec3 vU;uniform float uFlow;uniform vec4 uSeat;
 void main(){
   float x=vQ.x,s=vQ.y,w=world(s),d=length(vP);vec3 V=vP/d;
   vec2 q=vec2(x,s-uFlow);
   // two nets of waves, drawn out along the current; f: bubbles, long silky lines, soft noise, drops
   vec4 a=texture(tWave,q*vec2(.150,.058)),b=texture(tWave,q*vec2(.262,-.090)+vec2(.3,uTime*.031)),f=texture(tFoam,vec2(x*.125,(s-uFlow*1.5)*.026)),f2=texture(tFoam,vec2(x*.31+.4,(s-uFlow*1.25)*.045));
   vec4 a2=texture(tWave,q*vec2(.40,.155)+vec2(uTime*.013,.2)),b2=texture(tWave,q*vec2(.57,-.235)+vec2(.7,uTime*.05));float close=smoothstep(26.,5.,d);
   vec2 g=(a.xy-.5)*vec2(.9,.42)+(b.xy-.5)*vec2(.7,.34)+((a2.xy-.5)*vec2(.6,.3)+(b2.xy-.5)*vec2(.4,.2))*close;
   float fade=1./(1.+d*.030);
   vec3 R=normalize(vR),U=normalize(vU),F=cross(U,R),n=normalize(U-R*g.x*.62*fade-F*g.y*.62*fade);
   float t=texture(tFoam,vec2(x*.05,s*.017-uTime*.02)).b-.5;
   // where the rainbow runs: a broad band that swings a little from side to side, blue water beside it
   float run=.55*sin(s*.047+1.)+.35*sin(s*.021),u=(x-run)/(vW.x*.94)+g.x*.12+t*.16+(f.g-.25)*.07;
   vec3 bow=rainbow(u*.5+.5),pool=lin(vec3(.03,.42,.88));
   float band=smoothstep(1.22,.96,abs(u));
   vec3 c0=mix(pool,bow,band);
   vec3 c1=mix(lin(vec3(.01,.38,.72)),lin(vec3(.02,.66,.93)),sat(.45+g.y*.9+t*1.2));
   vec3 c2=mix(lin(vec3(.98,.40,.66)),lin(vec3(1.,.72,.46)),smoothstep(-.5,.6,u+t*1.6+.25*sin(s*.09)));c2=mix(c2,lin(vec3(.70,.32,.96)),smoothstep(.45,1.1,abs(u-.1)));
   float blue=uGate.x-s,rose=uGate.y-s,gold=uGate.z-s;
   vec3 c=of(w,mix(c0,c1,smoothstep(58.,6.,blue)*.85),mix(c1,c2,smoothstep(64.,4.,rose)*.9),mix(c2,lin(vec3(1.,.74,.42)),smoothstep(70.,8.,gold)*.75));
   // soft light and shade of the waves, silky lines along the current
   float lift=a.z*.6+b.z*.4;
   c*=max(.62,.90+.46*(lift-.5)+.10*(a2.z-.5)*close+.42*(f.g-.20)+.25*(f2.g-.2));
   vec3 shine=of(w,vec3(1.,.97,.92),vec3(.75,.98,1.),vec3(1.,.90,.80));
   // light nets, thin and white, only where the water rises
   float net=max(a.w,.7*b.w)*(1.-.45*close)+max(a2.w*(.35+.65*b.z),.6*b2.w*a.z)*close*.75;
   net*=.45+.55*smoothstep(.25,.70,f.b);
   c+=shine*net*net*of1(w,.80,.95,.75)*(.35+.65*fade)+shine*pow(sat(f.g*1.1),4.)*.42*fade;
   // the drum mirrors itself on the water, most of all far ahead
   vec3 r=reflect(V,n);r=normalize(r+U*max(0.,.02-dot(r,U)));float fr=.03+.60*pow(1.-sat(-dot(V,n)),4.);
   vec3 seen=drumAt(vec2(x,-.42*vW.z),vec3(dot(r,R),dot(r,U),dot(r,F)),s,vW.z,w,d);c=mix(c,seen,min(fr,.5));
   vec3 H=normalize(uFace*.72+U*.72);float sp=pow(sat(dot(r,H)),90.);c+=shine*sp*.55*fade*(1.-.8*close);
   float dust=texture(tFoam,q*vec2(.62,.44)).a;c+=shine*dust*smoothstep(.45,.85,b.z)*1.2*fade;
   c+=gleam(s)*(.20+.5*fr);
   // foam at the edge of the river
   float edge=abs(x)-vW.x,wob=(texture(tFoam,vec2(x*.09,s*.045)).b-.5)*1.5;
   float foam=smoothstep(-.34,.26,edge+wob*.42);vec4 fo=texture(tFoam,vec2(x*.30,(s-uFlow*.25)*.30)),fp=texture(tFoam,vec2(x*.83+.2,(s-uFlow*.25)*.83));
   float puff=fo.r*.65+fp.r*.45,lace=smoothstep(.70,1.02,puff+foam*.62-.10)*foam;
   vec3 white=mix(vec3(.24,.38,.82),vec3(.90,.95,1.),smoothstep(.45,1.,puff))*of(w,vec3(1.),vec3(.78,.96,1.),vec3(1.,.86,.92));
   c=mix(c,white*.95,sat(lace)*.95);
   // his shadow
   vec2 k=vec2(x-uSeat.x,s-uSeat.y)/vec2(.62+.10*uSeat.z,.50+.08*uSeat.z);c*=1.-.50*exp(-dot(k,k)*1.2)*uSeat.w;
   colour=vec4(far(c,d,s),1.);
 }`;
 // ---- steel rings with bulbs, the rail along the river ----
 const ringV=head+`layout(location=0) in vec2 V;layout(location=1) in vec4 Q;uniform vec4 uPlace;uniform vec2 uSize;out vec3 vP;out vec3 vN;out vec4 vQ;out float vS;
 // V: round the ring (turns), number of the profile point; Q: along the river, inward, normal along, normal inward
 void main(){
   float s=uPlace.x+Q.x*uSize.y,f=V.x*TAU;vec4 a,b,c;way(s,a,b,c);vec3 o=cos(f)*b.xyz+sin(f)*c.xyz,F=cross(c.xyz,b.xyz);float R=uPlace.y;
   vec3 p=a.xyz+c.xyz*a.w*.42+o*(R-Q.y*uSize.x);vP=p;vN=normalize(F*Q.z-o*Q.w);vQ=vec4(V.x,V.y,Q.x,Q.y);vS=s;gl_Position=uView*vec4(p,1.);
 }`;
 const ringF=head+paint+`in vec3 vP;in vec3 vN;in vec4 vQ;in float vS;uniform vec4 uRing;uniform vec3 uTint,uTube;
 // uRing: number of bulbs, brightness, how much the neon line glows, turn
 void main(){
   float d=length(vP),w=world(vS-.4);vec3 V=vP/d,n=normalize(vN);if(dot(n,V)>0.)n=-n;
   bool face=vQ.z<-.44;float up=vQ.w,fres=pow(1.-sat(-dot(V,n)),3.),br=texture(tSteel,vec2(vQ.x*9.,face?up*.4:vQ.z*.6)).b;
   vec3 r=reflect(V,normalize(n+(br-.5)*.10));
   vec3 c=uTint*(.22+.55*br)*(.7+.5*sat(dot(n,uUp)*.5+.5))+mirror(r,w)*(.34+.45*fres);
   if(face){
     // the band with the bulbs lies a little deeper; bright thin lines along its edges
     float in1=smoothstep(.20,.24,up)*smoothstep(.93,.88,up);c=mix(c*1.25,uTint*(.24+.42*br)+mirror(r,w)*.16,in1);
     c*=1.-.55*(exp(-pow((up-.215)/.018,2.))+exp(-pow((up-.915)/.018,2.)));
     float k=vQ.x*uRing.x+uRing.w,q=fract(k)-.5;vec2 e=vec2(q*uRing.y,(up-.565)*2.);float m=length(e);
     float lamp=smoothstep(.30,.23,m),halo=exp(-m*m*7.),wide=exp(-m*m*1.5);
     c+=vec3(1.,.46,.13)*(halo*1.25+wide*.26);
     c=mix(c,vec3(4.2,2.9,1.45),lamp);
   }else c+=vec3(1.,.55,.25)*.10*br;
   // neon lines: blue, white and rose close together on the outer edge, a warm one inside
   float run=vQ.x*2.+uTime*.05,l1=face?exp(-pow((up-.055)/.020,2.)):0.,l2=face?exp(-pow((up-.110)/.012,2.)):0.,l3=face?exp(-pow((up-.160)/.014,2.)):0.,l4=face?0.:exp(-pow((vQ.z+.20)/.03,2.))+exp(-pow((vQ.z-.22)/.03,2.));
   vec3 neon=mix(uTube,uTube.zxy*.9+.1*hue(run),.5+.5*sin(run*TAU));
   c+=(neon*l1*1.1+vec3(.9,.88,1.)*l2*.55+uTube.zxy*l3*.9+neon*l4*.42)*uRing.z;
   colour=vec4(far(c,d,vS)+vec3(1.,.55,.2)*(face?.25*exp(-pow(up-.565,2.)*9.):0.)*exp(-d*.03),1.);
 }`;
 const railV=head+`layout(location=0) in vec3 V;layout(location=1) in vec4 Q;uniform vec2 uRows;out vec3 vP;out vec3 vN;out vec3 vQ;out vec4 vB;
 // V: side, how far out from the river's edge, height; Q: normal outwards, normal up, along, place in the profile
 void main(){
   float s=uRows.x+uRows.y*pow(Q.z,1.75);vec4 a,b,c;way(s,a,b,c);float y=.42*a.w-V.z,wall=sqrt(max(1.,a.w*a.w-y*y)),x=V.x*(V.y>50.?wall+.05:min(b.w+V.y,wall-.02));
   vec3 p=a.xyz+b.xyz*x+c.xyz*V.z;vP=p;vN=b.xyz*V.x*Q.x+c.xyz*Q.y;vQ=vec3(Q.w,s,x);vB=vec4(b.xyz,a.w);gl_Position=uView*vec4(p,1.);
 }`;
 const railF=head+drum+paint+`in vec3 vP;in vec3 vN;in vec3 vQ;in vec4 vB;
 void main(){float d=length(vP),s=vQ.y,w=world(s);vec3 V=vP/d,n=normalize(vN),r=reflect(V,n);float fres=pow(1.-sat(-dot(V,n)),3.);
   float br=texture(tSteel,vec2(vQ.z*.31,s*.11)).b,shelf=smoothstep(.80,.88,vQ.x),flat_=smoothstep(.55,.95,dot(n,uUp));
   vec3 B=normalize(vB.xyz),U=normalize(uUp-B*dot(uUp,B)),r2=normalize(r+(br-.5)*.05*B),F=cross(U,B);
   vec3 seen=drumAt(vec2(vQ.z,.45-.42*vB.w),vec3(dot(r2,B),max(.03,dot(r2,U)),dot(r2,F)),s,vB.w,w,d);
   vec3 c=of(w,vec3(.115,.085,.27),vec3(.015,.11,.25),vec3(.24,.07,.24))*(.35+.65*br);
   c+=mix(mirror(normalize(r+(br-.5)*.12),w)*.62,seen*mix(.85,.60,shelf),flat_)*(.62+.5*fres);
   float l=exp(-pow((vQ.x-.42)/.045,2.))+.8*exp(-pow((vQ.x-.66)/.04,2.));c+=of(w,mix(vec3(.25,.75,1.25),vec3(1.15,.40,1.15),.5+.5*sin(s*.21)),vec3(.30,.95,1.15),vec3(1.25,.55,.70))*l*.50;
   float every=of1(w,23.,21.,20.),base=of1(w,9.,uGate.x+16.,uGate.y+16.),e=(s-base)/every;e=abs(e-floor(e+.5))*every;c+=vec3(1.,.58,.28)*exp(-e*.55)*.12*(.6+.6*br);
   c*=1.-.55*shelf*smoothstep(.98,1.,vQ.x);c+=gleam(s)*.35;colour=vec4(far(c,d,s),1.);}`;
 // ---- things with a shape of their own: coins, towel rolls, star hoops, paddles ----
 const thingV=head+`layout(location=0) in vec3 V;layout(location=1) in vec3 N;layout(location=2) in vec2 T;layout(location=3) in vec4 I0;layout(location=4) in vec4 I1;layout(location=5) in vec4 I2;layout(location=6) in vec4 I3;
 uniform float uPuff;out vec3 vP;out vec3 vN;out vec2 vT;out vec4 vI;out vec3 vO;out vec3 vAx;
 void main(){vec3 p=I0.xyz+I1.xyz*V.x+I2.xyz*V.y+I3.xyz*V.z+(I2.xyz*N.y+I3.xyz*N.z+normalize(I1.xyz)*N.x)*uPuff;vP=p;vN=I1.xyz*N.x+I2.xyz*N.y+I3.xyz*N.z;vT=T;vI=vec4(I0.w,I1.w,I2.w,I3.w);vO=V;vAx=I1.xyz;gl_Position=uView*vec4(p,1.);}`;
 const coinF=head+paint+`in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);vec3 r=reflect(V,n);
   float m=length(vO.xy)/.5,face=step(vT.x,1.5);
   float up=dot(r,uUp),go=dot(r,uFace);
   vec3 gold=mix(vec3(.62,.20,.012),vec3(1.,.63,.06),sat(.55+.55*up));gold+=vec3(1.,.86,.42)*pow(sat(.5+.5*up),7.)*1.3+vec3(1.,.80,.36)*pow(sat(1.-abs(up-.12)*3.),3.)*.55;
   vec3 c=gold;
   if(face>.5&&m<.80){vec4 t=texture(tGoods,vec2(.25,.5)+vO.xy*vec2(sign(vO.z),-1.)*vec2(.5,1.)*.985);c=lin(t.rgb)*(1.02+.35*sat(dot(n,-V)-.3))+vec3(1.,.9,.6)*pow(sat(up+.15),12.)*.5;}
   c+=gleam(vI.x)*vec3(.5,.35,.2);
   c+=vec3(1.,.85,.45)*vI.y;
   colour=vec4(far(c,d*.75,vI.x),1.);
 }`;
 const rollF=head+paint+`in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;uniform float uShell;
 // vT: along the roll in metres, round it (turns); the two ends show the towel wound up
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);bool end=vT.y>1.5;
   vec3 red=lin(vec3(.93,.16,.24)),cream=lin(vec3(1.,.93,.80));vec3 c;float loops,nap;
   if(end){float m=length(vO.yz)/.44,an=atan(vO.z,vO.y)/TAU,sp=m*4.6-an;float fr=fract(sp);c=mix(cream,red,smoothstep(.06,.14,fr)*smoothstep(.52,.44,fr));loops=texture(tFoam,vO.yz*1.4).r;nap=loops;c*=.55+.45*smoothstep(0.,.12,fr)*smoothstep(1.,.88,fr);}
   else{vec2 q=vec2(vT.x*vI.z,vT.y*2.76);float st=sin(q.x*TAU/.92+.25);loops=texture(tFoam,q*.62).r;nap=texture(tFoam,q*1.31+.37).r;c=mix(cream,red,smoothstep(-.12,.12,st+(loops-.5)*.25));}
   if(uShell>0.&&nap*.62+loops*.5<uShell*1.02)discard;
   float up=dot(n,uUp),light=.20+.66*smoothstep(-.75,.95,up)+.10*sat(-dot(n,V));float ao=mix(.50+.45*loops,.62+.50*uShell,step(.001,uShell));
   c*=light*ao*1.28*vec3(1.,.97+.03*up,1.02-.02*up);c+=c*pow(1.-sat(-dot(V,n)),2.5)*.8;
   vec3 bounce=of(w,vec3(.25,.35,.75),vec3(.02,.32,.62),vec3(.75,.28,.42));c+=bounce*.20*sat(-dot(n,uUp)+.25);
   c+=gleam(vI.x)*.10*light;c=mix(c,vec3(1.,.4,.4),vI.y);
   colour=vec4(far(c,d*.8,vI.x),1.);
 }`;
 const hoopF=head+paint+`in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN),r=reflect(V,n);float gone=smoothstep(3.6,1.7,vI.z);if(fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))<gone)discard;
   vec3 gold=mix(vec3(.60,.18,.01),vec3(1.,.66,.10),sat(.5+.6*dot(r,uUp)))+vec3(1.,.85,.45)*pow(sat(dot(r,uUp)*.5+.5),8.)*1.4;
   vec3 c=gold*.95;
   if(vT.y>1.5)c=vec3(1.05,.68,.12)*(.55+.55*sat(-dot(n,V)))+vec3(1.,.85,.5)*.16;                                            // the stars on it
   else{float k=fract(vT.x*3.-uTime*.55);c+=vec3(1.1,.75,.30)*pow(k,5.)*1.6;}
   c*=.92+vI.y*1.1;colour=vec4(far(c,d*.75,vI.x),1.);
 }`;
 const finF=head+paint+`uniform float uHoles;in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);if(dot(n,V)>0.)n=-n;vec3 r=reflect(V,n);
   vec3 base=of(w,vec3(.21,.17,.42),vec3(.05,.20,.40),vec3(.40,.13,.35));float br=texture(tSteel,vec2(vT.x*.7,vT.y*2.3)).b;
   vec3 m=mirror(normalize(r+(br-.5)*.10),w);m=mix(m,vec3(dot(m,vec3(.33))),.45);vec3 c=base*(.30+.55*br)*(.6+.5*sat(dot(n,uUp)*.5+.6))+m*(.42+.55*pow(1.-sat(-dot(V,n)),3.));
   vec2 q=vec2(vT.x*5.,vT.y*4.);vec2 g=fract(q+vec2(.5*mod(floor(q.y),2.),0.))-.5;float h=smoothstep(.27,.21,length(g*vec2(1.,.8)))*step(.18,vT.x)*step(vT.x,.80)*step(.20,vT.y)*step(vT.y,.80)*uHoles;
   c=mix(c,vec3(.003,.02,.06),h*.9);if(uHoles<.5&&vT.y>1.5){float f1=texture(tFoam,vO.xz*.5+vec2(-uTime*.9,0.)).g;c=mix(vec3(.05,.38,.85),vec3(.7,.92,1.1),f1);}c+=vec3(1.,.62,.32)*pow(sat(dot(r,normalize(uUp+uFace*.4))),24.)*1.3;c+=gleam(vI.x)*.25;
   colour=vec4(far(c,d,vI.x),1.);
 }`;
 const stackF=head+paint+`uniform float uShell;in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 vec3 tone(float k){k=mod(k,5.);return k<.5?vec3(.96,.56,.05):k<1.5?vec3(.06,.30,.88):k<2.5?vec3(.95,.17,.40):k<3.5?vec3(.42,.19,.90):vec3(.10,.70,.44);}
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);float part=floor(vT.y),q=fract(vT.y);
   vec2 m=vec2(vT.x*3.4,q*1.1);float a=texture(tFoam,m*.62).r,b=texture(tFoam,m*1.5+.3).r;
   if(uShell>0.&&b*.70+a*.45<uShell*1.02)discard;
   vec3 c=tone(vI.y+part*2.);
   // three layers in front, round the fold on one side
   float front=smoothstep(.0,-.25,vO.z),y=(q-.5)*2.,x=vO.x/.6,lay=0.;for(int i=0;i<2;i++){float o=(float(i)-.5)*.62;lay+=exp(-pow((y-o*(1.-smoothstep(.45,.95,x)))/.085,2.));}
   c*=1.-.62*sat(lay)*front*(1.-uShell*.6);
   float up=dot(n,uUp),light=.24+.62*smoothstep(-.8,.95,up)+.12*sat(-dot(n,V)),ao=mix(.55+.45*a,.66+.50*uShell,step(.001,uShell)),gap=smoothstep(.0,.13,q);c*=light*ao*mix(.42,1.,gap)*1.36;
   c+=tone(vI.y+part*2.)*pow(1.-sat(-dot(V,n)),2.2)*.45;c*=of(w,vec3(1.02,.93,1.10),vec3(.62,.92,1.12),vec3(1.1,.85,1.));
   c+=gleam(vI.x)*.08;colour=vec4(far(c,d,vI.x),1.);
 }`;
 // ---- ribbons: water jets, the rainbow behind him, shafts of light, neon ----
 const ribbonV=head+`layout(location=0) in vec3 V;layout(location=1) in vec4 T;layout(location=2) in vec4 C;out vec4 vT;out vec4 vC;out float vD;void main(){vT=T;vC=C;vD=length(V);gl_Position=uView*vec4(V,1.);if(T.z>.5&&T.z<1.5){vec4 q=uView*vec4(V*(1.-.30/max(vD,.6)),1.);if(q.w>.13)gl_Position.z=q.z/q.w*gl_Position.w;}}`;
 const ribbonF=head+paint+`in vec4 vT;in vec4 vC;in float vD;
 // vT: across -1..1, along (metres), kind, strength
 void main(){
   float u=vT.x,v=vT.y,k=vT.z,e=vT.w;vec4 o=vec4(0.);
   if(k<.5){ // a jet of water
     float a=texture(tFoam,vec2(u*.10+.3,v*.055-uTime*.62)).g,b=texture(tFoam,vec2(u*.22+.7,v*.13-uTime*1.05)).g,m=sqrt(max(0.,1.-u*u));
     float body=smoothstep(0.,.35,m);vec3 c=mix(vec3(.08,.42,.95),vec3(.45,.82,1.2),sat(a*.8+b*.5));c+=vec3(1.)*pow(sat(a+b*.7-.35),2.)*1.5+vec3(.7,.9,1.)*exp(-pow((u+.45)/.16,2.))*.55;
     o=vec4(c,1.)*body*sat(.62+.5*a)*e;
   }else if(k<1.5){ // the rainbow behind him, foam on both sides
     float q=abs(u),n=texture(tFoam,vec2(u*.35,v*.16+uTime*.5)).b,l=texture(tFoam,vec2(u*.42,v*.050)).g,s2=texture(tFoam,vec2(u*.9+.4,v*.10+.3)).g;
     float in1=smoothstep(.60,.42,q+(n-.5)*.10);vec3 c=rainbow(u/.52*.5+.5);c=c*(.72+1.0*l)+vec3(1.)*pow(s2,3.)*.80;
     float fo=texture(tFoam,vec2(u*.55,v*.34)).r,ray=texture(tFoam,vec2(u*.95+.2,v*.05)).g,ray2=texture(tFoam,vec2(u*2.1+.6,v*.11)).g,big=texture(tFoam,vec2(u*.24,v*.15)).b;
     float side=smoothstep(.30,.50,q+(n-.5)*.10)*smoothstep(1.,.46,q+(big-.5)*.62),lace=sat(side*(.66+.62*ray+.40*ray2+.45*(big-.45)+.30*(fo-.62)));
     vec3 wh=mix(vec3(.46,.68,1.),vec3(1.),sat(.30+.8*ray+.6*ray2+.45*(fo-.5)));float a1=in1*.94,al=max(a1,lace*.93);o=vec4(mix(c*a1,wh*lace*.93,sat(lace*1.25-a1*.32)),al)*e;
   }else if(k<2.5){ // a shaft of light, only adds
     float m=exp(-u*u*3.2),n=.65+.5*texture(tFoam,vec2(u*.08+v*.01,v*.012+uTime*.02)).b;o=vec4(vC.rgb*m*n*e,0.);
   }else{ // a band of light, only adds
     float m=exp(-u*u*18.)*1.4+exp(-u*u*3.)*.35;o=vec4(vC.rgb*m*e,0.);}
   float f=exp(-max(vD-10.,0.)*.010);colour=vec4(o.rgb*vC.rgb*f,o.a);if(k>1.5)colour=vec4(o.rgb*f,0.);
 }`;
 // ---- flat pictures that always face the lens: laundry, foam, drops, glows ----
 const cardV=`#version 300 es
 precision highp float;uniform mat4 uView;layout(location=0) in vec3 V;layout(location=1) in vec3 T;layout(location=2) in vec4 C;out vec2 vT;out vec4 vC;
 // T.z: so many metres nearer to the lens it counts, so that the water does not cut it off
 void main(){vT=T.xy;vC=C;gl_Position=uView*vec4(V,1.);if(T.z!=0.){vec4 q=uView*vec4(V*(1.-T.z/max(length(V),.5)),1.);if(q.w>.13)gl_Position.z=q.z/q.w*gl_Position.w;}}`;
 const cardF=`#version 300 es
 precision highp float;uniform sampler2D tPic;in vec2 vT;in vec4 vC;layout(location=0) out vec4 colour;
 // a negative strength means: light that only adds
 void main(){vec4 t=texture(tPic,vT.xy);if(t.a<.004)discard;float a=t.a*abs(vC.a);vec3 c=t.rgb/t.a;c*=c*vC.rgb*a;colour=vec4(c,vC.a<0.?0.:a);}`;
 // ---- him ----
 const toyV=`#version 300 es
 precision highp float;uniform mat4 uView;uniform vec3 uAt,uRight,uTall;uniform vec4 uPose,uMove;uniform vec4 uLook;
 layout(location=0) in vec2 V;layout(location=1) in vec4 W;out vec2 vT;out vec2 vL;
 // V: place in his picture (0..1); W: how much pompom, left arm, right arm, hat move it
 vec2 spin(vec2 p,vec2 o,float a){vec2 q=p-o;float c=cos(a),s=sin(a);return o+vec2(c*q.x-s*q.y,s*q.x+c*q.y);}
 void main(){
   vec2 p=vec2((V.x-.4965)*.9286,.9185-V.y);                // metres-like: x right, y up from where he sits, one = the height of the picture
   p=mix(p,spin(p,vec2(-.245,.355),uPose.y),W.y);p=mix(p,spin(p,vec2(.225,.355),uPose.z),W.z);
   vec2 top=spin(p,vec2(0.,.40),uPose.w);p=mix(p,top,W.w);
   vec2 pom=spin(p,vec2(0.,.60),uPose.x);p=mix(p,pom+vec2(0.,uMove.x),W.x);
   float sq=uMove.y;p.x*=1.-sq*.42*(1.-.5*V.y*0.);p.y*=1.+sq*(p.y<.42?1.:.55+.19/max(p.y,.42));
   vT=V;vL=p;vec3 q=uAt+uRight*p.x+uTall*p.y;gl_Position=uView*vec4(q,1.);vec4 z=uView*vec4(q*(1.-.55/length(q)),1.);gl_Position.z=z.z/z.w*gl_Position.w;
 }`;
 const toyF=`#version 300 es
 precision highp float;uniform sampler2D tToy;uniform vec3 uGlow,uRim,uShade;uniform vec4 uWet;in vec2 vT;in vec2 vL;layout(location=0) out vec4 colour;
 void main(){
   vec4 t=texture(tToy,vT);if(t.a<.01)discard;vec3 c=t.rgb/t.a;c*=c;
   // light of the world on his edges: where the picture gets clear a few steps further out
   vec2 e=vec2(.020,.0186);float l=texture(tToy,vT+vec2(-e.x,-.3*e.y)).a,r=texture(tToy,vT+vec2(e.x,-.3*e.y)).a,u=texture(tToy,vT-vec2(0.,e.y)).a,b=texture(tToy,vT+vec2(0.,e.y)).a;
   float rim=sat3(1.-l)+sat3(1.-r)+.8*sat3(1.-u);float under=smoothstep(.30,-.02,vL.y);
   c*=mix(vec3(1.),uShade,.55*under+.12);c+=uRim*rim*.34*(1.-.5*under);c+=uGlow*under*.30*(.4+c);
   // he sits in the water: the lowest part goes softly under
   float wet=smoothstep(uWet.x-uWet.y,uWet.x+uWet.y,vL.y+.012*sin(vL.x*34.+uWet.z));float a=t.a*mix(1.,wet,uWet.w);
   colour=vec4(c*a,a);
 }`.replace('void main',`float sat3(float x){return clamp(x,0.,1.);}
 void main`);
 // ---- the finished picture: glow around bright things, soft shoulder for the brightest, a little darker at the rim ----
 const fullV=`#version 300 es
 out vec2 vT;void main(){vec2 p=vec2(gl_VertexID%2*4-1,gl_VertexID/2*4-1);vT=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
 const brightF=`#version 300 es
 precision highp float;uniform sampler2D tPic;uniform vec2 uPx;in vec2 vT;layout(location=0) out vec4 colour;
 vec3 g(vec2 o){vec3 c=min(texture(tPic,vT+o*uPx).rgb,vec3(6.));float m=max(c.r,max(c.g,c.b));return c*smoothstep(.80,1.9,m);}
 void main(){colour=vec4((g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)))*.25,1.);}`;
 const downF=`#version 300 es
 precision highp float;uniform sampler2D tPic;uniform vec2 uPx;in vec2 vT;layout(location=0) out vec4 colour;
 void main(){vec3 c=texture(tPic,vT).rgb*4.;for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);c+=texture(tPic,vT+o*uPx).rgb;}colour=vec4(c/8.,1.);}`;
 const upF=`#version 300 es
 precision highp float;uniform sampler2D tPic;uniform vec2 uPx;uniform float uMix;in vec2 vT;layout(location=0) out vec4 colour;
 void main(){vec3 c=vec3(0.);c+=texture(tPic,vT+vec2(-2.,0.)*uPx).rgb+texture(tPic,vT+vec2(2.,0.)*uPx).rgb+texture(tPic,vT+vec2(0.,-2.)*uPx).rgb+texture(tPic,vT+vec2(0.,2.)*uPx).rgb;
   c+=2.*(texture(tPic,vT+vec2(-1.,1.)*uPx).rgb+texture(tPic,vT+vec2(1.,1.)*uPx).rgb+texture(tPic,vT+vec2(1.,-1.)*uPx).rgb+texture(tPic,vT+vec2(-1.,-1.)*uPx).rgb);colour=vec4(c/12.*uMix,1.);}`;
 const lastF=`#version 300 es
 precision highp float;uniform sampler2D tPic,tGlow;uniform vec4 uTone;uniform vec3 uWash;in vec2 vT;layout(location=0) out vec4 colour;
 // uTone: strength of the glow, light, darker rim, soft white
 void main(){
   vec3 c=texture(tPic,vT).rgb+texture(tGlow,vT).rgb*uTone.x;c*=uTone.y;
   vec2 q=vT-.5;c*=1.-uTone.z*smoothstep(.30,.95,dot(q,q)*2.4);
   c=mix(c,uWash,uTone.w);
   vec3 k=max(c-.60,0.);c=min(c,vec3(.60))+.40*(1.-exp(-k/.40));                      // up to .6 untouched, then a soft shoulder
   colour=vec4(sqrt(max(c,0.)),1.);
 }`;
 B.shaders={wall:[wallV,wallF],water:[waterV,waterF],ring:[ringV,ringF],rail:[railV,railF],coin:[thingV,coinF],roll:[thingV,rollF],hoop:[thingV,hoopF],fin:[thingV,finF],stack:[thingV,stackF],ribbon:[ribbonV,ribbonF],card:[cardV,cardF],toy:[toyV,toyF],
   bright:[fullV,brightF],down:[fullV,downF],up:[fullV,upF],last:[fullV,lastF]};
})(BW);
