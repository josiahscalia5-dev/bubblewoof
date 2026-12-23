# tones.py A B ... : the main colours of the wall and of the water in a picture (0..255), with their share
import sys,numpy as np,cv2
cv2.setNumThreads(2)
for f in sys.argv[1:]:
    a=cv2.imread(f)[:,:,::-1];h,w=a.shape[:2];a=cv2.resize(a,(200,int(200*h/w)),interpolation=cv2.INTER_AREA);h=a.shape[0]
    print(f)
    for n,(p,q,l,r) in {'wall ':(.02,.30,0,1),'water':(.55,.98,0,1),'far  ':(.24,.34,.35,.65)}.items():
        b=a[int(p*h):int(q*h),int(l*200):int(r*200)].reshape(-1,3).astype(np.float32)
        lab=cv2.cvtColor((b/255).reshape(-1,1,3),cv2.COLOR_RGB2LAB).reshape(-1,3)
        _,k,_=cv2.kmeans(lab,7,None,(3,40,.1),3,cv2.KMEANS_PP_CENTERS)
        o=sorted([(np.mean(k==i),b[k.ravel()==i].mean(0)) for i in range(7)],key=lambda t:-t[0])
        print('  ',n,'  '.join('%2d%% %3d,%3d,%3d'%(100*s,*c) for s,c in o))
