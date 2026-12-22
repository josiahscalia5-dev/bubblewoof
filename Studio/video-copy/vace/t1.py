import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
a,z=int(sys.argv[1]),int(sys.argv[2]);H=int(sys.argv[3]);name=sys.argv[4];opt=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
top=cv2.imread(D+'sd/t/top.png');V=[];M=[]
for i,n in enumerate(range(a,z+1)):
    c,m=canvas(n)
    if i<5 and a<44:c[:TOP]=top[:TOP];m[:TOP]=0
    V.append(c[:H]);M.append(m[:H])
print(len(V),V[0].shape);t=time.time();job(name,V,M,opt.pop('words','top'),**opt);o=take(name);print('%.0fs'%(time.time()-t));np.save(D+f'vace/{name}.npy',o)
r=opt.get('rows') or [0,H]
R=[]
for i in list(range(0,len(V),max(1,len(V)//11)))[:12]:
    v=V[i].copy();v[M[i]>127]=(90,90,90);w=v.copy();w[r[0]:r[1]]=o[i];R.append(np.vstack([v,w]))
cv2.imwrite(D+f'vace/{name}.jpg',np.hstack(R),[1,86])
