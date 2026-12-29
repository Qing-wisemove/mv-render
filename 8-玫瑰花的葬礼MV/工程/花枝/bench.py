"""Small modelmaking kit. CPU geometry only. +y up, right handed metres."""
import numpy as np
from math import sin,cos,pi,tau,sqrt,atan2
from functools import lru_cache

def V(x,y,z):return np.array((x,y,z),dtype='d')
def unit(a):
    a=np.asarray(a,dtype='d')
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def S(a,b,t):
    x=min(1.,max(0.,(t-a)/(b-a)));return x*x*(3.-2.*x)
def lerp(a,b,t):return a+(b-a)*t
def M(pos=(0,0,0),rx=0,ry=0,rz=0,k=1):
    x,X=sin(rx),cos(rx);y,Y=sin(ry),cos(ry);z,Z=sin(rz),cos(rz)
    g=np.array([[Y*Z+y*x*z,y*x*Z-Y*z,y*X,0],[X*z,X*Z,-x,0],
                [Y*x*z-y*Z,y*z+Y*x*Z,Y*X,0],[0,0,0,1]],'d')
    g[:3,3]=pos;g[:3,:3]*=k
    return g
I=M()
def color(c):
    if isinstance(c,str):return [int(c.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return c
def change(a,R):
    if R is None:return a
    b=a.copy()
    b[:,:3]=a[:,:3]@R[:3,:3].T+R[:3,3]
    b[:,3:6]=unit(a[:,3:6]@np.linalg.pinv(R[:3,:3]))
    return b
@lru_cache(None)
def angles(n):
    u=np.arange(n+1)*tau/n
    return np.cos(u),np.sin(u)
def basis(v):
    u=unit(np.cross([1,0,0] if abs(v[0])<.82 else [0,1,0],v))
    return np.array([u,np.cross(v,u)])
@lru_cache(None)
def shell(n):
    v=np.linspace(-pi*.5,pi*.5,max(4,n//2)+1)[:,None]
    c,s=angles(n);r=np.cos(v)
    return np.stack([r*c,r*s,np.sin(v)+0*c],-1)
@lru_cache(None)
def faceindex(h,w):
    base=(np.arange(h-1)[:,None]*w+np.arange(w-1)).reshape(-1,1)
    return (base+np.array([[0,1,w,w,1,w+1]])).ravel()
_CUBE=np.array([[-1,-1,-1],[-1,-1,1],[-1,1,-1],[-1,1,1],[1,-1,-1],[1,-1,1],[1,1,-1],[1,1,1]],'d')*.5
_BOX=_CUBE[np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])][:,[0,1,2,2,3,0]].reshape(-1,3,3)
def norms(P):return unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
_BN=norms(_BOX)
class Mesh:
    def __init__(self):
        self.parts=[]
    def data(self):
        if not self.parts:return np.empty((0,10),'f')
        if len(self.parts)>1:self.parts=[np.concatenate(self.parts)]
        return self.parts[0]
    def __len__(self):return sum(map(len,self.parts))//3
    def _write(self,P,N,c,m,R=None,idx=None):
        a=np.empty((P.size//3,10),dtype='f')
        a[:,:3]=P.reshape(-1,3);a[:,3:6]=N.reshape(-1,3)
        a[:,6:9]=color(c);a[:,9]=m
        if R is not None:a=change(a,R)
        self.parts.append(a if idx is None else a[idx])
    def tris(self,P,c,m=0):
        P=np.asarray(P,dtype='d').reshape(-1,3,3)
        self._write(P,np.repeat(norms(P),3,axis=0),c,m)
    def tri(self,a,b,d,c,m=0):self.tris([a,b,d],c,m)
    def quad(self,a,b,d,e,c,m=0):self.tris([a,b,d,d,e,a],c,m)
    def box(self,center,size,c,m=0,R=None):
        self._write(_BOX*size+center,np.repeat(_BN,3,axis=0),c,m,R)
    def grid(self,P,c,m=0,flip=False):
        P=np.asarray(P,dtype='d')
        if flip:P=P[::-1]
        H,W=P.shape[:2]
        dy,dx=np.gradient(P,axis=(0,1)); N=unit(np.cross(dx,dy))
        if W>=4 and np.allclose(P[:,0],P[:,-1]):N[:,0]=N[:,-1]=unit(N[:,0]+N[:,-1])
        if H>=4 and np.allclose(P[0],P[-1]):N[0]=N[-1]=unit(N[0]+N[-1])
        self._write(P,N,c,m,idx=faceindex(H,W))
    def ell(self,center,radii,c,m=0,n=16,R=None):
        p=shell(int(n)); self._write(p*radii+center,unit(p/np.maximum(radii,1e-8)),c,m,R,faceindex(*p.shape[:2]))
    def rod(self,a,b,r,c,m=0,n=10,r2=None,cap=True):
        a=np.asarray(a);b=np.asarray(b);r2=r if r2 is None else r2
        ax=b-a;L=sqrt(ax@ax)
        if L<1.e-10:return
        ax=ax/L;n=int(n);d=np.stack(angles(n),1)@basis(ax)
        no=unit(d+ax*((r-r2)/L));p=np.stack([a+r*d,b+r2*d])
        self._write(p,np.stack([no,no]),c,m,idx=faceindex(2,n+1))
        if cap:
            rim=np.empty((2,n,3,3));rim[0,:,0]=a;rim[1,:,0]=b
            rim[0,:,1]=p[0,1:];rim[0,:,2]=p[0,:-1]
            rim[1,:,1]=p[1,:-1];rim[1,:,2]=p[1,1:]
            self._write(rim,np.repeat([-ax,ax],n*3,axis=0),c,m)
    def line(self,points,r,c,m=0,n=6,loop=False):
        p=np.asarray(points,'d')
        if len(p)<2:return
        if loop and np.linalg.norm(p[-1]-p[0])<1e-8:p=p[:-1]
        axis=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)) if loop else unit(np.gradient(p,axis=0))
        # parallel transport around bends
        A=np.empty_like(p);u=basis(axis[0])[0]
        for i,v in enumerate(axis):
            u=u-v*(u@v);d=sqrt(u@u)
            u=u/d if d>1e-7 else basis(v)[0];A[i]=u
        B=np.cross(axis,A);x,y=angles(n)
        d=A[:,None]*x[None,:,None]+B[:,None]*y[None,:,None]
        P=p[:,None]+d*np.asarray(r).reshape(-1,1,1)
        if loop:P=np.concatenate([P,P[:1]]);d=np.concatenate([d,d[:1]])
        self._write(P,d,c,m,idx=faceindex(*P.shape[:2]))
    def ring(self,center,normal,r,tube,c,m=0,n=48,minor=6):
        u=unit(normal);A=np.stack(angles(int(n)),1)@basis(u)
        x,y=angles(int(minor));d=A[:,None]*x[None,:,None]+u*y[None,:,None]
        self._write(center+A[:,None]*r+tube*d,d,c,m,idx=faceindex(*d.shape[:2]))
    def add(self,other,R=None):
        self.parts.append(change(other.data(),R))
