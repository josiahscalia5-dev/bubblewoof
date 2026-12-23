import sys; sys.path.insert(0,"."); sys.argv=["x"]; exec(open("ride2.py").read()); cv2.setNumThreads(2)
rows=[]
for n,vp,f in((14,VP1,nocoin),(34,VP1,nocoin),(92,VP2,lambda n:blue(pic(n))),(112,VP2,lambda n:blue(pic(n))),(156,VP2,lambda n:blue(pic(n)))):
    P=f(n); C=film(n*10000)[1]; a=C[...,3]/255
    rows.append(np.hstack([P,wipe(P,a),nohim(P,vp),water0(P,vp)])[330:])
for n in(190,204,236,262,300,340):
    P=pic(n); C=film(n*10000)[1]; a=C[...,3]/255
    rows.append(np.hstack([P,wipe(P,a),water0(P,VP3),water0(P,VP3,col=True)])[330:])
S=.5; cv2.imwrite("g/l0a.jpg",cv2.resize(np.vstack(rows[:5]).clip(0,255).astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_AREA),[1,88]); cv2.imwrite("g/l0b.jpg",cv2.resize(np.vstack(rows[5:]).clip(0,255).astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_AREA),[1,88])
