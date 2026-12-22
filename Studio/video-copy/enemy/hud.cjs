'use strict';const {open}=require('/tmp/claude-0/s/518830892029/scratchpad/r2/stage/stage.cjs'),R='/tmp/claude-0/s/518830892029/scratchpad/';
(async()=>{const S=await open({w:400,h:890,dpr:2.7,tube:R+'r2/stage/tube.webm',tunnel:R+'r1/stage/quick.webm',stills:'tunnel='+R+'r1/stage/sn,tube='+R+'r2/stage/sn'});
const u=await S.page.evaluate(async()=>{const a=BW.app,g=a.g;a.ride(0);BW.dial=()=>{};g.reset();a.set('play');await reel(0,5);g.t=5;g.time=g.limit-5;g.steered=9;g.leapt=1;g.lastButton=-9;g.score=48;a.hudKey='';a.draw();return a.ctx.canvas.toDataURL('image/png')});
require('fs').writeFileSync('/tmp/claude-0/s/518830892029/scratchpad/bl/hud.png',Buffer.from(u.split(',')[1],'base64'));await S.close()})().catch(e=>{console.error(e);process.exit(1)});
