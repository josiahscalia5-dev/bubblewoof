# fill.py : fills the white part of a mask in a picture with Stable Diffusion (dreamshaper-8-inpainting + LCM, free, the results may be used in a paid app). f=Fill(); f(img_bgr,mask,prompt,seed) -> picture of the same size
import os,sys,time
os.environ.setdefault('HF_HUB_OFFLINE','1')
import numpy as np,torch,cv2
from PIL import Image
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd'
class Fill:
    def __init__(s,threads=4,lcm=True):
        from diffusers import StableDiffusionInpaintPipeline,LCMScheduler,DPMSolverMultistepScheduler
        torch.set_num_threads(threads);s.lcm=lcm
        p=StableDiffusionInpaintPipeline.from_pretrained(D+'/model',torch_dtype=torch.bfloat16,safety_checker=None,feature_extractor=None,requires_safety_checker=False,local_files_only=True)
        if lcm:
            p.scheduler=LCMScheduler.from_config(p.scheduler.config);p.load_lora_weights(D+'/lora',weight_name='pytorch_lora_weights.safetensors');p.fuse_lora()
        else:p.scheduler=DPMSolverMultistepScheduler.from_config(p.scheduler.config,algorithm_type='dpmsolver++',use_karras_sigmas=True)
        p.set_progress_bar_config(disable=True);s.p=p
    def __call__(s,img,mask,prompt,seed=1,steps=None,cfg=None,strength=1.0,neg='text, watermark, logo, signature, frame, border, blurry, person, people, face'):
        h,w=img.shape[:2];assert h%8==0 and w%8==0
        g=torch.Generator().manual_seed(seed);k=dict(num_inference_steps=steps or (8 if s.lcm else 24),guidance_scale=cfg if cfg is not None else (1.5 if s.lcm else 7.0))
        with torch.inference_mode():
            r=s.p(prompt=prompt,negative_prompt=neg if k['guidance_scale']>1 else None,image=Image.fromarray(img[...,::-1].copy()),mask_image=Image.fromarray(mask),height=h,width=w,generator=g,strength=strength,**k).images[0]
        return np.array(r)[...,::-1].copy()
