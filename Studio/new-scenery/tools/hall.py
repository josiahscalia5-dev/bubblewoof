# hall.py wash|rinse|spin out.png : one and the same drum for all three worlds, drawn exactly (machine.py) in the camera of the owner's World 2 (far point in the middle, 37.7 % from the top); only light and colour change. The water path is always in the same place
import sys;exec(open('/tmp/claude-0/s/518830892029/scratchpad/scene/lay_a.py').read().split("if __name__=='__main__':")[0]);sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/machine')
import machine as M
K=dict(wash=dict(d=(70,58,60),m=(172,150,146),l=(250,240,238),w=(150,215,255),h=(52,38,36),g=(190,220,255),f=(214,205,200)),
 rinse=dict(d=(120,66,12),m=(206,150,62),l=(255,244,205),w=(225,250,255),h=(92,44,6),g=(255,252,225),f=(235,200,110)),
 spin=dict(d=(62,20,18),m=(150,66,62),l=(240,160,175),w=(255,225,235),h=(255,252,248),g=(255,240,250),f=(150,70,90)))
VX,VY=.5,.372
def hall(kind,turn=.26):
    M.STEEL['now']=K[kind];L=[(a,1.3+.9*i,.34,.8) for i,a in enumerate((1.25,2.2,.75,1.75))] if kind!='spin' else []
    return M.drum(540,960,VX,VY,.70,.20,'now',turn=turn,lamps=L,N=36,hole=.17,seam=1.25,band=.66,paddles=(),fog=7.5)
if __name__=='__main__':
    import time;t=time.time();r=[hall(k)[0] for k in('wash','rinse','spin')];cv2.imwrite(S+'look/hall.jpg',np.hstack(r).astype(np.uint8),[1,92]);print('%.0f s'%(time.time()-t))
