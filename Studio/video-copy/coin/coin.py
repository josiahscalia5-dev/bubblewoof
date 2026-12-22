# coin.py : the small gold button of the game, seen from the front, made from the crisp big gold button of the owner's own first room (picture 16, button A)
# -> coin.png (1024x1024 with see-through outside), check.jpg. The old one was a soft piece of the laundry room's video.
import sys;S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,S+'pylib')
import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2;o.log_severity_level=3;s=ort.InferenceSession(S+'dl/m_general/model.onnx',o,providers=['CPUExecutionProvider']);i=s.get_inputs()[0]
f=16;B=np.load(S+'r1/btnfit.npy');q=B[(B[:,0]==0)&(B[:,1]==f)][0];cx,cy=(q[2]+48)*1.5,(q[3]+104)*1.5
a=cv2.imread(S+f'r1/ext/{f:03d}.png');h=128;x0,y0=round(cx-h),round(cy-h);c=a[y0:y0+2*h,x0:x0+2*h]
r=s.run(None,{i.name:(c[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1].clip(0,1);print(r.shape)
cv2.imwrite('up.png',(r*255).astype(np.uint8))
