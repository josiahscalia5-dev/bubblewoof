# marks.py : KLING's two standing marks as white pictures with alpha for the game's sheet (the game draws them fixed on the glass) -> g/mark_ai.png, g/mark_text.png (3 x as large as in the film picture 480x848)
import sys,os; S='/tmp/claude-0/s/518830892029/scratchpad/'; sys.path.insert(0,S+'pl_ov'); sys.path.insert(1,S+'bw/pylib'); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"; os.chdir(S+"nw")
import cv2,numpy as np,openvino as ov
M=np.load("marka.npy").astype(np.float32); print(M.shape,M.max())
c=ov.Core(); view=[]
for name,(x0,y0,x1,y1) in dict(ai=(14,14,56,54),text=(314,810,466,838)).items():
    a=M[y0:y1,x0:x1]; top=float(a.max()); x=np.repeat((a/top)[None,None],3,1); m=c.read_model(S+'bw/dl/m_general/model.onnx'); m.reshape([1,3,*a.shape]); n=c.compile_model(m,"CPU",{"INFERENCE_PRECISION_HINT":"f32","INFERENCE_NUM_THREADS":2}); y=n([np.ascontiguousarray(x)])[n.output(0)][0].mean(0).clip(0,1)
    h,w=a.shape; y=cv2.resize(y,(w*3,h*3),interpolation=cv2.INTER_AREA); soft=cv2.resize(a/top,(w*3,h*3),interpolation=cv2.INTER_CUBIC).clip(0,1); y=np.where(cv2.dilate(soft,np.ones((5,5)))<.04,0,y); print(name,(x0,y0,w,h),"top",round(top,3),"sum old/new",round(float(a.sum()),1),round(float(y.sum()*top/9),1))
    np.savez(f"g/mark_{name}.npz",box=np.array([x0,y0,w,h]),top=top); cv2.imwrite(f"g/mark_{name}.png",(y*255+.5).astype(np.uint8)); view+=[cv2.copyMakeBorder(v,4,4,4,480-4-v.shape[1],cv2.BORDER_CONSTANT) for v in(soft,y)]
cv2.imwrite("g/marks.jpg",cv2.resize((np.vstack(view)*255).astype(np.uint8),None,fx=2,fy=2),[1,92])
