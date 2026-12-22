# film.py : hands pieces of the opening to the film painter and takes them back. TOP = 104 film pixels above, LOW = 168 below the 480x848 film
import sys,os,json,time;D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np
TOP,LOW=104,168;UP=D+'bw/open/up/%04d.png';J=D+'vace/jobs/'
SM=np.zeros((848,480),np.uint8);SM[26:54,20:50]=255;SM[812:836,318:476]=255              # the two signs (AI, KlingAI): hidden from the painter, they stay in the film
_c={}
def small(n):
    if n not in _c:
        if len(_c)>200:_c.clear()
        v=cv2.resize(cv2.imread(UP%n),(480,848),interpolation=cv2.INTER_AREA);_c[n]=cv2.inpaint(v,SM,5,cv2.INPAINT_TELEA)
    return _c[n]
def canvas(n,known=None):                         # 480 x 1120 with the film in the middle, and what is not known yet = mask 255
    c=np.zeros((1120,480,3),np.uint8);m=np.full((1120,480),255,np.uint8);c[TOP:TOP+848]=small(n);m[TOP:TOP+848]=0
    if known is not None:
        k,q=known;c[q>0]=k[q>0];m[q>0]=0
    return c,m
def job(name,V,M,words,**k):
    os.makedirs(J,exist_ok=True)
    for e in ('.out.npy','.done','.bad'):os.path.exists(J+name+e) and os.remove(J+name+e)
    V=np.stack(V)[...,::-1].copy();M=np.stack(M);V[M>127]=127;np.savez(J+name+'.npz',video=V,mask=M);json.dump(dict(words=words,**k),open(J+name+'.tmp','w'));os.replace(J+name+'.tmp',J+name+'.job')
def take(name,wait=3000):
    t=time.time()
    while not os.path.exists(J+name+'.out.npy'):
        if os.path.exists(J+name+'.bad'):raise RuntimeError(open(J+name+'.bad').read())
        if time.time()-t>wait:raise RuntimeError('late '+name)
        time.sleep(.3)
    time.sleep(.1);return np.load(J+name+'.out.npy')[...,::-1]
