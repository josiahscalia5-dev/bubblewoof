'use strict';
const fs=require('node:fs'),path=require('node:path');
const [web,out]=process.argv.slice(2);
const read=(where,name)=>fs.readFileSync(path.join(where,name),'utf8');
const plates=fs.readdirSync(path.join(web,'art')).filter(f=>f.endsWith('.webp')).sort().map(name=>{
  const src='art/'+name,b=fs.readFileSync(path.join(web,src)),format=b.toString('ascii',12,16);
  if(format==='VP8 ')return [src,b.readUInt16LE(26)&16383,b.readUInt16LE(28)&16383];
  if(format==='VP8X')return [src,1+b.readUIntLE(24,3),1+b.readUIntLE(27,3)];
  if(format==='VP8L')return [src,1+(b.readUInt32LE(21)&16383),1+(b.readUInt32LE(21)>>14&16383)];
  throw Error('Unrecognized WebP '+src);
});
const files=Array.from(read(web,'index.html').matchAll(/<script src="([^"]+)"/g),m=>m[1]);
if(files.pop()!=='app.js')throw Error('Expected app.js last');
fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,'mobile.js'),[
  "'use strict';",...files.map(name=>read(web,name)),'const plates='+JSON.stringify(plates),
  read(__dirname,'mobile.js'),read(web,'app.js')
].join('\n;\n'));
fs.writeFileSync(path.join(out,'textures.txt'),plates.map(row=>row[0]).join('\n')+'\n');
