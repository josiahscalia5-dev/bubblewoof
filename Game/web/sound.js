'use strict';
((B)=>{
 // The videos bring their own sound. What the player does on top of it (jump,
 // splash, buttons) and the ending are made here, note by note.
 const tick=60/136/2;
 const notes=[0,2,4,7,9,12,14,16];
 const hz=n=>440*Math.pow(2,(n-69)/12);
 class Mix {
   constructor(ctx){
     const C=this.c=ctx;
     const lim=this.bus=C.createDynamicsCompressor();
     lim.threshold.value=-14;lim.knee.value=9;lim.ratio.value=4;
     lim.attack.value=.004;lim.release.value=.18;lim.connect(C.destination);
     const tape=this.echo=C.createDelay(1);tape.delayTime.value=tick*1.52;
     const gain=C.createGain();gain.gain.value=.16;tape.connect(gain);gain.connect(lim);
     const noise=this.wave=C.createBuffer(1,Math.ceil(C.sampleRate*2.1),C.sampleRate);
     const a=noise.getChannelData(0);
     const rand=B.rng(771928);for(let i=0;i<a.length;i++)a[i]=rand()*2-1;
   }
   route(node,t,amp,duration,attack,echo,pan){
     const c=this.c,env=c.createGain(),g=env.gain;
     g.setValueAtTime(0,t);
     g.linearRampToValueAtTime(amp,t+Math.min(.74*duration,attack));
     g.exponentialRampToValueAtTime(.00006,t+duration);
     node.connect(env);
     let output=env;
     if(pan&&c.createStereoPanner){output=c.createStereoPanner();output.pan.value=pan;env.connect(output)}
     output.connect(this.bus);if(echo)output.connect(this.echo);
   }
   tone(t,from,to,dur,amp,wave='sine',att=.004,echo=false,pan=0){
     const s=this.c.createOscillator();
     s.type=wave;s.frequency.setValueAtTime(from,t);
     if(from!==to)s.frequency.exponentialRampToValueAtTime(to,t+dur*.84);
     this.route(s,t,amp,dur,att,echo,pan);s.start(t);s.stop(t+dur+.01);
   }
   hiss(t,f,tail,dur,amp,attack=.007,q=.94,pan=0){
     const c=this.c,s=c.createBufferSource(),filter=c.createBiquadFilter();
     s.buffer=this.wave;s.loop=true;filter.type='bandpass';filter.Q.value=q;
     filter.frequency.setValueAtTime(f,t);filter.frequency.exponentialRampToValueAtTime(tail,t+dur);
     s.connect(filter);this.route(filter,t,amp,dur,attack,false,pan);
     s.start(t,(t*.897)%1.8);s.stop(t+dur+.012);
   }
   bell(t,n,size=.06,dur=.45,pan=0){
     const f=hz(n);
     this.tone(t,f*1.002,f,dur,size,'sine',.006,true,pan);
     this.tone(t,f*2.004,f*2.002,dur*.41,size*.35,'sine',.005,false,pan);
     this.tone(t,3.984*f,3.967*f,dur*.16,size*.128,'sine',.002,false,pan);
   }
   chord(t,n,step=.068,amp=.063){
     n.forEach((p,i)=>this.bell(t+i*step,p,amp,.69,(i/n.length-.5)*.47));
   }
   cue(t,name,v=0){
     switch(name){
       case 'button': {
         // Spread simultaneous pickups into a brief arpeggio, retaining
         // one audible note per button even on a slow display.
         t=Math.max(t,this.nextNote||0);
         this.nextNote=t+.028;
         const pitch=hz(74+notes[v%notes.length]);
         this.tone(t,pitch*.67,pitch,.065,.065,'sine',.003);
         this.tone(t+.017,pitch,pitch,.24,.048,'sine',.006,true);
         this.tone(t+.017,pitch*2.008,pitch*2,.14,.021); break;
       }
       case 'ride': this.hiss(t,464,1450,1.1,.197,.096,.54);break;
       case 'jump':
         this.hiss(t,480,4470,.811,.19,.108,.79);
         this.tone(t,372,1345,.396,.107,'sine',.026);
         this.tone(t+.028,198,672,.384,.067,'triangle',.018,true);break;
       case 'clear':this.chord(t,[81,86],.097,.068);break;
       case 'splash':
         this.hiss(t,1147,163,.66,.468,.031,.44);
         this.hiss(t+.018,3852,564,.85,.298,.08,.56);
         this.tone(t,117,43,.214,.152);
         for(let j=0;j<7;j++){
           const f=220+B.hash(j*516+35)*688;
           this.tone(t+.051+j*.041,f,f*1.62,.118,.061,'sine',.004,false,j%2?.54:-.54);
         }
         break;
       // Suds, the foam enemy. v: the side he comes from
       case 'bubbling':                                   // the foam starts to bubble: blub, blub, faster and faster
         this.hiss(t,520,1700,.95,.21,.30,.9,v*.5);
         for(let j=0;j<18;j++){
           const h=B.hash(j*37+5),f=j%3?430+h*820:300+h*160,at=t+.95*Math.pow(j/18,.82)+B.hash(j*11)*.02;
           this.tone(at,f,f*(1.8+.6*B.hash(j*7)),j%3?.075:.11,(j%3?.115:.17)+.07*(j/17),'sine',.005,j%4===0,v*(.3+.3*B.hash(j*3)));
         }
         break;
       case 'surge':                                      // he slides in, and giggles
         this.hiss(t,430,2700,.60,.40,.17,.6,v*.6);
         this.hiss(t+.10,3300,1200,.55,.17,.12,.7,v*.3);
         [76,79,77,81,79,84].forEach((n,j)=>this.tone(t+.12+j*.082,hz(n)*.93,hz(n)*1.06,.080,.150,'triangle',.010,j%2===0,v*.45));break;
       case 'pops':                                       // he bursts: a handful of soap bubbles, one after the other
         this.hiss(t,3400,1100,.30,.17,.012,.6,v*.5);
         for(let j=0;j<22;j++){
           const f=560+B.hash(j*29+3)*1350,at=t+.012+j*.027+B.hash(j*13)*.020;
           this.tone(at,f,f*2.4,.044,.165*(1-j*.030),'sine',.002,j%4===0,v*(.6-.05*j));
         }
         this.chord(t+.12,[86,90,93],.055,.052);break;
       case 'bump':                                       // right into the foam: soft, and wet
         this.tone(t,230,78,.21,.34,'sine',.006,false,v*.25);
         this.hiss(t,1250,320,.42,.44,.012,.5,v*.3);
         for(let j=0;j<12;j++){const f=420+B.hash(j*17+1)*800;this.tone(t+.05+j*.036,f,f*2.1,.05,.115,'sine',.003,false,v*(.5-.08*j))}
         break;
       case 'home':this.chord(t,[62,66,69,74,78,81,86],.106,.10);this.hiss(t,760,2500,1.2,.123,.3);break;
       case 'freeze':
         this.tone(t,137,53,.21,.15,'sine',.014);
         this.hiss(t,1476,413,.44,.22,.034,.57);
         this.hiss(t+.09,3121,790,.42,.074,.068,.78);break;
       case 'carry':
         this.hiss(t,840,1235,.76,.091,.12,.69);
         this.chord(t,[74,78,81,86],.182,.072);break;
       case 'late':this.chord(t,[74,71,69,62],.183,.084);break;
     }
   }
   close(){this.bus.disconnect()}
 }
 class Sound {
   constructor(){this.mix=null;this.ctx=null}
   unlock(){
     try{
       if(!this.ctx){
         const Engine=window.AudioContext||window.webkitAudioContext;
         if(!Engine)return;
         this.ctx=new Engine({latencyHint:'interactive'});
         this.mix=new Mix(this.ctx);
       }
       if(this.ctx.state!=='running')this.ctx.resume().catch(()=>{});
     }catch(e){this.ctx=null;this.mix=null}
   }
   sleep(){if(this.ctx?.state==='running')this.ctx.suspend().catch(()=>{})}
   reset(){
     if(!this.mix)return;
     this.mix.close();this.mix=new Mix(this.ctx);
   }
   event(name,value){
     if(!this.mix)return;
     this.mix.cue(this.ctx.currentTime+.01,name,value);
   }
 }
 Object.assign(B,{Mix,Sound});
})(BW);
