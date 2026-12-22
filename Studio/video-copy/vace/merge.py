# merge.py : builds the fast film painter: the body of Self-Forcing (Apache-2.0, 4 steps instead of 50) + the control part of Wan2.1-VACE-1.3B (Apache-2.0) -> m/fast.safetensors (16 bit)
import torch,json,glob,time
from safetensors.torch import load_file,save_file
t=time.time();ck=torch.load('lora/self_forcing_dmd.pt',map_location='cpu',mmap=True,weights_only=True);print(type(ck),list(ck.keys())[:5])
g=ck.get('generator_ema') or ck.get('generator') or ck;g={k.replace('model._fsdp_wrapped_module.','').replace('model.',''):v for k,v in g.items()}
v={}
for f in sorted(glob.glob('m/transformer/*.safetensors')):v.update(load_file(f))
print(len(g),len(v),next(iter(g.values())).dtype,next(iter(v.values())).dtype);open('keys_sf.txt','w').write('\n'.join(f'{k} {tuple(x.shape)}' for k,x in g.items()));open('keys_vace.txt','w').write('\n'.join(f'{k} {tuple(x.shape)}' for k,x in v.items()))
R=[('text_embedding.0','condition_embedder.text_embedder.linear_1'),('text_embedding.2','condition_embedder.text_embedder.linear_2'),('time_embedding.0','condition_embedder.time_embedder.linear_1'),('time_embedding.2','condition_embedder.time_embedder.linear_2'),
 ('time_projection.1','condition_embedder.time_proj'),('head.modulation','scale_shift_table'),('head.head','proj_out'),('modulation','scale_shift_table'),('ffn.0','ffn.net.0.proj'),('ffn.2','ffn.net.2'),('norm2','norm__placeholder'),('norm3','norm2'),('norm__placeholder','norm3'),
 ('self_attn.q','attn1.to_q'),('self_attn.k','attn1.to_k'),('self_attn.v','attn1.to_v'),('self_attn.o','attn1.to_out.0'),('self_attn.norm_q','attn1.norm_q'),('self_attn.norm_k','attn1.norm_k'),
 ('cross_attn.q','attn2.to_q'),('cross_attn.k','attn2.to_k'),('cross_attn.v','attn2.to_v'),('cross_attn.o','attn2.to_out.0'),('cross_attn.norm_q','attn2.norm_q'),('cross_attn.norm_k','attn2.norm_k')]
FINE=('scale_shift_table','time_embedder','norm1','norm2','norm3')
D=lambda k:torch.float32 if any(f in k for f in FINE) else torch.bfloat16
out={k:x.to(D(k)).clone() for k,x in v.items()};n=0;miss=[];d=[]
for k,x in g.items():
    q=k
    for a,b in R:q=q.replace(a,b)
    if q in out and out[q].shape==x.shape:
        d.append((float((v[q].float()-x.float()).norm()/(v[q].float().norm()+1e-9)),q));out[q]=x.to(D(q)).clone();n+=1
    else:miss.append((k,q,tuple(x.shape)))
print('replaced',n,'of',len(g),'not found',miss[:6]);left=[k for k in v if not k.startswith('vace') and k not in {q for _,q in d}];print('left as they were',left[:8],len(left))
d.sort();print('difference to the slow one: smallest',d[:3],'middle',d[len(d)//2],'biggest',d[-3:])
save_file({k:x.contiguous() for k,x in out.items()},'m/fast.safetensors');print('done %.0fs'%(time.time()-t))
