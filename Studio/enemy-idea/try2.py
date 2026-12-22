# try.py : first ideas for the one who tries to stop him: painted from words with the free painter
import sys;sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/383958245476/scratchpad/sd')
import cv2,numpy as np
from ask import put,get
N='ears, animal, panda, cat, bear, bird, legs, feet, paws, arms, belly, text, watermark, human, person, hands, multiple characters, two, photo, scary, blood, gore, frame, border, cropped, out of frame'
B='round fuzzy ball monster made of dark charcoal purple gray fluffy lint and yarn fuzz, no body, only a big fluffy round head, %s, thick angry eyebrows, grumpy frown with two tiny white fangs, 3d animated movie character, cute villain, centered, front view, plain light blue background, soft studio lighting, highly detailed fluffy fur strands'
C=dict(red=B%'big angry glowing red orange eyes',green=B%'big angry glowing lime green eyes',yel=B%'big angry glowing yellow eyes')
img=np.full((512,512,3),(235,205,170),np.uint8);m=np.full((512,512),255,np.uint8);J=[]
for k,p in C.items():
    for s in (11,12,13):J.append((k,s,put(cv2,f'foe_{k}_{s}',img,m,p,seed=s,steps=8,cfg=2.0,neg=N)))
R=[]
for k,s,o in J:
    v=get(cv2,o,300);cv2.imwrite(f'{k}{s}.png',v);R.append(v)
cv2.imwrite('try2.jpg',np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]),[1,88])
