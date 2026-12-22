# still.py : two still pictures for the game, after topwall.py and comp.py: art/sits.webp = the first picture of the turn (shown while its file opens),
#  art/wall.webp = the wall above the film while he sits in the water (places x -6..486, y -150..6 of picture 154; the last 5 go over softly into the film)
import sys;sys.argv=['x','no'];sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
exec(open("/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam/topwall.py").read().split("if __name__=='__main__' and sys.argv[1]=='pieces'")[0])
G='/home/user/bubblewoof/Game/web/art/';cv2.imwrite(G+'sits.webp',cv2.imread(S+'/cam/out/154.png'),[cv2.IMWRITE_WEBP_QUALITY,86])
P=np.load(S+'/cam/wall/154.npz')['o'].astype(np.float32)/65535;yy,xx=np.mgrid[0:234,0:738].astype(np.float32);xx=(xx+.5)/K-6;yy=(yy+.5)/K-150;o=tex(P,xx,yy,X0,Y0)
n=cv2.resize(nat(154),(720,1272),interpolation=cv2.INTER_CUBIC)[4:90];q=tex(P,*[v.astype(np.float32) for v in np.meshgrid((np.arange(720)+.5)/K,(np.arange(4,90)+.5)/K)],X0,Y0)
hp=lambda a:a-lp(a,2.);r=float(np.sqrt((hp(n[:,100:])**2).mean()/(hp(q[:,100:])**2).mean()));o=o-hp(o)*(1-min(r,1.))                 # as crisp as the film below it
a=1-ss(0,5,yy);cv2.imwrite(G+'wall.webp',(np.dstack([o.clip(0,1),a])*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92]);print('sits.webp, wall.webp',[os.path.getsize(G+f) for f in ('sits.webp','wall.webp')],'crispness',round(r,2))
