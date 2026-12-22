// A player for the recordings: one finger, real touch events, nothing else.
window.hands=(plan)=>{
  const app=BW.app,g=app.g,box=document.getElementById('menu').getBoundingClientRect(),W=box.width,H=box.height;
  let now=null,i=0,x=W*.5,y=H*.80;window.finger={x,y,on:0};
  const full=Math.min(W,H*.64);
  return (t,dt)=>{                    // t = the ride's own clock
    const f=window.finger;
    if(!now&&i<plan.length&&t>=plan[i].t){
      const p=plan[i++];
      if(p.up){x=p.x!==undefined?W*p.x:W*.62;y=H*.80;now={up:1,a:0,n:p.n||.13}}
      else{const need=(p.to-g.target)/(BW.REACHED||80)*1.72/8.7*full;x=W*.5-need*.5;y=H*(.80+.01*Math.sin(i*5));now={to:p.to,need:need+Math.sign(need)*full*.0125,a:0,n:p.n||.20,x0:x}}
      now.y0=y;now.x0=x;touch('down',x,y);f.on=1;f.x=x;f.y=y;return;
    }
    if(now){
      now.a=Math.min(1,now.a+dt/now.n);const k=now.a*now.a*(3-2*now.a);
      if(now.up){y=now.y0-H*.13*k;x=now.x0+W*.015*k}else{x=now.x0+now.need*k;y=now.y0-H*.006*Math.sin(k*3)}
      touch('move',x,y);f.x=x;f.y=y;
      if(now.a>=1){touch('up',x,y);now=null}
    }else f.on=Math.max(0,f.on-dt/.16);
  };
};
// the finger, drawn only in the recording
window.drawFinger=(k,W,H)=>{
  const f=window.finger;if(!f||f.on<=0)return;
  const box=document.getElementById('menu').getBoundingClientRect(),s=W/box.width,r=25*s*(1+.35*(1-f.on));
  k.save();k.globalAlpha=f.on;k.beginPath();k.arc(f.x*s,f.y*s,r,0,7);k.fillStyle='rgba(255,255,255,.34)';k.fill();
  k.lineWidth=2.6*s;k.strokeStyle='rgba(255,255,255,.92)';k.stroke();k.restore();
};
