import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/nw"); sys.argv=["x"]
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/lama.py").read().split('if __name__')[0]); exec("\n".join(l for l in open("/tmp/claude-0/s/518830892029/scratchpad/nw/magic.py").read().split("# ---------- the giant soap bubble")[0].split("\n")[1:]))
rb=rainbow(); o=[]; G=lambda P,s:cv2.GaussianBlur(P,(0,0),s)
for n in(6,20,38):
    P=src(n); u=U(n); L=lama(P,u); w=cv2.GaussianBlur(cv2.dilate(u,EL(5)).astype(np.float32),(0,0),6)[...,None]
    A=lerp(L,L-G(L,14)+rb,w*.999)                                       # LaMa's fine lines on the river's own row of colours
    D=np.where((u>0)[...,None],rb,P); dots=np.zeros((H,W),np.uint8)
    for y in range(400,700,44):
        for x in range(20,470,44): cv2.circle(dots,(x+(y//44%2)*22,y),7,1,-1)
    B=lama(D,((u>0)&(dots==0)).astype(np.uint8)); B=lerp(L,B,w)
    o.append(np.hstack([P,L,A,B])[336:])
cv2.imwrite("g/w1.jpg",np.vstack(o).clip(0,255).astype(np.uint8),[1,86])
