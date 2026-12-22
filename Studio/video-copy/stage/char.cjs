// char.cjs folder : real game screens for the sheet about him: whirlpool, camera move, ride, steering, jumping, pause
'use strict';const {open}=require('./stage.cjs'),fs=require('fs');
(async()=>{
  const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
  const S=await open({w:400,h:867,dpr:2,tube:process.env.TUBE,stills:process.env.STILLS,movie:process.env.MOVIE}),p=S.page;await p.evaluate(()=>{window.STILL='jpg'});
  const size=[960,2080];
  const clip=async(name,reel,f)=>{await p.evaluate(async([reel,f])=>{const a=BW.app;BW.launchStory(a,reel);const v=a.movies[reel];v.pause();v.currentTime=(f+.5)/24;await v.go(0);a.draw()},[reel,f]);await S.grab(`${out}/${name}.png`,size)};
  await clip('w152',1,152);await clip('w60',1,60);for(const f of [0,6,10,14,18,22,26,30,35,41])await clip('t'+String(f).padStart(2,'0'),2,f);
  const ride=async(name,f,x,jump,pause)=>{await p.evaluate(async([f,x,jump,pause])=>{
      const a=BW.app,g=a.g;a.ride(0);a.film.pause();await reel(0,(f+.5)/24);g.t=(f+.5)/24;g.time=g.limit-g.t;g.real=10;g.x=g.target=x;g.past=[{t:0,x,on:1},{t:10,x,on:1}];g.steered=9;g.leapt=1;g.lastButton=-9;g.buttons=[];
      if(jump>0){g.air=jump*BW.LEAP;g.jump=BW.filmLift(g.air);g.past=[{t:0,x,on:1},{t:10-g.air-.001,x,on:1},{t:10-g.air,x,on:0},{t:10,x,on:0}]}
      for(const b of g.buttons)b.gone=true;for(const b of g.giants)if(b.t<g.t){b.taken=true;g.score+=10}a.draw();if(pause)a.pause();
    },[f,x,jump,pause]);await S.grab(`${out}/${name}.png`,size)};
  await ride('r_rest',72,0,0);await ride('r_right',72,70,0);await ride('r_left',72,-70,0);await ride('r_jump',72,0,.5);await ride('r_lean',192,0,0);await ride('r_pause',72,0,0,true);
  console.log(S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
