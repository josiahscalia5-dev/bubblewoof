# join.py OUT.mp4 [FROM TO] : approved World 1 (pictures 0..47), the new part (199 pictures), then the approved ride from picture 148 to the end. 720x1248, 30 a second
import sys,subprocess; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np; NEW,LEAD,BACK=199,48,148; TOTAL=LEAD+NEW+563-BACK
def ride(k):      # the ride's finished picture, without coins and marks, same cut as the new pictures
    m=cv2.imread(S+f"bw/nw/sn/{k:03d}.jpg")[0:864,0:1272].transpose(1,0,2)[:,72:792]; return cv2.warpAffine(m,np.float32([[1,0,0],[0,1.5*826.8/1248,15.9]]),(720,1248),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
new=lambda i:cv2.imread(S+f"wan/n30s/{i:03d}.png")
def out(k):
    if k<LEAD: return ride(k)
    i=k-LEAD
    if i<NEW:
        a=new(i)
        if i<6: w=(i+1)/7; return cv2.addWeighted(a,w,ride(LEAD+i),1-w,0)
        if i>=NEW-6: w=(i-NEW+7)/7; return cv2.addWeighted(a,1-w,ride(BACK-NEW+i),w,0)
        return a
    return ride(k-LEAD-NEW+BACK)
if __name__=="__main__":
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,TOTAL)
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1248","-r","30","-i","-","-ss",str(a/30),"-i",S+"wan/new.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","17","-vf","scale=out_color_matrix=bt709:out_range=tv","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
    for k in range(a,b): p.stdin.write(out(k).tobytes())
    p.stdin.close(); p.wait(); print(b-a,"pictures, %.2f s"%((b-a)/30))
