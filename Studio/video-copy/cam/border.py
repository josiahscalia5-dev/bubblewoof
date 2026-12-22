# border.py : how the whirlpool's camera-move pictures move at their four borders, from one picture to the next and back -> border.npz
#  each border: a smooth line of (dx,dy) along it. fwd[f] = where a place of picture f is in picture f+1; back[f] = where a place of picture f was in picture f-1
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
from cl import *
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0)
G0,G1=153,212
def gray(g): return cv2.cvtColor(cv2.imread(f'n/{g}.png'),cv2.COLOR_BGR2GRAY)
def mask(g):
    m=cv2.dilate((him(g)>.2).astype(np.uint8),np.ones((25,25)));m[790:]=np.where(np.arange(480)[None]>300,1,m[790:]);m[:64,:70]=1;return m<1
def fit(x,v,w,deg):
    """a smooth line through noisy numbers: polynomial, outliers lose their weight"""
    u=(x-x.mean())/(np.ptp(x)/2);A=np.vander(u,deg+1);c=np.zeros(deg+1);k=w.copy()
    for _ in range(12):
        W_=np.sqrt(k)[:,None];c=np.linalg.lstsq(A*W_,v*W_[:,0],rcond=None)[0];r=np.abs(v-A@c);s=np.median(r[w>0])*1.5+.4;k=w/(1+(r/s)**2)
    return A@c
def lines(a,b,ma):
    u=D.calc(a,b,None);o={};xs=np.arange(480.);ys=np.arange(848.)
    def med(P,M,ax):                                          # median across the band, only trusted places
        q=np.where(M[...,None],P,np.nan);n=M.sum(ax);v=np.nan_to_num(np.nanmedian(q,axis=ax));return v,(n>3).astype(float)
    for k,band,deg in (('top',np.s_[4:60,:],3),('bot',np.s_[770:846,:],2)):
        v,w=med(u[band],ma[band],0);o[k]=np.stack([fit(xs,v[:,i],w,deg) for i in(0,1)],-1)
    for k,band in (('left',np.s_[:,2:50]),('right',np.s_[:,430:478])):
        v,w=med(u[band],ma[band],1);r=[]
        for i in (0,1):                                       # along the side the wall and the water move differently: only smoothed
            s=v[:,i]*w;n=w.copy();q=np.array([np.median(v[max(0,j-14):j+15,i][w[max(0,j-14):j+15]>0]) if (w[max(0,j-14):j+15]>0).any() else 0 for j in range(0,848,8)]);r.append(cv2.GaussianBlur(np.interp(ys,np.arange(0,848,8),q)[None,:],(0,0),sigmaX=10,sigmaY=.1)[0])
        o[k]=np.stack(r,-1)
    return o
if __name__=='__main__':
    import warnings;warnings.filterwarnings('ignore')
    P=[gray(g) for g in range(G0,G1+1)];M=[mask(g) for g in range(G0,G1+1)];out={}
    for i,g in enumerate(range(G0,G1+1)):
        for nm,j in (('fwd',i+1),('back',i-1)):
            if 0<=j<len(P):
                for k,v in lines(P[i],P[j],M[i]).items(): out[f'{nm}_{k}_{g}']=v.astype(np.float32)
    np.savez('border.npz',**out);np.set_printoptions(suppress=True,precision=1,linewidth=190)
    for g in range(154,208,6): print(g,'top dx',out[f'back_top_{g}'][::96,0],'dy',out[f'back_top_{g}'][::96,1],'| bot dx',out[f'back_bot_{g}'][::96,0],'dy',out[f'back_bot_{g}'][::96,1],'| right dx',out[f'fwd_right_{g}'][::140,0])
