# tiles.py : single pictures out of the small sheets of the owner's older films (Studio/guides), four times larger with the free model of the project
import numpy as np,cv2,onnxruntime as ort
cv2.setNumThreads(1);O='/tmp/claude-0/s/248242175845/scratchpad/paint/journey/';R='/home/user/bubblewoof/'
o=ort.SessionOptions();o.intra_op_num_threads=1;o.log_severity_level=3
s=ort.InferenceSession(R+'Studio/video-copy/models/general/model.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
def up(a):
    p=cv2.copyMakeBorder(a,8,8,8,8,cv2.BORDER_REFLECT);v=s.run(None,{n:(p[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1];return (v[32:-32,32:-32]*255).clip(0,255).astype(np.uint8)
for f,L in (('spin',(3,4,5,6,8,9,11,12)),('done',(7,8,9,11,12,13))):
    a=cv2.imread(R+'Studio/guides/'+f+'.jpg');H=a.shape[0]/3
    for i in L:
        r,c=divmod(i,5);t=a[int(round(r*H))+2:int(round((r+1)*H))-2,c*144+1:(c+1)*144-1];v=up(t);cv2.imwrite(O+f'{f}{i:02d}.png',v)
print(v.shape)
