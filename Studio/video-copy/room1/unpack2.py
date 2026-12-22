# unpack2.py part parts [first last] : Room 1's working pictures back from the finished film (un/NNN.png = the packed pictures of Game/web/art/tunnel.mp4, 12..330):
#   ext/NNN.png   the tall picture (864x1680). Inside the owner's film: the sharpened picture itself (up/, rl.frame), so nothing is coded twice; what was repaired there (near the border and at the lower end: ZONE)
#                 and what lies outside comes from the film file.   again: only that repair once more, on the files that are there
#   cw/NNN.png, cw/NNN_m.png  the world without him and its two masks
# needs up/ and matte/ (stock r1-up, r1-matte). un/: ffmpeg -i tunnel.mp4 -vf "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp" -fps_mode passthrough -pix_fmt rgb24 -start_number 12 un/%03d.png
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from rl import *
os.makedirs('ext',exist_ok=True);os.makedirs('cw',exist_ok=True)
x,y=grid();IN=(x>0)&(x<W)&(y>0)&(y<H);DO=cv2.distanceTransform(IN.astype(np.uint8),cv2.DIST_L2,5)/K;IK=ss(6,14,DO)[...,None]
def outer(o):
    """the tall picture as the film file has it"""
    E=np.zeros((CH,CW,3),np.float32);m=round(MT*K);E[m:m+1272]=cv2.transpose(o[0:864,0:1272]);up=lambda r,h:cv2.resize(r.astype(np.float32),(CW,h),interpolation=cv2.INTER_CUBIC)
    t=up(o[880:992,600:1176],168);E[:m]=t[:m];l=up(o[880:1056,8:584],264);E[m+1272:]=l[12:];return E/255.
ZONE=((DO<30)|(y>770)).astype(np.float32)
def both(I,E):
    d=np.abs(lp(E,2.)-lp(I,2.)).max(-1)*IN*ZONE;m=cv2.dilate((d>.045).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype(np.float32);w=(1-lp(m,4.))[...,None]*IK;return I*w+E*(1-w)
if __name__=='__main__':
    again='again' in sys.argv and not sys.argv.remove('again');a,b=int(sys.argv[1]),int(sys.argv[2]);lo,hi=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (12,331)
    for f in range(lo,hi):
        if f%b!=a:continue
        o=cv2.imread(f'un/{f:03d}.png');E=outer(o);I=np.zeros((CH,CW,3),np.float32)
        if again:save(f'ext/{f:03d}.png',both(cv2.imread(f'ext/{f:03d}.png').astype(np.float32)/255,E));continue
        I[round(MT*K):round(MT*K)+1272,round(MX*K):round(MX*K)+720]=frame(f)
        d=np.abs(E-I)[round((MT+20)*K):round((MT+H-20)*K),round((MX+20)*K):round((MX+W-20)*K)];
        if f%40==0:print(f,'film file against the sharpened picture: mean %.2f, 99.9%% %.1f, biggest %.0f of 255'%(d.mean()*255,np.percentile(d,99.9)*255,d.max()*255),flush=True)
        save(f'ext/{f:03d}.png',both(I,E))
        c=cv2.resize(o[8:654,1288:1808].astype(np.float32)/255,(576,716),interpolation=cv2.INTER_CUBIC);save(f'cw/{f:03d}.png',c)
        q=lambda v:cv2.resize(v.astype(np.float32)/255,(576,716),interpolation=cv2.INTER_LINEAR);save(f'cw/{f:03d}_m.png',np.dstack([q(o[662:841,1704:1848,1]),q(o[849:1028,1704:1848,1]),np.zeros((716,576),np.float32)]))
