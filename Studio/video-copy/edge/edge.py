# edge.py job|look|join : repairs two spots at the outer edges of the first room (seen only when he steers far to one side), painted by the film painter vace/
#   L: left edge, pictures 31..59 (the glass tube goes out of the picture, the golden cloud of the button)      R: right edge, pictures 80..120 (the big lamp arch)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
R1=D+'bw/r1/';K=1.5;Y0,Y1=-104,696
P=dict(L=dict(x0=-48,a=31,b=59,un=(-48,0),full=(33,57),use=(33,34,49,54)),R=dict(x0=352,a=80,b=132,un=(480,528),full=(81,128),use=(80,82,125,129)))      # the painter works in groups of four pictures (a+1..a+4 ...): known and unknown must not meet inside a group. use = where the new edge fades in and out
P['S']=dict(x0=352,a=104,b=132,un=(480,528),full=(109,128))      # the end of R once more: goes on from R's pictures 104..108
def pic(f,x0,d='ext'):
    a=cv2.imread(R1+f'{d}/{f:03d}.png')[round((Y0+104)*K):round((Y1+104)*K),round((x0+48)*K):round((x0+48+176)*K)];return cv2.resize(a,(176,Y1-Y0),interpolation=cv2.INTER_AREA)
if sys.argv[1]=='job':
    for k in sys.argv[2]:
        p=P[k];V=[];M=[]
        for f in range(p['a'],p['b']+1):
            c=pic(f,p['x0']);m=np.zeros(c.shape[:2],np.uint8)
            if p['full'][0]<=f<=p['full'][1]:m[:,max(p['un'][0]-p['x0']-(4 if k!='L' else 0),0):p['un'][1]-p['x0']+(4 if k=='L' else 0)]=255
            if k=='S' and f<=108:c[:,480-p['x0']-4:]=take('edge_R',5)[f-80][:,480-p['x0']-4:]
            V.append(c);M.append(m)
        job('edge_'+k,V,M,'world');q=J+f'edge_{k}.job';t=os.path.getmtime(q)-1800;os.utime(q,(t,t));print(k,len(V),V[0].shape)
if sys.argv[1]=='look':
    k=sys.argv[2];p=P[k];r=take('edge_'+k,5);R=[]
    for f in map(int,sys.argv[4:]):
        a=pic(f,p['x0']);b=r[f-p['a']];n=np.vstack([a,b]) if 0 else np.hstack([a,b]);n=np.ascontiguousarray(n);cv2.putText(n,str(f),(4,22),0,.7,(255,255,255),2);R.append(n);R.append(np.zeros((n.shape[0],6,3),np.uint8))
    cv2.imwrite(sys.argv[3],np.hstack(R),[1,90])
ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)
def sharp(a,s=.55,r=1.1):return np.clip(a+s*(a-cv2.GaussianBlur(a,(0,0),r)),0,255)
if sys.argv[1]=='join':                            # the painted edge goes into r1/ext (864 x 1680) and into the clean world r1/cw (576 x 716, y 300..1016); the old pictures are kept in old/
    import shutil
    os.makedirs('old',exist_ok=True)
    for k in sys.argv[2]:
        p=P[k];r=take('edge_'+k,5).astype(np.float32);left=k=='L'
        if k=='R':r=np.concatenate([r[:29],take('edge_S',5).astype(np.float32)[5:]])
        for f in range(p['full'][0],p['full'][1]+1):
            u=p['use'];tw=float(min(ss(u[0]-.01,u[1],f) if f<u[1] else 1,1-ss(u[2],u[3],f)));print(f,round(tw,2),end=' ')
            for d,n in (('ext',f'{f:03d}.png'),('cw',f'{f:03d}.png')):
                q=f'old/{d}_{n}'
                if not os.path.exists(q):shutil.copy(R1+f'{d}/{n}',q)
            E=cv2.imread(f'old/ext_{f:03d}.png').astype(np.float32);c=r[f-p['a']]
            o=cv2.resize(E[round((Y0+104)*K):round((Y1+104)*K),round((p['x0']+48)*K):round((p['x0']+48+176)*K)],(176,Y1-Y0),interpolation=cv2.INTER_AREA)
            e=(0-p['x0']) if left else (480-p['x0'])                                        # column of the seam
            s=slice(e+1,e+9) if left else slice(e-9,e-1);d0=(o[:,s]-c[:,s]).mean(1);d0=cv2.GaussianBlur(np.clip(d0,-30,30)[:,None,:],(1,0),sigmaX=.01,sigmaY=14)      # what is brighter or darker at the seam fades out over the strip
            x=np.arange(176);h=np.clip((e-x) if left else (x-e+1),0,None).astype(np.float32);c=c+d0*np.exp(-h/40.)[None,:,None]
            w=ss(-1.5,3.5,h if 1 else h)*0+np.clip((((e+4)-x) if left else (x-(e-5)))/7.,0,1);w=(w*w*(3-2*w))[None,:]*np.clip((Y1-np.arange(Y0,Y1))/28.,0,1)[:,None];w=(w*tw).astype(np.float32)
            H,Wd=round((Y1-Y0)*K),round(176*K);C=sharp(cv2.resize(c,(Wd,H),interpolation=cv2.INTER_CUBIC));w2=cv2.resize(w,(Wd,H),interpolation=cv2.INTER_LINEAR)[...,None]
            ys=slice(round((Y0+104)*K),round((Y0+104)*K)+H);xs=slice(round((p['x0']+48)*K),round((p['x0']+48)*K)+Wd);N=E.copy();N[ys,xs]=N[ys,xs]*(1-w2)+C*w2;cv2.imwrite(R1+f'ext/{f:03d}.png',np.clip(N+.5,0,255).astype(np.uint8))
            P0=cv2.imread(f'old/cw_{f:03d}.png').astype(np.float32);E1=cv2.resize(E,(576,1120),interpolation=cv2.INTER_AREA)[404:1120];N1=cv2.resize(N,(576,1120),interpolation=cv2.INTER_AREA)[404:1120]
            g=cv2.GaussianBlur((np.abs(P0-E1).max(-1)<34).astype(np.float32),(0,0),2);g=np.clip(g*2-.8,0,1);ch=np.zeros((1120,576),np.float32);ch[Y0+104:Y1+104,p['x0']+48:p['x0']+48+176]=w;g=(g*ch[404:1120]*np.clip((590-np.arange(300,1016))/24.,0,1)[:,None])[...,None].astype(np.float32);cv2.imwrite(R1+f'cw/{f:03d}.png',np.clip(P0*(1-g)+N1*g+.5,0,255).astype(np.uint8))
        print(k,'joined')
if sys.argv[1]=='see':                             # see out.jpg L|R pictures... : the finished outer edge, with the clean world below
    k=sys.argv[3];x0=-48 if k=='L' else 368;R=[]
    for f in map(int,sys.argv[4:]):
        a=cv2.imread(R1+f'ext/{f:03d}.png')[0:1290,round((x0+48)*K):round((x0+48+160)*K)];b=cv2.imread(R1+f'cw/{f:03d}.png')[0:396,x0+48:x0+48+160];b=cv2.resize(b,(240,594),interpolation=cv2.INTER_CUBIC);n=np.vstack([a,b]);cv2.putText(n,str(f),(6,34),0,1,(255,255,255),2);R.append(n)
    cv2.imwrite(sys.argv[2],cv2.resize(np.hstack(R),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,90])
