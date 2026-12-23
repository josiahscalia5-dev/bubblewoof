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
   vec3 c=vec3(.93,.28,.72);
   c=mix(c,vec3(1.,.47,.38),smoothstep(0.,1.1,u));c=mix(c,vec3(1.,.86,.30),smoothstep(1.,2.05,u));
   c=mix(c,vec3(.36,.88,.52),smoothstep(2.05,3.,u));c=mix(c,vec3(.05,.72,.98),smoothstep(3.,4.,u));
   c=mix(c,vec3(.12,.38,.98),smoothstep(4.,5.,u));c=mix(c,vec3(.55,.28,.96),smoothstep(5.,6.,u));return lin(c);
 }
 // the light that comes from far away, so that nothing ever ends in the dark; near a gate the colour of the next world shines into this one
 vec3 haze(float s){float w=world(s);return of(w,vec3(.050,.045,.235),vec3(.006,.105,.255),vec3(.150,.035,.215));}
 vec3 gleam(float s){
   vec3 l=vec3(0.);float a=uGate.x-s,b=uGate.y-s,c=uGate.z-s;
   if(a>-6.)l+=vec3(.02,.42,.72)*exp(-max(a,0.)*.052);if(b>-6.)l+=vec3(.95,.42,.12)*exp(-max(b,0.)*.055);if(c>-6.)l+=vec3(1.,.58,.22)*exp(-max(c,0.)*.030);return l;
 }
 vec3 far(vec3 c,float d,float s){float k=1.-exp(-max(d-6.,0.)*.0125);return mix(c,haze(s)+gleam(s)*.55,k*k*(3.-2.*k)*.9);}
 // what shiny steel mirrors: the river's colours from below, the lamps and the light of the world from above and ahead
 vec3 mirror(vec3 r,float w){
   float up=dot(r,uUp),go=dot(r,uFace),side=dot(r,uSide);
   vec3 low=of(w,rainbow(.5+side*.6)*.75,vec3(.02,.33,.62),mix(vec3(.75,.20,.42),vec3(.9,.45,.22),sat(side+.5)))*.9;
   vec3 high=of(w,vec3(.13,.075,.42),vec3(.015,.17,.36),vec3(.33,.06,.36));
   vec3 c=mix(low,high,smoothstep(-.35,.25,up));
   c+=of(w,vec3(.12,.55,.9),vec3(.10,.62,.85),vec3(.95,.48,.70))*pow(sat(go),7.)*1.1;
   float lamp=pow(sat(1.-abs(go-.28)*3.2),3.)+.7*pow(sat(1.-abs(go+.35)*3.4),3.);
   c+=vec3(1.,.66,.36)*lamp*smoothstep(-.2,.35,up)*.85;return c;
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
   vec3 n=normalize(n0+L*(st.a-.5)*1.5+L*(rough-.5)*.16+T*(ne.a-.5)*.22);
   vec3 r=reflect(V,n);
   // distance to the lamps of this world's rings
   float every=of1(w,uEvery.x,uEvery.y,uEvery.z),base=of1(w,9.,uGate.x+16.,uGate.y+16.),e=(s-base)/every;e=abs(e-floor(e+.5))*every;
   float warm=exp(-e*.42),beads=pow(.5+.5*cos(vQ.x*TAU*24.),7.);
   vec3 steel=of(w,vec3(.105,.075,.335),vec3(.006,.088,.235),vec3(.235,.045,.265));
   vec3 c=steel*(.50+.95*rough)*(.72+.55*ne.a);
   c+=mirror(r,w)*(.10+.34*rough*rough)*(.55+.45*pow(1.-sat(-dot(V,n)),2.));
   c+=vec3(1.,.55,.25)*warm*(.10+.75*beads*(.35+.9*rough))*of1(w,.75,.62,.8);
   // light of the river on the lower walls
   float low=sat(1.-(sin(vQ.x*TAU)+.42)*1.35),side=cos(vQ.x*TAU);
   c+=of(w,rainbow(.5+.5*side)*.62,vec3(.01,.22,.40),vec3(.62,.20,.30))*low*low*(.5+.7*rough);
   // holes: deep and dark, a fine bright lip
   vec3 deep=of(w,vec3(.008,.006,.045),vec3(.001,.014,.055),vec3(.032,.004,.042));
   if(w>1.5){ // the starlight world: some of the holes twinkle
     vec2 id=floor(vec2(turn*32.+.5*mod(floor(s/1.05),2.),s/1.05));float k=fract(sin(dot(id,vec2(12.99,78.23)))*43758.5),tw=pow(.5+.5*sin(uTime*(1.2+3.*k)+k*40.),6.);
     deep+=mix(vec3(1.4,.75,.95),vec3(1.5,1.15,.6),fract(k*7.))*step(.62,k)*(.25+1.6*tw);
   }
   c=mix(c,deep,hole*.94);
   c+=of(w,vec3(.42,.34,.80),vec3(.16,.52,.78),vec3(.95,.45,.72))*st.g*(.16+.40*warm+.35*ne.a);
   // long streaks of light, two colours
   float dim=1.-.62*hole;
   vec3 one=of(w,vec3(.03,.62,1.),vec3(.12,.72,.95),vec3(1.,.34,.70)),two=of(w,vec3(.78,.16,1.),vec3(.35,.80,1.),vec3(1.,.66,.24));
   float amount=of1(w,1.,.34,1.15);
   c+=(one*(ne.r*2.5+ne.r*ne.r*2.)+two*(ne.g*2.3+n2.g*1.5+ne.g*ne.g*2.))*dim*amount;
   c+=vec3(1.,.62,.24)*ne.b*of1(w,1.9,.35,1.6);
   c+=gleam(s)*(.10+.34*rough+.5*st.g);
   colour=vec4(far(c,d,s),1.);
 }`;
 // ---- the river ----
 const swell=`float swell(float x,float s,float t){return .085*sin(.52*s+.45*x-1.9*t)+.055*sin(1.07*s-.71*x+2.7*t)+.035*sin(1.9*s+1.3*x-3.4*t);}
 `;
 const waterV=head+swell+`layout(location=0) in vec2 V;uniform vec2 uRows;out vec3 vP;out vec2 vQ;out vec2 vW;out vec3 vR;out vec3 vU;
 void main(){
   float s=uRows.x+uRows.y*pow(V.y,1.75);vec4 a,b,c;way(s,a,b,c);float wide=a.w*.915,x=V.x*wide;
   float h=swell(x,s,uTime)+.34*smoothstep(b.w-.2,wide,abs(x));
   vec3 p=a.xyz+b.xyz*x+c.xyz*h;vP=p;vQ=vec2(x,s);vW=vec2(b.w,wide);vR=b.xyz;vU=c.xyz;gl_Position=uView*vec4(p,1.);
 }`;
 const waterF=head+paint+`in vec3 vP;in vec2 vQ;in vec2 vW;in vec3 vR;in vec3 vU;uniform float uFlow;uniform vec4 uSeat;
 void main(){
   float x=vQ.x,s=vQ.y,w=world(s),d=length(vP);vec3 V=vP/d;
   vec2 q=vec2(x,s-uFlow);
   vec4 a=texture(tWave,q*vec2(.128,.094)),b=texture(tWave,q*vec2(.205,-.137)+vec2(.3,uTime*.041)),f=texture(tFoam,vec2(x*.115,(s-uFlow*1.5)*.034));
   vec2 g=(a.xy-.5)*1.25+(b.xy-.5)*1.05;
   float fade=1./(1.+d*.035);
   vec3 R=normalize(vR),U=normalize(vU),F=cross(U,R),n=normalize(U-R*g.x*.95*fade-F*g.y*.95*fade);
   float t=texture(tFoam,vec2(x*.05,s*.017-uTime*.02)).b-.5;
   // where the rainbow runs: a broad band that swings a little from side to side
   float run=.55*sin(s*.047+1.)+.35*sin(s*.021),u=(x-run)/(vW.x*1.02)+g.x*.10+t*.18+(f.g-.3)*.05;
   vec3 bow=rainbow(u*.5+.5),pool=lin(vec3(.05,.44,.88));
   float band=smoothstep(1.28,.92,abs(u));
   vec3 c0=mix(pool,bow,band);
   vec3 c1=mix(lin(vec3(.02,.42,.74)),lin(vec3(.02,.66,.92)),sat(.5+g.y*.7+t));
   vec3 c2=mix(lin(vec3(.98,.42,.66)),lin(vec3(1.,.72,.48)),smoothstep(-.5,.6,u+t*1.6+.25*sin(s*.09)));c2=mix(c2,lin(vec3(.74,.36,.96)),smoothstep(.45,1.1,abs(u-.1)));
   float blue=uGate.x-s,rose=uGate.y-s,gold=uGate.z-s;
   vec3 c=of(w,mix(c0,c1,smoothstep(58.,6.,blue)*.85),mix(c1,c2,smoothstep(64.,4.,rose)*.9),mix(c2,lin(vec3(1.,.74,.42)),smoothstep(70.,8.,gold)*.75));
   // silky lines along the current, soft light and shade of the waves
   c*=.74+.30*(a.z+b.z)*.9+.42*(f.g-.28);
   c+=c*c*.35*f.g;
   // light nets, thin and white, brighter where the water rises
   float net=a.w*b.z*1.5+b.w*a.z*1.2;net*=smoothstep(.15,.85,f.b+.25);
   vec3 shine=of(w,vec3(1.,.97,.90),vec3(.72,.98,1.),vec3(1.,.90,.80));
   c+=shine*net*of1(w,.72,.80,.62)*(.35+.65*fade);
   // the sky of the drum on the water
   vec3 r=reflect(V,n);r=normalize(r+U*max(0.,.02-dot(r,U)));float fr=.035+.50*pow(1.-sat(-dot(V,n)),4.);
   c=mix(c,mirror(r,w)*1.15,fr*.75);
   vec3 H=normalize(uFace*.72+U*.72);float sp=pow(sat(dot(r,H)),70.);c+=shine*sp*1.5;
   c+=shine*f.a*smoothstep(.55,.9,a.z)*1.1*fade;
   c+=gleam(s)*(.22+.5*fr);
   // foam at the edge of the river
   float edge=abs(x)-vW.x,wob=(texture(tFoam,vec2(x*.09,s*.045)).b-.5)*1.5;
   float foam=smoothstep(-.42,.34,edge+wob*.55);vec4 fo=texture(tFoam,vec2(x*.21,(s-uFlow*.35)*.21));
   float lace=smoothstep(.62,.95,fo.r+foam*.75-.12)*foam;
   vec3 white=mix(vec3(.42,.56,.92),vec3(.93,.97,1.),fo.r)*of(w,vec3(1.),vec3(.80,.97,1.),vec3(1.,.88,.92));
   c=mix(c,white*.92,sat(lace)*.93);
   // his shadow
   vec2 k=vec2(x-uSeat.x,s-uSeat.y)/vec2(.62+.10*uSeat.z,.50+.08*uSeat.z);c*=1.-.46*exp(-dot(k,k)*1.2)*uSeat.w;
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
   vec3 r=reflect(V,n);vec3 c=uTint*(.30+.35*sat(dot(n,uUp)*.5+.5))+mirror(r,w)*(.55+.45*pow(1.-sat(-dot(V,n)),3.));
   float front=smoothstep(.10,.16,vQ.w)*smoothstep(.90,.84,vQ.w)*step(vQ.z,-.40);
   // the band with the bulbs lies a little deeper and is darker
   c=mix(c,uTint*.42+mirror(r,w)*.18,front*.8);
   float k=vQ.x*uRing.x+uRing.w,q=fract(k)-.5;
   float wide=length(dFdx(vP))+length(dFdy(vP));vec2 e=vec2(q*uRing.y,(vQ.w-.5)*2.);float m=length(e);
   float lamp=smoothstep(.40,.30,m)*step(vQ.z,-.40),halo=exp(-m*m*1.6)*step(vQ.z,-.30);
   c+=vec3(1.,.60,.28)*halo*.85*(.5+front);c=mix(c,vec3(2.9,2.25,1.35),lamp);
   float line=exp(-pow((vQ.w-.95)/.045,2.))+exp(-pow((vQ.w-.06)/.045,2.)),run=vQ.x*2.+uTime*.05;
   vec3 neon=mix(uTube,uTube.zxy*.9+.1*hue(run),.5+.5*sin(run*TAU));c+=neon*line*uRing.z;
   colour=vec4(far(c,d,vS)+vec3(1.,.62,.3)*lamp*.8*exp(-d*.02),1.);
 }`;
 const railV=head+`layout(location=0) in vec3 V;layout(location=1) in vec4 Q;uniform vec2 uRows;out vec3 vP;out vec3 vN;out vec3 vQ;
 // V: side, how far out from the river's edge, height; Q: normal outwards, normal up, along, place in the profile
 void main(){
   float s=uRows.x+uRows.y*pow(Q.z,1.75);vec4 a,b,c;way(s,a,b,c);float y=.42*a.w-V.z,wall=sqrt(max(1.,a.w*a.w-y*y)),x=V.x*(V.y>50.?wall+.05:min(b.w+V.y,wall-.02));
   vec3 p=a.xyz+b.xyz*x+c.xyz*V.z;vP=p;vN=b.xyz*V.x*Q.x+c.xyz*Q.y;vQ=vec3(Q.w,s,x);gl_Position=uView*vec4(p,1.);
 }`;
 const railF=head+paint+`in vec3 vP;in vec3 vN;in vec3 vQ;
 void main(){float d=length(vP),s=vQ.y,w=world(s);vec3 V=vP/d,n=normalize(vN),r=reflect(V,n);float fres=pow(1.-sat(-dot(V,n)),3.);
   float br=texture(tSteel,vec2(vQ.z*.31,s*.11)).b,shelf=smoothstep(.80,.88,vQ.x);
   vec3 c=of(w,vec3(.15,.11,.36),vec3(.02,.14,.30),vec3(.30,.09,.29))*(.45+.55*br)+mirror(normalize(r+(br-.5)*.12),w)*mix(.72,.42,shelf)*(.7+.5*fres);
   float l=exp(-pow((vQ.x-.42)/.045,2.))+.8*exp(-pow((vQ.x-.66)/.04,2.));c+=of(w,mix(vec3(.25,.75,1.25),vec3(1.15,.40,1.15),.5+.5*sin(s*.21)),vec3(.30,.95,1.15),vec3(1.25,.55,.70))*l*.50;
   float every=of1(w,23.,21.,20.),base=of1(w,9.,uGate.x+16.,uGate.y+16.),e=(s-base)/every;e=abs(e-floor(e+.5))*every;c+=vec3(1.,.58,.28)*exp(-e*.55)*(.10+.6*pow(sat(dot(r,uUp)),6.))*(.6+.6*br);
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
   float light=.46+.52*sat(dot(n,uUp)*.62+.46)+.20*sat(-dot(n,V));float ao=mix(.62+.5*loops,.86+.35*uShell,step(.001,uShell));
   c*=light*ao*1.22;c+=c*pow(1.-sat(-dot(V,n)),2.5)*.9;
   vec3 bounce=of(w,vec3(.25,.35,.75),vec3(.02,.32,.62),vec3(.75,.28,.42));c+=bounce*.20*sat(-dot(n,uUp)+.25);
   c+=gleam(vI.x)*.10*light;c=mix(c,vec3(1.,.4,.4),vI.y);
   colour=vec4(far(c,d*.8,vI.x),1.);
 }`;
 const hoopF=head+paint+`in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN),r=reflect(V,n);float go=1.-vI.y;
   vec3 gold=mix(vec3(.60,.18,.01),vec3(1.,.66,.10),sat(.5+.6*dot(r,uUp)))+vec3(1.,.85,.45)*pow(sat(dot(r,uUp)*.5+.5),8.)*1.4;
   vec3 c=gold*.95;
   if(vT.y>1.5)c=vec3(1.25,.92,.30)*(.75+.35*sat(-dot(n,V)))+vec3(1.,.9,.6)*.35;                                            // the stars on it
   else{float k=fract(vT.x*3.-uTime*.55);c+=vec3(1.1,.75,.30)*pow(k,5.)*1.6;}
   c*=1.+vI.y*2.2;colour=vec4(far(c,d*.75,vI.x),1.);
 }`;
 const finF=head+paint+`uniform float uHoles;in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);if(dot(n,V)>0.)n=-n;vec3 r=reflect(V,n);
   vec3 base=of(w,vec3(.24,.17,.36),vec3(.07,.24,.42),vec3(.42,.14,.34));float br=texture(tSteel,vec2(vT.x*.7,vT.y*2.3)).b;
   vec3 c=base*(.32+.5*br)+mirror(normalize(r+(br-.5)*.10),w)*(.62+.5*pow(1.-sat(-dot(V,n)),3.));
   vec2 q=vec2(vT.x*5.,vT.y*4.);vec2 g=fract(q+vec2(.5*mod(floor(q.y),2.),0.))-.5;float h=smoothstep(.27,.21,length(g*vec2(1.,.8)))*step(.18,vT.x)*step(vT.x,.80)*step(.20,vT.y)*step(vT.y,.80)*uHoles;
   c=mix(c,vec3(.003,.02,.06),h*.9);if(uHoles<.5&&vT.y>1.5){float f1=texture(tFoam,vO.xz*.5+vec2(-uTime*.9,0.)).g;c=mix(vec3(.05,.38,.85),vec3(.7,.92,1.1),f1);}c+=vec3(1.,.62,.32)*pow(sat(dot(r,normalize(uUp+uFace*.4))),24.)*1.3;c+=gleam(vI.x)*.25;
   colour=vec4(far(c,d,vI.x),1.);
 }`;
 const stackF=head+paint+`in vec3 vP;in vec3 vN;in vec2 vT;in vec4 vI;in vec3 vO;in vec3 vAx;
 vec3 tone(float k){k=mod(k,5.);return k<.5?vec3(.96,.56,.05):k<1.5?vec3(.05,.27,.86):k<2.5?vec3(.95,.15,.38):k<3.5?vec3(.40,.17,.88):vec3(.10,.70,.42);}
 void main(){
   float d=length(vP),w=world(vI.x);vec3 V=vP/d,n=normalize(vN);float part=floor(vT.y),q=fract(vT.y);
   vec2 m=vec2(vT.x*4.4,q*1.5);vec4 a=texture(tFoam,m*.55),b=texture(tFoam,m*1.7+.3);float loops=a.r*.65+b.r*.45;
   vec3 c=tone(vI.y+part);c*=.50+.75*loops;
   float fold=smoothstep(.06,.0,abs(q-.5)-.02)*step(vO.z,.1);c*=1.-.55*fold;
   float light=.40+.62*sat(dot(n,uUp)*.55+.45)+.18*sat(-dot(n,V));float gap=smoothstep(.0,.16,q)*smoothstep(1.,.84,q);c*=light*mix(.50,1.,gap)*1.25;
   c+=tone(vI.y+part)*pow(1.-sat(-dot(V,n)),2.2)*.55;c*=of(w,vec3(1.02,.92,1.12),vec3(.62,.92,1.12),vec3(1.1,.85,1.));
   c+=gleam(vI.x)*.08;colour=vec4(far(c,d,vI.x),1.);
 }`;
 // ---- ribbons: water jets, the rainbow behind him, shafts of light, neon ----
 const ribbonV=head+`layout(location=0) in vec3 V;layout(location=1) in vec4 T;layout(location=2) in vec4 C;out vec4 vT;out vec4 vC;out float vD;void main(){vT=T;vC=C;vD=length(V);gl_Position=uView*vec4(V,1.);}`;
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
     float in1=smoothstep(.70,.56,q+(n-.5)*.16);vec3 c=rainbow(u/.62*.5+.5);c=c*(.80+.75*l)+vec3(1.)*pow(s2,3.)*.75;
     vec4 fo=texture(tFoam,vec2(u*.62,v*.33));float side=smoothstep(.48,.72,q+(n-.5)*.22)*smoothstep(1.,.74,q+(n-.5)*.30),lace=sat(side*(.25+1.05*fo.r)*1.05);
     vec3 wh=mix(vec3(.50,.70,1.),vec3(1.),fo.r);float a1=in1*.90,al=max(a1,lace);o=vec4(mix(c*a1,wh*lace,sat(lace*1.3)),al)*e;
   }else if(k<2.5){ // a shaft of light, only adds
     float m=exp(-u*u*3.2),n=.65+.5*texture(tFoam,vec2(u*.08+v*.01,v*.012+uTime*.02)).b;o=vec4(vC.rgb*m*n*e,0.);
   }else{ // a band of light, only adds
     float m=exp(-u*u*18.)*1.4+exp(-u*u*3.)*.35;o=vec4(vC.rgb*m*e,0.);}
   float f=exp(-max(vD-10.,0.)*.010);colour=vec4(o.rgb*vC.rgb*f,o.a);if(k>1.5)colour=vec4(o.rgb*f,0.);
 }`;
 // ---- flat pictures that always face the lens: laundry, foam, drops, glows ----
 const cardV=`#version 300 es
 precision highp float;uniform mat4 uView;layout(location=0) in vec3 V;layout(location=1) in vec2 T;layout(location=2) in vec4 C;out vec2 vT;out vec4 vC;void main(){vT=T;vC=C;gl_Position=uView*vec4(V,1.);}`;
 const cardF=`#version 300 es
 precision mediump float;uniform sampler2D tPic;in vec2 vT;in vec4 vC;layout(location=0) out vec4 colour;
 // a negative strength means: light that only adds
 void main(){vec4 t=texture(tPic,vT);float a=t.a*abs(vC.a);vec3 c=t.rgb*t.rgb*vC.rgb*a;colour=vec4(c,vC.a<0.?0.:a);}`;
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
   vT=V;vL=p;vec3 q=uAt+uRight*p.x+uTall*p.y;gl_Position=uView*vec4(q,1.);
 }`;
 const toyF=`#version 300 es
 precision highp float;uniform sampler2D tToy;uniform vec3 uGlow,uRim,uShade;uniform vec4 uWet;in vec2 vT;in vec2 vL;layout(location=0) out vec4 colour;
 void main(){
   vec4 t=texture(tToy,vT);if(t.a<.01)discard;vec3 c=t.rgb*t.rgb;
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
 vec3 g(vec2 o){vec3 c=min(texture(tPic,vT+o*uPx).rgb,vec3(6.));float m=max(c.r,max(c.g,c.b));return c*smoothstep(.62,1.5,m);}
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
