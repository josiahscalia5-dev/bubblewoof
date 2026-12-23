# clean.py : pictures of the ride without speed lines, sparkles, coins and marks, from the same recipe as the game's ride (g/big.py)
import sys,os; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); src=open("g/big.py").read(); cut=src.index('\nif __name__'); sys.argv=["g/big.py"]
exec(compile(src[:cut],"g/big.py","exec"))
streaks=lambda P,*a,**k:P; SP.draw=lambda P,*a,**k:P; stamp=lambda P,*a,**k:P
for k in [int(v) for v in os.environ["K"].split(",")]:
    m,c,a=layers(k); m=np.clip(m,0,255).round().astype(np.uint8); print(k,m.shape); cv2.imwrite(f"/tmp/claude-0/s/518830892029/scratchpad/v3/kling/c/{k:03d}.png",m[OY:OY+848,OX:OX+480]); a=np.clip(a*(255 if a.max()<=1.01 else 1),0,255).astype(np.uint8); cv2.imwrite(f"/tmp/claude-0/s/518830892029/scratchpad/v3/kling/c/{k:03d}a.png",a[OY:OY+848,OX:OX+480])
