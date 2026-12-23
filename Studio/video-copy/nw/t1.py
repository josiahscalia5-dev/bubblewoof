import sys; sys.argv=["x"]; exec(open("magic.py").read())
o=[]
for n,h,(cx,cy,R,s,deg),wl in ((20,30,(238,505,168,.98,0),640),(30,32,(240,430,168,.95,-6),None),(38,34,(262,330,96,.55,9),None)):
    P=nohim(nocoin(n),VP1,low=rainbow()); C=pre(crisp(film(h*10000)[1])); o.append(bubble(P,cx,cy,R,place(C,cx,cy+R*.06,s,deg),t=n/24,water=wl))
cv2.imwrite("bubble1.jpg",np.clip(np.hstack(o),0,255).astype(np.uint8),[1,92])
v=[]
for n in (26,28,30,32,34,36):
    C=crisp(film(n*10000)[1]); a=C[...,3:]/255; bg=np.full((H,W,3),(150,120,60),np.float32); v.append((bg*(1-a)+C[...,:3]*a)[380:670,90:390])
cv2.imwrite("alone2.jpg",np.clip(np.hstack(v),0,255).astype(np.uint8),[1,90])
