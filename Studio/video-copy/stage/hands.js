// A player for the recordings: one finger, real touch events, nothing else.
// The plan: {t,path:[[second, where he shall be then], ...]} = one swipe that goes on along a row of coins; {t,to,n} = a short swipe; {t,up:1} = a flick up.
window.hands=(plan)=>{
  const app=BW.app,g=app.g,box=document.getElementById('menu').getBoundingClientRect(),W=box.width,H=box.height;
  let now=null,i=0,x=W*.5,y=H*.80;window.finger={x,y,on:0};
  const full=Math.min(W,H*.64),px=d=>d/(BW.REACHED||80)*1.72/8.7*full,soft=k=>k*k*(3-2*k);
  return (t,dt)=>{                    // t = the ride's own clock
    const f=window.finger;
    if(!now&&i<plan.length&&t>=plan[i].t){
      const p=plan[i++];
      if(p.up){x=p.x!==undefined?W*p.x:W*.62;y=H*.80;now={up:1,a:0,n:p.n||.13}}
      else{
        const way=p.path||[[t+(p.n||.20),p.to]],xs=way.map(q=>px(q[1]-g.target)),lo=Math.min(0,...xs),hi=Math.max(0,...xs);      // the whole way lies in the middle of the glass
        x=W*.5-(lo+hi)/2;y=H*(.80+.01*Math.sin(i*5));const s=Math.sign(xs[0]||1)*full*.0125;now={way:[[t,0],...way.map((q,j)=>[q[0],xs[j]+s])]};
      }
      now.y0=y;now.x0=x;touch('down',x,y);f.on=1;f.x=x;f.y=y;return;
    }
    if(now){
      let end=false;
      if(now.up){now.a=Math.min(1,now.a+dt/now.n);const k=soft(now.a);y=now.y0-H*.13*k;x=now.x0+W*.015*k;end=now.a>=1}
      else{
        const w=now.way,l=w.length-1;let j=0;while(j<l-1&&t>w[j+1][0])j++;
        const k=Math.max(0,Math.min(1,(t-w[j][0])/Math.max(.01,w[j+1][0]-w[j][0])));x=now.x0+w[j][1]+(w[j+1][1]-w[j][1])*(j?k:soft(k));y=now.y0-H*.006*Math.sin((t-w[0][0])*5);end=t>=w[l][0];
      }
      touch('move',x,y);f.x=x;f.y=y;
      if(end){touch('up',x,y);now=null}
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
