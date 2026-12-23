import sys; sys.argv=["x"]; exec(open("ride.py").read())
a=[]
for m in (84,92,100,108,116,123): P=film(m*10000)[0]; a.append(np.vstack([P[270:470,120:440],nogold(m*4)[270:470,120:440]]))
cv2.imwrite("ng.jpg",np.clip(np.hstack(a),0,255).astype(np.uint8),[1,90])
cv2.imwrite("ng2.jpg",np.hstack([cv2.imread(f"R/{k:03d}.png")[270:520,100:400] for k in(140,144,148,170,174,178)]),[1,90])
