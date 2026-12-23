# coin.py: the film's own gold coin (left side of World 1, pictures 0..52, half a turn) cut out as 27 small pictures: coin/00.png ... (colour + cover, 96x96)
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import numpy as np,cv2,os,onnxruntime as ort
o=ort.SessionOptions(); o.intra_op_num_threads=4; s=ort.InferenceSession("/tmp/claude-0/s/518830892029/scratchpad/dl/m_isnet/model.onnx",o); I=s.get_inputs()[0]; print(I.name,I.shape)
os.makedirs("coin",exist_ok=True); C=[(0,121,411,43),(20,131,407,42),(40,140,407,42),(44,143,407,42),(48,147,407,44),(52,150,407,45)]; row=[]
for k,n in enumerate(range(0,53,2)):
    cx,cy,R=[np.interp(n,[c[0] for c in C],[c[i] for c in C]) for i in(1,2,3)]; h=56; P=cv2.imread(f"c/{n:03d}.png"); M=np.float32([[512/h,0,512-cx*512/h],[0,512/h,512-cy*512/h]]); Z=cv2.warpAffine(P,M,(1024,1024),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    x=(cv2.cvtColor(Z,cv2.COLOR_BGR2RGB).astype(np.float32)-128)/256; y=s.run(None,{I.name:x.transpose(2,0,1)[None]})[0][0,0]; a=np.clip(y,0,1); a=cv2.resize(a.astype(np.float32),(112,112),interpolation=cv2.INTER_AREA); z=cv2.resize(Z,(112,112),interpolation=cv2.INTER_AREA); cv2.imwrite(f"coin/{k:02d}.png",np.dstack([z,(a*255).astype(np.uint8)])); bg=np.full((112,112,3),(150,120,60),np.float32); row.append(bg*(1-a[...,None])+z*a[...,None])
cv2.imwrite("coins.jpg",np.vstack([np.hstack(row[:14]),np.hstack(row[13:27])]).astype(np.uint8),[1,92])
