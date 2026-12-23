# pack2.py : the ride's room file. All layers side by side in one picture (1920x1088), numbers in the file's comment.
#   python3 g/pack2.py masks P        -> M/NNN.png (blue: what is his wave, green: where water is, red: -) from L/ ; box.json
#   python3 g/pack2.py pics FROM TO   -> pk/NNN.png (needs up/NNN.png = the sharpened main picture; without it the plain one)
#   python3 g/pack2.py video OUT.mp4 SOUND.wav [CRF]
import sys,json,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); NW="/tmp/claude-0/s/518830892029/scratchpad/nw/"; os.chdir(NW)
import cv2,numpy as np,subprocess; cv2.setNumThreads(1)          # before any other process is started, else they wait for each other for ever
PW,PH=1920,1088; N=563; KD,KP=231,308; smooth=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1)); EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
R=dict(main=(0,0,1272,864),low=(8,880,576,176),top=(600,880,576,112),clean=(1288,8,520,646),him=(1288,662,405,418),mask=(1704,662,144,179),slide=(1704,849,144,179))
def put(o,name,a,pad=8):
    x,y,w,h=R[name]; assert a.shape[:2]==(h,w),(name,a.shape); x0,y0,x1,y1=max(x-pad,0),max(y-pad,0),min(x+w+pad,PW),min(y+h+pad,PH); o[y0:y1,x0:x1]=cv2.copyMakeBorder(a,y-y0,y1-y-h,x-x0,x1-x-w,cv2.BORDER_REPLICATE)[:y1-y0,:x1-x0]
g3=lambda a:cv2.cvtColor(a,cv2.COLOR_GRAY2BGR); free=lambda k:k<KD or k>=KP
def number(o,f):
    bits=[(f>>i)&1 for i in range(10)]; bits.append(sum(bits)&1); o[1036:1064,1696:1888]=0
    for i,b in enumerate(bits): o[1040:1056,1704+16*i:1720+16*i]=255*b
    return o
def changed(k):
    """what belongs to him and his wave: there the two layers are not the same"""
    A=cv2.imread(f"L/{k:03d}.png").astype(np.int16)[404:]; C=cv2.imread(f"L/{k:03d}c.png").astype(np.int16)[404:]; a=cv2.imread(f"L/{k:03d}a.png",0)[404:]; D=np.abs(A-C).max(2).astype(np.float32); D=cv2.GaussianBlur(D,(0,0),1.); m=(D>5).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,EL(3)); m[a>4]=1
    m=cv2.morphologyEx(cv2.dilate(m,EL(9)),cv2.MORPH_CLOSE,EL(15)); n,l,st,_=cv2.connectedComponentsWithStats(m,8); ok=np.zeros(n,np.uint8); ok[1:]=st[1:,4]>260; m=ok[l]; m=cv2.dilate(m,EL(9)).astype(np.float32); return cv2.GaussianBlur(m,(0,0),3.2)
def masks(P):
    global KEND; src=open("g/river.py").read().split('\nif __name__=="__main__"')[0]; g={}; exec(src,g); os.makedirs("M",exist_ok=True)
    from multiprocessing import Pool
    ks=[k for k in range(N) if free(k)]
    global one_
    def one_(k):
        cv2.setNumThreads(1); f=f"M/{k:03d}.png"; m=changed(k); s=g["water"](k)[404:]; q=lambda a:(cv2.resize(a,(144,179),interpolation=cv2.INTER_AREA).clip(0,1)*255+.5).astype(np.uint8); cv2.imwrite(f,np.dstack([q(m),q(s),np.zeros((179,144),np.uint8)])); a=cv2.imread(f"L/{k:03d}a.png",0)>8; y,x=np.nonzero(a); return k,int(x.min())-48,int(y.min())-104,int(x.max())-47,int(y.max())-103
    with Pool(P) as p: r=p.map(one_,ks,chunksize=8)
    r=np.array(r); b=[int(r[:,1].min())-3,int(r[:,2].min())-3,int(r[:,3].max())+3,int(r[:,4].max())+3]; json.dump(dict(box=[b[0],b[1],b[2]-b[0],b[3]-b[1]],each=r.tolist()),open("g/box.json","w")); print("box",b,"bottom of him (middle of all)",np.median(r[:,4]),"x middle",np.median((r[:,1]+r[:,3])/2))
def picture(k):
    BOX=json.load(open("g/box.json"))["box"]; o=np.zeros((PH,PW,3),np.uint8); A=cv2.imread(f"L/{k:03d}.png"); f=f"up/{k:03d}.png"
    U=cv2.imread(f) if os.path.exists(f) else cv2.resize(A[104:952],(864,1272),interpolation=cv2.INTER_CUBIC); put(o,"main",cv2.transpose(U)); put(o,"low",A[944:1120]); put(o,"top",A[0:112])
    C=cv2.imread(f"L/{k:03d}c.png") if free(k) else A; put(o,"clean",cv2.resize(C[404:1120],(520,646),interpolation=cv2.INTER_AREA)); m=cv2.imread(f"M/{k:03d}.png") if free(k) else np.zeros((179,144,3),np.uint8); put(o,"mask",g3(m[...,0])); put(o,"slide",g3(m[...,1]))
    if free(k): a=cv2.imread(f"L/{k:03d}a.png",0); x,y=np.meshgrid((np.arange(405)+.5)/405*BOX[2]+BOX[0]+48-.5,(np.arange(418)+.5)/418*BOX[3]+BOX[1]+104-.5); put(o,"him",g3(cv2.remap(a,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR)))
    return number(o,k)
if __name__=="__main__":
    if sys.argv[1]=="masks": masks(int(sys.argv[2]) if len(sys.argv)>2 else 3); sys.exit()
    if sys.argv[1]=="pics":
        os.makedirs("pk",exist_ok=True)
        import time                                                     # it follows the sharpening: waits until up/NNN.png is there (written completely)
        whole=lambda f:os.path.exists(f) and os.path.getsize(f)>12 and open(f,"rb").read()[-8:-4]==b"IEND"
        for k in range(int(sys.argv[2]),int(sys.argv[3])):
            f=f"up/{k:03d}.png"
            for i in range(900):
                if whole(f): break
                time.sleep(1)
            else: print("no sharpened picture",k,flush=True)
            cv2.imwrite(f"pk/{k:03d}.png",picture(k),[cv2.IMWRITE_PNG_COMPRESSION,1])
    if sys.argv[1]=="video":
        out,snd=sys.argv[2:4]; crf=sys.argv[4] if len(sys.argv)>4 else "17"; head="BWROOM"+json.dumps(json.load(open("g/info.json")),separators=(",",":"))+"BWROOM"; open(out+".meta.txt","w").write(";FFMETADATA1\ncomment="+head.replace("\\","\\\\").replace("=","\\=").replace(";","\\;").replace("#","\\#")+"\n")
        web=out.endswith(".webm"); code=["-c:v","libvpx-vp9","-crf",crf,"-b:v","0","-row-mt","1","-cpu-used","5","-deadline","good","-g","60","-c:a","libopus","-b:a","160k"] if web else ["-c:v","libx264","-preset",os.environ.get("PRESET","slow"),"-crf",crf,"-profile:v","high","-level","4.0","-g","60","-bf","2","-maxrate","18M","-bufsize","18M","-c:a","aac","-b:a","192k","-movflags","+faststart"]
        sys.exit(subprocess.call(["ffmpeg","-v","error","-y","-framerate","30","-start_number","0","-i","pk/%03d.png","-i",snd,"-i",out+".meta.txt","-map","0:v","-map","1:a","-map_metadata","2","-frames:v",str(N),"-vf","scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-r","30","-t",f"{N/30:.6f}"]+code+[out]))
