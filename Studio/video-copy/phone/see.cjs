// see.cjs 'expression' ... : looks into the game running in the web view of the simulated phone (the look.apk copy only)
'use strict';const {execSync}=require('child_process');const A='/opt/android-sdk/platform-tools/adb -s emulator-5554 ';
(async()=>{
  const sock=execSync(A+"shell cat /proc/net/unix").toString().match(/@(webview_devtools_remote_\d+)/);if(!sock){console.log('no web view open');process.exit(2)}
  execSync(A+`forward tcp:9333 localabstract:${sock[1]}`);
  const list=await (await fetch('http://127.0.0.1:9333/json')).json();const ws=new WebSocket(list[0].webSocketDebuggerUrl);await new Promise((y,n)=>{ws.onopen=y;ws.onerror=n});
  let id=0;const wait={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id&&wait[d.id]){wait[d.id](d.result||d.error);delete wait[d.id]}};
  const ask=(method,params={})=>new Promise(y=>{wait[++id]=y;ws.send(JSON.stringify({id,method,params}))});
  for(const e of process.argv.slice(2)){const r=await ask('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});console.log(JSON.stringify(r.result?r.result.value??r.result.description:r),r.exceptionDetails?JSON.stringify(r.exceptionDetails).slice(0,300):'')}
  ws.close();process.exit(0);
})().catch(e=>{console.log('failed',e.message||e);process.exit(1)});
