# um.py: what belongs to him in a film picture: he himself, his foam and splashes (everything that has to move with him)
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/nw"); sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/door.py").read().split('if __name__')[0])
EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def poly(p): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],1); return m
def src(n): return nocoin(n) if n<=42 else pic(n)
def his(n):
    a=cutmask(n); return cv2.dilate((a>.06).astype(np.uint8),EL(17))
Z1=poly([(60,520),(420,520),(440,600),(400,655),(300,705),(150,705),(20,665),(0,590)]); Z2=poly([(118,500),(362,500),(480,590),(480,848),(0,848),(0,590)])
Z3=poly([(128,560),(160,520),(320,520),(350,560),(420,620),(480,690),(480,848),(0,848),(0,690),(70,620)])            # calm purple river, and the last stretch before the door
Z4=poly([(140,572),(170,520),(345,520),(376,600),(340,700),(262,848),(0,848),(0,650),(62,612)])                       # the spin: he leans, his trail goes to the lower left
Z5=poly([(118,590),(352,590),(372,690),(108,690)])                                                                   # before the open door: only the ring of foam at his bottom
def foam(n):
    P=src(n); b,g,r=P[...,0],P[...,1],P[...,2]
    if n<=42: w=((np.minimum(np.minimum(b,g),r)>158)).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,EL(5)); z=Z1
    elif n<=172: w=((cv2.GaussianBlur(r,(0,0),1.2)>92)&(cv2.GaussianBlur(b-r,(0,0),1.2)>-6)).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,EL(3)); z=Z2
    else: w=(cv2.GaussianBlur(np.minimum(g,b),(0,0),1.2)>(176 if n<309 else 168 if n<331 else 178)); w=(w&(cv2.GaussianBlur(r-b,(0,0),1.2)<62) if n>=309 else w).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,EL(3)); z=Z3 if n<216 or 284<=n<331 else Z4 if n<284 else Z5
    return cv2.dilate(cv2.morphologyEx(w*z,cv2.MORPH_CLOSE,EL(7)),EL(9))
def U(n): return np.maximum(his(n),foam(n))
