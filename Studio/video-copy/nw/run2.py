# run2.py OUTDIR k,k,k | FROM TO [STEP]: draws pictures of the whole ride
import sys; args=sys.argv[:]; sys.argv=["x"]; exec(open("ride2.py").read())
def one(k):
    P=stamp(frame2(k)) if k>=KD else frame(k); cv2.imwrite(f"{args[1]}/{k:03d}.png",np.clip(P,0,255).round().astype(np.uint8)); return k
if __name__=="__main__":
    os.makedirs(args[1],exist_ok=True); cv2.setNumThreads(1); ks=[int(v) for v in args[2].split(",") if v] if "," in args[2] else list(range(int(args[2]),int(args[3]),int(args[4]) if len(args)>4 else 1))
    early=[k for k in ks if k<206]; ks=[k for k in ks if k>=206]        # the first half has its own rule for the film's coins: ride.py draws it itself (as in the video the owner saw)
    if early: import subprocess; subprocess.run([sys.executable,"ride.py",args[1],",".join(map(str,early))+","],check=True)
    if not ks: sys.exit()
    from multiprocessing import Pool
    src3(); srcbank(); blue(pic(100))
    with Pool(int(os.environ.get("P","4"))) as p: list(p.imap_unordered(one,ks,chunksize=max(1,min(4,len(ks)//12))))
