# serve.py : the film painter (Wan2.1-VACE-1.3B + Self-Forcing, both Apache-2.0) waits here for jobs. Start: ../sd/env/bin/python -I serve.py 4 > serve.log &
# A job is jobs/NAME.npz: video (F,H,W,3) RGB, mask (F,H,W) 255 = paint, words = key of words.pt, seed, hold. F = 4k+1, H and W by 16. The answer is jobs/NAME.out.npz with video.
import sys,os,glob,time,json,traceback
import numpy as np,torch
from safetensors.torch import load_file
from diffusers import AutoencoderKLWan
from diffusers.models.transformers.transformer_wan_vace import WanVACETransformer3DModel as Net
torch.set_num_threads(int(sys.argv[1]) if len(sys.argv)>1 else 4);torch.set_grad_enabled(False)
say=lambda *a:print(*a,flush=True);t0=time.time();B=torch.bfloat16
with torch.device('meta'):net=Net(**{k:v for k,v in json.load(open('m/transformer/config.json')).items() if not k.startswith('_')})
w=load_file('m/fast.safetensors');r=net.load_state_dict(w,strict=False,assign=True);say('weights',r)
net.rope=type(net.rope)(128,(1,2,2),1024);net.eval()
vae=AutoencoderKLWan.from_pretrained('m/vae',torch_dtype=torch.float32).eval()
M=torch.tensor(vae.config.latents_mean).view(1,16,1,1,1);S=torch.tensor(vae.config.latents_std).view(1,16,1,1,1)
W={k:v.float() for k,v in torch.load('words.pt').items()};say('ready %.0fs'%(time.time()-t0))
def enc(v):
    with torch.autocast('cpu',B,enabled=ENC16):z=vae.encode(v).latent_dist.mode()
    return (z.float()-M)/S
ENC16=True
def text(k):
    e=torch.zeros(1,512,4096);e[0,:len(W[k])]=W[k];return e.to(B)
SIG=[1.,.9375,.8333333,.625]
def nothing(F,H,W):                               # an empty film, coded once for every size
    n=f'jobs/empty_{F}_{H}_{W}.pt'
    if not os.path.exists(n):torch.save(enc(torch.zeros(1,3,F,H,W)),n)
    return torch.load(n)
def paint(video,mask,words,seed=1,hold=1,sig=SIG,scale=1.,rows=None):
    t=time.time();F,H,Wd=mask.shape;v=torch.from_numpy(np.ascontiguousarray(video)).permute(3,0,1,2)[None].float()/127.5-1;m=(torch.from_numpy(mask)[None,None]>127).float()
    a=enc(v*(1-m));b=nothing(F,H,Wd);h,w=H//8,Wd//8;f=(F+3)//4
    k=m[0,0].view(F,h,8,w,8).permute(2,4,0,1,3).flatten(0,1);k=torch.nn.functional.interpolate(k[None],size=(f,h,w),mode='nearest-exact')
    ctl=torch.cat([a,b,k],1).to(B);t1=time.time();g=torch.Generator().manual_seed(seed);n=torch.randn(a.shape,generator=g);x=n.clone();e=text(words)
    soft=torch.nn.functional.max_pool3d(k.max(1,keepdim=True)[0],(1,5,5),1,(0,2,2)) if hold else None     # cells that see nothing unknown
    sc=torch.full((len(net.config.vace_layers),),float(scale))
    T=[]
    for i,s in enumerate(sig):
        q=time.time();o=net(hidden_states=x.to(B),timestep=torch.tensor([s*1000.]),encoder_hidden_states=e,control_hidden_states=ctl,control_hidden_states_scale=sc,return_dict=False)[0].float();x0=x-s*o
        if hold:x0=torch.where(soft>0,x0,a)
        if i+1<len(sig):x=(1-sig[i+1])*x0+sig[i+1]*torch.randn(a.shape,generator=g)
        T.append(time.time()-q)
    t2=time.time()
    if rows:x0=x0[:,:,:,rows[0]//8:rows[1]//8]
    with torch.autocast('cpu',B,enabled=DEC16):d=vae.decode(x0*S+M,return_dict=False)[0]
    d=((d[0].float().clamp(-1,1)+1)*127.5).round().byte().permute(1,2,3,0).numpy();say('in %.0fs, steps %s, out %.0fs'%(t1-t,' '.join('%.0f'%y for y in T),time.time()-t2));return d
DEC16=True
os.makedirs('jobs',exist_ok=True)
while True:
    J=sorted(glob.glob('jobs/*.job'),key=os.path.getmtime)
    if not J:time.sleep(.3);continue
    j=J[0];n=j[:-4];t=time.time()
    try:
        z=np.load(n+'.npz');o=json.load(open(j));d=paint(z['video'],z['mask'],**o);np.save(n+'.tmp.npy',d);os.replace(n+'.tmp.npy',n+'.out.npy');say(os.path.basename(n),z['mask'].shape,'%.0fs'%(time.time()-t))
    except Exception as x:say('ERROR',n,x);traceback.print_exc();open(n+'.bad','w').write(str(x))
    os.path.exists(j) and os.replace(j,n+'.done')
