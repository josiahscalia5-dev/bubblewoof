'use strict';
// What stands on the glass while he rides: coins, clock, three star places, pause, the name of each world, short hints. And the panels: paused, time's up, world done, choice of worlds.
((B)=>{
 const {TAU,PI,clamp,mix,smooth,felt,coin,text,rect,circle,dial,hint,cream,white,shadow,clearShadow,gradient}=B,{sin,cos,min,max,abs,ceil,exp,floor}=Math,C=B.course;
 const INK=['#b0265e','#1467c9','#8a2bb8'],SKY=['#ff8fc0','#59d2ff','#d69aff'];
 function star(c,x,y,r,turn=0){                    // the round five pointed star of the coins
   c.beginPath();for(let i=0;i<10;i++){const a=turn-PI/2+i*PI/5,q=i%2?r*.52:r;c[i?'lineTo':'moveTo'](x+cos(a)*q,y+sin(a)*q)}c.closePath();c.lineJoin='round';
 }
 // a place for a star. fill: how near he is to it, 0..1; won: earned; pop: seconds since then
 function slot(c,x,y,r,fill,won,pop=9){
   const big=won?1+.55*exp(-5*pop)*cos(9*pop):1;c.save();c.translate(x,y);c.scale(big,big);
   shadow(c,3,1.6,'#2a0c2ea8');star(c,0,0,r);c.lineWidth=r*.62;c.strokeStyle='#7c2a12';c.stroke();clearShadow(c);
   star(c,0,0,r);c.lineWidth=r*.40;c.strokeStyle='#ffd277';c.stroke();star(c,0,0,r);c.fillStyle='#3a1232';c.fill();c.lineWidth=r*.18;c.strokeStyle='#3a1232';c.stroke();
   if(won||fill>0){c.save();if(!won){c.beginPath();c.rect(-r*1.3,r*1.1-r*2.15*fill,r*2.6,r*2.6);c.clip();c.globalAlpha*=.72}
     star(c,0,0,r*.92);c.fillStyle=gradient(c,0,-r,0,r,['#fff7b8','#ffd23c','#ff9d12']);c.fill();c.lineWidth=r*.16;c.strokeStyle='#ffe88f';c.stroke();c.restore()}
   if(won&&pop<.7){c.globalAlpha*=1-pop/.7;for(let i=0;i<8;i++){const a=i/8*TAU,d=r*(1.3+pop*4);circle(c,cos(a)*d,sin(a)*d,r*.16,'#fff3a8')}}
   c.restore();
 }
 // The glass is only painted when something on it changes.
 function hud(app){
   const {ctx:c,g,W:w,H:h,safe:a}=app,s=app.show_,t=g.t,bump=s.coin-0<0?9:g.t-s.coin;
   const name=s.name>=0?t-s.at:9,banner=smooth(.10,.40,name)*(1-smooth(2.1,2.6,name));
   const word=s.word?t-s.wordAt:9,times=s.times.filter(q=>t-q.t<1.1);s.times=times;
   const swim=!g.steered||g.steered<1.1?smooth(.9,1.3,t)*(1-smooth(5.2,5.7,t)):0;
   const next=C.rolls.find(r=>r.s>g.s&&r.wide>2),gap=next?(next.s-g.s)/max(6,g.v):9,jump=g.leapt?0:smooth(1.9,1.5,gap)*smooth(-.05,.12,gap);
   const push=!s.leaned&&abs(g.push)>.25?min(1,(abs(g.push)-.25)*3):0;
   const pops=s.star.map(q=>t-q),moving=bump<.75||banner>.004||word<1||times.length||swim>.01||jump>.01||push>.01||app.blend>0||pops.some(q=>q<1);
   const fill=[0,1,2].map(i=>g.stars[i]?1:clamp(g.keep[i]/g.need(i))),key=[g.score,ceil(g.time*4),w,h,a.top,a.bottom,g.stars.join()].join();
   if(!moving&&key===app.hudKey)return;
   app.hudKey=moving?'':key;
   c.setTransform(app.k,0,0,app.k,0,0);c.clearRect(0,0,w,h);
   const cx=w/2,y=a.top+26,x1=a.left+14,x2=w-38-a.right,wide=g.score>99?90:80;
   felt(c,x1+wide/2,y+4,wide,37);
   coin(c,x1+22,y+4,11.61+3.29*exp(-9.41*bump),-.035+.41*exp(-8*bump));
   text(c,x1+40+(wide-44)*.5,y+5.1,String(g.score),18.93,cream,1.3);
   dial(c,cx,a.top+47,40.6,g);
   for(let i=0;i<3;i++){const q=(i-1)*.62;if(g.only&&i!==g.first)continue;slot(c,cx+sin(g.only?0:q)*61,a.top+45+cos(g.only?0:q)*61,9.6,fill[i],g.stars[i],pops[i])}
   felt(c,x2,y+4,39,39);
   for(const k of [-1,1])rect(c,x2+k*4.35,y+4,4.72,16.44,2.28,cream);
   for(const q of times){const k=(t-q.t)/1.1;c.save();c.globalAlpha=smooth(0,.10,k)*(1-smooth(.6,1,k));text(c,cx+74,a.top+58-26*k,(q.v>0?'+':'−')+abs(q.v)+' sec',20+5*exp(-9*k),q.v>0?'#a9ffd9':'#ffb3bf',4,'#3c1034');c.restore()}
   if(banner>.004){
     const by=h*.245,big=1+.10*exp(-7*max(0,name-.1));c.save();c.globalAlpha=banner;c.translate(cx,by);c.scale(big,big);
     text(c,0,-25,g.only?'Practice':'World '+(s.name+1),17,SKY[s.name],4,'#33103f');text(c,0,4,C.NAMES[s.name],34,white,7,INK[s.name]);c.restore();
   }
   if(word<1){const k=word;c.save();c.globalAlpha=smooth(0,.10,k)*(1-smooth(.55,1,k));c.translate(cx,h*.36-24*k);c.rotate(-.05);const q=1+.35*exp(-12*k);c.scale(q,q);text(c,0,0,s.word,31,'#fff6c4',7,'#b5480c');c.restore()}
   const low=h-a.bottom-41;
   hint(c,cx,low,'Swipe to steer!',swim,false,t);
   if(swim<.02)hint(c,cx,low,'Swipe up to jump!',jump,true,t);
   if(swim<.02&&jump<.02)hint(c,cx,low,g.push>0?'Lean to the left!':'Lean to the right!',push,false,t);
   if(app.blend>0){c.save();c.globalAlpha=smooth(0,1,app.blend);B.storyFrame(app,w,h);c.restore()}      // out of the camera's way round him, into the ride
 }
 // What the ride tells, for the glass: when the last coin came, a star, seconds won or lost, a word of praise
 function hudNews(app,name,value){
   const s=app.show_,t=app.g.t;
   if(name==='coin'){s.coin=t;const n=value+1;if(n===10||n===20||n===32){s.word=n===10?'Nice!':n===20?'Super!':'Amazing!';s.wordAt=t}}
   else if(name==='star')s.star[value]=t;
   else if(name==='hoop'||name==='bump')s.times.push({t,v:value});
   else if(name==='gate'){s.name=value;s.at=t}
   else if(name==='great'){s.word='Woohoo!';s.wordAt=t}
 }
 const newShow=world=>({coin:-9,name:world,at:0,word:'',wordAt:-9,times:[],star:[-9,-9,-9],leaned:false});

 // ---- panels ----
 const plate=(app,h,y=app.H/2)=>{const c=app.ctx;c.fillStyle='#1d0d39a1';c.fillRect(0,0,app.W,app.H);felt(c,app.W/2,y,316,h,46)};
 function stars(app,x,y,r,won){for(let i=0;i<3;i++)slot(app.ctx,x+(i-1)*r*2.75,y+(i===1?-r*.22:0),i===1?r*1.12:r,0,won[i],app.elapsed-.25-i*.16)}
 function panel(app){
   const {ctx:c,g,W:w,H:h,mode,elapsed:t}=app,x=w/2,y=h/2,pause=mode==='pause';
   if(mode==='late'){
     plate(app,330);text(c,x,y-126,'Time’s up!',32,cream);text(c,x,y-93,'World '+(g.world+1)+' · '+C.NAMES[g.world],16,SKY[g.world]);
     stars(app,x,y-48,14,g.only?[0,1,2].map(i=>g.stars[g.first]&&i===g.first):g.stars);coin(c,x-34,y-4,13);text(c,x+14,y-3,String(g.score),23,white);
     app.button(x,y+48,212,48,'Try again',()=>app.again(),true);app.button(x-20,y+113,150,36,'Main menu',()=>app.set('title'));app.soundButton(x+88,y+113);return;
   }
   if(mode==='done'){
     const k=g.first,m=g.stars[k];plate(app,336);text(c,x,y-128,m?'Star earned!':'World '+(k+1)+' done!',31,cream);text(c,x,y-96,C.NAMES[k],17,SKY[k]);slot(c,x,y-50,22,0,m,t-.25);
     coin(c,x-46,y-3,13);text(c,x+14,y-2,g.keep[k]+' of '+g.total[k],20,white);
     app.button(x,y+46,212,48,k<2?'Next world':'Again',()=>k<2?app.begin(k+1,true):app.again(),true);app.button(x-55,y+113,100,36,'Again',()=>app.again());app.button(x+58,y+113,100,36,'Worlds',()=>app.set('worlds'));return;
   }
   plate(app,350);text(c,x,y-137,'Wash paused',31,cream);
   coin(c,x-41,y-97,13);text(c,x+13,y-96,String(g.score),23,white);text(c,x,y-64,B.clockText(g.time)+' left',16,cream);
   app.button(x,y-12,212,48,'Resume',()=>app.resume(),true);
   app.button(x-55,y+51,100,36,'Restart',()=>app.begin(g.only?g.first:0,g.only));app.button(x+58,y+51,100,36,'Worlds',()=>app.set('worlds'));
   app.button(x-55,y+109,100,36,'Menu',()=>app.set('title'));app.soundButton(x+58,y+109);
 }
 // Three round washing machine windows, one for each world, with what he has won there.
 function worlds(app){
   const {ctx:c,W:w,H:h,safe:a,best,now}=app,x=w/2,mid=(a.top+h-a.bottom)/2,step=min(188,(h-a.top-a.bottom-190)/3),r=step*.42,top=mid-step-10;
   const back=gradient(c,0,0,0,h,['#2a1268','#5a1d7c','#251052']);c.fillStyle=back;c.fillRect(0,0,w,h);
   for(let i=0;i<26;i++){const q=B.hash(i*37+5),v=(B.hash(i*11+3)+now*(.012+.02*q))%1;circle(c,B.hash(i*7+1)*w,h*(1-v),1+3*q,'#ffffff'+(q<.5?'1c':'2e'))}
   text(c,x,max(a.top+34,top-r-46),'Choose a world',28,cream,5,'#33103f');
   for(let i=0;i<3;i++){
     const y=top+i*step+18,cx=x-78,pic=app.art['world'+(i+1)];
     shadow(c,8,4,'#12062b90');circle(c,cx,y,r+9,gradient(c,0,y-r,0,y+r,['#e8e4f6','#8d86b4','#d9d3ee']),'#4a3f74',1.2);clearShadow(c);circle(c,cx,y,r+2,'#2b1650');
     if(pic){c.save();c.beginPath();c.arc(cx,y,r,0,TAU);c.clip();c.imageSmoothingQuality='high';c.drawImage(pic,cx-r,y-r,r*2,r*2);c.restore()}
     c.save();c.globalAlpha=.35;c.beginPath();c.ellipse(cx-r*.32,y-r*.55,r*.36,r*.16,-.5,0,TAU);c.fillStyle='#fff';c.fill();c.restore();
     const tx=x+72;text(c,tx,y-32,'World '+(i+1),15,SKY[i],3,'#2a0f3a');text(c,tx,y-9,C.NAMES[i],19,white,4,INK[i]);slot(c,tx-32,y+22,11,0,best.stars[i]);coin(c,tx+2,y+22,9.5);text(c,tx+34,y+23,best.coins[i]+'/'+app.g.total[i],14.5,cream);
     app.buttons.push({x,y,w:w-30,h:step-10,fn:()=>app.begin(i,true)});
   }
   const y=top+3*step+4;app.button(x,min(y,h-a.bottom-34),150,38,'Back',()=>app.set('title'));
 }
 Object.assign(B,{hud,hudNews,newShow,panel,worlds,starSlot:slot});
})(BW);
