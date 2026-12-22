# att.py : a faster way to do the painter's attention on this processor (its matrix units, in pieces) - compared with the normal one
import torch,time,math
torch.set_grad_enabled(False);torch.set_num_threads(4);B=torch.bfloat16
def fast(q,k,v,C=1024):
    b,h,n,d=q.shape;s=1/math.sqrt(d);kt=k.transpose(-1,-2).contiguous();o=torch.empty_like(q)
    for i in range(0,n,C):
        a=torch.matmul(q[:,:,i:i+C],kt).float().mul_(s);a=torch.softmax(a,-1);o[:,:,i:i+C]=torch.matmul(a.to(B),v)
    return o
for n in (2850,6750):
    q,k,v=(torch.randn(1,12,n,128).to(B)*x for x in (1.5,1.5,1))
    t=time.time();a=torch.nn.functional.scaled_dot_product_attention(q,k,v);t1=time.time()-t
    for C in (512,1024,2048):
        t=time.time();b=fast(q,k,v,C);t2=time.time()-t;print(n,C,'normal %.2fs fast %.2fs'%(t1,t2),'difference %.4f of %.4f'%(float((a.float()-b.float()).abs().mean()),float(a.float().abs().mean())),flush=True)
