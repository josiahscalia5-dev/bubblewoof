# paints the last traces of the cloud world out of the picture with the rainbow circles (Flow film 2, picture 12)
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np,onnxruntime as ort
P=cv2.imread(S+"f2/n/012.png"); m=np.zeros(P.shape[:2],np.uint8)
s=lambda q:np.int32([[(x-972)/2.4+250,(y-680)/2.4+300] for x,y in q])          # from the enlarged sheet to the picture
cv2.fillPoly(m,[s([(1386,738),(1440,740),(1505,755),(1565,785),(1625,832),(1605,858),(1560,842),(1512,800),(1450,790),(1388,792)])],255)      # laundry
cv2.fillPoly(m,[s([(1650,1010),(1668,950),(1700,905),(1722,960),(1735,1040),(1736,1110),(1722,1175),(1700,1215),(1655,1200),(1640,1130)])],255)      # cloud
X,Y=208,190; c=P[Y:Y+512,X:X+512]; mm=(m[Y:Y+512,X:X+512]>0).astype(np.float32)
so=ort.SessionOptions(); so.intra_op_num_threads=4; L=ort.InferenceSession(S+"bw/dl/m_lama/model.onnx",so,providers=["CPUExecutionProvider"]); n=[i.name for i in L.get_inputs()]
y=L.run(None,{n[0]:(c[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None],n[1]:mm[None,None]})[0][0].transpose(1,2,0)[...,::-1]; y=y*255 if y.max()<=2 else y
w=cv2.GaussianBlur(cv2.dilate(mm,np.ones((3,3))),(0,0),1.2)[...,None]; Q=P.copy(); Q[Y:Y+512,X:X+512]=(c*(1-w)+np.clip(y,0,255)*w).round().astype(np.uint8)
cv2.imwrite(S+"wan/mid.png",Q); z=lambda a:cv2.resize(a[300:570,250:650],None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC); cv2.imwrite(S+"wan/mid_look.jpg",np.hstack([z(P),z(Q)]),[1,92])
