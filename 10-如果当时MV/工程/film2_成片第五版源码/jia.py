"""jia.py : houses, parapets, creepers and full trees, one make for the whole film.
Rows are (material, vertices); 9 columns where the shader wants local coordinates."""
import math, numpy as np
from math import pi, sin, cos
import kit
from kit import box, beam, tube, grid, lathe, rot, nz
import trees, sets

def uv(V,u,v,k): return np.column_stack((V[:,:6],u,v,np.broadcast_to(np.asarray(k,float),(len(V),))))

def turned(B,yaw,p):
    R=rot(0,yaw,0); O=[]
    for m,V in B:
        W=np.array(V,float); W[:,:3]=W[:,:3]@R.T+p; W[:,3:6]=W[:,3:6]@R.T; O.append((m,W))
    return O

def merge(A):
    """one array per material"""
    d={}
    for m,V in A:
        V=np.asarray(V,'f4')
        if m>=40 and V.shape[1]==6: V=np.column_stack((V,V[:,:3]))
        if m<40: V=V[:,:6]
        d.setdefault(m,[]).append(V)
    return [(np.concatenate(v),m) for m,v in d.items()]

def _wall(c,s,seed,h0,H):
    V=box(c,s); side=np.abs(V[:,3])>.6
    return 97,uv(V,np.where(side,V[:,2],V[:,0])+seed*7.31,V[:,1]-h0,H)

def _slope(B,x0,x1,z0,z1,y0,rise,lift=0.,ribs=True,sag=1.45):
    """tiles from the eave at z0 up to z1; lift raises the two corners"""
    L=math.hypot(z1-z0,rise); xm,hw=(x0+x1)/2,(x1-x0)/2
    def f(u,v):
        a=2*u-1
        return np.stack([x0+(x1-x0)*u,y0+rise*v**sag+lift*np.abs(a)**4*(1-v)**1.5,z0+(z1-z0)*v],-1)
    g=grid(f,13,8)
    if (g[:,4].mean())<0: g[:,3:6]*=-1
    B.append((57,uv(g,g[:,0],(g[:,2]-z0)/(z1-z0+1e-9)*L,4.)))
    if ribs:
        n=max(int((x1-x0)/.235),2); v=np.linspace(0,1,6)
        for u in (np.arange(n)+.5)/n:
            P=f(u+0*v,v)+[0,.022,0]; T=tube(P,.040,5); B.append((57,uv(T,T[:,0],(T[:,2]-z0)/(z1-z0+1e-9)*L,5.)))
            B.append((9,box(P[0]+[0,-.018,(-.012 if z1>z0 else .012)],(.085,.075,.03))))
    u=np.linspace(0,1,11); B.append((9,tube(f(u,0*u)-[0,.045,0],.034,6)))

def _ridge(B,x0,x1,y,z,up=.24):
    u=np.linspace(-1,1,19); X=(x0+x1)/2+(x1-x0)/2*u; Y=y+up*np.abs(u)**7
    for dy,r in ((.02,.075),(.11,.052),(.185,.062)): B.append((9,tube(np.stack([X*(1+0*dy),Y+dy,0*u+z],1),r,7)))
    for e in (-1,1):
        q=np.linspace(0,1,7); xe=x1 if e>0 else x0
        B.append((9,tube(np.stack([xe+e*.34*q,y+up+.17+.30*q**1.8,0*q+z],1),np.linspace(.062,.012,7),6)))

def _lattice(B,x,y,z,w,h,face,seed):
    """paper light in a wooden sash: frame, sill and transom stand proud"""
    V=box((x,y,z),(w,h,.024)); B.append((58,uv(V,(V[:,0]-x)/w,(V[:,1]-y)/h,seed)))
    o=.030*face
    for yy,k in ((y+h/2+.028,.062),(y-h/2-.032,.075)): B.append((9,box((x,yy,z+o),(w+.12,k,.095))))
    for xx in (x-w/2-.026,x+w/2+.026): B.append((9,box((xx,y,z+o),(.056,h+.05,.085))))

def house(x,y,z,w,h,d,yaw=0.,seed=0,gable=None,both=True,ribs=True):
    """white wall, black tile. Footprint w by d, eaves at h over the ground y."""
    r=np.random.default_rng(int(abs(seed*977+x*13.7+z*31.1))+5); B=[]; two=h>4.1
    rise=.27*d+.10; ov=.52; ma=r.random()<.62 if gable is None else gable
    B.append(_wall((0,h/2,0),(w,h,d),seed+x,0.,h)); B.append((3,box((0,.17,0),(w+.13,.44,d+.13))))
    x0,x1=(-w/2+.02,w/2-.02) if ma else (-w/2-.48,w/2+.48)
    for s in (-1,1): _slope(B,x0,x1,s*(d/2+ov),0.,h-.10,rise,0. if ma else .20,ribs)
    _ridge(B,x0+.1,x1-.1,h-.10+rise,0.,.10 if ma else .22)
    if ma:
        # horse-head gables: three steps each way, capped with tiles, the ends flicked up
        br=[0.,.24*d,.42*d,.5*d+.34]; top=[rise+.42,rise*.60+.30,rise*.20+.20]
        for e in (-1,1):
            X=e*(w/2+.02)
            for i in range(3):
                for s in ((0,) if i==0 else (-1,1)):
                    a,b=(-br[1],br[1]) if i==0 else sorted((s*br[i],s*br[i+1])); T=h+top[i]
                    B.append(_wall((X,(T+h-.9)/2,(a+b)/2),(.26,T-h+.9,b-a),seed+3+i,0.,T))
                    q=np.linspace(0,1,9); zz=a-.09+(b-a+.18)*q; fl=.13*(np.abs(2*q-1)**5)*(1. if i==0 else np.where(s*(2*q-1)>0,1.,0.))
                    for dx,dy,k in ((-.105,.02,.058),(.105,.02,.058),(0,.085,.066)): B.append((9,tube(np.stack([0*q+X+dx,T+dy+fl,zz],1),k,6)))
    else:
        for e in (-1,1):     # plain gable: a triangle of wall under the overhang
            v=np.linspace(0,1,9)
            def tri(u,vv):
                z0=-e*d*(u-.5)
                t=np.abs(z0)/(d/2+ov)
                top=h-.10+rise*(1-t)**1.45+.20*((w/2-.01)/x1)**4*t**1.5
                return np.stack([0*u+e*(w/2-.01),h-.12+vv*(top-h+.12),z0],-1)
            V=grid(tri,17,3); B.append((97,uv(V,V[:,2]+seed,V[:,1],h+rise)))
            for s in (-1,1): B.append((9,tube(np.stack([0*v+e*(w/2+.44),h-.17+rise*v**1.45,s*(d/2+ov)*(1-v)],1),.055,6)))
    n=3 if w>4.3 else 2; pw=w/n*.60
    for s in ((-1,1) if both else (1,)):
        Z=s*(d/2+.016)
        yy=h-1.02 if two else h-1.12
        for i in range(n):
            X=(i-(n-1)/2)*w/n*.93; _lattice(B,X,yy,Z,pw,1.14 if two else 1.08,s,abs(x)*3.1+z*7.7+i*1.37+s*.4+seed)
        for i in range(n+1): B.append((9,box(((i-n/2)*w/n*.95,h*.75 if two else h/2,s*(d/2+.03)),(.105,h*.5 if two else h,.10))))
        B.append((9,box((0,h-.30,s*(d/2+.05)),(w+.02,.15,.15))))
        for i in range(2*n+1): B.append((9,beam(((i/n-1)*w/2*.96,h-.40,s*(d/2+.02)),((i/n-1)*w/2*.96,h-.14,s*(d/2+.42)),.055,.07)))
        if two:
            m=h*.50; _slope(B,-w/2-.12,w/2+.12,s*(d/2+.86),s*(d/2+.02),m-.02,.34,.07,ribs,1.15)
            g=r.random()<.5
            if g:            # a gallery over the lower eave
                B.append((9,box((0,m+.50,s*(d/2+.30)),(w*.96,.075,.62))))
                for yy_,k in ((m+1.12,.060),(m+.64,.040),(m+1.00,.030)): B.append((9,box((0,yy_,s*(d/2+.57)),(w*.96,k,.055))))
                for i in range(int(w*.96/.155)): B.append((9,box((-w*.48+.08+i*.155,m+.84,s*(d/2+.57)),(.026,.40,.030))))
                for i in range(n+1): B.append((9,box(((i-n/2)*w*.955/n,(m+.5+h-.2)/2,s*(d/2+.57)),(.082,h-m-.68,.082))))
            for i in range(n):
                X=(i-(n-1)/2)*w/n*.93
                if (i+int(seed))%n==n//2:
                    for q in (-1,1): B.append((9,box((X+q*pw*.27,.98,s*(d/2+.03)),(pw*.50,1.62,.07))))
                    B.append((9,box((X,1.85,s*(d/2+.05)),(pw*1.2,.13,.13))))
                else: _lattice(B,X,1.18,Z,pw*.92,.98,s,abs(x)*1.7+i*2.9+z+11+seed)
    for e in (-1,1):         # a small window with an eyebrow of tile in the blank side
        V=box((e*(w/2+(.155 if ma else .012)),h*.62,d*.12),(.024,.62,.46)); B.append((58,uv(V,(V[:,2]-d*.12)/.46,(V[:,1]-h*.62)/.62,seed+e+60.5)))
        B.append((9,box((e*(w/2+(.20 if ma else .06)),h*.62+.40,d*.12),(.20,.07,.70))))
    return turned(B,yaw,np.array([x,y,z],float))

def parapet(top,x,z0,z1,side=1,winter=False,step=1.22):
    """stone railing along z over a curved deck: lotus posts, carved slabs, coping on little vases"""
    B=[]; n=max(int(round((z1-z0)/step)),1); Z=np.linspace(z0,z1,n+1); P=lambda z,h:np.stack([np.asarray(z)*0+x,top(np.asarray(z))+h,np.asarray(z)],-1)
    bud=[(.0,1.235),(.034,1.205),(.078,1.145),(.098,1.07),(.090,1.00),(.058,.965),(.082,.945),(.104,.92),(.104,.885)]
    for z in Z:
        y=float(top(np.array([z]))[0]); B.append((99,box((x,y+.42,z),(.205,.94,.205))))
        for f in (-1,1): B.append((99,box((x+f*.106,y+.46,z),(.012,.52,.125))))
        L=lathe(bud,1.,1.,14,.0); L[:,:3]+=(x,y,z); B.append((99,L))
        if winter: L=lathe([(0,1.262),(.05,1.235),(.094,1.165),(.100,1.13)],1.,1.,12,.0); L[:,:3]+=(x,y,z); B.append((26,L))
    for a,b in zip(Z[:-1],Z[1:]):
        c=np.linspace(a+.10,b-.10,4)
        for u,v in zip(c[:-1],c[1:]):
            B.append((99,beam(P(u,.245),P(v,.245),.085,.40)))
            for h,k,t in ((.045,.155,.10),(.455,.125,.065),(.655,.165,.105)): B.append((99,beam(P(u,h),P(v,h),k,t)))
            if winter: B.append((26,beam(P(u,.722),P(v,.722),.150,.045)))
        for t in (.30,.70):
            z=a+(b-a)*t; y=float(top(np.array([z]))[0]); L=lathe([(.030,.61),(.052,.585),(.036,.55),(.058,.515),(.040,.475)],1.,1.,10,.0); L[:,:3]+=(x,y,z); B.append((99,L))
        m=(a+b)/2; w=(b-a)*.27                     # a raised cloud panel on both faces of the slab
        for f in (-1,1):
            q=np.linspace(0,2*pi,41); rr=1+.10*np.cos(4*q); zz=m+w*np.cos(q)*rr; hh=.245+.115*np.sin(q)*rr
            B.append((99,tube(np.stack([0*q+x+f*.050,top(zz)+hh,zz],1),.013,5)))
    return B

def creeper(top,x,z0,z1,out,seed,n=46,long=1.9):
    """fig and ivy let down from the edge of the deck: stems, and rows for the leaves"""
    r=np.random.default_rng(abs(int(seed))*2+(seed<0)); B=[]; Q=[]; Dn=[]
    pat=r.uniform(z0,z1,max(n//9,2))
    for i in range(n):
        z=float(np.clip(r.choice(pat)+r.normal(0,.42),z0,z1)); L=long*r.beta(1.3,2.2)+.18; u=np.linspace(0,1,12); y0=float(top(np.array([z]))[0])-.06
        P=np.stack([0*u+x+out*(.035+.05*np.sin(u*3+i)**2),np.maximum(y0-L*u,.10),z+.10*L*np.sin(u*4.+i*1.7)+.05*np.sin(u*11+i)],1); B.append((22,tube(P,np.linspace(.010,.0035,12),4)))
        k=max(int(L*30),6); t=r.uniform(0,1,k)*10.99; j=t.astype(int); Q.append(P[j]+(P[j+1]-P[j])*(t-j)[:,None]+r.normal(0,.030,(k,3))+[out*.02,0,0]); Dn.append(np.column_stack([out*(.6+.5*r.random(k)),-.8+.4*r.random(k),r.normal(0,.6,k)]))
    Q,Dn=np.concatenate(Q),np.concatenate(Dn); m=len(Q)
    return B,kit.Sn.rows(Q,Dn,np.tile([out,.35,0.],(m,1))+r.normal(0,.25,(m,3)),r.uniform(.055,.105,m),r.uniform(.048,.085,m),r.random((m,4)))

def bloom(F,dup=2,k=1.45,seed=3):
    """blossom in clusters instead of single dots: every flower a little larger, with companions close by"""
    F=np.asarray(F,'f4'); r=np.random.default_rng(seed); O=[F.copy()]; s=np.linalg.norm(F[:,3:6],axis=1,keepdims=True)
    for i in range(dup):
        G=F.copy(); G[:,:3]+=r.normal(0,1,(len(F),3))*s*2.5; q=r.permutation(len(F)); G[:,3:12]=F[q,3:12]; G[:,12:14]=np.clip(F[:,12:14]*r.uniform(.72,1.12,(len(F),1)),0,1); O.append(G)
    O=np.concatenate(O); O[:,3:12]*=k*r.uniform(.78,1.15,(len(O),1)); return O.astype('f4')

def orchard(L,seeds=(5,8,13,21)):
    """trees at (x,y,z,height): {seed: rows that place the wood}, all blossoms"""
    W={}; F=[]
    for i,(x,y,z,h) in enumerate(L):
        sd=seeds[i%len(seeds)]; f=sets.base(sd)[2]; k=h/2.75; R=rot(0,i*2.399+.4,0)*k; W.setdefault(sd,[]).append(np.r_[x,y-.04,z,R[:,0],R[:,1]*(.94+.13*((i*7)%5)/4),R[:,2],0,0,0,0])
        q=np.array(f,float); q[:,:3]=f[:,:3]@R.T+[x,y-.04,z]
        for a in (3,6,9): q[:,a:a+3]=f[:,a:a+3]@R.T
        F.append(q)
    return {k:np.array(v,'f4') for k,v in W.items()},np.concatenate(F).astype('f4')

# ---------------------------------------------------------------- the waterfront by the landing
def gatewall():
    """the landing of the hero shot with its garden wall cut to the part round the moon gate"""
    import inspect, ferry3 as F
    s=inspect.getsource(F.place)
    for a,b in (('X, Y0, Y1 = 27., .90, 4.05','X, Y0, Y1 = 6.4, .90, 4.05'),('(54, .16, .62)','(12.8, .16, .62)'),('(u-.5)*54*s','(u-.5)*12.8*s'),('np.arange(-24, 24.01, .17)','np.arange(-6.3, 6.31, .17)'),
                ('(-27, Y1+.50, ZW), (27, Y1+.50, ZW)','(-6.4, Y1+.50, ZW), (6.4, Y1+.50, ZW)'),('np.linspace(-27, 27, 270)','np.linspace(-6.4, 6.4, 64)')):
        assert s.count(a)==1,a; s=s.replace(a,b)
    g=dict(vars(F)); exec(s,g); return g['place']()

def clear(V,cols=3):
    """without the trees that stood where the covered walk is now"""
    V=np.asarray(V)
    if V.shape[1]>9: q=V[:,:3]; k=(q[:,0]>7.2)&(q[:,2]>-14.2); return V[~k]
    T=V.reshape(-1,3,V.shape[1]); q=T[:,:,:3].mean(1); k=(q[:,0]>7.2)&(q[:,2]>-14.2); return T[~k].reshape(-1,V.shape[1])

def sweep(V):
    """boughs that reach out over the berth are drawn back over the bank, wood and flowers alike: no cut ends, and nobody on the boat stands in a branch"""
    X=np.array(V)
    k=np.maximum(X[:,2]+9.8,0)
    X[:,2]=-9.8+np.minimum(X[:,2]+9.8,0)+1.16*np.tanh(k/1.16)
    X[:,0]+=np.sign(X[:,0])*k*.59
    X[:,1]+=k*.34
    return X

def garden_wall(x0,x1,z,seed=0,y=.92):
    """low white wall with a rolling top and lattice openings"""
    B=[]; n=max(int((x1-x0)/.30),6); X=np.linspace(x0,x1,n+1); top=lambda x:2.42+.22*np.sin((np.asarray(x)-x0)*2*pi/3.1+seed)
    def face(s): return lambda u,v:np.stack([x0+(x1-x0)*u,y+(top(x0+(x1-x0)*u))*v,0*u+z+s*.13],-1)
    for s in (-1,1):
        V=grid(face(s),n*2,5); V[:,3:6]=(0,0,s); B.append((97,uv(V,V[:,0]+seed*3.7,V[:,1]-y,2.62)))
        P=np.stack([X,y+top(X)+.05,0*X+z+s*.13],1); B.append((9,tube(P,.070,6)))
    B.append((9,tube(np.stack([X,y+top(X)+.15,0*X+z],1),.085,7)))
    for x,s in ((x0,-1),(x1,1)):
        h=top(x)
        V=grid(lambda u,v:np.stack([0*u+x,y+h*v,z-s*.26*(u-.5)],-1),2,2)
        B.append((97,uv(V,V[:,2]+seed,V[:,1]-y,2.62)))
    V=grid(lambda u,v:np.stack([x0+(x1-x0)*u,y+top(x0+(x1-x0)*u),z+.13-.26*v],-1),n*2,2)
    B.append((9,V))
    for x in np.arange(x0+1.3,x1-.8,2.35): _lattice(B,x,y+1.42,z+.14,.95,.82,1,x*1.3+40.2)
    B.append((3,box(((x0+x1)/2,y+.13,z),(x1-x0,.30,.36))))
    return B

def bamboo(x0,x1,z0,z1,n,seed,y=.9):
    r=np.random.default_rng(seed); B=[]; P=[]; D=[]
    for i in range(n):
        b=np.array([r.uniform(x0,x1),y,r.uniform(z0,z1)]); H=r.uniform(4.2,7.0); a=r.uniform(0,6.28); l=r.uniform(.25,.9); u=np.linspace(0,1,12)
        Q=b+np.stack([l*np.cos(a)*u**2.2,H*u-.18*l*u**3,l*np.sin(a)*u**2.2],1); B.append((96,tube(Q,np.linspace(.040,.008,12),6)))
        for f in np.linspace(.32,1.,15):
            c=np.array([np.interp(f,u,Q[:,k]) for k in range(3)])
            for j in range(2):
                an=r.uniform(0,6.28); L=r.uniform(.45,.95)*(1.15-.5*f); e=c+np.array([cos(an)*L,.10*L-.12,sin(an)*L]); k=int(r.integers(10,17)); t=r.uniform(.25,1.05,k)[:,None]
                P.append(c+(e-c)*t+r.normal(0,.07,(k,3))); D.append(np.array([cos(an)*.6,-.75,sin(an)*.6])+r.normal(0,.35,(k,3)))
    P,D=np.concatenate(P),np.concatenate(D); m=len(P); return B,kit.Sn.rows(P,D,r.normal(size=(m,3)),r.uniform(.15,.27,m),r.uniform(.018,.030,m),r.random((m,4)))

def _rock(p,k,r):
    a=r.uniform(0,6.28,9); q=r.uniform(.7,1.3,3)*k*np.array([1.15,.72,.95])
    def f(u,v):
        th,ph=u*2*pi,(v-.5)*pi; d=1+.16*np.sin(2*th+a[0])*np.cos(ph)+.13*np.sin(3*th+a[1]+2*ph)+.09*np.sin(5*th+a[2]-3*ph)+.05*np.sin(9*th+a[3]+5*ph)
        return np.stack([q[0]*d*np.cos(ph)*np.cos(th),q[1]*d*np.sin(ph),q[2]*d*np.cos(ph)*np.sin(th)],-1)+p
    return grid(f,17,11)

def revet(x0,x1,zt,zb,seed,rocks=True):
    """dressed stone bank leaning back from the water: courses, a ledge at the water line,
    tumbled boulders, reeds and ferns; nothing ruler-straight. rows are for the leaf mesh"""
    r=np.random.default_rng(seed); B=[]; P=[]; D=[]; U=[]; Ls=[]; Ws=[]
    def n1(x,c,k): return np.sin(x*c+k)*.5+np.sin(x*c*2.3+k*1.7)*.3+np.sin(x*c*5.1+k*.6)*.2
    bulge=lambda x,v:.05*n1(x,.9,seed)*np.sin(pi*v)
    def face(u,v):
        X=x0+(x1-x0)*u; return np.stack([X,1.06-1.44*v,zt+(zb-zt)*v**1.15+bulge(X,v)],-1)
    V=grid(face,int((x1-x0)*3)+2,14); V[:,3:6]*=np.where(V[:,5:6]<0,-1,1); B.append((99,V))
    x=x0
    while x<x1-.1:                                   # coping stones, each a little out of line
        w=min(r.uniform(.8,1.5),x1-x); B.append((99,box((x+w/2,1.075+r.uniform(-.012,.012),zt+.03+r.uniform(-.02,.03)),(w-.015,.15,.46)))); x+=w
    x=x0
    while x<x1-.1:                                   # a course that steps forward just above the water
        w=min(r.uniform(.7,1.4),x1-x)
        if r.random()<.82: B.append((99,box((x+w/2,.17+r.uniform(-.02,.03),zb-.10+r.uniform(0,.10)),(w-.02,.24,.42))))
        x+=w
    if rocks:
        x=x0+r.uniform(.2,.9)
        while x<x1:
            for j in range(int(r.integers(1,5))): B.append((99,_rock(np.array([x+r.normal(0,.35),r.uniform(-.10,.07),zb+.22+abs(r.normal(0,.20))]),r.uniform(.12,.34),r)))
            x+=r.uniform(.9,3.1)
    x=x0+.3
    while x<x1-.2:                                   # green: reeds in the shallows, grass on the ledge, ferns in the joints
        kind=r.random(); m=int(r.integers(26,60))
        if kind<.40: b=np.array([x,-.05,zb+.36]); s_,L,W_=(.20,.05,.10),(.45,.95),(.010,.018); up=np.array([0,1.,.05])
        elif kind<.72: b=np.array([x,.28,zb+.02]); s_,L,W_=(.17,.015,.07),(.16,.36),(.008,.014); up=np.array([0,1.,.30])
        else: b=np.array([x,r.uniform(.45,.95),zt+(zb-zt)*.35]); s_,L,W_=(.13,.07,.02),(.14,.30),(.022,.040); up=np.array([0,.25,1.])
        P.append(b+r.normal(0,1,(m,3))*s_); D.append(up+r.normal(0,.30,(m,3))); Ls.append(r.uniform(*L,m)); Ws.append(r.uniform(*W_,m)); x+=r.uniform(.45,1.7)
    P,D=np.concatenate(P),np.concatenate(D); m=len(P); return B,kit.Sn.rows(P,D,np.tile([0.,.2,1.],(m,1))+r.normal(0,.3,(m,3)),np.concatenate(Ls),np.concatenate(Ws),r.random((m,4)))

def lantern(p,k=1.,pole=None):
    B=[]; q=lathe([(.05,-.20),(.12,-.185),(.165,-.10),(.178,0),(.165,.10),(.12,.185),(.05,.20)],1.,1.,18,.0); q[:,:3]=q[:,:3]*k+p; B.append((98,q))
    for h in (-.215,.215): B.append((9,box((p[0],p[1]+h*k,p[2]),(.12*k,.030,.12*k))))
    B.append((9,tube([(p[0],p[1]-.22*k,p[2]),(p[0],p[1]-.42*k,p[2])],[.014*k,.003],5)))
    if pole is not None:
        x,z=pole; B+=[(9,tube([(x,.9,z),(x,p[1]+.62*k,z)],[.042,.030],8)),(9,tube([(x,p[1]+.55*k,z),(p[0],p[1]+.60*k,p[2])],.018,6)),(9,tube([(p[0],p[1]+.60*k,p[2]),(p[0],p[1]+.2*k,p[2])],.005,4))]
    else: B.append((9,tube([(p[0],p[1]+.2*k,p[2]),(p[0],p[1]+.60*k,p[2])],.005,4)))
    return B

def waterfront(walk=True):
    """both sides of the landing. walk = the covered walk stands at x 5..22, so what is there sits further back"""
    A=[]; O=[]; s=1.2 if walk else 0.
    for e in (-1,1): A.append(_wall((e*6.52,(.9+4.35)/2,-13.2),(.34,3.45,.72),e*3+5,.9,3.45)); A.append((9,box((e*6.52,4.42,-13.2),(.52,.16,.92))))
    A+=house(-9.75,.92,-15.4,5.7,5.5,4.7,seed=11,gable=True); A+=garden_wall(-16.9,-12.75,-13.3,1); B,q=bamboo(-16.8,-12.9,-16.6,-13.9,34,5); A+=B; O.append(q)
    A+=house(-19.7,.92,-15.5,5.0,3.5,4.6,seed=6,gable=False); A+=house(-25.3,.92,-15.4,5.6,5.8,4.8,seed=4,gable=True)
    A+=house(9.6,.92,-15.4-s,5.3,5.7,4.6,seed=8,gable=False); A+=house(15.0,.92,-15.3-s,4.9,3.7,4.6,seed=3,gable=True); A+=house(20.4,.92,-15.5-s,5.4,5.4,4.7,seed=9,gable=True)
    A+=garden_wall(23.4,29.4,-13.5,2); B,q=bamboo(23.6,29.2,-17.2,-14.2,40,8); A+=B; O.append(q)
    for a,b,zt,zb,sd in ((-28.,-13.9,-9.62,-9.02,3),(-10.7,-2.62,-9.62,-9.02,7),(2.62,4.95,-9.62,-9.02,9),(4.95,22.1,-9.12,-8.78,12),(22.1,24.2,-9.62,-9.02,15)):
        B,q=revet(a,b,zt,zb,sd); A+=B; O.append(q)
    for i in range(6): A.append((99,box((-13.6+.52*i,.93-.17*i-.55,-9.28+.03*i),(.56,1.1,.95))))            # a side stair down to the water
    for x in (-12.6,-5.1,3.7): A+=[(99,lathe([(0,1.52),(.07,1.50),(.11,1.42),(.10,1.34),(.085,1.24),(.10,1.12),(.10,.9)],1.,1.,14,.0)+np.r_[x,0,-9.95,0,0,0][None])]
    for x,z in ((-7.6,-10.15),(-14.9,-10.2),(-22.6,-10.2)): A+=lantern(np.array([x+.42,2.95,z+.18]),1.15,(x,z))
    for x,y,z in ((-11.6,3.02,-12.35),(-7.9,3.02,-12.35),(-26.9,3.12,-12.35),(-23.7,3.12,-12.35)): A+=lantern(np.array([x,y,z]),1.05)
    return A,np.concatenate(O)
