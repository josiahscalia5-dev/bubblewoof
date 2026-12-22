# try.py : first ideas for the one who tries to stop him: painted from words with the free painter
import sys;sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/sd')
import cv2,numpy as np
from ask import put,get
N='text, watermark, human, person, hands, multiple characters, two, photo, scary, blood, gore, frame, border, cropped, out of frame'
C=dict(lint='grumpy little monster made of dark gray fluffy lint and dust, round fuzzy ball, big angry glowing yellow eyes, thick angry eyebrows, frowning mouth with two tiny fangs, 3d animated movie character, cute villain, centered, full body, plain light blue background, soft studio lighting, highly detailed fur',
 stain='grumpy little slime monster, dark purple black ink stain blob with shiny dripping surface, big angry glowing yellow eyes, frowning mouth, 3d animated movie character, cute villain, centered, full body, plain light blue background, soft studio lighting, highly detailed',
 sock='grumpy sock monster, old dark gray striped knitted sock with big angry yellow button eyes and zigzag stitched teeth, 3d animated movie character, cute villain, centered, full body, plain light blue background, soft studio lighting, highly detailed wool')
img=np.full((512,512,3),(235,205,170),np.uint8);m=np.full((512,512),255,np.uint8);J=[]
for k,p in C.items():
    for s in (1,2,3):J.append((k,s,put(cv2,f'foe_{k}_{s}',img,m,p,seed=s,steps=8,cfg=1.8,neg=N)))
R=[]
for k,s,o in J:
    v=get(cv2,o,300);cv2.imwrite(f'{k}{s}.png',v);R.append(v)
cv2.imwrite('try.jpg',np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]),[1,88])
