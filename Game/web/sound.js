'use strict';
((B)=>{
 // Original miniature score, one eighth-note at a time. The ride clock
 // drives the arrangement. The clip retains its own recorded soundtrack.
 const tick=60/136/2;
 const notes=[0,2,4,7,9,12,14,16];
 const roots=[50,45,47,43,50,45,43,45];
 const chords=[[62,66,69,76],[61,64,69,71],[59,62,66,69],[59,62,67,69]];
 const lead=[
   [78,0,76,74,81,0,78,0],[76,0,73,0,69,71,73,0],
   [71,0,74,78,81,0,83,0],[79,0,78,0,76,0,74,0],
   [78,0,81,0,86,0,85,81],[76,0,73,76,81,0,83,0],
   [79,0,78,0,74,0,71,74],[73,0,76,0,69,0,0,0]
 ];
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
   beat(t,index,room,boost){
     const bar=(index>>3)%8,k=index%8,root=roots[bar],accent=k===0||k===4;
     const family=[0,1,2,3,0,1,3,1][bar];
     // Gentle syncopation under the glockenspiel.
     if(accent||k===3||k===6){
       const f=hz(root-12+(k===3?7:k===6?12:0));
       this.tone(t,f*1.024,f,accent?.41:.26,.124,'triangle',.012);
       this.tone(t,f*2,f*2,.27,.044);
     }
     if(k===1||k===5||k===7&&bar%2===0)for(const n of chords[family]){
       this.tone(t,hz(n),hz(n),.26,.035,'triangle',.013,false,(n%2?-.26:.26));
     }
     if(accent||boost>.7&&k===6){
       this.tone(t,155,48,.183,.227,'sine',.006);
       this.hiss(t,1070,285,.08,.122);
     }
     if(k===2||k===6){
       this.hiss(t,2300,990,.175,.14,.008,.68);
       this.tone(t,314,175,.137,.092,'triangle');
       this.hiss(t+.021,3210,1670,.11,.071);
     }
     this.hiss(t+(k%2?.016:0),6350,5660,k%2?.139:.068,k%2?.057:.032,.006,1.14,k%2?.32:-.27);
     const n=lead[bar][k];
     if(n&&room!==2)this.bell(t+(k%2?.016:0),n-(room===1?12:0),.062,k%2?.287:.58,.14*Math.sin(index));
     if(room===1||room===2||room===3&&k%2===1){
       const f=hz(chords[family][[0,2,1,3,1,2,3,2][k]]+(room===1?12:0));
       this.tone(t,f,f*(room===2?1.008:1),.41,.053,'triangle',.024,true,k%2?-.4:.37);
     }
     if(k===0)this.hiss(t,882,1670,2.22,.057+.018*boost,.41,.54);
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
       case 'boost':
         this.hiss(t,255,4250,1.48,.24,.21,.72);
         this.tone(t,151,970,.81,.108,'sine',.076);
         this.chord(t,[62,66,69,73,76,81,86],.045,.075);break;
       case 'jump':
         this.hiss(t,480,4470,.811,.19,.108,.79);
         this.tone(t,372,1345,.396,.107,'sine',.026);
         this.tone(t+.028,198,672,.384,.067,'triangle',.018,true);break;
       case 'clear':this.chord(t,[81,86],.097,.068);break;
       case 'splash':case 'bump':
         this.hiss(t,1147,163,.66,.468,.031,.44);
         this.hiss(t+.018,3852,564,.85,.298,.08,.56);
         this.tone(t,117,43,.214,.152);
         for(let j=0;j<7;j++){
           const f=220+B.hash(j*516+35)*688;
           this.tone(t+.051+j*.041,f,f*1.62,.118,.061,'sine',.004,false,j%2?.54:-.54);
         }
         break;
       case 'room':this.chord(t,[62,69,78,86],.093,.079);break;
       case 'unlock':
         // A gentle double latch and two panes sliding apart.
         this.tone(t,348,151,.10,.083,'triangle',.004);
         this.tone(t+.094,280,113,.13,.086,'triangle',.009);
         for(const side of [-1,1])this.hiss(t+.14,392,1580,1.89,.104,.27,.74,side*.55);
         this.chord(t+.21,[62,69,74,78],.123,.045);break;
       case 'threshold':
         this.hiss(t,815,5600,.92,.096,.29,.53);
         this.chord(t,[74,78,81,86,90,93,98],.067,.052);break;
       case 'home':this.chord(t,[62,66,69,74,78,81,86],.106,.10);this.hiss(t,760,2500,1.2,.123,.3);break;
       case 'freeze':
         this.tone(t,137,53,.21,.15,'sine',.014);
         this.hiss(t,1476,413,.44,.22,.034,.57);
         this.hiss(t+.09,3121,790,.42,.074,.068,.78);break;
       case 'carry':
         this.hiss(t,840,1235,.76,.091,.12,.69);
         this.chord(t,[74,78,81,86],.182,.072);break;
       case 'late':this.chord(t,[74,71,69,62],.183,.084);break;
       case 'basket':this.chord(t,[62,66,69,74],.14,.074);break;
       case 'load':this.hiss(t,1190,300,.84,.188,.183);this.chord(t+.29,[62,69],.19,.052);break;
       case 'power':this.tone(t,152,52,.16,.149);this.chord(t+.12,[74,81],.124,.094);break;
       case 'leave':
         for(let j=0;j<4;j++){
           this.tone(t+j*.32,134,61,.14,.126-.022*j);
           this.hiss(t+.026+j*.32,740,280,.17,.118-.019*j);
         }
         this.hiss(t+.87,172,954,2.32,.213,.93,.74);break;
       case 'tumble':this.cue(t,'splash');this.tone(t+.1,476,876,.238,.081);break;
       case 'surprise':this.chord(t,[74,81,86],.085,.082);this.hiss(t,486,1882,.94,.165,.24);break;
       case 'dizzy':
         for(let j=0;j<5;j++)this.tone(t+j*.12,756-j*87,563-j*79,.188,.074,'triangle',.009,true,j%2?.5:-.5);
         this.hiss(t,924,363,.99,.171,.2);break;
       case 'hold':this.hiss(t,271,1602,1.32,.231,.49,.74);this.tone(t,203,90,.32,.097);break;
       case 'spin':this.hiss(t,239,2920,1.62,.31,.53,.69);this.chord(t,[57,62,66,69,74,78,81,86],.096,.073);break;
       case 'portal':this.tone(t,517,96,.36,.144);break;
     }
   }
   close(){this.bus.disconnect()}
 }
 class Sound {
   constructor(){this.mix=null;this.ctx=null;this.count=-1;}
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
     this.mix.close();this.mix=new Mix(this.ctx);this.count=-1;
   }
   event(name,value){
     if(!this.mix)return;
     if(name==='ride')this.count=0;
     this.mix.cue(this.ctx.currentTime+.01,name,value);
   }
   run(g){
     if(!this.mix)return;
     if(this.count<0||this.count*tick<g.t-.40)this.count=Math.ceil(g.t/tick);
     while(this.count*tick<g.t+.122){
       this.mix.beat(this.ctx.currentTime+Math.max(.003,this.count*tick-g.t),this.count,g.stage,g.boost);
       this.count++;
     }
   }
 }
 // Use the same instruments and the game's actual event timestamps when
 // exporting a frame-stepped playthrough on a computer without a sound card.
 function replaySound(ctx,log){
   const mix=new Mix(ctx);
   for(const a of log){
     for(const [frame,name,v] of a.events)mix.cue(frame/60+.01,name,v);
   }
   for(let n=0;n*tick<ctx.length/ctx.sampleRate;n++){
     const row=log[Math.min(log.length-1,Math.floor(n*tick*60))];
     if(row.mode==='home')break;
     mix.beat(n*tick,n,row.stage,row.boost);
   }
   return mix;
 }
 Object.assign(B,{Mix,Sound,replaySound});
})(BW);
