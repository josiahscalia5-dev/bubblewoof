'use strict';
((B)=>{
 // Slower phones keep a smooth ride by drawing the 3D water at a lower
 // resolution. The menu, score and buttons always stay at full sharpness.
 // Steps only go down during a visit. The next visit tries one step higher.
 const steps=[1,.84,.70,.58,.48];
 const WINDOW=40,SLOW=23,STALL=400,GAIN=.93;
 class Quality {
   constructor(saved=0){
     this.level=B.clamp(Math.floor(saved)-1||0,0,steps.length-1);
     this.settled=false;this.start=null;this.rest();
   }
   get scale(){return steps[this.level]}
   // Drop the partial window after a pause, a menu or a resolution change.
   rest(){this.count=-8;this.total=0}
   // Feed the milliseconds between two frames. True means the scale changed.
   frame(ms){
     if(this.settled||!(ms>0)||ms>STALL)return false;
     if(++this.count<=0)return false;
     this.total+=ms;
     if(this.count<WINDOW)return false;
     const mean=this.total/this.count;this.rest();
     if(mean<=SLOW){this.start=null;return false}
     if(!this.start)this.start={level:this.level,mean};
     if(this.level<steps.length-1){this.level++;return true}
     // The screen refresh can hide the gain of a single step, so judge the
     // whole descent. If fewer pixels never helped, something else sets the
     // pace (a 30 Hz power saver, for example). Return to the sharper picture.
     this.settled=true;
     const {level,mean:first}=this.start;
     if(level===this.level||mean<=first*GAIN)return false;
     this.level=level;return true;
   }
 }
 B.Quality=Quality;
})(typeof BW==='undefined'?require('./track.js'):BW);
