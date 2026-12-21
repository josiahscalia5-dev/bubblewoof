const {chromium}=require('playwright')
;(async()=>{
const b=await chromium.launch({headless:true,executablePath:'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-gpu-sandbox']})
try{const p=await b.newPage(); console.log(await p.evaluate(()=>{const gl=document.createElement('canvas').getContext('webgl2')
return gl&&[gl.getParameter(gl.VERSION),gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),gl.getParameter(gl.MAX_TEXTURE_SIZE),document.createElement("video").canPlayType('video/mp4; codecs="avc1.42E01E, mp4a.40.2"')]}))}finally{await b.close()}
})()
