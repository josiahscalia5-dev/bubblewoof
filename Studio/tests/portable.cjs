const {run}=require('./scene.cjs');
run(async p=>{
 await p.waitForFunction(()=>BW.app?.mode==='title',{}, {timeout:25000});
 await p.touchscreen.tap(270,860);
 await p.waitForFunction(()=>BW.app?.mode!=='title',{}, {timeout:10000});
 console.log(await p.evaluate(()=>[BW.app.mode,BW.app.paint.gl.getError(),document.fonts.check('900 17px Pillow')]));
},process.argv[2]).catch(e=>{console.log(e);process.exit(1)})
