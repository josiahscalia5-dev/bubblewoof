# rest.py folder : how far is the game from the owner's video when nobody steers, picture by picture (0..255)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
d=sys.argv[1];r=[]
for f in range(361):
    p=f'{d}/{f:03d}.png'
    if not os.path.exists(p): continue
    g=cv2.imread(p).astype(np.float32);o=cv2.imread(f'n/{f:03d}.png').astype(np.float32)
    top=.3725*(1040-848)
    M=np.float32([[1,0,0],[0,1,top]])
    g=cv2.warpAffine(g,M,(480,848),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
    e=np.abs(g-o)[8:-8,4:-4];b=np.abs(cv2.GaussianBlur(g,(0,0),1.6)-cv2.GaussianBlur(o,(0,0),1.6))[8:-8,4:-4]
    s=np.mean((g-o)[8:-8,4:-4],axis=(0,1));r.append((f,e.mean(),b.mean(),np.percentile(b,99),*s))
r=np.array(r);print('pictures',len(r),'mean difference %.2f of 255 (%.2f%%), without the fine grain %.2f (%.2f%%), 99%% of places under %.1f'%(r[:,1].mean(),r[:,1].mean()/2.55,r[:,2].mean(),r[:,2].mean()/2.55,r[:,3].mean()))
print('colour shift b g r',r[:,4:].mean(0).round(2));w=r[np.argsort(-r[:,2])[:8]];print('worst',[(int(a[0]),round(a[1],2),round(a[2],2)) for a in w]);np.save(d+'.npy',r)
