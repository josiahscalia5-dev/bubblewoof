import sys; sys.argv=["x"]; exec(open("magic.py").read())
v=[]
for n in (26,42):
    P=np.clip(pic(n),0,255).astype(np.uint8); ox,oy,r=opening(n); K=3
    Z=cv2.resize(P[40:380,60:460],None,fx=2.2,fy=2.2,interpolation=cv2.INTER_CUBIC); f=lambda x,y:(int((x-60)*2.2),int((y-40)*2.2))
    for k,c in((1,(0,255,0)),(1.13,(255,255,255)),(1.20,(0,255,255)),(1.28,(0,0,255))): cv2.circle(Z,f(ox,oy),int(r*k*2.2),c,1)
    # rays every 15 degrees
    for a in range(-210,40,15): ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); cv2.line(Z,f(ox+ca*r*1.28,oy+sa*r*1.28),f(ox+ca*r*1.33,oy+sa*r*1.33),(255,255,255),1); cv2.putText(Z,str(a),f(ox+ca*r*1.36-6,oy+sa*r*1.36),0,.4,(255,255,255),1)
    v.append(Z); print(n,"opening",ox,oy,r,"ring size",1/Qf(n))
cv2.imwrite("ringA.jpg",np.clip(np.hstack(v),0,255).astype(np.uint8),[1,92])
# the near water of the blue world, from 84 to 164
w=[]
for n in range(84,168,6): w.append(cv2.resize(pic(n)[400:848],None,fx=.52,fy=.52,interpolation=cv2.INTER_AREA))
cv2.imwrite("near2.jpg",np.clip(np.vstack([np.hstack(w[:7]),np.hstack(w[7:14])]),0,255).astype(np.uint8),[1,88])
