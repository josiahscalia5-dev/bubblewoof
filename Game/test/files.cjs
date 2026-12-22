// Is every file of the game there, and nothing left over? node Game/test/files.cjs. No packages needed.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const web=path.join(__dirname,'../web'),read=f=>fs.readFileSync(path.join(web,f),'utf8'),page=read('index.html');
const scripts=[...page.matchAll(/<script src="([^"]+)"><\/script>/g)].map(m=>m[1]);
assert.deepEqual([...scripts].sort(),fs.readdirSync(web).filter(f=>f.endsWith('.js')).sort(),'The page loads exactly the scripts that are there');
const code=scripts.map(read).join('\n');for(const f of scripts)new Function(read(f));                       // each can be read
const rooms=[...page.matchAll(/class="room" data-file="(\w+)"/g)].map(m=>m[1]+'.mp4'),films=code.match(/REEL=\[([^\]]+)\]/)[1].match(/\w+/g).map(n=>n+'.mp4');
assert.deepEqual(rooms,['tunnel.mp4','tube.mp4']);assert.deepEqual(films,['landing.mp4','whirlpool.mp4','turn.mp4']);
const pictures=code.match(/names=\[([^\]]+)\]/)[1].match(/[\w.]+/g),font=['nunito.ttf'];
const wanted=[...rooms,...films,...pictures,...font],there=fs.readdirSync(web+'/art');
for(const f of wanted)assert(there.includes(f),f+' is missing');
const spare=there.filter(f=>!wanted.includes(f)&&!/LICENSE/.test(f));assert.deepEqual(spare,[],'Not used by the game: '+spare);
// The Android app hands out only names of a certain form.
const java=fs.readFileSync(path.join(__dirname,'../app/src/main/java/com/bubblewashkingdom/ride/KingdomActivity.java'),'utf8'),form=new RegExp('^'+java.match(/file\.matches\("(.+?)"\)/)[1]+'$');
for(const f of ['index.html',...scripts,...wanted.map(f=>'art/'+f)])assert(form.test(f),'The app would refuse '+f);
for(const f of [...rooms,...films]){
  const b=fs.readFileSync(path.join(web,'art',f));assert(b.indexOf('moov')<b.indexOf('mdat'),f+' can start before it is read completely');
  assert(b.includes('avc1'),f+' is H.264');assert(b.length<50e6);
}
console.log(scripts.length,'scripts,',wanted.length,'art files,',(wanted.reduce((s,f)=>s+fs.statSync(web+'/art/'+f).size,0)/1e6).toFixed(1),'MB. All there, nothing left over.');
