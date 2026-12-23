# lay_b.py : rough layout for the end of World 1 = the start of World 2: the round door of the machine (its real ring from the opening film) between the foam towers (painting "foam"), behind it the drum full of blue water (painting "rinse")
import sys;exec(open('/tmp/claude-0/s/518830892029/scratchpad/scene/lay_a.py').read().split("if __name__=='__main__':")[0])
foam=cv2.imread(sys.argv[1]).astype(np.float32);rinse=cv2.imread(sys.argv[2]).astype(np.float32);out=sys.argv[3]
DX,DY,RI=.5,.352,.300                                    # the door: middle and inner radius (part of the width)
p=warp(foam,.519,.349,DX,DY,2.05)
q=warp(rinse,.515,.350,DX,DY-.004,.66);g=q@np.array([.114,.587,.299],np.float32)      # under water: everything a little bluer, the far end light turquoise, sunbeams from above
R=np.hypot(x-DX,(y-DY)*H/W);far=np.exp(-(R/.16)**2)[...,None];blue=np.stack([g*.55+122,g*.62+62,g*.42+2],2);q=q*.42+blue*.58;q=q*(1-far*.45)+np.array([250,238,170],np.float32)*far*.45
ang=np.arctan2(x-DX+.10,(y+.05)*H/W);ray=(np.clip(np.sin(ang*31+1.3)*.6+np.sin(ang*17)*.5,0,1)**2*ss(.62,.05,y)*.33)[...,None];q=q+(np.array([255,250,215],np.float32)-q)*ray
inn=ss(RI+.004,RI-.004,R)[...,None];sh=(np.exp(-((R-RI)/.05)**2)*.45)[...,None];q=q*(1-sh);p=p*(1-inn)+q*inn
o=np.exp(-(np.clip(R-RI*700/528,0,9)/.03)**2)[...,None]*.5*(1-inn);p=p*(1-o)                                                                      # the ring's shadow on the wall
rg=cv2.imread(S+'paint/refs/ring.png',-1).astype(np.float32);m=RI*W/528;rg[...,:3]*=rg[...,3:]/255;A=np.array([[m,0,DX*W-750*m],[0,m,DY*H-750*m]],np.float32);z=cv2.warpAffine(rg,A,(W,H),flags=cv2.INTER_LINEAR if m>1 else cv2.INTER_AREA);al=z[...,3:]/255;steel=z[...,:3];gs=(steel@np.array([.114,.587,.299],np.float32))[...,None];steel=steel*.55+gs*np.array([1.10,1.0,.98],np.float32)*.45*1.12
p=p*(1-al)+steel
# the water: turquoise in front of the door, running through it into the blue slide
ln=.500;ax=np.abs(x-.5);n8=cv2.resize(np.random.default_rng(3).random((H//10,W//50)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);hw=.150+.62*np.clip(y-ln,0,1)**.9+.018*np.sin(y*41)+.010*np.sin(y*88+2)
riv=(ss(ln-.003,ln+.008,y)*ss(hw+.02,hw-.02,ax))[...,None];wat=np.stack([200+0*y,205+0*y,62+0*y],2)*(.84+.34*n8)[...,None];deep=ss(ln,ln+.10,y)[...,None];wat=wat*deep+np.array([225,195,95],np.float32)*(.9+.2*n8[...,None])*(1-deep);p=p*(1-riv)+wat*riv
rng=np.random.default_rng(8)                                                          # soft foam banks along both edges, nearer = bigger
for t in np.sort(rng.random(150)):
    yy=ln+.02+t*(1-ln);side=rng.choice([-1,1]);hwy=.150+.62*(yy-ln)**.9;xx=.5+side*(hwy+.020+rng.random()*(.05+.10*t));r=(.016+.085*t)*(.6+.7*rng.random());b0=np.clip(1-((x-xx)**2+((y-yy)*H/W)**2)/r**2,0,1);m0=ss(0,.22,b0)[...,None];lit=(.80+.20*np.clip(((yy-y)*H/W+(xx-x)*.4)/r,-1,1))[...,None];p=p*(1-m0)+np.array([255,247,243],np.float32)*lit*m0
v=.215+.70*np.clip(y-.665,0,1);wob=.012*np.sin(y*46)+.008*np.sin(y*97+1);m2=(ss(v+.045,v-.02,ax+wob)*ss(.655,.72,y))[...,None];p=p*(1-m2)+turq(a)*m2
c=him(p);cv2.imwrite(out,c.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/lay_b.jpg',cv2.resize(c.clip(0,255).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA),[1,90]);print('layout',out)
