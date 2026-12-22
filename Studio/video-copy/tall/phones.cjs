// phones.cjs out.jpg [WxH ...] : the opening in the running game on phones of every shape: girl at the start, middle, end, whirlpool start, middle, end, camera turn. Pictures from tall/movie (movie.py)
'use strict';const S='/tmp/claude-0/s/518830892029/scratchpad/',{open}=require(S+'r2/stage/stage.cjs'),cp=require('child_process'),fs=require('fs');
(async()=>{
  const [out,...sizes]=process.argv.slice(2),rows=[],T=[.05,2.6,6.6,9.44,9.56,13,16.4,16.75,18,19.3];
  for(const s of sizes.length?sizes:['360x640','360x800','360x840','412x1005']){
    const [w,h]=s.split('x').map(Number),G=await open({w,h,dpr:1,stills:'tunnel='+S+'r1/stage/sn,tube='+S+'r2/stage/sn',tube:S+'r2/stage/tube.webm',tunnel:S+'r1/stage/quick.webm',movie:S+'tall/movie'}),p=G.page,list=[];
    const go=sec=>p.evaluate(async sec=>{window.skim=true;const n=Math.max(1,Math.round(sec*60));for(let i=0;i<n;i++){if(i>n-3)window.skim=false;await movie(1/60);await reel(1/60);turn(1000/60)}window.skim=false;await movie(0);await reel(0);turn(1);return BW.app.mode+' '+BW.app.reel+' '+BW.app.video.currentTime.toFixed(2)},sec);
    await go(.3);await p.locator('#play').dispatchEvent('click');await go(.02);let now=0;
    for(const t of T){const q=await go(t-now);now=t;const f=`${out}-${s}-${t}.png`;await G.grab(f,[Math.round(420*w/h),420]);list.push(f);process.stdout.write(q+' | ')}
    console.log(s,G.said.filter(x=>!/404/.test(x)).slice(0,3).join(' '));await G.close();cp.execFileSync('convert',[...list,'+append',`${out}-${s}.png`]);list.forEach(f=>fs.unlinkSync(f));rows.push(`${out}-${s}.png`);
  }
  cp.execFileSync('convert',[...rows,'-background','black','-append','-quality','90',out]);rows.forEach(f=>fs.unlinkSync(f));
})().catch(e=>{console.error(e);process.exit(1)});
