# thick.py : how far out the gold band of each ring reaches (in ring radii), picture by picture, measured in the owner's video along rays towards the upper corners
import sys,runpy,json,os
os.environ['SN']='r2/stage/sn_gold';sys.argv=['ringtop.py','none']
g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py');np,cv2=g['np'],g['cv2']
o={}
for R in json.load(open('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.json')):
    L=[]
    for t in range(R['ts']-3,R['ts']+4):
        s,a,u,v=g['place'](R,t);r=R['rb']*s;b=g['lp'](g['pic'](t),1.2);A=np.deg2rad(np.r_[-52:-24:3,24:53:3]);q=np.arange(.80,1.9,.01);x=u+np.sin(A)[:,None]*q[None]*r;y=v-np.cos(A)[:,None]*q[None]*r
        c=cv2.remap(b,((x+48)*1.5-.5).astype(np.float32),((y+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR);m=g['ss'](-.02,-.12,-0*c[...,0]) if 0 else 1-g['ss'](-.02,.06,c[...,0]-c[...,1]);ok=(x>3)&(x<477)&(y>3);E=[];I=[]
        for k in range(len(A)):
            i=20                                    # q = 1
            if not ok[k,i] or m[k,i]<.5:continue
            j=i
            while j<len(q)-1 and ok[k,j] and m[k,j]>.5:j+=1
            if ok[k,j]:E.append(q[j])
            j=i
            while j>0 and ok[k,j] and m[k,j]>.5:j-=1
            if ok[k,j]:I.append(q[j])
        L.append((t,round(float(np.median(I)),2) if len(I)>2 else None,round(float(np.median(E)),2) if len(E)>2 else None,len(E)))
    print(R['ts'],' '.join(f'{t}:{i}-{e}({n})' for t,i,e,n in L));o[R['ts']]=L
json.dump(o,open('/tmp/claude-0/s/518830892029/scratchpad/gold/thick.json','w'))
