"""离散 · 残响。A five-piece kit with four independently sprung cymbals.

The cache holds the rest geometry in metres. Times and poses can be sought in
any order, including the short exposure samples of a single frame.
"""
from wind import V, S, np, tau, pi, sin, cos, seeds, lru_cache

_X,_Y,_Z=np.eye(3)
def _unit(a):
    return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))

def _basis(n):
    x=_unit(np.cross(_Y if abs(n[1])<.8 else -_Z,n))
    return x,np.cross(n,x)

# Outside centres of the struck heads, radius, shell depth and head normal.
_DRUMS=(
    (V(0.,.511,.510),.464,.620,_Z),
    (V(-.708,.966,.060),.281,.166,_unit(V(.097,1.,.26))),
    (V(-.244,1.287,.252),.210,.258,_unit(V(.184,1.,.412))),
    (V(.242,1.256,.237),.226,.289,_unit(V(-.155,1.,.361))),
    (V(.824,.991,-.026),.303,.423,_unit(V(-.052,1.,.123))),
)
# Left crash, ride, splash and hi-hat. The post centres stay stationary.
_PLATES=(
    (V(-.910,1.693,-.224),.411,_unit(V(.32,1.,.285))),
    (V(.914,1.582,-.226),.426,_unit(V(-.291,1.,.236))),
    (V(.204,1.819,-.526),.254,_unit(V(-.071,1.,.22))),
    (V(-1.105,1.298,.416),.218,_unit(V(.051,1.,.078))),
)
def _polar(n,m,offset=0.):
    x,y=_basis(n)
    a=tau*(np.arange(m)+offset)/m
    e=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y
    return e,np.cross(n,e),a

class _Builder:
    def __init__(self):
        self.layers=[]
        self.paths=[]
    def add(self,p,n,t,size,bright=1.,metal=.12,col=1.,cup=.54,part=9,u=0.,a=0.,mode=0.):
        p=np.atleast_2d(p)
        b=np.empty((len(p),18))
        b[:,:3]=p;b[:,3:6]=n;b[:,6:9]=t
        for j,v in enumerate((size,bright,metal,col,cup,part,u,a,mode)):
            b[:,9+j]=v
        self.layers.append(b)
    def tube(self,p,q,w,c=.493,bright=1.12):
        t=_unit(q-p)
        m=max(2,int(np.ceil(np.linalg.norm(q-p)/(1.39*w))))
        v=(np.arange(m)+.5)/m
        n=_unit(np.cross(t,_X if abs(t[0])<.87 else _Y))
        # Pinched flutes twist around the shaft and catch alternating highlights.
        th=np.arange(m)*.783
        normals=np.cos(th)[:,None]*n+np.sin(th)[:,None]*np.cross(n,t)
        self.add(p+(q-p)*v[:,None],normals,t,w,bright+.152*np.sin(2.32*th),.971,c,.319)
    def band(self,p,n,r,m,w,col=.58,b=.1):
        e,h,a=_polar(n,m)
        self.add(p+r*e,e+b*n,h,w,1.417,.987,col,.33)
    def rail(self,p,q,w=.014):
        self.paths.append((np.linspace(p,q,7),2,w,.756))
    def hoop(self,p,n,r,w=.016,gain=.733):
        e,_,_=_polar(n,74)
        self.paths.append((p+r*np.vstack([e,e[:1]]),2,w,gain))
    def drum(self,j,p,r,depth,n):
        kick=(j==0)
        m=33 if kick else 21
        # Staggered scallops, top and bottom binding and tension screws.
        rows=(7,2,3,3,5)[j]
        for i in range(rows):
            u=(i+.5)/rows
            e,h,a=_polar(n,m,.46*(i%2))
            rad=r*(.961+.015*sin(pi*u))
            size=max(.87*depth/rows,4.91*r/m)
            self.add(p-u*depth*n+rad*e,e+n*(u-.5)*.51,n+.182*h,size,
                     .711+.349*np.cos(a*3+u*3.5)**4+.202*u,.126,.993,.732)
        for sign,offset in ((1,0.),(-1,-depth)):
            q=p+offset*n
            self.band(q,n,r,m+8,4.43*r/(m+8),.624,.82*sign)
            if sign==1:
                self.hoop(q+.014*n,n,r,.019 if kick else .013,.92)
            elif kick:
                self.hoop(q,n,r,.016,.75)
        lugs=10 if kick else 7
        e,h,a=_polar(n,lugs,.5)
        for u in np.linspace(.087,.913,(9,3,4,4,6)[j]):
            b=1.721 if u<.12 or u>.88 else .944
            self.add(p+n*(-depth*u)+e*(r+.012),e,n,.041 if kick else .026,
                     b,.981,.503,.241)
        # Petal grain spirals from the centre to the tension hoop.
        rings=6 if kick else 4
        for k in range(1,rings+1):
            u=(k-.44)/rings
            e,h,a=_polar(n,k*6,k*.351)
            peak=np.cos(a*5.+2.93*u)**4
            center=p+e*(r*u)+(.003-.011*u*u)*n
            c=(.98-.125*peak) if kick else (.883-.162*peak)
            self.add(center,n+.075*e,e+.72*h,r*.897/rings,
                     (.493 if kick else .72)+.231*peak+.159*u,.128+.116*peak,c,.251,
                     j,u,a,1.)
        self.add(p,n,_basis(n)[0],r*.203,.92,.3,.93,.32,j,0.,0.,1.)
        if kick:
            # Rose medallion floats with the resonant head, not the rim.
            for k,count in enumerate((7,11,15)):
                e,h,a=_polar(n,count,.61*k)
                u=.068+.106*k
                self.add(p+e*(r*u)+n*(.061-.016*k),n*.43+e,h+.48*n,
                         .039+k*.008,.991+.193*k,.20+.11*k,1.,.93,j,u,a,1.)
            e,h,a=_polar(n,43,.132)
            self.add(p+e*(r*.783)+.018*n,n,e+.251*h,.015,
                     1.338,.991,.673,.33,j,.783,a,1.)
    def plate(self,j,p,r,n):
        rows=(6,6,4,4)[j]
        for k in range(1,rows+1):
            u=(k-.50)/rows
            e,h,a=_polar(n,6*k,.41*k)
            z=r*(.096*(1.-u)+.104*np.exp(-18.*u*u))
            normal=n+e*(.096+3.74*u*np.exp(-18.*u*u))
            self.add(p+r*u*e+z*n,normal,e+.48*h,r*.861/rows,
                     .961+.34*(k%2)+.21*np.cos(a*4)**4,.98,.626,.225,
                     j+5,u,a,2.)
        # Thin beaten edge and the hammer marks around a small bell.
        e,h,a=_polar(n,rows*7)
        self.add(p+r*.993*e-.003*n,n+.162*e,h,4.43*r/(rows*7),
                 1.661,.993,.641,.18,j+5,1.,a,2.)
        if j==3:
            for k in range(2):
                e,h,a=_polar(n,23-7*k,k*.48)
                self.add(p+r*(.939-k*.31)*e-n*(.053+.008*k),n-.217*e,h,
                         .046,1.144,.938,.623,.25,8,.93-.31*k,a,3.)
        self.add(p+.183*r*n,n,_basis(n)[0],.203*r,1.039,.997,.54,.5,j+5,0.,0.,2.)
        self.tube(p-.039*_Y,p+.26*r*_Y,.020)
        self.band(p+.224*r*_Y,_Y,.028,6,.018,.561)
        self.tube(p+.256*r*_Y-.032*_X,p+.256*r*_Y+.032*_X,.017)
    def stand(self,p,foot,span,phase=0.):
        hub=foot+_Y*.238
        mid=hub+.56*(p-hub)
        self.tube(foot+.028*_Y,mid,.025)
        self.tube(mid,p,.018)
        self.rail(foot+.014*_Y,p,.015)
        for q in [hub,mid]:
            self.band(q,_Y,.028,6,.019,.612)
        for i in range(3):
            a=phase+i*tau/3
            toe=foot+span*V(cos(a),0.,sin(a))+.032*_Y
            self.tube(hub,toe,.025)
            self.add(toe,_Z,_Y,.029,.491,.444,.553,.33)


@lru_cache(None)
def _kit():
    g=_Builder()
    for i,row in enumerate(_DRUMS):g.drum(i,*row)
    for i,row in enumerate(_PLATES):g.plate(i,*row)
    # The booms sit behind the toms. Their feet clear both the shells and
    # the adjacent stands, so a sideways move can look right through the kit.
    for i,(p,r,n) in enumerate(_PLATES):
        foot=(V(-.927,0.,-.567),V(.909,0.,-.651),V(.057,0.,-.625),V(-1.105,0.,.416))[i]
        joint=foot+(p[1]-.215)*_Y
        g.stand(joint,foot,.221,i*.961)
        g.tube(joint,p,.023)
    q=_DRUMS[1][0]-.166*_DRUMS[1][3]
    g.stand(q,V(q[0],0.,q[2]),.247,.41)
    for side in (-1,1):
        g.tube(V(.361*side,.297,.235),V(.505*side,.033,.431),.027)
        p=V(.505*side,.033,.431)
        g.add(p,_Z,_Y,.03,.641,.588,.458,.271)
        g.tube(V(.0,.962,.076),V(.253*side,1.062,.109),.031)
    g.band(V(0.,.991,.082),_Y,.032,7,.023,.57)
    for a in (.17,2.32,4.48):
        e=V(cos(a),0.,sin(a))
        p=V(.824,.712,-.026)+e*.294
        q=V(.824,.037,-.026)+e*.358
        g.tube(p,p-.209*_Y+e*.052,.024)
        g.tube(p-.209*_Y+e*.052,q,.021)
        g.add(q,_Z,_Y,.031,.591,.861,.566,.37)
    return np.vstack(g.layers),tuple(g.paths)

def _plate_motion(i,u,a,dt):
    # The bell is bolted down. A rocking mode and two out-of-phase flexural
    # modes move the bow and rim independently about the cymbal post.
    swing=(.185,.128,.213,.059)[i]
    decay=np.exp(-(2.23 if i!=3 else 7.24)*dt)
    s=np.sin((19.+i*4.11)*dt+.26)
    wave=swing*decay*u*np.cos(a+i*2.44)*s
    flex=.043*decay*u*u*np.sin(a*3.+dt*42.1)
    return wave+flex

def _bloom(grow,p,t):
    n=len(p)
    (a,b,c,d,e,f,h,i,j,k),noise=seeds(n,1384)
    # A circular bow wave runs from the base of the resonant shell to the
    # far edges of the plates. Scatter reverses the same continuous path.
    order=.21*p[:,1]+.17*a+.048*(1.+np.cos(p[:,0]*5.+p[:,2]))
    v=S(order,.354+order,grow)
    v*=S(0.,.143,grow)
    spin=2.54*a+4.91*b+t*.994
    off=np.stack([.311*np.cos(spin)+.122*noise[0],
                  .184+.226*c+.111*noise[1],.324*np.sin(spin)+.084*noise[2]],1)
    return v,off,np.stack([4.72*(d-.5),3.42*(e-.5),6.11*(f-.5)],1)

def _angles(n,t):
    n=_unit(n)
    az=np.arctan2(n[:,0],n[:,2])
    el=np.arcsin(np.clip(n[:,1],-1.,1.))
    x=np.stack([np.cos(az),np.zeros(len(n)),-np.sin(az)],1)
    y=np.cross(n,x)
    roll=np.arctan2(-np.sum(t*x,axis=1),np.sum(t*y,axis=1))
    return np.stack([az,el,roll],1)

def _sparks(s,ages,grow,t,A,R,O,scale):
    # Only a few cool petals per strike. They rise freely, reach their apex
    # and curl away before the next stroke; there is no persistent state.
    n=104
    (a,b,c,d,e,f,h,i,j,k),noise=seeds(n,1895)
    part=np.repeat(np.arange(9),[19,24,6,6,6,14,10,8,11])
    source=np.array([row[0] for row in _DRUMS+_PLATES])[part]
    normal=np.array([row[-1] for row in _DRUMS+_PLATES])[part]
    axis=np.array([_basis(row[-1])[0] for row in _DRUMS+_PLATES])[part]
    ang=tau*a+.27*np.sin(3.6*t+.74*part)
    outward=np.cos(ang)[:,None]*axis+np.sin(ang)[:,None]*np.cross(normal,axis)
    age=ages[part]-.047*d
    life=np.where(part==8,.396,.683+.143*i)
    u=np.clip(age/life,0.,1.)
    size=(.011+.025*e**1.2)*S(-.005,.048,age)*S(1.,.486,u)*S(.6,.965,grow)
    high=np.where(part>=5,.146,.47)
    kick=part==0
    height=4.*u*(1.-u)*high*(.33+.66*b)
    radius=np.where(kick,.143,.044)+(.096+.148*f)*u
    lift=np.where(kick,.119+.29*u,.052+.21*u)
    p=source+outward*radius[:,None]+normal*lift[:,None]+height[:,None]*_Y
    p[:,0]=np.clip(p[:,0],-1.344,1.344)
    p[:,1]=np.minimum(2.069,p[:,1])
    head=normal+.286*outward+.21*noise[:3].T
    rot=_angles(head@R.T,outward@R.T)+np.stack([.41+1.71*a,.64+d,1.11+4.2*e],1)*u[:,None]
    s.petals(p@A.T+O,0,size*scale,18051,bright=1.71+.68*(1.-u),metal=.38,
             rpy=rot.T,spread=.035,close=True)

def play(s,t,B,pose,grow):
    """Append the ensemble to s. pose maps local metres into world space."""
    if grow<=.00001:return s
    pose=np.eye(4) if pose is None else np.asarray(pose,float)
    A,O=pose[:3,:3],pose[:3,3]
    scale=float(np.linalg.norm(A[:,0]))
    if scale<1.e-8:return s
    R=A/scale
    model,paths=_kit()
    p=model[:,:3].copy()
    n=model[:,3:6].copy()
    tangent=model[:,6:9].copy()
    size,light,metal,col,cup,part,u,a,mode=model[:,9:].T
    light=light.copy()
    # Alternating downbeat/kick and backbeat/snare. A descending tom fill
    # leads every fourth beat and gives way to the next left crash.
    ages=(B-np.array([0.,1.,2.75,3.25,3.5,0.,.5,2.5,0.]))%[2.,2.,4.,4.,4.,4.,1.,4.,.5]
    gate=S(.543,.949,grow)
    def trail(P,color,width,amp):
        if amp*gate>.002:s.trails.append((P@A.T+O,color,width*scale,float(amp*gate)))
    for P,c,w,b in paths:trail(P,c,w,b)
    for j,(q,r,depth,axis) in enumerate(_DRUMS):
        ii=(part==j)
        v=u[ii]
        dt=ages[j]
        attack=np.exp(-6.7*dt)
        # Fundamental mode has a nodal rim. A second short pulse travels
        # outwards across the membrane and catches the gilt inlay.
        ring=np.exp(-73.*(v-3.03*dt)**2)
        motion=(1.-v*v)*attack*np.cos(48.*dt+v*2.7)
        p[ii]+=(r*(.071*motion+.037*ring*attack))[:,None]*axis
        e=_unit(tangent[ii])
        n[ii]+=(.141*attack*np.sin(48.*dt+v*4.2))[:,None]*e
        light[ii]*=1.+.51*attack+.772*ring*np.exp(-2.31*dt)
        if j<=1:
            e,_,phi=_polar(axis,77)
            for delay in (.0,.117):
                age=dt-delay
                if not .0<age<.586:continue
                travel=age/.586
                radius=r*(.14+(.914 if j==0 else 1.06)*travel)
                P=q+axis*(.062+.172*travel)+e*radius
                P+=np.sin(phi*5.-age*8.3)[:,None]*axis*.0043
                energy=.85*np.sin(pi*travel)**.56*(1.-.44*travel)
                trail(np.vstack([P,P[:1]]),2 if delay==0. else 0,.014+.021*travel,energy)
    for j,(q,r,axis) in enumerate(_PLATES):
        ii=(part==5+j)&(mode==2)
        dt=ages[j+5]
        v=u[ii];ang=a[ii]
        shift=_plate_motion(j,v,ang,dt)
        if j==3:shift+=.082*np.exp(-9.*dt)*sin(20.1*dt)
        p[ii]+=axis*(shift*r)[:,None]
        e=_unit(p[ii]-q)
        n[ii]-=e*shift[:,None]
        tangent[ii]+=axis*(shift*.78)[:,None]
        light[ii]*=1.+np.exp(-5.92*dt)*(.414+.292*np.cos(ang*2.-dt*17.))
        e,_,phi=_polar(axis,74)
        P=q+r*e+axis*(r*_plate_motion(j,1.,phi,dt))[:,None]
        if j==3:P+=axis*r*.082*np.exp(-9.*dt)*sin(20.1*dt)
        trail(np.vstack([P,P[:1]]),2,.017,.783+.416*np.exp(-5.31*dt))
    rot=_angles(n@R.T,tangent@R.T)
    if grow<.999999:
        v,off,spin=_bloom(grow,p,t)
        p+=off*(1.-v)[:,None]
        p[:,1]+=.145*np.sin(pi*v)
        p[:,0]=np.clip(p[:,0],-1.321,1.321)
        p[:,1]=np.clip(p[:,1],size,2.085)
        p[:,2]=np.clip(p[:,2],-.93,.91)
        rot+=spin*(1.-v)[:,None]
        size=size*v**.69
        light*=.72+.28*v
    # Leave clearance for the curled lip at floor level, even during an
    # incomplete bloom. Keep the unscaled centres on the original shell.
    size=np.minimum(size,p[:,1]/1.208)
    out=s.petals(p@A.T+O,col,size*scale,4052,bright=light,rpy=rot.T,
                 spread=.021,metal=.24,close=True)
    out[:,10]=cup
    out[:,11]=metal
    if gate>.0:_sparks(s,ages,grow,t,A,R,O,scale)
    return s

