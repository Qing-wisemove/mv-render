"""Small Pillow/NumPy substitutes for the join reel on machines without SciPy.
Used only when SciPy is unavailable. Production continues to prefer SciPy.
"""
import numpy as np
from PIL import Image, ImageFilter

def _float(a):
    return Image.fromarray(np.asarray(a,dtype=np.float32))
def zoom(a,factor,order=3):
    y,x=np.broadcast_to(factor,(2,))
    h,w=a.shape
    ny,nx=round(y*h),round(x*w)
    if min(h,w,ny,nx)<=1:
        return np.asarray(_float(a).resize((nx,ny),Image.Resampling.BILINEAR))
    sx,sy=(w-1)/(nx-1),(h-1)/(ny-1)
    kind=Image.Resampling.BILINEAR if order==1 else Image.Resampling.BICUBIC
    return np.asarray(_float(a).transform((nx,ny),Image.Transform.AFFINE,
                      (sx,0,.5-.5*sx,0,sy,.5-.5*sy),kind)).copy()

def map_coordinates(a,coords,order=1,mode='constant',cval=0.):
    y,x=coords
    h,w=a.shape
    if mode=='reflect':
        y=h-.5-np.abs((y+.5)%(2*h)-h)
        x=w-.5-np.abs((x+.5)%(2*w)-w)
    xx=np.clip(x,0,w-1); yy=np.clip(y,0,h-1)
    j=xx.astype('i'); i=yy.astype('i')
    u=(xx-j).astype('f'); v=(yy-i).astype('f')
    k=np.minimum(j+1,w-1); l=np.minimum(i+1,h-1)
    b=(a[i,j]*(1-u)+a[i,k]*u)*(1-v)+(a[l,j]*(1-u)+a[l,k]*u)*v
    if mode=='constant':b=np.where((x<0)|(x>w-1)|(y<0)|(y>h-1),cval,b)
    return b

def gaussian_filter(a,sigma,mode='reflect'):
    # Separable symmetric convolution for narrow filters, including small text.
    if a.ndim==3:
        return np.stack([gaussian_filter(c,np.broadcast_to(sigma,(3,))[0]) for c in np.moveaxis(a,-1,0)],-1)
    sy,sx=np.broadcast_to(sigma,(2,))
    if sy!=sx or mode=='wrap':
        # The existing brush uses unequal radii and a periodic grain tile.
        for axis,s in enumerate((sy,sx)):
            if s<=.1:continue
            r=int(s*4+.5)
            k=np.exp(-.5*(np.arange(-r,r+1)/s)**2)
            k=(k/k.sum()).astype('f')
            a=np.moveaxis(a,axis,0)
            p=np.pad(a,((r,r),(0,0)),'wrap' if mode=='wrap' else 'symmetric')
            a=sum(v*p[i:i+len(a)] for i,v in enumerate(k))
            a=np.moveaxis(a,0,axis)
        return a
    s=float(sy)
    if s<=.1:return a
    if s<=2.2:
        r=int(s*4+.5)
        k=np.exp(-.5*(np.arange(-r,r+1)/s)**2)
        k=(k/k.sum()).astype('f')
        for axis in [0,1]:
            a=np.moveaxis(a,axis,0)
            p=np.pad(a,((r,r),(0,0)),'symmetric')
            a=sum(v*p[i:i+len(a)] for i,v in enumerate(k))
            a=np.moveaxis(a,0,axis)
        return a
    # Float precision at broad radii, using three variance-matched box passes.
    n=max(1,int((np.sqrt(4*s*s+1)-1)/2))
    k=round(3*((n+1)*(n+2)/3-s*s)*3/(2*n+2))
    for i in range(3):
        r=n+(i>=k)
        for axis in [0,1]:
            a=np.moveaxis(a,axis,0)
            b=np.pad(a,((r+1,r),(0,0)),'symmetric')
            b=np.cumsum(b,axis=0,dtype='d')
            a=np.moveaxis(((b[2*r+1:]-b[:-2*r-1])/(2*r+1)).astype('f'),0,axis)
    return a

def maximum_filter(a,size):
    for axis,k in enumerate(size):
        if k<=1:continue
        pads=[(0,0)]*a.ndim
        pads[axis]=(k//2,(k-1)//2)
        b=np.pad(a,pads,'symmetric')
        a=np.lib.stride_tricks.sliding_window_view(b,k,axis=axis).max(-1)
    return a

class cKDTree:
    """Small exact 2D nearest-sample query for the three legacy brush paths.
    Take blocks of nearby pixels and discard only points outside the nearest
    distance plus two block radii. It avoids a full pixels x samples matrix."""
    def __init__(self,data):
        self.data=np.asarray(data,float)
    def query(self,points,workers=1):
        p=np.asarray(points,float)
        cell=np.floor(p*32).astype(np.int64)
        code=cell[:,0]*65536+cell[:,1]
        order=np.argsort(code,kind='stable')
        cuts=np.flatnonzero(np.diff(code[order]))+1
        idx=np.empty(len(p),np.intp)
        for block in np.split(order,cuts):
            group=p[block]
            mid=(group.max(0)+group.min(0))*.5
            radius=np.hypot(*(mid-group.min(0)))
            d=np.hypot(*(self.data-mid).T)
            valid=np.flatnonzero(d<=d.min()+2*radius+1.e-10)
            pts=self.data[valid]
            for i in range(0,len(block),256):
                x,y=group[i:i+256].T
                dd=(x[:,None]-pts[:,0])**2+(y[:,None]-pts[:,1])**2
                idx[block[i:i+256]]=valid[dd.argmin(1)]
        return np.hypot(*(p-self.data[idx]).T),idx
