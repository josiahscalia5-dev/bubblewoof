import sys; args=sys.argv[:]; sys.argv=["x","-"]
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/pack2.py").read().split('\nif __name__=="__main__"')[0]); g={}; exec(open("g/river.py").read().split('\nif __name__=="__main__"')[0],g); o=[]
for k in [int(v) for v in args[2].split(",") if v]:
    m=changed(k); s=g["water"](k)[404:]; A=cv2.imread(f"L/{k:03d}.png")[404:].astype(np.float32); A[...,1]+=m*90; A[...,2]+=(1-s)*110; A=A.clip(0,255).astype(np.uint8).copy(); cv2.putText(A,str(k),(20,40),0,1.2,(255,255,255),3); o.append(A)
cv2.imwrite(args[1],cv2.resize(np.hstack(o),None,fx=.47,fy=.47,interpolation=cv2.INTER_AREA),[1,86])
