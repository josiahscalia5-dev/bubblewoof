# model.py : him as a real shape, once as he sits in the whirlpool (A, seen from the front) and once as in the ride (B, seen from behind)
# units: 1 = one video pixel of the whirlpool picture at his middle. y up from the water, +z the way he looks, +x his left hand side
import sys,os
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
F=700.
CA=dict(d=700.,h=282.,hy=330.,k=1.)                  # camera in front of him: distance, height, horizon line on the picture
CB=dict(d=700./.64,h=316/.64,hy=320.,k=.64)          # camera behind him
AZ,NV=160,48
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def project(P,c,back):
    """where a point is on the picture (video pixels) and how far away"""
    x,y,z=P[...,0],P[...,1],P[...,2]
    if back: x,z=-x,-z
    Z=c['d']-z
    return np.stack([240+F*x/Z,c['hy']+F*(c['h']-y)/Z,Z],-1)
az=np.linspace(-np.pi,np.pi,AZ+1)                    # 0 = his face
def body(pose):
    v=np.linspace(0,1,NV+1)
    if pose=='A': Y=np.array([-2,0,4,10,20,34,56,90,120,150,180,205,226,244,256]);R=np.array([0,30,44,62,80,98,112,121,121,117,110,101,88,62,0]);q=.93;sq=0
    else: Y=np.array([-2,0,6,16,32,56,84,110,134,160,185,205,222,234])*1.;R=np.array([0,70,102,118,129,133,131,126,120,111,96,75,46,0]);q=.90;sq=0
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(Y),np.diff(R)))]);s/=s[-1]
    y=np.interp(v,s,Y);r=np.interp(v,s,R)
    k=np.array([1,2,3,2,1.]);k/=k.sum();y=np.convolve(np.pad(y,2,mode='edge'),k,'valid');r=np.convolve(np.pad(r,2,mode='edge'),k,'valid')
    P=np.zeros((NV+1,AZ+1,3));P[...,0]=r[:,None]*np.sin(az);P[...,1]=y[:,None];P[...,2]=r[:,None]*q*np.cos(az);return P
def brimline(pose,a):
    """height of the hat's lower and upper edge, and its radius, all the way round"""
    c=np.cos(a);f=np.where(c>0,c,0)**1.6;b=np.where(c<0,-c,0)**1.6;s=np.sin(a)
    if pose=='A': lo=134+71*f+16*b+9*s;up=lo+54-9*f;r=126.-17*f-4*b
    else: lo=175+26*f+20*b+2*s;up=lo+50-2*b;r=115.-7*f
    return lo,up,r
def brim(pose):
    g=np.radians(np.linspace(-125,125,NV+1))[:,None];lo,up,r=brimline(pose,az);t=9. if pose=='A' else 7.
    m,h=(lo+up)/2,(up-lo)/2;f=np.where(np.cos(az)>0,np.cos(az),0)**1.6;lean=(np.sin(g)*h)/60*((9.+22*f) if pose=='A' else (7.+8*f))
    R=r-t+t*np.sign(np.cos(g))*np.abs(np.cos(g))**.6*1.-lean;Y=m+h*np.sign(np.sin(g))*np.abs(np.sin(g))**.75
    P=np.zeros((NV+1,AZ+1,3));P[...,0]=R*np.sin(az);P[...,1]=Y;P[...,2]=R*.95*np.cos(az);return P
def top(pose): return np.array([-9.,272.,-26.]) if pose=='A' else np.array([0.,280.,0.])
def crown(pose):
    v=np.linspace(0,1,NV+1)[:,None];lo,up,r=brimline(pose,az);a=top(pose);f=np.where(np.cos(az)>0,np.cos(az),0)**1.6;r=r-((10.+12*f) if pose=='A' else (9.+5*f));up=up-4
    b=v*np.pi/2;e=1.14 if pose=='A' else .98;cr=np.cos(b)**e;sr=np.sin(b)**(.93 if pose=='A' else .92)
    x0,z0=r*np.sin(az),r*.95*np.cos(az)
    P=np.zeros((NV+1,AZ+1,3));P[...,0]=a[0]*(1-cr)+x0*cr;P[...,2]=a[2]*(1-cr)+z0*cr;P[...,1]=up+(a[1]-up)*sr;return P
def ball(c,r,axes,n=24,m=40):
    t=np.linspace(0,np.pi,n+1)[:,None];p=np.linspace(-np.pi,np.pi,m+1)
    q=np.stack([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)*np.ones_like(p)],-1)*np.array(r)
    return q@np.array(axes)+np.array(c)
def unit(v): v=np.array(v,float);return v/np.linalg.norm(v)
def frame(n,up=(0,1,0)):
    """axes for something whose third axis points along n"""
    n=unit(n);x=np.cross(up,n);x=unit(x);y=np.cross(n,x);return [x,y,n]
PARTS=dict(body=body,brim=brim,crown=crown)
# arms and feet: middle, half sizes, which way the long side (arms) or the sole (feet) points. l = his left (+x), r = his right
def limb(name,pose):
    A=dict(arm_l=dict(c=(133,72,4),r=(24,24,39),n=(.52,-.84,.14)),arm_r=dict(c=(-136,62,4),r=(26,26,42),n=(-.60,-.79,.14)),
           foot_l=dict(c=(67,43,112),r=(34,27,26),n=(.12,-.71,.69)),foot_r=dict(c=(-47,41,114),r=(36.5,28.5,26),n=(-.06,-.73,.68)))
    B=dict(arm_l=dict(c=(131,136,-8),r=(29,28,48),n=(.985,-.17,.0)),arm_r=dict(c=(-131,136,-8),r=(29,28,48),n=(-.985,-.17,.0)),
           foot_l=dict(c=(112,75,-76),r=(32.5,43,25),n=(.36,.16,-.92),up=(.80,1,0)),foot_r=dict(c=(-112,75,-76),r=(32.5,43,25),n=(-.36,.16,-.92),up=(-.80,1,0)))
    return (A if pose=='A' else B)[name]
def limbmesh(name,pose):
    L=limb(name,pose);return ball(L['c'],L['r'],frame(L['n'],L.get('up',(0,1,0))),NV,AZ)
POM=dict(A=dict(c=(-19,262,-30),r=60.),B=dict(c=(0,304,-4),r=69.))
def lines(im,P,c,back,col,step=8):
    q=project(P,c,back);k=im.shape[1]/480
    d=np.linalg.norm(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)),axis=-1)
    for i in range(0,q.shape[0],step):
        cv2.polylines(im,[np.round(q[i,:,:2]*k).astype(np.int32)],False,col,1,cv2.LINE_AA)
    for j in range(0,q.shape[1],step): cv2.polylines(im,[np.round(q[:,j,:2]*k).astype(np.int32)],False,col,1,cv2.LINE_AA)
if __name__=='__main__':
    a=cv2.imread('up/152.png');b=cv2.imread(S+'/r2/up/000.png')
    for im,pose,c,bk in ((a,'A',CA,False),(b,'B',CB,True)):
        for n,col in (('body',(255,255,255)),('crown',(0,255,255)),('brim',(0,255,0))): lines(im,PARTS[n](pose),c,bk,col)
        for n in ('arm_l','arm_r','foot_l','foot_r'): lines(im,limbmesh(n,pose),c,bk,(255,120,60))
        q=project(np.array(POM[pose]['c'],float),c,bk);k=im.shape[1]/480;cv2.circle(im,(int(q[0]*k),int(q[1]*k)),int(POM[pose]['r']*F/q[2]*k),(255,0,255),2,cv2.LINE_AA)
    cv2.imwrite('fit.jpg',np.hstack([a[600:1480,120:1000],cv2.resize(b[880:1470,240:830],(880,880))]),[1,90])
