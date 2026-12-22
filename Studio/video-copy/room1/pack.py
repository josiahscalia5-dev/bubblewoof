# pack.py out.mp4 first last [numbers] : Room 1, all layers of the room side by side in one video file, with its numbers and its own sound inside
#   first = the video's picture this file begins with (12: the pictures 0..11 are the end of the camera's way round him, see cam/), last = 331
import sys,json,subprocess
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from rl import *
from flow import C,PW as POW,HZ
PW,PH=1920,1088
def hm(f): return cv2.imread(f'mat/{f:03d}.png',0)
def box():
    """the smallest frame that always holds all of him (video pixels)"""
    if os.path.exists('box.npy'): return [float(v) for v in np.load('box.npy')]
    u=np.zeros((512,512),np.uint8)
    for f in range(331): u=np.maximum(u,cv2.threshold(hm(f),6,255,0)[1])
    y,x=np.nonzero(u);k=320/512.;b=[HX+x.min()*k-3,HY+y.min()*k-3,HX+(x.max()+1)*k+3,HY+(y.max()+1)*k+3];b=[float(np.floor(b[0])),float(np.floor(b[1])),float(np.ceil(b[2])),float(np.ceil(b[3]))]
    np.save('box.npy',[b[0],b[1],b[2]-b[0],b[3]-b[1]]);return [b[0],b[1],b[2]-b[0],b[3]-b[1]]
BOX=box()
# name: x, y, w, h in the packed picture
R=dict(main=(0,0,1272,864),low=(8,880,576,176),top=(600,880,576,112),clean=(1288,8,520,646),him=(1288,662,405,418),mask=(1704,662,144,179),slide=(1704,849,144,179))
def put(o,name,a,pad=8):
    x,y,w,h=R[name];assert a.shape[:2]==(h,w),(name,a.shape)
    x0,y0,x1,y1=max(x-pad,0),max(y-pad,0),min(x+w+pad,PW),min(y+h+pad,PH)
    o[y0:y1,x0:x1]=cv2.copyMakeBorder(a,y-y0,y1-y-h,x-x0,x1-x-w,cv2.BORDER_REPLICATE)[:y1-y0,:x1-x0]
g3=lambda a:cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
def picture(f):
    o=np.zeros((PH,PW,3),np.uint8);E=cv2.imread(f'ext/{f:03d}.png');k=K
    put(o,'low',cv2.resize(E[round((840+MT)*k):round((1016+MT)*k)],(576,176),interpolation=cv2.INTER_AREA))
    put(o,'top',cv2.resize(E[0:round(112*k)],(576,112),interpolation=cv2.INTER_AREA))
    put(o,'main',cv2.transpose(E[round(MT*k):round((848+MT)*k)]))
    put(o,'clean',cv2.resize(cv2.imread(f'cw/{f:03d}.png'),(520,646),interpolation=cv2.INTER_AREA))
    m=cv2.imread(f'cw/{f:03d}_m.png')
    put(o,'mask',g3(cv2.resize(m[...,0],(144,179),interpolation=cv2.INTER_AREA)));put(o,'slide',g3(cv2.resize(m[...,1],(144,179),interpolation=cv2.INTER_AREA)))
    w,h=R['him'][2:];y,x=np.mgrid[0:h,0:w].astype(np.float32);x=(x+.5)/w*BOX[2]+BOX[0];y=(y+.5)/h*BOX[3]+BOX[1];s=512/320.
    a=cv2.GaussianBlur(hm(f),(0,0),.45);a=cv2.remap(a,((x-HX)*s-.5).astype(np.float32),((y-HY)*s-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);put(o,'him',g3(a))
    return number(o,f)
def number(o,f):
    """the picture's own number, as black and white squares the game reads"""
    bits=[(f>>i)&1 for i in range(9)];bits.append(sum(bits)&1)
    o[1036:1064,1696:1872]=0
    for i,b in enumerate(bits): o[1040:1056,1704+16*i:1720+16*i]=255*b
    return o
def info(plan,a=0,b=331):
    """the room's numbers. w: how fast the water runs away behind him (the pictures since it passed him, at 200 pixels behind him), in millionths"""
    s=np.load('seat.npy');l=np.load('lean.npy');I=lambda a,m=1:[int(round(float(v)*m)) for v in a];rs=s[:,1]-HZ
    past=(rs**(1-POW)-(rs+200)**(1-POW))/((POW-1)*C);w=np.clip((1/303.-1/503.)/past,1.55e-4,6e-4)
    n=b-a;s,l,w=s[a:b],l[a:b],w[a:b]                      # everything counts from the file's own first picture
    giants=[[round(g[0]-a,2)]+list(g[1:]) for g in plan['giants']];rings=[[round(r[0]-a,2)]+list(r[1:]) if isinstance(r,list) else round(r-a,2) for r in plan['rings']]
    def way(q):                                              # a button's way: [its first picture, five numbers per picture]
        k=max(a-q[0],0);return [q[0]+k-a,q[1][5*k:]]
    buttons=[[round(q[0]-a/24,4),q[1],q[2]]+([way(q[3])] if len(q)>3 else []) for q in plan['buttons']]
    flash=plan.get('flash');flash=dict([('from',flash['from']-a),('at',flash['at'])]) if flash else None
    return dict(v=1,frames=n,fps=24,flash=flash,solid=[[round(v-a,2) for v in q] for q in plan.get('solid',[])],limit=plan['limit'],next=plan['next']-a,far=plan['far'],wake=plan['wake'],mirror=plan['mirror'],fade=[30,42],grow=1.12,flow=[1.105,-.4],box=[round(v,2) for v in BOX],
        pose=dict(x=I(s[:,0],10),y=I(s[:,1],10),lean=I(l,1000),ax=[0]*n,ay=[1000]*n,ex=[240]*n,ey=[283]*n,w=I(w,1e6)),giants=giants,rings=rings,buttons=buttons)
if __name__=='__main__':
    sys.path.append('/tmp/claude-0/s/518830892029/scratchpad/suds');import foes
    out=sys.argv[1];a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,331)
    head='BWROOM'+json.dumps(foes.add(info(json.load(open('plan.json')),a,b),'r1'),separators=(',',':'))+'BWROOM';open(out+'.meta.txt','w').write(';FFMETADATA1\ncomment='+head.replace('\\','\\\\').replace('=','\\=').replace(';','\\;').replace('#','\\#')+'\n')
    web=out.endswith('.webm')
    if len(sys.argv)>4 and sys.argv[4]=='numbers':        # only new numbers for a file that is there already
        t=out.replace('.','.old.',1) if '/' not in out else os.path.join(os.path.dirname(out),'old.'+os.path.basename(out))
        os.replace(out,t);sys.exit(subprocess.call(['ffmpeg','-v','error','-y','-i',t,'-i',out+'.meta.txt','-map','0','-map_metadata','1','-c','copy','-movflags','+faststart',out]))
    code=['-c:v','libvpx-vp9','-crf','17','-b:v','0','-row-mt','1','-cpu-used','4','-deadline','good','-g','48','-c:a','libopus','-b:a','160k'] if web else ['-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','17'),'-profile:v','high','-level','4.0','-g','48','-bf','2','-maxrate','18M','-bufsize','18M','-c:a','copy','-movflags','+faststart']
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{PW}x{PH}','-r','24','-i','-','-ss',str(a/24),'-i',os.environ['ROOM_VIDEO'],'-i',out+'.meta.txt','-map','0:v','-map','1:a','-map_metadata','2',
        '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','24','-t',f'{(b-a)/24:.6f}']+code+[out],stdin=subprocess.PIPE)
    ready=lambda f: cv2.imread(f'pics/{f:03d}.png') if os.path.exists(f'pics/{f:03d}.png') else picture(f)
    for f in range(a,b): p.stdin.write(number(ready(f),f-a).tobytes())
    p.stdin.close();sys.exit(p.wait())
