# sidestep.py film.mp4 out.npy : how hard the edge between the owner's video (x 0..480) and the strips beside it is (seen only when he steers), for every picture
import sys,subprocess;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
PW,PH=1920,1088;p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','crop=1280:880:0:0,scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=1280*880*3);R=[]
while True:
    d=p.stdout.read(1280*880*3)
    if len(d)<1280*880*3:break
    M=cv2.transpose(np.frombuffer(d,np.uint8).reshape(880,1280,3)[0:864,0:1272]).astype(np.float32);r=[]
    for i,o in ((slice(73,79),slice(65,71)),(slice(785,791),slice(793,799))):
        a=M[:,i].mean(1);b=M[:,o].mean(1);s=cv2.GaussianBlur((a-b)[None],(0,0),12)[0];i2=slice(79,85) if i.start<400 else slice(779,785);n=cv2.GaussianBlur((a-M[:,i2].mean(1))[None],(0,0),12)[0];r+=[np.abs(s).mean(),np.percentile(np.abs(s).max(-1),95),np.abs(n).mean(),np.percentile(np.abs(n).max(-1),95)]
    R.append(r)
R=np.array(R);np.save(sys.argv[2],R);print(sys.argv[1].split('/')[-1],R.shape,'typical step L %.1f R %.1f; natural %.1f %.1f'%(np.median(R[:,1]),np.median(R[:,5]),np.median(R[:,3]),np.median(R[:,7])))
for k,name in ((1,'left'),(5,'right')):
    x=R[:,k]-R[:,k+2];w=[i for i in np.argsort(-x) if x[i]>22];print(name,'hard edges (more than 22 over natural):',sorted(w))
