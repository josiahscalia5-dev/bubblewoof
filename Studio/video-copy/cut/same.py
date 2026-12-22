# same.py a b n : are the first n pictures of two videos the same?
import subprocess,sys
sys.path.insert(0,'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pylib')
import numpy as np
def rd(f,n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','yuv420p','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,848*3//2,480)
a,b=rd(sys.argv[1],int(sys.argv[3])),rd(sys.argv[2],int(sys.argv[3]))
d=np.abs(a.astype(np.int16)-b).reshape(len(a),-1).mean(1);print(sys.argv[4],'pictures',len(a),len(b),'mean difference of 255: %.3f, worst picture %.3f, exactly equal pictures %d'%(d.mean(),d.max(),(d==0).sum()))
