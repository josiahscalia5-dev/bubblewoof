# words.py : turns the descriptions of the scenes into numbers for the film painter, once (the big language model is needed only here). -> words.pt
import torch,time,json,glob
from safetensors.torch import load_file
from transformers import UMT5EncoderModel,UMT5Config,AutoTokenizer
D='m/text_encoder';t0=time.time()
P=dict(
 top='3D animated family movie scene in a cozy warm laundry room at golden hour. A little girl with shiny brown hair tied in a round bun with a golden star hair clip kneels in front of a mint green washing machine. Behind her a white window with soft sunlight, green ivy leaves hanging down from a wooden shelf, a glowing yellow star lamp, and a high stack of folded cream and purple knitted blankets on top of the washing machine. Warm soft light, sharp clean details, high quality rendering.',
 topstill='3D animated family movie scene in a cozy warm laundry room at golden hour. White window with soft sunlight, green ivy leaves hanging down from a wooden shelf, a glowing yellow star lamp, and a high stack of folded cream and purple knitted blankets on top of a mint green washing machine. Warm soft light, sharp clean details, high quality rendering.',
 bottom='3D animated family movie scene in a cozy warm laundry room at golden hour. A woven wicker laundry basket with clothes and a red and white striped knitted sock hanging over its rim stands on a warm wooden plank floor next to a mint green washing machine. Warm sunlight on the wooden floor, sharp clean details, high quality rendering.',
 zoom='3D animated family movie scene. The camera flies close to the front of a mint green washing machine, to its round door with a shiny copper and chrome ring and swirling blue water behind the glass. Warm light, sharp clean details, high quality rendering.',
 drum='3D animated family movie scene. Inside a spinning washing machine drum: shiny steel walls with small round holes, swirling blue and purple soapy water with foam and bubbles, a small pink plush teddy bear toy in the middle. Fast turning motion, sharp clean details, high quality rendering.',
 swirl='3D animated family movie scene. A magical whirlpool tunnel of blue and purple water spinning around, glowing light in the center, splashes, foam and bubbles, a small pink plush teddy bear toy in the middle. Fast turning motion, sharp clean details, high quality rendering.',
 sea='3D animated family movie scene. View from above onto a wide river of clear turquoise soapy water with soft gentle waves and glittering sparkles of light, small white soap bubbles, a little white foam along the sides. Only water, empty water surface. Sharp clean details, high quality rendering.',
 world='3D animated family movie scene. A magical world of knitted wool: a big arched wall of purple and blue knitting with golden yarn stars and moons, glowing warm lamps, and below a river of blue soapy water with foam and big golden buttons floating. Sharp clean details, high quality rendering.')
import os
old=torch.load('words.pt') if os.path.exists('words.pt') else {}
P={k:v for k,v in P.items() if k not in old or k in os.environ.get('AGAIN','').split(',')}      # only new descriptions are worked out
print('to do',list(P))
if not P:raise SystemExit
tok=AutoTokenizer.from_pretrained('m/tokenizer')
sd={}
for f in sorted(glob.glob(D+'/model-*.safetensors')):sd.update(load_file(f))
print('files',len(sd),next(iter(sd.values())).dtype,'%.0fs'%(time.time()-t0),flush=True)
c=UMT5Config(**json.load(open(D+'/config.json')))
with torch.device('meta'):e=UMT5EncoderModel(c)
if 'encoder.embed_tokens.weight' not in sd and 'shared.weight' in sd:sd['encoder.embed_tokens.weight']=sd['shared.weight']
print(e.load_state_dict(sd,strict=False,assign=True));e.eval()
if e.dtype!=torch.bfloat16:print('type',e.dtype)
out={}
with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16):
    for k,p in P.items():
        t=time.time();i=tok(p,return_tensors='pt',add_special_tokens=True,truncation=True,max_length=512)
        out[k]=e(i.input_ids,attention_mask=i.attention_mask).last_hidden_state[0].float().half().clone();print(k,out[k].shape,'%.0fs'%(time.time()-t),float(out[k].abs().mean()),flush=True)
torch.save({**old,**out},'words.pt');print('done')
