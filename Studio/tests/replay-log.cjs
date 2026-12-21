// Rebuild or check the complete 60 Hz soundtrack timeline without reading
// back 3,600 images. Run in the project root from a compact backup.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
process.env.W='720';process.env.H='1280';
const {run}=require('./scene.cjs'),{init}=require('./ride.cjs');
const folder=path.resolve(__dirname,'../work/Rooms');
const saved=path.join(folder,'events.jsonl');
async function replay(p){
  await init(p);
  const rows=await p.evaluate(()=>{
    const log=[];
    for(let n=0;n<3600;n++)log.push(JSON.stringify(window.rideFrame(n,'events')));
    return log;
  });
  const prior=fs.existsSync(saved)?fs.readFileSync(saved,'utf8').trimEnd().split('\n').filter(Boolean):[];
  assert(prior.length<=rows.length,'Saved timeline is longer than the new run');
  const endScores=[87,194,304,350];
  let pairs=0;
  for(const [i,raw] of rows.entries()){
    const v=JSON.parse(raw);
    assert.equal(v.frame,i);assert.equal(v.stage,Math.floor(i/900));
    assert.equal(v.mode,i<3420?'play':'home');
    assert.equal(v.width,720);assert.equal(v.height,1280);
    if(i%900===899)assert.equal(v.score,endScores[v.stage]);
    if(i<prior.length)assert.deepEqual(v,JSON.parse(prior[i]),'Saved event mismatch at '+i);
    const file=path.join(folder,String(i).padStart(4,'0')+'.json');
    if(fs.existsSync(file)){
      assert.deepEqual(v,JSON.parse(fs.readFileSync(file,'utf8')),'Captured event mismatch at '+i);
      pairs++;
    }
  }
  const cues=rows.flatMap(r=>JSON.parse(r).events);
  const counts={};
  for(const [,name] of cues)counts[name]=(counts[name]||0)+1;
  assert.deepEqual(counts,{ride:1,button:350,boost:11,jump:5,clear:6,splash:9,room:3,unlock:1,threshold:1,home:1,freeze:1,carry:1});
  fs.mkdirSync(folder,{recursive:true});
  const data=rows.join('\n')+'\n';
  const dest=process.argv[2]?path.resolve(process.argv[2]):saved;
  if(!fs.existsSync(dest)||fs.readFileSync(dest,'utf8')!==data){
    if(dest!==saved)assert(!fs.existsSync(dest),'Choose a new file name for the timeline');
    fs.writeFileSync(dest+'.part',data);
    fs.renameSync(dest+'.part',dest);
  }
  assert.equal(fs.readFileSync(dest,'utf8'),data);
  console.log('Verified',rows.length,'steps,',prior.length,'prior events and',pairs,'captured steps.');
  console.log('Cues',JSON.stringify(counts));
  console.log('Timeline',dest);
}
run(replay,'Game/web/index.html').catch(e=>{console.error(e);process.exitCode=1});
