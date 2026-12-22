import sys,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
def L(p,wh=(120,212)):
    return np.asarray(Image.open(p).convert('RGB').resize(wh,Image.BILINEAR),np.float32)
with ThreadPoolExecutor(4) as ex:
    ref=np.stack(list(ex.map(lambda i:L(S+f'f/{i:04d}.jpg'),range(678))))
    o1=np.stack(list(ex.map(lambda i:L(S+f'orig1/{i:04d}.png'),range(361))))
    o2=np.stack(list(ex.map(lambda i:L(S+f'orig2/{i:04d}.png'),range(361))))
np.savez(S+'small.npz',ref=ref,o1=o1,o2=o2)
o=np.concatenate([o1,o2]);of=o.reshape(len(o),-1)
prev=None
for i in range(678):
    d=np.abs(of-ref[i].reshape(1,-1)).mean(1);j=int(d.argmin());r='A' if j<361 else 'B';k=j if j<361 else j-361
    if i<60 or i%12==0 or (300<i<350) or d[j]>6: print(i,r,k,round(float(d[j]),2),end=' | ')
    if i%6==5:print()
