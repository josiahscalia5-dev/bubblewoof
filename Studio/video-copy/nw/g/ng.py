exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/big.py").read().split('\nif __name__=="__main__" and len(args)')[0])
r1,r2,r3=[],[],[]
for k in range(126,231,8): print(k,"m=%.1f"%min(max(78.,D2m(X2(k))),123.),end="  ")
print()
for n in range(78,136,4):
    f=lambda P:np.clip(P,0,255).astype(np.uint8)[400:640,150:480].copy(); a,b,c=f(pic(n)),f(picc(n)),f(nogold(n*4)); cv2.putText(a,str(n),(8,26),0,.8,(255,255,255),2); r1.append(a); r2.append(b); r3.append(c)
cv2.imwrite("g/e3.jpg",cv2.resize(np.vstack([np.hstack(r1),np.hstack(r2),np.hstack(r3)]),None,fx=.40,fy=.40,interpolation=cv2.INTER_AREA),[1,92])
