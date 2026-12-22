# words.py prompts.json out.pt : turns the descriptions into numbers for the painter (Qwen3 4B, Apache-2.0)
import sys,json,time,types,torch,torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(4)
from transformers import AutoTokenizer,Qwen3ForCausalLM
from diffusers import Flux2KleinPipeline
K='/tmp/claude-0/s/248242175845/scratchpad/paint/models/klein'
src,out=sys.argv[1:3];P=json.load(open(src));t=time.time()
tok=AutoTokenizer.from_pretrained(K+'/tokenizer');te=Qwen3ForCausalLM.from_pretrained(K+'/text_encoder',dtype=torch.bfloat16,low_cpu_mem_usage=True).eval()
te.model.layers=te.model.layers[:28]                     # layers 9, 18 and 27 are used; the last one kept is only the lid
for m in te.modules():
    if isinstance(m,nn.Linear):
        m.forward=types.MethodType(lambda s,x:F.linear(x.float(),s.weight.float(),None if s.bias is None else s.bias.float()).to(x.dtype),m)
pipe=Flux2KleinPipeline(scheduler=None,vae=None,text_encoder=te,tokenizer=tok,transformer=None)
print('loaded %.0f s'%(time.time()-t),flush=True);R={}
with torch.inference_mode():
    for k,v in P.items():
        t=time.time();e=pipe.encode_prompt(prompt=v,device='cpu',num_images_per_prompt=1,max_sequence_length=512);e=e[0] if isinstance(e,tuple) else e
        n=len(tok(v)['input_ids']);R[k]=e.clone();print(k,tuple(e.shape),'words',n,'%.0f s'%(time.time()-t),flush=True)
        assert n<480,'too long'
torch.save(R,out);print('SAVED',out)
