// Stream complete PNGs in order to a local FFmpeg process as they become
// available. rooms.cjs commits each matching event record last.
'use strict';
const {once}=require('node:events');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const folder=process.env.TAKE;
const room=Number(process.env.ROOM_COUNT);
assert(Number.isInteger(room)&&room>=1&&room<=4);
const records=fs.readFileSync(path.join(folder,'events.jsonl'),'utf8').trimEnd().split('\n');
assert.equal(records.length,3600,'Run replay-log.cjs before a simultaneous capture and encode.');
function written(file){
  if(fs.existsSync(file))return;
  return new Promise((resolve,reject)=>{
    const watcher=fs.watch(folder,check);
    const timeout=setTimeout(()=>finish(new Error('No completed capture for '+file+' in 5 minutes. Check rooms.cjs.')),300000);
    function finish(err){
      clearTimeout(timeout);watcher.close();
      if(err)reject(err);else resolve();
    }
    function check(){if(fs.existsSync(file))finish()}
    watcher.once('error',finish);
    check();
  });
}
(async()=>{
  const start=(room-1)*900;
  for(let i=start;i<start+900;i++){
    const stem=path.join(folder,String(i).padStart(4,'0'));
    await written(stem+'.json');
    assert.deepEqual(JSON.parse(fs.readFileSync(stem+'.json','utf8')),JSON.parse(records[i]),'Event log mismatch at '+i);
    const png=fs.readFileSync(stem+'.png');
    assert(png.length>10000&&png.readUInt32BE(16)===720&&png.readUInt32BE(20)===1280);
    assert.equal(png.toString('ascii',png.length-8,png.length-4),'IEND');
    if(!process.stdout.write(png))await once(process.stdout,'drain');
    if((i+1)%150===0)console.error(new Date().toISOString(),'Passed',i+1-start,'of 900 images to FFmpeg.');
  }
})().catch(e=>{console.error(e);process.exitCode=1});
