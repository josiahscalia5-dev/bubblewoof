// Check the JS side of the native bridge using its declared GL calls as stubs.
// This checks resources, packet budgets and missing methods. It cannot measure
// native graphics performance or replace the on-device tests.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const source=path.resolve(__dirname,'../../Game');
const native=path.join(source,'native');
const read=p=>fs.readFileSync(p,'utf8');
const bundle=path.resolve(process.argv[2]||path.join(__dirname,'../work/Native/mobile.js'));
const bridge=read(path.join(native,'bridge.c'));
const gl={},log=[];
let handle=0;
for(const [,key] of bridge.matchAll(/M\((\w+),\d+\)/g))gl[key]=()=>++handle;
for(const [,key] of bridge.matchAll(/K\(([A-Z_0-9]+)\)/g))gl[key]=++handle;
const c=vm.createContext({nativeGL:gl,nativeLog:(...m)=>log.push(m)});
function run(program){return vm.runInContext(program,c)}
run(read(bundle));
run('nativeResize(390,844,720,1558,0,0,36,0,25,0)');
setImmediate(()=>{
 assert.equal(run('BW.app?.mode'),'title',JSON.stringify(log));
 assert.equal(run('plates.length'),9);
 assert.equal(run('nativeTick(1,-1)[0]'),0);
 run('BW.app.start()');
 let peak=0,packets=0;
 const tick=()=>{
   const frame=run('nativeTick(2,-1)');
   assert(frame.every(Number.isFinite));
   assert.equal(frame[10]%10,0);
   assert.equal(run('overlay.stack.length'),0);
   peak=Math.max(peak,frame.length);
   packets++;
 };
 for(const s of [0,75,286,311,315,322,335,339.4,342,432,520,628,630,759,978,1095,1175,1201,1203,1204,1205,1206,1207,1207.98]){
   run('Object.assign(BW.app.g,{s:'+s+',stage:BW.roomAt('+s+'),arrival:'+Math.max(0,12-(1208-s)/9.4)+'})');
   tick();
 }
 for(const t of [0,.04,.22,.52,.728,.74,.88,1.65,1.66,1.97,2.6,3.0,3.5]){
   run('BW.app.set("home"); BW.app.elapsed='+t);
   tick();
 }
 console.log(packets,'native JS packets checked, largest',peak,'of',run('packet.length'),'floats using stub GL functions.');
});
