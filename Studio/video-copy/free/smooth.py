# smooth.py : both new parts at 30 pictures a second (RIFE 4.25 lite, MIT), speed evened out so that nothing jumps where the parts meet
import sys,os,json; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import numpy as np; from multiprocessing import Process
Z=json.load(open(S+"wan/speed.json")); NA,NB=57,65; N=NA-1+NB      # one row of source pictures: A1..A57 = 0..56 (A57 = B1), B2..B65 = 57..120
z=np.array([Z["tA"][str(k)] for k in range(1,NA)]+[Z["tB"][str(k)] for k in range(1,NB)]); z=np.convolve(np.pad(z,3,mode="edge"),np.ones(7)/7,"valid")
def goal(u): return np.interp(u,[0,14,60,84,96,104,108,120],[.45,.72,.72,.85,2.2,2.2,.58,.56])
def most(u): return np.interp(u,[0,8,14,104,109,120],[1.9,1.7,1.3,1.3,1.5,1.5])
u,L=0.0,[]
while u<N-1: L.append(u); i=min(int(u),len(z)-1); u+=16/30*float(np.clip(goal(u)/max(z[i],.05),.85,most(u)))
L.append(float(N-1)); L=np.array(L); d=np.diff(L); d=np.convolve(np.pad(d,4,mode="edge"),np.ones(9)/9,"valid"); L=np.r_[0,np.cumsum(d)]; L*=(N-1)/L[-1]
json.dump([float(x) for x in L],open(S+"wan/when.json","w")); T=lambda n:int(np.argmin(np.abs(L-n)))
print(len(L),"pictures = %.2f s;"%(len(L)/30),"speed factor",(d*30/16).round(2)[::12],"| circles around him at",T(56),"first passes",T(60),"second passes",T(76),"blue ring passes",T(56+47),"splash",T(56+50))
def work(q,n,th):
    import cv2,onnxruntime as ort; so=ort.SessionOptions(); so.intra_op_num_threads=th; R=ort.InferenceSession(S+"bw/dl/m_rife425l/model.onnx",so,providers=["CPUExecutionProvider"])
    def src(i): i=int(i); return cv2.imread(S+(f"wan/tA/{i+1:03d}.png" if i<=NA-2 else f"wan/tB/{i-NA+2:03d}.png"))
    pad=lambda a:cv2.copyMakeBorder(a,0,0,16,16,cv2.BORDER_REPLICATE); x=lambda a:(pad(a)[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None].copy()
    for o in range(q,len(L),n):
        a=int(np.floor(L[o]+1e-6)); t=L[o]-a
        if t<.03 or a>=N-1: im=src(min(a,N-1))
        elif t>.97: im=src(a+1)
        else: y=R.run(None,{"img0":x(src(a)),"img1":x(src(a+1)),"timestep":np.full((1,1,1,1),t,np.float32)})[0]; im=(np.clip(y[0].transpose(1,2,0)[...,::-1],0,1)*255).round().astype(np.uint8)[:,16:-16]
        cv2.imwrite(S+f"wan/n30/{o:03d}.png",im)
if __name__=="__main__" and len(sys.argv)>1:
    P=[Process(target=work,args=(q,4,1)) for q in range(4)]; [p.start() for p in P]; [p.join() for p in P]; print("done",len(os.listdir(S+"wan/n30")))
