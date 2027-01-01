"""The place round her in the washing shot (c40), four times as fine as the water maps. jinxi.py [frames a:b:c] -> xi/n%04d.jpg
Each map of the silk is taken as a mixture of the painting before (j0000) and after (j0266); the mixture comes from the water, the drawing from hua/jin."""
import sys,os,json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc
h=os.path.dirname(os.path.abspath(__file__));os.chdir(h);X0,X1,Y0,Y1=202,716,933,1226;K=4;w,q=X1-X0,Y1-Y0
o=lambda f:np.asarray(Image.open(f).convert('RGB').crop((X0,Y0,X1,Y1)),'f4')/255
def big(f,sz):return np.asarray(Image.open(f).convert('RGB').resize(sz,Image.BOX if sz[0]<3084 else 0),'f4')/255
a1,a2=big('hua/jin/guide.png',(w*K,q*K)),big('hua/jin/guide2.png',(w*K,q*K));g3=np.concatenate([a1,a2[...,:1]],-1);her=a2[...,1:2];b1,b2=big('hua/jin/guide.png',(w,q)),big('hua/jin/guide2.png',(w,q));g1=np.concatenate([b1,b2[...,:1]],-1);hl=b2[...,1]
yy,xx=np.mgrid[:q*K,:w*K].astype('f4');co=[(yy+.5)/K-.5,(xx+.5)/K-.5];up=lambda a:np.stack([mc(a[...,i],co,order=1,mode='nearest') for i in range(a.shape[-1])],-1)
wt=1-np.clip(G(hl,.8)*3,0,1);SG=4.5;s_=lambda a:G(a,SG)
def fit(T):
    n=4;W_=s_(wt)+1e-3;mu=[s_(wt*g1[...,i])/W_ for i in range(n)];A=np.zeros((q,w,n,n),'f4')
    for i in range(n):
        for j in range(i,n):A[...,i,j]=A[...,j,i]=s_(wt*g1[...,i]*g1[...,j])/W_-mu[i]*mu[j]
        A[...,i,i]+=6e-4
    mT=[s_(wt*T[...,c])/W_ for c in range(3)];B=np.stack([np.stack([s_(wt*g1[...,i]*T[...,c])/W_-mu[i]*mT[c] for i in range(n)],-1) for c in range(3)],-1);a=np.linalg.solve(A,B);b=np.stack([mT[c]-sum(a[...,i,c]*mu[i] for i in range(n)) for c in range(3)],-1);r=up(b)
    for i in range(n):r=r+up(a[...,i,:])*g3[...,i:i+1]
    return r
U,V=o('xi/j0000.jpg'),o('xi/j0266.jpg');UH,VH=fit(U),fit(V);D=U-V;DD=(D*D).sum(-1)
r=np.minimum(np.minimum(xx,xx[:,::-1]),np.minimum(yy,yy[::-1]))/(13*K);ed=np.clip(r,0,1)[...,None];ed=ed*ed*(3-2*ed)
F=range(*map(int,sys.argv[1].split(':')))
for f in F:
    p='xi/n%04d.jpg'%f
    if os.path.exists(p):continue
    T=o('xi/j%04d.jpg'%f);al=np.clip(G(((T-V)*D).sum(-1)*wt,1.6)/(G(DD*wt,1.6)+1e-4),0,1)[...,None];rs=(T-(al*U+(1-al)*V))*wt[...,None];rs=np.stack([G(rs[...,c],2.2)/(G(wt,2.2)+.05) for c in range(3)],-1)
    A=up(al);H=A*UH+(1-A)*VH+up(rs);bare=np.median(T[hl>.95],0);H=H*(1-her)+bare*her;H=up(T)*(1-ed)+H*ed;Image.fromarray((np.clip(H,0,1)*255+.5).astype('u1')).save(p+'.tmp','JPEG',quality=93,subsampling=0);os.replace(p+'.tmp',p)
