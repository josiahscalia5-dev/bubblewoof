# paint.py words.pt jobs.json outdir : jobs = [{"name","words","w","h","seed","refs":[files],"steps"}]; FLUX.2 klein 4B on the processor
import sys,json,time,os,torch
torch.set_num_threads(4)
from PIL import Image
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler,GGUFQuantizationConfig
M='/tmp/claude-0/s/248242175845/scratchpad/paint/models/';K=M+'klein'
W=torch.load(sys.argv[1],weights_only=True);J=json.load(open(sys.argv[2]));O=sys.argv[3];os.makedirs(O,exist_ok=True);t=time.time()
tr=Flux2Transformer2DModel.from_single_file(M+'klein-Q8_0.gguf',quantization_config=GGUFQuantizationConfig(compute_dtype=torch.float32),config=K,subfolder='transformer',torch_dtype=torch.float32)
vae=AutoencoderKLFlux2.from_pretrained(K+'/vae',torch_dtype=torch.float32)
pipe=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'/scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True);pipe.set_progress_bar_config(disable=True)
print('loaded %.0f s'%(time.time()-t),flush=True)
for j in J:
    f=f"{O}/{j['name']}.png"
    if os.path.exists(f): print('there',f,flush=True);continue
    t=time.time();refs=[Image.open(r).convert('RGB') for r in j.get('refs',[])]
    def cb(p,i,ts,kw): print('  %s step %d %.0f s'%(j['name'],i+1,time.time()-t),flush=True);return kw
    with torch.inference_mode():
        im=pipe(image=refs or None,prompt_embeds=W[j['words']].float(),width=j['w'],height=j['h'],num_inference_steps=j.get('steps',4),guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(j['seed']),callback_on_step_end=cb).images[0]
    im.save(f+'.part','PNG');os.replace(f+'.part',f);print('PAINTED',f,'%.0f s'%(time.time()-t),flush=True)
print('ALL DONE',flush=True)
