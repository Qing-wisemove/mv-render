"""花群几何。位置单位为米；正面朝向镜头 +Z。"""
import math
from functools import lru_cache
import numpy as np
from math import pi,sin,cos,sqrt
tau=math.tau
V=lambda *v:np.array(v,float)
def S(a,b,x):
    k=np.clip((x-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)
def mix(a,b,k):
    return np.asarray(a)*(1-k)+np.asarray(b)*k
def curve(u,*points):
    g=np.array(points,float)
    if np.ndim(u)==0:
        p=g
        while len(p)>1:p=mix(p[:-1],p[1:],u)
        return p[0]
    q=np.asarray(u)[:,None]
    if len(points)==4:return (1-q)**3*g[0]+3*(1-q)**2*q*g[1]+3*(1-q)*q*q*g[2]+q**3*g[3]
    a=np.repeat(g[None,:,:],len(q),0)
    while a.shape[1]>1:a=mix(a[:,:-1],a[:,1:],q[:,:,None])
    return a[:,0,:]
@lru_cache(None)
def seeds(n,key):
    r=np.random.default_rng(501+key*719)
    return r.random((10,n)),r.normal(0.,1.,(4,n))
def arc(n,key,time,r=1.,tail=0.,side=1.,gap=0.):
    (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,key)
    th=a*6.28318+(1.36+.61*e)*time+side*1.25*zz+2.52*b
    radii=r*(.32+.68*b**.78+.105*xx+.12*np.sin(th*3.+time))
    sideflow=side*tail*g**3
    x=radii*np.cos(th)-sideflow
    y=.68*radii*np.sin(th)+r*(.14*yy+.13*np.cos(5.*b-time))+.32*sideflow*np.cos(time*1.6-3.*g)
    z=r*(.38*zz+.4*np.sin(1.33*th+2.2*b))+.29*sideflow*np.sin(time-6.*g)
    y+=gap*np.tanh(y*14.)
    return np.array([x,y,z]).T
def yawpos(p,ang):
    x,y,z=p.T
    return np.stack([x*cos(ang)+z*sin(ang),y,-x*sin(ang)+z*cos(ang)],axis=1)
class Shot:
    def __init__(self,t):
        self.t=t
        self.eye=V(.0,1.20,4.)
        self.at=V(.0,.79,0.)
        self.fov=37.;self.focus=0.;self.roll=0.;self.lens=.0068;self.dof=.008
        self.water=1.;self.below=0.;self.bridge=False;self.city=0.;self.citywarm=0.
        self.moon=.27;self.night=1.;self.sun=V(.263,.157,-1.)
        self.key=(1.,.75,.52)
        self.sky=(.0035,.006,.025)
        self.horizon=(.048,.085,.152)
        self.cold=.66;self.power=.80;self.ex=.92;self.gilt=.03
        self.dust=.22;self.rain=0.;self.fw=0;self.ft=0.;self.flash=0.;self.fade=1.
        self.drop=None;self.dropglow=.0
        self.groups=[[],[]];self.rings=np.zeros((6,4),'f');self.nr=0
        self.metro=0.;self.crown=0.;self.fold=0.;self.pulse=0.;self.trails=[]
        self.eclipse=0.;self.velvet=.58;self.galaxy=0.;self.speed=0.
    def look(self,E,A,deg=36,dof=.008,lens=.006,roll=0):
        self.eye=np.array(E);self.at=np.array(A);self.fov=deg;self.dof=dof;self.lens=lens;self.roll=roll
    def sunset(self,v=1):
        self.sky=mix(self.sky,(.071,.086,.209),v)
        self.horizon=mix(self.horizon,(1.02,.455,.26),v)
        self.key=mix(self.key,(1.,.62,.36),v)
        self.sun=V(-.185,.119,-1.)
        self.moon=.52*v
        self.night=1.-.86*v
        self.cold=.3
        self.gilt=.47*v
    def nightcity(self):
        self.night=1.;self.moon=.054;self.city=1.;self.sky=(.002,.0035,.015)
        self.horizon=(.014,.044,.09);self.key=(.77,.86,1.);self.cold=.84;self.rain=.43
    def deep(self):
        self.below=1.;self.water=0.;self.dust=.85
        self.sun=V(-.23,.52,-1.);self.key=(.48,.92,1.)
        self.ex=.97;self.power=.98
        self.cold=.86
    def ring(self,x,z,age,strength=1.):
        if self.nr>=6 or age<0:return
        self.rings[self.nr]=x,z,age,strength;self.nr+=1
    def hero(self,p,col,size,angles=(0.,0.,0.),bright=1.,key=3,cupping=1.,metal=.66):
        if size<=.00005:return
        self.groups[0].append(np.array([[*p,size,*angles,col,(key*.26893)%1.,bright,cupping,metal]],'f'))
    def petals(self,xyz,col,r,key,bright=1.,spin=1.,rpy=None,spread=.4,metal=.36,close=False):
        n=len(xyz);(a,b,c,d,e,f,g,h,j,k),_=seeds(n,key)
        dst=np.empty((n,12),'f')
        dst[:,:3]=xyz
        dst[:,3]=r*(1.+spread*(2*d-1.))
        t=self.t*spin*.38
        if rpy is None:
            dst[:,4]=a*tau+t*(1.35+.73*c)
            dst[:,5]=np.sin(b*tau+t*(.76+g))*(1.38+.15*c)
            dst[:,6]=c*tau+t*(f*2.-1.)
        else:
            dst[:,4],dst[:,5],dst[:,6]=rpy
        dst[:,7]=col;dst[:,8]=e;dst[:,9]=bright*(.77+.43*j)
        dst[:,10]=.8+.63*k;dst[:,11]=metal*(.21+g*.92)
        # Always select the same particles. Never redraw a random population.
        if not close and not getattr(self,'composed',False):
            if n>300:
                density=.46 if 132.155<=self.t<143.863 else (.38 if n<880 else .305)
                sub=np.arange(0,n,1./density).astype(np.int32)
                dst=dst[sub].copy()
                dst[:,3]*=1.105 if n>880 else 1.018
            dst[:,11]*=.41
        self.groups[0 if close else 1].append(dst)
        return dst
    def cluster(self,p,col,rad=.59,tail=.9,side=1,n=670,key=None,gap=0.,speed=.85,
                size=.051,bright=1.,metal=.35,bend=None,fade=1.,ang=0.):
        key=key or 12+int(col)*2
        if fade<=0:return
        (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,key)
        points=arc(n,key,self.t*speed*.295,rad,tail,side,gap)
        if bend is not None:points=bend(points)
        if ang:points=yawpos(points,ang)
        points+=np.asarray(p)
        if self.water:points[:,1]=.024+np.sqrt((points[:,1]-.024)**2+.00021)
        rr=size*(1.-.44*g*g)*S(.0,.21,fade-.79*b)
        return self.petals(points,col,rr,key,bright,spin=speed,metal=metal)
    def stream(self,pts,col,wd=.14,n=950,size=.047,key=52,speed=.16,twist=2.,fade=1.,metal=.6,bright=1.,lift=True):
        if fade<=0:return
        (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,key)
        u=(a+self.t*speed*(.487+.051*c))%1.
        P=curve(u,*pts)
        th=tau*(u*twist+np.floor(3.*g)/3.)+self.t*.39
        span=wd*(.71+.31*np.sin(u*8.-self.t*.52))
        P[:,0]+=span*(.53*xx+.67*np.sin(th*.67))
        P[:,1]+=span*(.46*yy+np.sin(th))
        P[:,2]+=span*(.47*zz+np.cos(th))
        if self.water and lift:P[:,1]=.023+np.abs(P[:,1]-.023)
        v=S(0.,.089,u)*S(1.,.91,u)
        return self.petals(P,col,size*v*S(.0,.24,fade-.76*e),key,bright,speed*5.,metal=metal)
    def rose(self,p,col,radius,normal=(0,1,0),turn=0.,openness=1.,loose=0.,key=48,bright=.95,n=188):
        if radius<=.0001:return
        (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,key)
        i=np.arange(n);u=(i+.35)/n
        th=i*2.399963+turn+np.sin(u*7.)*.13+a*.32
        dist=radius*u**.73*(.55+.34*openness)
        z=radius*((1.-u)*.27+.030*yy)
        x=dist*np.cos(th);y=dist*np.sin(th)
        normal=np.array(normal,dtype=float);normal/=np.linalg.norm(normal)
        X=np.cross([.0,1.,.0],normal)
        if np.linalg.norm(X)<.03:X=V(1,0,0)
        else:X/=np.linalg.norm(X)
        Y=np.cross(normal,X)
        P=x[:,None]*X+y[:,None]*Y+z[:,None]*normal+np.array(p)
        P+=np.array([xx,yy,zz]).T*radius*loose
        if self.water:P[:,1]=np.maximum(.036,P[:,1])
        # Rotate the inner leaves upright around their base, tip of each petal outwards.
        beta=.38+1.03*(1.-u**.54)+.22*(a-.5)+.73*(1.-openness)
        radial=np.cos(th)[:,None]*X+np.sin(th)[:,None]*Y
        NB=normal*np.cos(beta)[:,None]-radial*np.sin(beta)[:,None]
        T=radial*np.cos(beta)[:,None]+normal*np.sin(beta)[:,None]
        az=np.arctan2(NB[:,0],NB[:,2]);el=np.arcsin(np.clip(NB[:,1],-1.,1.))
        ax=np.stack((np.cos(az),np.zeros(n),-np.sin(az)),axis=1)
        ay=np.cross(NB,ax)
        rot=np.arctan2(-(T*ax).sum(1),(T*ay).sum(1))+.32*(b-.5)
        self.petals(P,col,radius*(.095+.158*u**.56),key,bright=bright,rpy=(az+loose*xx,el+loose*yy,rot+loose*zz),spread=.188,metal=.45,close=True)
    def batches(self):
        return [np.concatenate(g) if g else np.empty((0,12),'f') for g in self.groups]

