// prof.cjs : what costs how much time in one picture (software graphics here, so only the proportions count)
const cp=require('child_process');const S='/tmp/claude-0/s/518830892029/scratchpad/v3/';
const flat="const X=p.sharp;[1,2,3,4].forEach(i=>{p.gl.activeTexture(p.gl.TEXTURE0+i);p.gl.texParameterf(p.gl.TEXTURE_2D,X.TEXTURE_MAX_ANISOTROPY_EXT,1)})";
const off=n=>`{const q=p.${n};q.draw=()=>{}}`;
const cases={all:'',flat,'flat, no wall':flat+';'+off('wall'),'flat, no water':flat+';'+off('water'),'flat, no rail':flat+';'+off('rail'),'flat, no ring':flat+';'+off('ring'),'flat, no cards':flat+';'+off('cards'),'flat, no stacks':flat+';'+off('stack'),'flat, no wake,jets':flat+';'+off('ribbon')};
for(const k in cases){const r=cp.spawnSync('node',[S+'py/shot.cjs','prof','405x877','40'],{env:{...process.env,MS:'0',K:'1',EX:cases[k]},encoding:'utf8',timeout:40000});console.log(k.padEnd(22),(r.stdout.match(/"ms":(\d+)/)||[])[1],(r.stdout.match(/page.*/)||[''])[0].slice(0,120))}
