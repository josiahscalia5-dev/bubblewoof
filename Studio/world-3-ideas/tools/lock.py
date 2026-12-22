# lock.py words.pt jobs.json outdir : finishes a rough layout. jobs = [{"name","words","layout","keep","w","h","seed","start":[sigmas before the shift],"refs":[...],"self":0/1}]; what is white in "keep" stays the owner's own picture
import sys,json,time,os,numpy as np,torch
torch.set_num_threads(4)
from PIL import Image
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler,GGUFQuantizationConfig
M='/tmp/claude-0/s/248242175845/scratchpad/paint/models/';K=M+'klein'
W=torch.load(sys.argv[1],weights_only=True);J=json.load(open(sys.argv[2]));O=sys.argv[3];os.makedirs(O,exist_ok=True);t=time.time()
tr=Flux2Transformer2DModel.from_single_file(M+'klein-Q8_0.gguf',quantization_config=GGUFQuantizationConfig(compute_dtype=torch.float32),config=K,subfolder='transformer',torch_dtype=torch.float32)
vae=AutoencoderKLFlux2.from_pretrained(K+'/vae',torch_dtype=torch.float32)
pipe=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'/scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True);pipe.set_progress_bar_config(disable=True)
from diffusers.pipelines.flux2.pipeline_flux2_klein import compute_empirical_mu
print('loaded %.0f s'%(time.time()-t),flush=True)
for j in J:
    f=f"{O}/{j['name']}.png"
    if os.path.exists(f): print('there',f,flush=True);continue
    t=time.time();w,h=j['w'],j['h'];g=torch.Generator('cpu').manual_seed(j['seed']);lay=Image.open(j['layout']).convert('RGB').resize((w,h),Image.LANCZOS)
    with torch.inference_mode():
        x0=pipe._encode_vae_image(pipe.image_processor.preprocess(lay,h,w).float(),g);noise=torch.randn(x0.shape,generator=g)
        keep=torch.from_numpy(np.asarray(Image.open(j['keep']).convert('L').resize((w//16,h//16),Image.BOX),np.float32)/255)[None,None];keep=((keep-.55)/.4).clamp(0,1)
        s=j['start'];mu=compute_empirical_mu(x0.shape[2]*x0.shape[3],len(s));e=float(np.exp(mu));sh=[e/(e+1/q-1) for q in s];x=(1-sh[0])*x0+sh[0]*noise;px,pn,pk=[pipe._pack_latents(q) for q in (x0,noise,keep)]
        def cb(p,i,ts,kw):
            n=sh[i+1] if i+1<len(sh) else 0.;l=kw['latents'];kw['latents']=l*(1-pk)+pk*((1-n)*px+n*pn);print('  %s step %d (%.2f) %.0f s'%(j['name'],i+1,sh[i],time.time()-t),flush=True);return kw
        refs=([lay] if j.get('self') else [])+[Image.open(r).convert('RGB') for r in j.get('refs',[])]
        im=pipe(image=refs or None,prompt_embeds=W[j['words']].float(),width=w,height=h,sigmas=s,num_inference_steps=len(s),guidance_scale=1.0,latents=x,generator=g,callback_on_step_end=cb).images[0]
    im.save(f+'.part','PNG');os.replace(f+'.part',f);print('PAINTED',f,'%.0f s'%(time.time()-t),flush=True)
print('ALL DONE',flush=True)
