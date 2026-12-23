# fast.py folder outdir : waits for job files folder/*.json (and descriptions folder/*.pt) and paints them one after the other; a file folder/STOP ends it.
# It is like paint.py and lock.py together, but about four times faster on processors with AMX (bfloat16, the original FLUX.2 klein 4B file, Apache-2.0).
# jobs = [{"name","words","w","h","seed","refs":[files],"steps" | "start":[sigmas before the shift],"layout":file,"keep":file}] ; with a layout the painter finishes a rough picture, what is white in "keep" stays as it is there
import sys,json,time,os,glob,numpy as np,torch
torch.set_num_threads(4)
from PIL import Image
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler
from diffusers.pipelines.flux2.pipeline_flux2_klein import compute_empirical_mu
K='/tmp/claude-0/s/518830892029/scratchpad/paint/models/klein'
Q,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);t=time.time()
tr=Flux2Transformer2DModel.from_pretrained(K,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
vae=AutoencoderKLFlux2.from_pretrained(K+'/vae',torch_dtype=torch.float32)
B=torch.bfloat16;tr.register_forward_pre_hook(lambda m,a,k:(a,{n:(v.to(B) if n in('hidden_states','encoder_hidden_states') else v) for n,v in k.items()}),with_kwargs=True)
tr.register_forward_hook(lambda m,i,o:tuple(q.float() if torch.is_tensor(q) else q for q in o) if isinstance(o,tuple) else o)      # the steps themselves are added up in float32
pipe=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'/scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True);pipe.set_progress_bar_config(disable=True)
print('loaded %.0f s'%(time.time()-t),flush=True)
def words(k):
    for f in sorted(glob.glob(Q+'/*.pt'),key=os.path.getmtime,reverse=True):
        d=torch.load(f,weights_only=True)
        if k in d:return d[k]
    raise KeyError(k)
def paint(j):
    f=f"{O}/{j['name']}.png"
    if os.path.exists(f):print('there',f,flush=True);return
    t=time.time();w,h=j['w'],j['h'];g=torch.Generator('cpu').manual_seed(j['seed']);refs=[Image.open(r).convert('RGB') for r in j.get('refs',[])];kw0={}
    with torch.inference_mode():
        s=j.get('start')
        if j.get('layout'):
            lay=Image.open(j['layout']).convert('RGB').resize((w,h),Image.LANCZOS);x0=pipe._encode_vae_image(pipe.image_processor.preprocess(lay,h,w).float(),g).float();noise=torch.randn(x0.shape,generator=g)
            mu=compute_empirical_mu(x0.shape[2]*x0.shape[3],len(s));e=float(np.exp(mu));sh=[e/(e+1/q-1) for q in s];x=(1-sh[0])*x0+sh[0]*noise;px,pn=[pipe._pack_latents(q) for q in (x0,noise)];pk=None
            if j.get('keep'):
                k=torch.from_numpy(np.asarray(Image.open(j['keep']).convert('L').resize((w//16,h//16),Image.BOX),np.float32)/255)[None,None];pk=pipe._pack_latents(((k-.55)/.4).clamp(0,1))
            kw0=dict(latents=x,sigmas=s,num_inference_steps=len(s))
            if j.get('self'):refs=[lay]+refs
        else:kw0=dict(num_inference_steps=j.get('steps',4))
        def cb(p,i,ts,kw):
            if j.get('layout') and pk is not None:
                n=sh[i+1] if i+1<len(sh) else 0.;l=kw['latents'].float();kw['latents']=(l*(1-pk)+pk*((1-n)*px+n*pn)).to(kw['latents'].dtype)
            print('  %s step %d %.0f s'%(j['name'],i+1,time.time()-t),flush=True);return kw
        im=pipe(image=refs or None,prompt_embeds=words(j['words']).float(),width=w,height=h,guidance_scale=1.0,generator=g,callback_on_step_end=cb,output_type='latent',**kw0).images
        a=vae.decode(im.float(),return_dict=False)[0]              # numbers to picture, in float32
        im=pipe.image_processor.postprocess(a,output_type='pil')[0]
    im.save(f+'.part','PNG');os.replace(f+'.part',f);print('PAINTED',f,'%.0f s'%(time.time()-t),flush=True)
done=set()
while not os.path.exists(Q+'/STOP'):
    todo=[(f,j) for f in sorted(glob.glob(Q+'/*.json')) for j in json.load(open(f)) if j['name'] not in done]
    if not todo:time.sleep(1);continue
    f,j=todo[0];done.add(j['name'])
    try:paint(j)
    except Exception as e:print('FAILED',j['name'],repr(e)[:300],flush=True)
print('STOPPED',flush=True)
