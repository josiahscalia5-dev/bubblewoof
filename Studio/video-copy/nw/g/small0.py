# small0.py OUT k,k,k : the approved drawing code on its own small sheet, with him in the middle and without the game's coins: to check big.py against
import sys,os; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); sys.path.insert(0,os.getcwd()); args=sys.argv[:]; sys.argv=["x"]
def fix(t,*pairs):
    for a,b,n in pairs: assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
    return t
T1=fix(open("ride.py").read().split('if __name__=="__main__"')[0],("SP.add(kc+_r.randint(0,2),238+path(kc)[0]","SPX.add(kc+_r.randint(0,2),238+path(kc)[0]",1),("SP=Sparks(); _r","SP=Sparks(); SPX=Sparks(); SPB=Sparks(); _r",1),("SP.add(KH+_r.randint(-2,4),238","SPB.add(KH+_r.randint(-2,4),238",1),("COINS.append((kc,h))","pass",1))
T2=fix(open("ride2.py").read(),("""exec(open("ride.py").read().split('if __name__=="__main__"')[0])""","",1),("SP.add(kc+_r.randint(0,2),238+x","SPX.add(kc+_r.randint(0,2),238+x",1),("COINS3.append((kc,h))","pass",1),('if __name__=="__main__": print',"if 0: print",4))
exec(T1); _pA=path; path=lambda k:(0.,_pA(k)[1],0.); nogold1=nogold
ks=[int(v) for v in args[2].split(",") if v]; os.makedirs(args[1],exist_ok=True)
for k in [k for k in ks if k<206]: cv2.imwrite(f"{args[1]}/{k:03d}.png",np.clip(frame(k),0,255).round().astype(np.uint8))
if [k for k in ks if k>=206]:
    exec(T2); _pB=path; path=lambda k:(0.,_pB(k)[1],0.)
    for k in [k for k in ks if k>=206]: cv2.imwrite(f"{args[1]}/{k:03d}.png",np.clip(stamp(frame2(k)) if k>=KD else frame(k),0,255).round().astype(np.uint8))
