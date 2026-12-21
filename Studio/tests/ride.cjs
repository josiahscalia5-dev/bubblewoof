const {run,W,H}=require('./scene.cjs'),fs=require('fs'),path=require('path');
const here=path.resolve(__dirname,'../work');
function playScript(){
   const app=BW.app,g=app.g,c=app.canvas;
   const fire=(type,x,y)=>c.dispatchEvent(new PointerEvent(type,{pointerId:114,isPrimary:true,clientX:x,clientY:y,pointerType:'touch',bubbles:true}));
   c.setPointerCapture=()=>{};
   const ptr=(state,x,y)=>fire('pointer'+state,c.offsetLeft+x*app.root.clientWidth,y*app.root.clientHeight);
   const tap=(x,y)=>{ptr('down',x,y);ptr('up',x,y)};
   let index=0,hold=false,x=.58;
   const marks=[];
   const skipKeys=new Set();
   // Chase a left-side string after the second Wash ring, plus two
   // optional airborne lines, using the same swipes as a human player.
   const jumps=[...g.waves,{s:585}].sort((a,b)=>a.s-b.s);
   function driver(){
     const target=g.route.find(q=>q.s>g.s+1.6);
     const wave=jumps.find(w=>w.s>g.s);
     let to=target?target.x:0;
     if(target){
       const prev=g.route[g.route.indexOf(target)-1]||{x:0,s:2};
       to=BW.mix(prev.x,to,BW.clamp((g.s+1.6-prev.s)/(target.s-prev.s)));
     }
     const left=BW.smooth(179,190,g.s)*BW.smooth(222,207,g.s);
     to=BW.mix(to,-2.36,left);
     to=BW.mix(to,0,BW.smooth(565,576,g.s)*BW.smooth(608,596,g.s));
     if(!hold){x=.5;ptr('down',x,.84);hold=true}
     const dx=(to-g.target)/8.7;
     if(Math.abs(dx)>.0001){
       x+=dx;ptr('move',x,.84);
     }
     if(wave&&wave.s-g.s<g.speed*.704&&g.air<0&&!skipKeys.has(wave.s)){
       skipKeys.add(wave.s);
       ptr('move',x,.733);ptr('up',x,.718);hold=false;
     }
     if(x<.13||x>.87){ptr('up',x,.84);hold=false}
   }
   window.beginRide=()=>{
     app.start();app.last=0;
   };
   let logSignal=app.signal.bind(app);
   app.signal=(name,value)=>{marks.push([index,name,Number(value)||0]);logSignal(name,value)};
   window.rideFrame=(goal,kind='png')=>{
      while(index<goal){driver();app.advance(1/60);index++}
      // The sound mix can be recovered independently of the 3D buffers.
      // This uses the very same pointer events and simulation clock.
      const info={frame:index,stage:g.stage,time:g.t,s:g.s,x:g.x,score:g.score,boost:g.boost,h:g.jump,mode:app.mode,width:c.width,height:c.height};
      if(kind==='events')return {...info,events:marks.splice(0)};
      app.draw();
      const out=document.createElement('canvas');out.width=c.width;out.height=c.height;
      const ctx=out.getContext('2d');ctx.drawImage(app.paint.canvas,0,0,c.width,c.height);ctx.drawImage(c,0,0,c.width,c.height);
      let data=out.toDataURL('image/'+kind,.953).split(',')[1];
      return {...info,data,events:marks.splice(0)};
   }
}
async function init(p,roll=false){
 await p.addInitScript(()=>{window.requestAnimationFrame=f=>{window.cb=f;return 1}});
 await p.goto(await p.evaluate(()=>new URL('../../Game/web/index.html',location.href).href));
 await p.waitForFunction(()=>typeof BW!=='undefined'&&!!BW.app,undefined,{polling:150,timeout:75000});
 await p.evaluate(playScript);
 if(!roll)await p.evaluate(()=>beginRide());
}
async function main(p){
 await init(p,true);
 const save=async label=>{
  let info=await p.evaluate(n=>rideFrame(n),Number(label)||0),{data,...meta}=info;
  console.log(label,meta.mode,meta.width,meta.score,meta.x.toFixed(2),meta.h.toFixed(2),meta.events.length);
  fs.writeFileSync(here+'/'+(process.env.OUT||'ride')+'-'+label+'.png',Buffer.from(data,'base64'));
 };
 await save('title');
 await p.evaluate(()=>beginRide());
 for(const n of process.argv.slice(2))await save(n);
}
module.exports={playScript,init};
if(require.main===module)run(main,'Game/web/index.html').catch(e=>{console.error(e);process.exit(1)})
