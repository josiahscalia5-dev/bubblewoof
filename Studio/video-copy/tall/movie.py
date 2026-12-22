# movie.py [part parts] : the three opening films as single jpg pictures for the test stage (it cannot open phone videos) -> movie/landing, whirlpool, turn/0001.jpg ...
import sys,os;S='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,S+'pylib')
import cv2
T=S+'tall/turnpics'
if not os.path.isdir(T):os.makedirs(T);os.system('ffmpeg -nostdin -v error -i /home/user/bubblewoof/Game/web/art/turn.mp4 -start_number 0 '+T+'/%04d.png')
p,q=map(int,sys.argv[1:3]) if len(sys.argv)>2 else (0,1);M=S+'tall/movie/';J=[('landing',n,S+f'tall/film/{n:04d}.png') for n in range(1,229)]+[('whirlpool',n-228,S+f'tall/film/{n:04d}.png') for n in range(229,399)]+[('turn',n+1,S+f'tall/turnpics/{n:04d}.png') for n in range(len(os.listdir(S+'tall/turnpics')))]
for name in ('landing','whirlpool','turn'):os.makedirs(M+name,exist_ok=True)
for name,n,f in J[p::q]:
    o=M+f'{name}/{n:04d}.jpg'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):continue
    cv2.imwrite(o,cv2.imread(f),[1,92])
