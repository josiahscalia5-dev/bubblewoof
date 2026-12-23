# pack.py : puts the materials (tex/) and pictures (out/) into the game's art folder, small. Four-channel materials become one picture without a clear channel: the fourth channel stands below the other three.
import sys,json,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2,shutil
V=S+"v3/"; A="/home/user/bubblewoof/Game/web/art/"
def four(name,q,size=None,exact=False):
    a=cv2.imread(V+f"tex/{name}.png",-1)
    if size: a=cv2.resize(a,size,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; o=np.zeros((h*2,w,3),np.uint8); o[:h]=a[...,:3]; o[h:]=a[...,3:4]
    cv2.imwrite(A+f"{name}.webp",o,[cv2.IMWRITE_WEBP_QUALITY,q]); b=cv2.imread(A+f"{name}.webp"); print(name,(w,h),os.path.getsize(A+f"{name}.webp"),"mean error",[round(float(np.abs(o[...,k].astype(int)-b[...,k]).mean()),2) for k in range(3)])
four("wave",92); four("foam",92); four("steel",92); four("neon",90)
# the coin's face, the striped towel rolled out (not needed: painted by numbers) -> goods.webp
f=cv2.imread(V+"tex/coinface.png"); g=np.zeros((256,512,3),np.uint8); g[:,:256]=cv2.resize(f,(256,256),interpolation=cv2.INTER_AREA); cv2.imwrite(A+"goods.webp",g,[cv2.IMWRITE_WEBP_QUALITY,92]); print("goods",os.path.getsize(A+"goods.webp"))
for n in ("pip.webp","laundry.webp","spray.webp"): shutil.copy(V+"out/"+n,A+n); print(n,os.path.getsize(A+n))
print(json.dumps(json.load(open(V+"out/laundry.json"))["pics"]).replace(" ","").replace('"','')); print(json.dumps(json.load(open(V+"out/spray.json"))["pics"]).replace(" ","").replace('"',''))
