import numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/ref/';k=2.25
def st(n):
    d={}
    for r in np.load(S+n):
        a,b,tx,c,e,ty=r[2:];s=np.sqrt(abs(a*e-b*c));px=lambda X,Y:((a*(X*k-.5)+b*(Y*k-.5)+tx+.5)/k,(c*(X*k-.5)+e*(Y*k-.5)+ty+.5)/k)
        d[int(r[0])]=(r[1],s,np.degrees(np.arctan2(c-b,a+e)),*px(283,276),*px(216,246))
    return d
D={(k_,w):st(f't2_{k_}_{w}.npy') for k_ in('ref','orig') for w in('arch','in')}
ra,ri,oa,oi=D['ref','arch'],D['ref','in'],D['orig','arch'],D['orig','in']
f=lambda d,i:' '.join(f'{v:7.3f}' for v in d[i][:5]) if i in d else ' '*39
print('pic | REF arch: cc scale rot x y | REF inside: cc scale rot x y | inside/arch dx dy || ORIG arch | ORIG inside')
for i in range(0,101,3):
    q=f'{ri[i][1]/ra[i][1]:6.3f} {ri[i][3]-ra[i][3]:6.1f} {ri[i][4]-ra[i][4]:5.1f}' if i in ri and i in ra else ' '*19
    print(f'{i:3d} | {f(ra,i)} | {f(ri,i)} | {q} || {f(oa,i)} | {f(oi,i)}')
