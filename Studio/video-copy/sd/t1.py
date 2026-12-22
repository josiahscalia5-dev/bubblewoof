import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/sd')
from fill import *
t=time.time();f=Fill(2);print('loaded',round(time.time()-t,1),flush=True)
a=cv2.imread('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/look/g001.png')   # 480x848
o=np.zeros((104+848+168,480,3),np.uint8);o[104:952]=a
TOP='cozy laundry room, wooden wall, hanging green plant, warm golden light, 3d animated movie, detailed, soft depth of field'
BOT='wicker basket standing on a warm wooden floor, sunlight, 3d animated movie, detailed'
os.makedirs(D+'/t',exist_ok=True)
for y0,m,pr,nm in ((0,slice(0,104),TOP,'top'),(1120-512,slice(512-168,512),BOT,'bot')):
    t=time.time();q=cv2.copyMakeBorder(o[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101);k=np.zeros((512,512),np.uint8);k[m]=255
    q[k>0]=cv2.resize(q[(k>0)[:,0].argmin() if m.start==0 else m.start-1][None],(512,1))[0].mean(0)
    r=f(q,k,pr,seed=1);print(nm,round(time.time()-t,1),'s',flush=True);cv2.imwrite(D+f'/t/{nm}.png',r[:,16:-16])
