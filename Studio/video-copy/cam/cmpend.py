import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam')
sys.argv=['x'];exec(open('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam/comp.py').read().split("if __name__=='__main__':")[0])
f=cv2.imread('fig/end.png',-1).astype(np.float32)/255;f=np.dstack([f[...,:3]*f[...,3:],f[...,3]]);F=like(at(f,xx,yy,0,250,K,cv2.BORDER_CONSTANT),1.);F=tint(F,1.);C=room(5);E=room(5,False);O=C*(1-F[...,3:])+F[...,:3]
q=np.s_[round((380+104)*1.5):round((720+104)*1.5),round((60+48)*1.5):round((420+48)*1.5)];sheet('/tmp/claude-0/s/336304574931/scratchpad/bw/bw/t.jpg',[tag(E[q],'real'),tag(O[q],'figure'),tag((E[q]+O[q])/2,'half')],3,1.1)
