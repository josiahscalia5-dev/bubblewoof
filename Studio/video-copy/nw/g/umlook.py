exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
o=[]
for n in [int(v) for v in sys.argv[2].split(",")]: P=src(n).copy(); u=U(n)>0; P[u]=P[u]*.45+np.array([0,255,0])*.55; P=P[336:].clip(0,255).astype(np.uint8).copy(); cv2.putText(P,str(n),(6,30),0,.9,(255,255,255),2); o.append(P)
k=int(sys.argv[3]) if len(sys.argv)>3 else 6
while len(o)%k: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],cv2.resize(np.vstack([np.hstack(o[i:i+k]) for i in range(0,len(o),k)]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,86])
