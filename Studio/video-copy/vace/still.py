# still.py job|look : the strip below the girl's video while the camera stands still (pictures 1..45), painted by the film painter from pictures 33..41, three tries -> still.jpg; the chosen one becomes strip/still_low.png
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
if sys.argv[1]=='job':
    for s in map(int,sys.argv[2:]):
        V=[];M=[]
        for n in range(33,42):c,m=canvas(n);V.append(c[752:1120]);M.append(m[752:1120])
        job(f'still{s}',V,M,'bottom',seed=s,rows=[128,368]);p=J+f'still{s}.job';os.utime(p,(1000+s,1000+s))
if sys.argv[1]=='look':
    R=[]
    for s in map(int,sys.argv[2:]):
        o=take(f'still{s}',5);R.append(np.vstack([np.hstack([o[1][20:],o[8][20:]])]))
    cv2.imwrite('still.jpg',np.vstack(R),[1,92])
