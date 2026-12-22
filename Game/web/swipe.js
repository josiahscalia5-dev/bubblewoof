'use strict';
((B)=>{
 const {abs}=Math;
 // Pointer deltas are relative to the playfield, never quantized into lanes.
 class Drag {
   constructor(game){this.game=game;this.cancel()}
   cancel(){this.id=null;this.axes=0}
   down(id,x,y,width,height,time){
     if(this.id!==null)return;
     this.id=id;this.startX=this.x=x;this.startY=this.y=y;
     this.lastY=y;this.lastT=time;this.scale=1/Math.min(width,height*.64);
     this.axes=0;
   }
   move(id,x,y,time){
     if(id!==this.id)return;
     const dx=(x-this.x)*this.scale,up=(this.startY-y)*this.scale,
       side=abs(x-this.startX)*this.scale,quick=(this.lastY-y)*this.scale;
     // An upward flick can follow a steering drag without lifting the finger.
     if(this.axes!==2 && ((up>.075 && up>side*.91)||
          (quick>.078 && quick>abs(dx)*1.2))){
       this.game.leap();this.axes=2;this.x=x;
     }else if(this.axes===1||side>.012||this.axes===2){
       if(this.axes!==2)this.axes=1;
       if(this.axes!==2||abs(dx)>.002)this.game.steer(dx*8.7);
       this.x=x;
     }
     if(time-this.lastT>106||y>this.lastY){this.lastT=time;this.lastY=y}
     this.y=y;
   }
   up(id,x,y,time){if(id===this.id){this.move(id,x,y,time);this.cancel()}}
 }
 Object.assign(B,{Drag});
})(typeof BW==='undefined'?require('./base.js'):BW);
