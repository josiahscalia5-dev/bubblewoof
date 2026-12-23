import sys; sys.argv=["x"]; exec(open("ride2.py").read())
a=[]
for k in(KD+2,KD+6,KD+10,KD+13,KD+16):
    B,C,hN=dash(k); s=sh(k); B=rblur(B,VPg,.06*float(smooth((k-KD)/8))); hm=film(int(round(rnd(mk(k))*1e4)))[1]; p=pic(int(mk(k))); bx=238*s+VPg[0]*(1-s); by=287+353*s-lift(k)*s; B=over(B,himat(p,hm,s,bx,by)); a.append(B)
cv2.imwrite("d1.jpg",np.clip(np.hstack(a),0,255).astype(np.uint8)[:, :],[1,88])
