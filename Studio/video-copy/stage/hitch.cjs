// hitch.cjs [warm] : where does the time go when room 2 takes over? (real player) prints the longest pictures and the slow calls
'use strict';const {open}=require('./stage.cjs');
(async()=>{
  const warm=process.argv[2]==='warm',S=await open({w:120,h:260,dpr:1,tube:process.env.TUBE,tunnel:process.env.TUNNEL,real:true}),p=S.page,until=(f,ms=40000)=>p.waitForFunction(f,undefined,{timeout:ms,polling:20});
  await p.evaluate(()=>{BW.app.ride(0)});await until(()=>BW.app.g.t>1);
  await p.evaluate(warm=>{
    const a=BW.app,P=a.paint,gl=P.gl;window.slow=[];const time=(o,n)=>{const f=o[n];o[n]=function(...q){const t=performance.now(),r=f.apply(this,q),d=performance.now()-t;if(d>12)slow.push([+a.g.t.toFixed(2),n,Math.round(d)]);return r}};
    if(warm){const v=P.view(120/260);P.scene(a.g,P.rooms[0],{view:v,zoom:1,rest:0},P.second());gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.useProgram(P.copy.p);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,P.over.page);gl.uniform1i(P.copy.u.P,3);gl.uniform1f(P.copy.u.uSolid,.01);gl.bindVertexArray(P.empty);gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(null)}
    for(const n of ['scene','second','flush'])time(P,n);for(const f of a.film.films){time(f,'upload');time(f,'play')}time(a.film,'step');time(gl,'drawArrays');time(gl,'texImage2D');
    window.gap=[];let l=performance.now();const k=()=>{const n=performance.now();if(n-l>60)gap.push([+a.g.t.toFixed(2),a.film.at,Math.round(n-l)]);l=n;requestAnimationFrame(k)};requestAnimationFrame(k);
  },warm);
  await p.waitForTimeout(400);await p.evaluate(()=>{const f=BW.app.film;f.now.v.currentTime=10.6;BW.app.g.t=10.6});await until(()=>BW.app.g.t>15);
  console.log(warm?'warmed up':'cold','long pictures',JSON.stringify(await p.evaluate(()=>gap)),'slowest calls',JSON.stringify(await p.evaluate(()=>slow.sort((a,b)=>b[2]-a[2]).slice(0,4))),S.said.filter(x=>!/404/.test(x)).slice(0,3));await S.close();
})().catch(e=>{console.error(e);process.exit(1)});
