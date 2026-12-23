# marks.py: takes the two standing marks ("KlingAI 4.5 Preview", "AI") out of every picture, so they don't swim with the scenery, and keeps them as one standing layer to put back on top
from geo import *
from multiprocessing import Pool
cv2.setNumThreads(1); N=361; box=[(312,808,474,842),(14,12,64,56)]
def hi(n):
    g=cv2.cvtColor(cv2.imread(f"n/{n:03d}.png"),cv2.COLOR_BGR2GRAY).astype(np.float32); return [g[y0:y1,x0:x1]-cv2.medianBlur(g.astype(np.uint8),21)[y0:y1,x0:x1] for x0,y0,x1,y1 in box]
if __name__=="__main__":
    with Pool(3) as p: Hs=p.map(hi,[n for n in range(0,361,3) if not 66<=n<=76 and not 174<=n<=186])
    M=np.zeros((H,W),np.uint8); A=np.zeros((H,W),np.float32)
    for i,(x0,y0,x1,y1) in enumerate(box):
        s=np.stack([h[i] for h in Hs]); med=np.median(s,0); lo=np.percentile(s,25,axis=0); th=(24,9)[i]
        m=((med>th)&(lo>th*.35)).astype(np.uint8); M[y0:y1,x0:x1]=m*255; print(box[i],"points",int(m.sum()),"median strength",float(med[m>0].mean()) if m.any() else 0)
    cv2.imwrite("markmask.png",cv2.dilate(M,np.ones((3,3),np.uint8)))
    def clean(n):
        im=cv2.imread(f"n/{n:03d}.png"); MM=cv2.imread("markmask.png",0); o=im.copy()
        for x0,y0,x1,y1 in box: a,b,c,d=max(0,x0-12),max(0,y0-12),min(W,x1+12),min(H,y1+12); o[b:d,a:c]=cv2.inpaint(im[b:d,a:c],MM[b:d,a:c],3,cv2.INPAINT_TELEA)
        cv2.imwrite(f"c/{n:03d}.png",o); return (np.clip((im.astype(np.float32)-o)/(np.maximum(250-o.astype(np.float32),25)),0,1)).mean(2)
    import os; os.makedirs("c",exist_ok=True)
    with Pool(3) as p: al=p.map(clean,range(N))
    a=np.median(np.stack([al[n] for n in range(0,361,4) if not 66<=n<=76 and not 174<=n<=186]),0); a=np.where(cv2.dilate(M,np.ones((5,5),np.uint8))>0,a,0); np.save("marka.npy",a.astype(np.float32)); print("standing mark strength up to %.2f"%a.max())
