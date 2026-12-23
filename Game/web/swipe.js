'use strict';
((B)=>{
 const {abs}=Math;
 // Pointer deltas are relative to the playfield, never quantized into lanes.
 class Drag {
   constructor(game,tap){this.game=game;this.tap=tap;this.cancel()}                // tap(x,y): touched and let go, 0..1 on the screen
   cancel(){this.id=null;this.axes=0}
   // x and y: on the screen; left and top of the playfield stand in the last two
   down(id,x,y,width,height,time,left=0,top=0){
     if(this.id!==null)return;
     this.id=id;this.startX=this.x=x;this.startY=this.y=y;
     this.lastY=y;this.lastT=this.first=time;this.scale=1/Math.min(width,height*.64);this.width=width;this.height=height;
     this.axes=0;this.left=left;this.top=top;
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
   up(id,x,y,time){
     if(id!==this.id)return;
     this.move(id,x,y,time);const quick=!this.axes&&time-this.first<320;this.cancel();
     if(quick&&this.tap)this.tap((x-this.left)/this.width,(y-this.top)/this.height);
   }
 }
 Object.assign(B,{Drag});
})(typeof BW==='undefined'?require('./base.js'):BW);
