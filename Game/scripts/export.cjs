'use strict';
console.error('This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.');process.exit(1);
// Offline desktop edition. Requires only Node.js 18+.
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../web');
const read=f=>fs.readFileSync(path.join(root,f));
const assets={},types={webp:'image/webp',png:'image/png',mp4:'video/mp4',ttf:'font/ttf'};
for(const file of fs.readdirSync(root+'/art')){
 const type=types[file.split('.').pop()];
 if(!type)continue;
 if(type==='video/mp4'&&process.env.SKIP_MOVIE==='yes')continue;
 assets[file]='data:'+type+';base64,'+read('art/'+file).toString('base64');
}
let page=read('index.html').toString().replace('url(art/nunito.ttf)','url("'+assets['nunito.ttf']+'")');
// Keep the font's OFL notice with the embedded font in the portable edition.
page=page.replace('</head>',()=>'<script type="text/plain" id="nunito-license">'+
 read('art/Nunito-LICENSE.txt').toString()+'</script></head>');
delete assets['nunito.ttf'];
page=page.replace(/<script src="([\w.-]+\.js)"><\/script>/g,(_,src)=>'<script>\n'+read(src).toString().replace("const media=name=>('art/'+name);",()=> 'const bundle='+JSON.stringify(assets)+';\n const media=name=>bundle[name];')+'\n</script>');
let output=process.argv[2]||path.resolve(__dirname,'../Play.html');
fs.writeFileSync(output,page);
console.log('Offline game written to '+output);
