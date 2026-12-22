# ask.py : ask(img_bgr, mask, prompt, seed..) -> painted picture, from the painter that runs in the background (serve.py). Works with any python that has cv2
import os,json,time,sys
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd'
def put(cv2,name,img,mask,prompt,**k):
    J=D+'/jobs';os.makedirs(J,exist_ok=True);a,b,o=[f'{J}/{name}.{v}.png' for v in ('img','mask','out')]
    if os.path.exists(o):os.remove(o)
    cv2.imwrite(a,img);cv2.imwrite(b,mask);json.dump(dict(img=a,mask=b,out=o,prompt=prompt,**k),open(f'{J}/{name}.tmp','w'));os.replace(f'{J}/{name}.tmp',f'{J}/{name}.json');return o
def get(cv2,o,wait=600):
    t=time.time()
    while not os.path.exists(o):
        if time.time()-t>wait or os.path.exists(o[:-8]+'.done') and not os.path.exists(o):raise RuntimeError('not painted: '+o)
        time.sleep(.2)
    return cv2.imread(o)
def ask(cv2,name,img,mask,prompt,**k):return get(cv2,put(cv2,name,img,mask,prompt,**k))
