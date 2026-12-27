"""共用渡口。船头朝 +x，人面朝 +z，角度均用弧度，长度用米。
boat 甲板 y=.22，空场 x=-.8..2.2。篷 x=-2.08..-.86，纸窗中心
(-1.47,.82,±.60)，灯用 lamp_at。draw=[water_light(lamp_at(p,yaw),lamp)]。
tiny('two') 的 p 在男方脚下。du 不含 far，另加 far 即可。
"""
import math
from math import pi, sin, cos
import numpy as np
import cv2
import kit
from kit import box, beam, tube, grid, place, rot, nz, I4, mg
import sets
import trees
import jia

if 'mat_g.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_g.glsl')

LAMP = (-2.60,1.12,.32)
HE = np.array([0.,.22,-8.52])
BRIDGE = (26.,0.,-4.55)
RADIUS = 3.20
DECK = .22
def _cache(s,k,fn):
    k=('gong',k)
    if k not in s.set_: s.set_[k]=fn()
    return s.set_[k]

def _mesh(s,V):
    V=np.asarray(V,'f4')
    if V.shape[1]==6: V=np.column_stack((V,V[:,:3]))
    b=s.c.buffer(V.tobytes())
    return (s.c.vertex_array(s.p[0],[(b,'3f 3f 3f','p','n','r')]),
            s.c.vertex_array(s.d[0],[(b,'3f 24x','p')]))

def _group(s,items):
    d={}
    for m,V in items:
        V=np.asarray(V,'f4')
        if V.shape[1]==6: V=np.column_stack((V,V[:,:3]))
        d.setdefault(m,[]).append(V)
    return [(_mesh(s,np.concatenate(a)),m) for m,a in d.items()]

def _oval(p,r,n=16):
    def f(u,v):
        a=v*(2*pi)
        b=(u-.5)*pi
        return np.stack([np.cos(b)*np.sin(a),np.sin(b),np.cos(b)*np.cos(a)],-1)*r+p
    return grid(f,10,n+1)

def _round(x,y,z,profile,depth=.75,n=24):
    def f(u,v):
        a=v*2*pi
        r=np.interp(u,np.linspace(0,1,len(profile)),np.asarray(profile)[:,1])
        h=np.interp(u,np.linspace(0,1,len(profile)),np.asarray(profile)[:,0])
        return np.stack((x+r*np.cos(a),y+h,z+depth*r*np.sin(a)),-1)
    return grid(f,len(profile),n+1)

def _profile(rows,n=24,fold=0.):
    """Rings specified by (height, centre x,z, half width, depth)."""
    a=np.linspace(0,2*pi,n+1)[None]
    y,x,z,r,d=np.asarray(rows,float).T[:,:,None]
    grain=np.sin(a*9+y*2)+.45*np.cos(15*a-3*y)
    rr=1.+fold*grain
    xyz=np.stack((x+rr*r*np.cos(a),y+a*0,z+rr*d*np.sin(a)),-1)
    return kit.lux._ring(xyz)

def _person(s,g):
    # A high nape, a bound topknot and two small loops well behind the crown.
    head=[_profile([(1.429,0,.078,.002,.001),(1.433,0,.073,.020,.017),
                   (1.442,0,.058,.035,.039),(1.456,0,.038,.053,.057),
                   (1.481,0,.019,.066,.078),(1.503,0,.014,.074,.084),
                   (1.537,0,.009,.077,.083),(1.574,0,.003,.079,.092),
                   (1.615,0,-.009,.071,.082),(1.648,0,-.02,.039,.044),
                   (1.650,0,-.02,.002,.002)],32),
          _profile([(1.488,0,.089,.006,.004),(1.498,0,.097,.011,.013),
                    (1.504,0,.099,.010,.014),(1.527,0,.088,.008,.005),
                    (1.539,0,.084,.006,.002)],14),
          _oval((0,1.571,-.023),(.088,.100,.108)),
          _oval((0,1.527,-.067),(.072,.082,.064))]
    if g:
        for side in (-1,1):
            head.extend([_oval((side*.054,1.646,-.083),(.052,.064,.053)),
                         _oval((side*.047,1.672,-.065),(.04,.042,.041)),
                         tube([(side*.076,1.628,-.048),(side*.097,1.558,-.026),
                               (side*.085,1.484,-.018),(side*.094,1.425,-.004)],
                              [.02,.012,.006,.0007],6),
                         tube([(side*.075,1.651,-.12),(side*.16,1.682,-.15)],.004,6)])
        head.append(_oval((0,1.53,-.123),(.054,.065,.044)))
    else:
        head += [_round(0,0,-.045,[(1.63,.047),(1.675,.041),(1.69,.056),
                       (1.73,.058),(1.75,.035),(1.752,0)],1),
                 tube([(-.122,1.704,-.038),(.106,1.693,-.044)],.005,7)]
    # Interlocked forearms lie inside one hanging fold of each sleeve.
    w=.83 if g else 1.
    body=[_profile([(.79,0,-.01,.166,.138),(.91,0,-.005,.162,.129),
                    (1.02,0,0,.136,.114),(1.10,0,0,.148,.116),
                    (1.235,0,.01,.181,.125),(1.30,0,.004,.194,.119),
                    (1.342,0,0,.199,.105),(1.373,0,0,.165,.091),
                    (1.405,0,0,.075,.078),(1.443,0,0,.054,.052),
                    (1.495,0,0,.053,.055)],32,.024),
          _round(0,0,0,[(.97,.151),(.99,.158),(1.032,.149),(1.04,.14)],.82)]
    for side in (-1,1):
        def sleeve(h,x,z,r,d):
            # With the forearms crossed the cuffs hang at different heights.
            low=max(0.,(1.33-h)*1.46)
            return h+side*.053*low,side*x*w,z+side*.022*low,r*(.91 if g else 1.),d
        body += [_profile([sleeve(.64 if g else .72,.181,.113,.008,.023),
                    sleeve(.695 if g else .76,.18,.108,.044,.092),
                    sleeve(.83,.187,.097,.060,.133),
                    sleeve(.925,.193,.081,.067,.144),
                    sleeve(1.035,.192,.046,.071,.136),
                    sleeve(1.119,.193,.008,.067,.102),
                    sleeve(1.248,.179,0,.063,.093),
                    sleeve(1.325,.164,0,.053,.078),
                    sleeve(1.355,.146,0,.035,.052),
                    sleeve(1.37,.127,0,.01,.02)],22,.044),
                 _profile([sleeve(.735,.122,.198,.038,.028),
                    sleeve(.815,.119,.187,.092,.047),
                    sleeve(.936,.095,.183,.116,.067),
                    sleeve(1.026,.089,.18,.111,.069),
                    sleeve(1.089,.065,.173,.084,.07),
                    sleeve(1.102,.042,.179,.057,.04),
                    sleeve(1.111,.036,.16,.017,.011)],20,.037),
                 tube([(side*.052,1.417,.032),(side*.079,1.35,.101),
                       (-side*.013,1.23,.140),(-side*.128,1.10,.07)],
                      [.016,.019,.017,.012],8)]
    hair=len(body)
    if g:
        body.append(_profile([(.65,.024,-.229,.002,.005),(.719,.012,-.208,.017,.013),
                     (.886,.011,-.172,.034,.018),(1.072,0,-.149,.055,.026),
                     (1.267,0,-.141,.060,.037),(1.43,0,-.116,.064,.052),
                     (1.515,0,-.086,.050,.045),(1.568,0,-.067,.03,.033)],18,.12))
        for side in (-1,1):
            body.append(tube([(side*.03,1.437,-.114),(side*.058,1.212,-.147),
                   (side*.046,1.043,-.171),(side*.05,.923,-.182),(side*.028,.724,-.227)],
                   [.012,.011,.009,.006,.0007],7))
    # No shoe meshes. Only the shaded inner hem in contact with the ground.
    hem=_profile([(0.,0,.003,.043,.077),(.010,0,.007,.052,.086),
                  (.028,0,.004,.059,.083),(.069,0,0,.063,.073),
                  (.145,0,0,.048,.049)],24,.087)
    for part in body:
        part[:,1]-=.019*np.clip((part[:,1]-1.10)/.27,0.,1.)
    clothes=np.concatenate(body[:hair]+[_round(0,0,-.01,[(1.34,.062),(1.424,.050),(1.498,.054)],1.1)])
    if g:
        # Tag the trailing hair in local texture space, not by a cutoff
        # plane through both shoulders.
        locks=np.concatenate(body[hair:])
        hair_uv=locks[:,:3].copy()
        hair_uv[:,1]+=1.
        clothes=np.vstack([np.column_stack([clothes,clothes[:,:3]]),np.column_stack([locks,hair_uv])])
    return (_mesh(s,clothes),_mesh(s,np.concatenate(head)),_mesh(s,hem),_Silk(s,g))

class _Silk:
    """One continuous pleated skirt. Fixed topology, only ~400 points move."""
    def __init__(self,s,g):
        a=np.arange(48,dtype='f4')[None]*(2*pi/48)
        h=np.array([.016,.027,.052,.108,.231,.40,.56,.75,.89,.98,1.02],'f4')[:,None]
        k=np.maximum(1-h,0.)
        self.a,self.h,self.k=a,h,k
        r=1+(.028+.043*k)*(np.sin(10*a+2*h+.52*np.sin(4*a))+.63*np.sin(15*a-2.2*h)+.28*np.sin(21*a))
        self.x=np.cos(a)*r*(.148+(.056 if g else .048)*k**2)
        self.z=np.sin(a)*r*(.124+.022*k**3)-.005*k
        self.y=h+.006*k**5*(np.sin(5*a)+.65*np.cos(11*a))
        self.drape=(np.sin(a)+.062*np.sin(3*a))*k**1.74
        self.arch=np.cos(a)**2*k**4
        self.leg=np.cos(a)*k**1.52
        self.flare=k**2.7*(.5+.5*np.cos(6*a))
        i=np.arange(self.x.size,dtype='i4').reshape(self.x.shape)[:-1]
        j=np.roll(i,-1,axis=1)
        idx=np.stack((i,j,j+48,i,j+48,i+48),-1).ravel()
        self.views=[]
        idx=s.c.buffer(idx.tobytes())
        for _ in range(6):
            b=s.c.buffer(reserve=self.x.size*9*4)
            v=s.c.vertex_array(s.p[0],[(b,'3f 3f 3f','p','n','r')],idx)
            d=s.c.vertex_array(s.d[0],[(b,'3f 24x','p')],idx)
            self.views.append((b,(v,d)))
        self.i=0

    def pose(self,feet,sway,bob,breeze):
        (z0,y0),(z1,y1)=feet
        ext=math.hypot(.028,(z1-z0)*.5)-.028
        x=self.x+self.h*sway+self.flare*breeze
        y=self.y+.42*(y1+y0)*self.k**2+.37*(y1-y0)*self.leg+self.h*bob+.21*ext*self.arch
        z=self.z+self.k**1.37*(z1+z0)*.5+1.19*ext*self.drape+.19*(z1-z0)*self.leg
        xyz=np.stack((x,y,z),-1)
        du=np.roll(xyz,-1,0)-np.roll(xyz,1,0)
        du[0]=xyz[1]-xyz[0]
        du[-1]=xyz[-1]-xyz[-2]
        dv=np.roll(xyz,-1,1)-np.roll(xyz,1,1)
        N=nz(np.cross(du,dv))
        buf,v=self.views[self.i]
        self.i=(self.i+1)%len(self.views)
        buf.write(np.concatenate((xyz,N,xyz),-1).astype('f4').tobytes())
        return v

def _step(d):
    """56% stance. In stance p.z + z is constant. Swing is C1 at both ends."""
    phase=(d+.252)%.9
    u=max(0.,(phase-.504)/.396)
    return .252-phase+.9*u*u*(3-2*u), .063*sin(pi*u)**2

def _stride(d):
    """Local z and lift of the left/right inner hems at travelled distance d."""
    feet=[_step(d),_step(d+.45)]
    # Half-swings leave both hems down at the pier, at the turn onto
    # the deck, and three steps later at the forward standing mark.
    for mark,j in ((0.,1),(1.8,1),(3.15,0)):
        delta=d-mark
        if abs(delta)<.198:
            u=abs(delta)/.198
            feet[j]=(math.copysign(.45*u*u*(3-2*u),delta)-delta,.048*sin(pi*u)**2)
    return feet

def tiny(s, who, p, yaw, t, walk=None):
    """Foot origin, heading 0 along +z, signed metres. 'two' uses his origin."""
    if who=='two':
        return (tiny(s,'he',p,yaw,t,walk)+tiny(s,'she',np.asarray(p)+rot(0,yaw,0)[:,0]*.55,yaw,t,walk))
    g=who=='she'
    body,head,lining,cloth=_cache(s,('people',g),lambda:_person(s,g))
    mat=51 if g else 50
    h=.947 if g else 1.
    M=place(p,yaw,k=(.945 if g else 1.,h,1.))
    d=0. if walk is None else float(walk)
    phase=d*(2*pi/.9)
    feet=_stride(d)
    sway=.018*sin(phase)+.003*sin(t*1.73)
    breath=.004*sin(t*1.95+g)
    bob=.010*(cos(2*phase)-1.)+breath
    twist=.056*sin(phase)+.014*sin(1.45*t)
    torso=M@place((sway,bob,0),twist,-.55*sway,.008*sin(t+.5))
    pivot=(0,1.433,0)
    turn=torso@place((0,1.450 if g else 1.433,.024),-.4*twist+.06*sin(t*.81+g),rx=.095+.04*sin(t*1.1+g))@place((0,-pivot[1],0))
    skirt=cloth.pose(feet,sway,bob,.023*sin(t*1.97+g))
    O=[(body,mat,torso,True),(head,mat,turn,True),(skirt,mat,M,True)]
    for j,(z,y) in enumerate(feet):
        O.append((lining,mat,M@place(((j-.5)*.120,y,z)),True))
    return O

def held(who, p, yaw, t, eye, walk=None, lean=(0.,0.), reach=1.08, spin=0., grey=0.):
    """An umbrella hugged to the breast. The figures stay plain silhouettes with folded sleeves: no arm, no hand. The foot of the stick is lost in the
    sleeves, it rests against the shoulder that is turned from the lens, and the paper is over the head. lean: how far the top bends, (sideways, forward)"""
    p=np.asarray(p,float)
    g=who=='she'
    M=rot(0,yaw,0)
    away=(p-np.asarray(eye,float))*[1,0,1]
    away=M.T@(away/max(np.linalg.norm(away),1e-6))
    ph=0. if walk is None else float(walk)*(2*pi/.9)
    on=0. if walk is None else 1.
    # it rises and rolls with the step, the paper a little after the breast
    foot=np.array([.018*sin(ph)*on,(1.00 if g else 1.05)+.010*(cos(2*ph)-1.)*on+.004*sin(t*1.95),.180])
    d=np.array([.14*math.tanh(2.5*away[0]+.8)+lean[0]+.016*sin(ph-.6)*on+.007*sin(1.3*t),1.,-.125+lean[1]+.012*sin(2*ph-1.)*on+.006*sin(1.9*t+1.)])
    axis=nz(M@d)
    return kit.axis_umb(p+M@foot+axis*reach,axis,spin,1.,grey)

def _boat(s):
    """Shaoxing black-awning boat. Blunt lifted ends, strakes, a working deck of
    loose boards, three tarred bamboo hoods that lap over each other down to the
    gunwale, a paper light in the middle one, scull, quant pole and rolled mat."""
    def rail(u):
        x=(u*2-1)
        e=np.maximum(0.,(abs(x)-.62)/.38)
        return 3.24*x,.225+.30*e**2.1+.06*e**2.1*(x<0),.700*(1-.80*np.abs(x)**3.4)
    def hull(u,v):
        x,h,b=rail(u)
        # flat floor, round bilge, a little flare below the rail
        a=(v*2-1)
        side=np.sign(a)*np.abs(a)**.62
        keel=(.50-.30*np.abs(x/3.24)**4)
        y=h-keel*(1-np.abs(a)**3.6)
        return np.stack([x,y,side*b*(.80+.20*np.abs(a)**1.7)],-1)
    H=[grid(hull,141,49)]
    B,D,P=[],[],[]
    for end in (0.,1.):
        # transom boards close the two square ends
        q=hull(np.full(33,end),np.linspace(0,1,33))
        k=np.linspace(0,1,33)
        H.append(grid(lambda u,v:np.stack([np.interp(v,k,q[:,0]),np.interp(v,k,q[:,1])*(1-u)+q[0,1]*u,
                       np.interp(v,k,q[:,2])],-1),2,33))
        x0=q[0,0]
        B.append(box((x0*.985,q[0,1]+.012,0),(.13,.045,2*abs(q[0,2])+.05)))
    lap=lambda v,k:hull(np.linspace(.004,.996,120),np.full(120,v))+[0,0,0]
    for sign in (-1,1):
        g=lambda a:.5+.5*sign*a
        for a,r in ((.985,.014),(.90,.010),(.80,.010),(.68,.009)):
            H.append(tube(lap(g(a),0),r,7))
        # rubbing strake and gunwale; open where people step aboard
        for low,high in ([(0.,.30),(.55,1.)] if sign<0 else [(0.,1.)]):
            x,h,b=rail(np.linspace(low,high,90))
            B.append(tube(np.stack([x,h+.020,(b+.004)*sign],1),.026,10))
            D.append(grid(lambda u,v:np.stack([np.interp(u,np.linspace(0,1,90),x),
                 np.interp(u,np.linspace(0,1,90),h)+.075*v-.004,
                 np.interp(u,np.linspace(0,1,90),b-.030)*sign],-1),90,2))
            B.append(tube(np.stack([x,h+.074,(b-.030)*sign],1),.013,8))
        for x in np.arange(-2.7,2.9,.62):
            if abs(x+1.47)<.95 or (sign<0 and -1.0<x<.4): continue
            _,h,b=rail(np.array([x/6.48+.5]))
            D.append(box((x,h[0]+.035,sign*(b[0]-.052)),(.045,.09,.042)))
    # loose boards across the deck, each with its own width and a shadow gap
    r=np.random.default_rng(63)
    x=-3.10
    while x<3.10:
        w=r.uniform(.115,.165)
        c=min(x+w/2,3.14)
        _,h,b=rail(np.array([c/6.48+.5]))
        slope=np.arctan2(rail(np.array([(c+.05)/6.48+.5]))[1][0]-rail(np.array([(c-.05)/6.48+.5]))[1][0],.1)
        V=box((0,0,0),(w-.007,.024,2*(b[0]-.030)))
        V=np.column_stack((V[:,:3]@rot(0,0,slope).T,V[:,3:6]@rot(0,0,slope).T))
        V[:,:3]+=(c,h[0]-.012+r.uniform(-.002,.002),0)
        D.append(V)
        x+=w
    # hawser, coiled and led to the bow post
    a=np.linspace(0,15*pi,240)
    q=.085+.0026*a
    P.append(tube(np.stack([2.52+1.08*q*np.cos(a),.262+.0012*a+.003*np.sin(a*3),.02+q*np.sin(a)],1),.0088,6))
    P.append(tube([(2.64,.30,.10),(2.80,.315,.09),(2.93,.42,.03),(2.95,.50,.0)],.0088,6))
    B.append(tube([(2.95,.24,0),(2.95,.56,0),(2.95,.575,0)],[.038,.034,.020],14))
    # quant pole along the offside rail and the scull over the quarter
    q=np.linspace(0,1,26)
    P.append(tube(np.stack([-.70+3.5*q,.335+.02*np.sin(pi*q)+.10*q**6,.575-.20*q**5],1),.019,9))
    for k in np.arange(.06,.98,.085):
        P.append(tube([(-.70+3.5*k-.008,.335+.02*sin(pi*k)+.10*k**6,.575-.20*k**5),(-.70+3.5*k+.008,.335+.02*sin(pi*k)+.10*k**6,.575-.20*k**5)],.0225,9))
    B.append(tube([(-3.02,.42,-.20),(-3.02,.60,-.20)],[.028,.018],10))
    loom=np.stack([-2.42-1.90*q,.86-.80*q-.10*np.sin(pi*q),-.24+.05*q],1)
    B.append(tube(loom,np.interp(q,[0,.4,1],[.019,.026,.030]),10))
    def blade(u,v):
        w=.09+.10*np.sin(.5*pi*np.clip(u*1.15,0,1))
        return np.stack([-4.10-.95*u,.17-.44*u-.02*np.sin(pi*u),-.193+(v-.5)*w],-1)
    B.append(grid(blade,16,3)); B.append(grid(lambda u,v:blade(u,1-v)-[0,.018,0],16,3))
    # lamp: bamboo that bends under the weight of a silk globe
    x,y,z=LAMP
    q=np.linspace(0,1,30)
    crook=np.stack([x-.02*np.sin(pi*q),.25+1.36*np.sin(q*pi*.56)/np.sin(pi*.56)*1.0-.02*q,-.14+.46*q**2.6],1)
    crook[-1,1]=1.60; crook[-2,1]=1.602
    P.append(tube(crook,np.interp(q,[0,1],[.019,.0085]),9))
    B.append(tube([(x,1.335,z),(x,1.60,z)],.0036))
    for gg in (-1,1):
        B.append(_round(x,y,z,[(gg*h,r_) for h,r_ in ((.168,.088),(.176,.098),(.184,.098),
                  (.188,.080),(.202,.076),(.206,.040),(.218,.016),(.219,0))],1.,36))
    for i in range(12):
        a=i*pi/6
        B.append(tube([(x,.905,z),(x+.009*cos(a),.83,z+.009*sin(a)),
                    (x+.020*cos(a)+.008,.775+.010*cos(3*a),z+.020*sin(a))],[.0032,.003,.0014],5))
    def lantern(u,v):
        a=v*pi*2
        b=(u-.5)*2
        r_=.156*(1.-.425*b**2-.012*np.cos(12*a)+.005*np.sin(b*89))
        return np.stack([x+r_*np.cos(a),y+b*.180,z+r_*np.sin(a)],-1)
    lamp=grid(lantern,63,97)
    # hoods: x range, how proud of each other, how far the mat comes down
    def hood(x0,x1,out,down,sag=0.):
        def f(u,v):
            a=(v*2-1)
            t=np.abs(a)
            w=.655+out
            th=np.clip(t/.80,0,1)*pi/2            # crown, then straight down the flank
            y=1.02+(.455+out)*np.cos(th)**.92-np.clip((t-.80)/.20,0,1)*(1.02-down)
            zz=np.sign(a)*(w*np.sin(th)**.96)
            X=x0+(x1-x0)*u
            return np.stack([X,y-.016*np.sin(pi*u)*sag+.004*np.sin(X*41.+a*9.),zz+.0035*np.sin(X*23.+a*14.)],-1)
        return f
    R=[]
    mid=hood(-2.045,-.895,.034,1.205)
    parts=[(hood(-2.31,-1.95,.0,.30),5),(hood(-.99,-.66,.0,.30),5),(mid,9)]
    for f,n in parts:
        R.append(grid(f,n*3,97))
        R.append(grid(lambda u,v:f(u,1-v)-[0,.010,0],n,97))
        for u,rr in ((0.,.0165),(1.,.0165),(.5,.0075)):
            P.append(tube(f(np.full(80,u),np.linspace(0,1,80))+[0,.004,0],rr,8))
        for vv in (.17,.33,.5,.67,.83):
            P.append(tube(f(np.linspace(0,1,12),np.full(12,vv))+[0,.007,0],.0062,6))
    # split-cane lashings where the hoods lap
    for X in (-2.0,-.945):
        for vv in np.linspace(.12,.88,9):
            p=mid(np.array([np.clip((X+2.045)/1.15,0,1)]),np.array([vv]))[0]
            P.append(tube([p+[-.030,.012,0],p+[0,.019,0],p+[.030,.012,0]],.0042,5))
    W=[]
    for sign in (-1,1):
        z=sign*.60
        W.append(box((-1.47,.82,z),(1.16,.752,.012)))
        # flank under the paper: tarred mat, with worn posts and a sill
        f=lambda u,v:np.stack([-2.02+1.10*u,.25+.215*v,sign*(.655+.004*np.sin(u*30.))+0*u],-1)
        R.append(grid(f if sign>0 else (lambda u,v:f(1-u,v)),20,4))
        for xx in (-2.035,-.905): B.append(tube([(xx,.24,sign*.645),(xx,1.225,sign*.645)],.021,9))
        B.append(box((-1.47,.462,sign*.630),(1.15,.036,.080)))
        B.append(box((-1.47,1.186,sign*.625),(1.15,.030,.050)))
        for yy in (.492,1.15): B.append(box((-1.47,yy,sign*.612),(1.12,.011,.01)))
        for xx in (-1.996,-1.938,-1.002,-.943): B.append(box((xx,.82,sign*.612),(.010,.706,.012)))
        for xx in (-1.969,-.972):
            for yy in np.arange(.51,1.15,.048): B.append(box((xx,yy,sign*.612),(.056,.006,.011)))
        # the lifted mat, rolled under the eave and tied up
        P.append(tube([(-2.0,1.205,sign*.672),(-1.7,1.199,sign*.675),(-1.2,1.200,sign*.675),(-.94,1.206,sign*.672)],.036,14))
        for k in range(14):
            b=k/14*2*pi
            P.append(tube([(-2.0,1.205+.036*sin(b),sign*.672+.036*cos(b)),(-.94,1.206+.036*sin(b),sign*.672+.036*cos(b))],.0042,5))
        for xx in (-1.80,-1.14):
            b=np.linspace(0,2*pi,21)
            B.append(tube(np.stack([b*0+xx,1.202+.042*np.sin(b),sign*.673+.042*np.cos(b)],1),.0045,6))
            B.append(tube([(xx,1.165,sign*.69),(xx+.004,1.085,sign*.692)],[.0042,.0022],5))
        # benches inside
        H.append(box((-1.47,.391,.408*sign),(1.03,.05,.289)))
    # hanging mat across the after opening
    for h in np.arange(.24,1.44,.0184):
        half=.60 if h<1.02 else .60*math.sqrt(max(0,1-((h-1.02)/.44)**2))
        P.append(tube([(-2.012,h,-half),(-2.012,h,half)],.0094,6))
    for zz in (-.47,-.157,.157,.47):
        P.append(tube([(-2.022,.24,zz),(-2.022,1.02+.43*math.sqrt(1-(zz/.60)**2),zz)],.005,5))
    return _group(s,[(55,np.concatenate(H)),(9,np.concatenate(B)),(59,np.concatenate(R)),(95,np.concatenate(D)),
                     (96,np.concatenate(P)),(53,np.concatenate(W)),(52,lamp)])

def _curtain(sign):
    """One half of the cloth at the bow end of the cabin. It hangs from a cane under the hood; the origin is on the cane."""
    def f(u,v):
        z=sign*(.012+.606*u)
        top=1.02+.435*np.sqrt(np.maximum(0.,1.-(z/.640)**2))**.92-.012
        hang=np.clip(v,0,1)
        y=top+(.375+.010*np.sin(z*19.)-top)*hang
        deep=.25+.75*hang**.8
        gather=1.-.10*hang*(1.-u)**2                 # the two halves part a little towards the hem
        x=(.020*np.sin(z*37.+.8*np.sin(3.*y))+.011*np.sin(z*71.+2.*y+1.))*deep+.012*hang
        return np.stack([x,y-1.40,sign*(np.abs(z)*gather+.030*hang**2*(1.-u))],-1)
    V=grid(f,97,33)
    return V

def lamp_at(p, yaw):
    return np.asarray(p,float)+rot(0,yaw,0)@LAMP

def boat(s, p, yaw, t, lamp=1., she=None, two=False, plank=0.):
    M=place(p,yaw)
    A=[]
    for v,m in _cache(s,'boat',lambda:_boat(s)):
        if m==53:
            a=float(she if she is not None else two)
            A.append((v,54 if two else 53,M,True,dict(burn=float(lamp),clp=(0.,0.,0.,max(0.,a)))))
        elif m==52: A.append((v,m,M,False,dict(burn=float(lamp))))
        else: A.append((v,m,M,True))
    for k,(v,rod) in enumerate(_cache(s,'curtain',lambda:[(_mesh(s,np.column_stack((V,V[:,:3]+[-.700,1.40,0]))),k) for k,V in enumerate((_curtain(-1),_curtain(1)))])):
        # a slow swing with the boat and a little draught, the halves not quite together
        a=.030*sin(1.05*t+.7*k+p[0]*.3)+.016*sin(2.3*t+1.9*k)+.022
        A.append((v,48,M@place((-.700,1.40,0),0.,a,0.),True,dict(burn=float(lamp))))
    if plank>0:
        def board():
            V=[box((u,-.021,-.5),(.151,.042,1.)) for u in (-.234,-.078,.078,.234)]
            for u in (-.22,.22): V.append(box((u,-.057,-.52),(.044,.039,.9)))
            return _mesh(s,np.concatenate(V))
        v=_cache(s,'plank',board)
        A.append((v,33,M@place((-.475,.248,-.62),.16,k=(1,1,1.04*min(plank,1.))),True))
    return A

def water_light(p, lamp=1., t=None):
    """Reflection pass only. Each glint lives at the ray's water intercept.
    kit then ripples, filters and depth-tests this along with the real lamp.
    """
    def draw(s,cm,VP,eye,ts,q):
        if eye[1]>=0 or lamp<=0: return
        def build():
            prog=s.c.program(vertex_shader="""#version 430
uniform mat4 VP;uniform vec3 C,eye;out vec3 pos;out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID&1)*2-1,gl_VertexID-1-(gl_VertexID&1));
    vec2 f=normalize(C.xz-eye.xz+vec2(1.e-5,0.));
    vec2 r=vec2(f.y,-f.x);
    uv=vec2(p.x,(p.y+1.)*.5);
    pos=vec3(C.x,0.,C.z)+vec3(r.x,0.,r.y)*p.x*2.05;
    pos.y=uv.y*6.;
    gl_Position=VP*vec4(pos,1.);gl_ClipDistance[0]=pos.y;
}""",fragment_shader="""#version 430
in vec3 pos;in vec2 uv;uniform vec3 C,eye;uniform float gain,T;out vec4 o;
"""+kit.NOISE[:kit.NOISE.index('vec3 fogc')]+"""
void main(){
    vec3 w=mix(eye,pos,-eye.y/max(pos.y-eye.y,.0001));
    vec2 f=normalize(C.xz-eye.xz+vec2(1.e-5,0.));
    vec2 r=vec2(f.y,-f.x);
    vec2 g=vec2(dot(w.xz,r),dot(w.xz,f));
    float a=vn(w.xz*2.2+vec2(T*.43,T*.16));
    float u=dot(w.xz-C.xz,r)+(.5-a)*.39;
    float v=pos.y-C.y;
    float band=exp(-u*u/(.034+.064*abs(v))-.65*abs(v));
    float root=exp(-18.*u*u-v*v*2.4);
    float ed=(1.-smoothstep(.80,1.,abs(uv.x)))*(1.-smoothstep(.68,1.,uv.y));
    float s=vn(g*vec2(3.9,31.)+vec2(.24*T,1.52*T+2.7*a));
    float h=vn(g*vec2(9.,64.)-vec2(.5*T,T*1.65-2.*s));
    float l=vn(w.xz*17.+T*.26);
    float peak=smoothstep(.545,.815,s*.48+h*.34+l*.18);
    float focus=1.-smoothstep(.04,.33,length(fwidth(g)));
    float light=.16*root+band*(.048+mix(.11,peak*peak*2.7,focus));
    o=vec4(vec3(1.,.424,.083)*ed*gain*light,0.);
}""")
            return prog,s.c.vertex_array(prog,[])
        prog,vao=_cache(s,'water',build)
        s.put(prog,C=tuple(map(float,p)),VP=VP.T,eye=tuple(map(float,eye)),
              T=float(ts if t is None else t),gain=float(lamp))
        c=s.c
        c.enable(mg.BLEND)
        c.blend_func=mg.ONE,mg.ONE
        s.rf[1].depth_mask=False
        vao.render(mg.TRIANGLE_STRIP,vertices=4)
        s.rf[1].depth_mask=True
        c.disable(mg.BLEND)
    return draw

def _uv(V,u,v,kind):
    return np.column_stack((V,u,v,np.full(len(V),float(kind))))

def _window(c,w,h,seed):
    V=box(c,(w,h,.026))
    return _uv(V,(V[:,0]-c[0])/w,(V[:,1]-c[1])/h,seed)

def _roof(A,x,y,z,w,d,rise,hip=.18,up=.25):
    """Lift the four corners from the eave line and draw in the upper hip."""
    for side in (-1,1):
        def sheet(u,v):
            a=u*2-1
            Y=y+rise*v**1.61+up*abs(a)**5*(1.-.67*v)
            return np.stack([x+w*a*(1.-hip*v),Y,z+side*d*(1.-v)],-1)
        V=grid(sheet,15,7)
        A.append((57,_uv(V,V[:,0],V[:,2],4)))
        u=np.linspace(0,1,15)
        P=sheet(u,0*u)
        A.append((9,tube(P,.074,6)))
        for sgn in (0,1):
            P=sheet(u*0+sgn,u)
            A.append((9,tube(P,.087,6)))
        def end(u,v):
            a=2*u-1
            Y=y+rise*v**1.61+up*(.18+.82*a*a)*(1-v)**2+.33*up*v
            return np.stack([x+side*w*(1.-hip*v),Y,z+a*d*(1.-v)],-1)
        V=grid(end,9,6)
        A.append((57,_uv(V,V[:,2],V[:,0],4)))
        P=end(u,0*u)
        A.append((9,tube(P,.071,6)))
    a=np.linspace(-1.,1.,21)
    P=np.stack([x+(w*(1-hip)+.12)*a,y+rise+.075+up*.36*abs(a)**5+.16*abs(a)**15,0*a+z],1)
    A.append((9,tube(P,.094,7)))

def _house(A,x,y,z,h,w):
    A.extend(jia.house(x,y,z,w,h,w*.86,0.,seed=x*.7+z*1.3))

def _tower(A,x,z,H,levels,seed):
    """Octagonal storeys, descending scale, tiled skirts and a ringed finial."""
    a=np.arange(9)*pi/4+.18
    def ring(r,y):
        return np.stack((x+r*np.cos(a),a*0+y,z+r*np.sin(a)),1)
    A.append((3,_round(x,0,z,[(-.4,3.35),(H,3.27),(H+.14,3.58),(H+.37,3.40)],1,8)))
    y=H+.35
    for level in range(levels):
        f=1-level*.075
        height=f*2.63
        base=ring(2.03*f,y)
        A.append((9,_round(x,0,z,[(y,2.21*f),(y+.18,2.21*f),(y+.25,2.*f),
                           (y+height,2.*f)],1,8)))
        for j in range(8):
            p,q=base[j],base[j+1]
            A.append((9,tube([p,p+[0,height,0]],.082*f,6)))
            V=_window((0,0,0),.64*f,1.16*f,seed+21.45*level+j*4.6)
            c=(p+q)/2
            ang=pi/2.-a[j]-pi/8
            move=rot(0,ang,0)
            V[:,:3]=V[:,:3]@move.T+c+[0,height*.53,0]+move[:,2]*.163
            V[:,3:6]=V[:,3:6]@move.T
            A.append((58,V))
        for i in range(2):
            r=(2.25+.23*i)*f
            A.append((9,_round(x,0,z,[(y+height-.79+i*.16,r),(y+height-.69+i*.16,r)],1,8)))
        def roof(u,v):
            k=u*8
            aa=np.floor(k)*pi/4+.18
            g=k%1.
            r=f*(3.35-(3.03 if level==levels-1 else 1.64)*v)
            Y=y+height+f*(-.58+(.46*(2*g-1)**6)*(1-v)+
                              (1.93 if level==levels-1 else .98)*v**1.72)
            return np.stack([x+r*((1-g)*np.cos(aa)+g*np.cos(aa+pi/4)),Y,
                             z+r*((1-g)*np.sin(aa)+g*np.sin(aa+pi/4))],-1)
        V=grid(roof,65,6)
        A.append((57,_uv(V,V[:,0]+V[:,2],V[:,1],4)))
        u=np.linspace(0,1,65)
        A.append((9,tube(roof(u,0*u),.069,6)))
        for j in range(8):
            v=np.linspace(0,1,8)
            P=roof(0*v+j/8,v)
            P[0,1]+=.22
            A.append((9,tube(P,.075*f,7)))
        y+=height
    y+=.72*f
    profile=[(y-.2,.255),(y+.32,.221)]
    for i in range(7):
        profile.extend(((y+.33+i*.159,.25-.017*i),(y+.404+i*.159,.083)))
    A.append((9,_round(x,0,z,profile+[(y+1.74,.076),(y+2.31,.004)],1,12)))

def _knoll(A,x,z,w,h,r):
    """Occlude the foundations with a low, irregular wooded bank."""
    def hill(u,v):
        a=u*2*pi
        b=v*pi/2
        R=w*np.cos(b)*(1.+.06*np.sin(7*a+z)+.045*np.cos(13*a))
        return np.stack([x+R*np.cos(a),-.31+h*np.sin(b),z+.71*R*np.sin(a)],-1)
    V=grid(hill,54,8)
    V[:,3:6]*=-1
    A.append((57,_uv(V,V[:,0],V[:,2],-1)))
    for i in range(26):
        a,b=r.uniform(0,2*pi),r.uniform(.42,.96)
        p=(x+w*b*cos(a),h*math.sqrt(1-b*b)-.48,z+w*.7*b*sin(a))
        H=r.uniform(1.6,4.21)
        V=_oval(p,(H*.56,H,H*.58),9)
        V[:,1]+=.23*np.sin(V[:,0]*7.)*np.sin(V[:,2]*9.+z)
        V[:,3:6]=nz((V[:,:3]-p)/np.square([.56,1.,.58]))
        A.append((57,_uv(V,V[:,0],V[:,2],-1)))

def _noise(x,z,seed):
    """Smooth lattice noise, 0..1, without a seam round the horizon."""
    T=np.random.default_rng(seed).random((256,256))
    i,j=np.floor(x).astype(int),np.floor(z).astype(int)
    u,v=x-i,z-j
    u,v=u*u*u*(u*(6*u-15)+10),v*v*v*(v*(6*v-15)+10)
    g=lambda a,b:T[(i+a)&255,(j+b)&255]
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v

def _ranges(nu=2000,nv=120):
    """Four long ridges, one behind the other, on real relief: broad shoulders,
    a few leading heads, gullies down the flanks. r = (share of the ridge's own
    height, ridge number 0..1, 0), so mist can lie at the foot of every one."""
    N=_noise
    def fold(x,z,f,seed,o=3):
        y,a=0.,1.
        for k in range(o):
            y=y+a*N(x*f+5.3*k,z*f-3.7*k,seed+k)
            a*=.42
            f*=2.15
        return y/1.6
    def land(u,v):
        a=u*2*pi
        bend=np.clip((abs(np.sin(a))-.63)/.26,0.,1.)
        bend=bend*bend*(3-2*bend)
        R=64.+18.*bend+(56.-18.*bend)*v
        x,z=R*np.sin(a),R*np.cos(a)
        best=np.full(R.shape,-9.)
        rel=np.zeros(R.shape)
        lay=np.zeros(R.shape)
        for i,(r0,H,wd,f) in enumerate(((73.,5.4,6.0,1/15.),(85.,9.6,7.5,1/19.),(99.,15.5,9.,1/24.),(113.,22.5,9.5,1/30.))):
            cx,cz=r0*np.sin(a),r0*np.cos(a)
            c=r0+18.*bend*(1-(r0-64)/56)+5.*(N(cx/17.+i*9,cz/17.,60+i)-.5)
            n=fold(cx+31*i,cz-17*i,f,70+7*i)
            head=np.clip((n-.40)/.42,0,1)
            top=H*(.26+1.02*head**1.35)
            top=top*(1+.30*(N(cx*.21+i*7,cz*.21,120+i)-.5)+.09*(N(cx*.52-i,cz*.52,130+i)-.5)+.025*(N(cx*1.25,cz*1.25+i,140+i)-.5))   # broken rock along the crest, no ruled slopes
            d=(R-c)/wd
            gul=1-abs(2*N(x*.33+z*.11+i*3,z*.33-x*.11,90+i)-1)
            fine=1-abs(2*N(x*.80,z*.80+i,95+i)-1)
            y=top*np.exp(-np.abs(d)**1.55*(1.05+.55*gul))*(1-.10*gul*np.clip(abs(d)*2,0,1))
            y=y+(.055*(fine-.5)+.10*(gul-.5))*top*np.exp(-d*d*1.5)
            m=y>best
            best=np.where(m,y,best)
            rel=np.where(m,y/np.maximum(H*.80,1.),rel)
            lay=np.where(m,i/3.,lay)
        land.r=np.stack([np.clip(rel,0,1.4),lay],-1)
        return np.stack([x+7,best-1.2,z-4],-1)
    V=grid(land,nu,nv)
    c=land.r
    C=np.stack([c[:-1,:-1],c[1:,:-1],c[1:,1:],c[:-1,:-1],c[1:,1:],c[:-1,1:]],2).reshape(-1,2)
    V[:,3:6]*=np.where(V[:,4:5]<0,-1.,1.)
    # Carry exposed banks down into the water on BOTH boundaries. Match the
    # exact vertices and mist coordinates of the old net at each join.
    ranges=[_uv(V,C[:,0],C[:,1],0.)]
    T=ranges[0].reshape(nu-1,nv-1,6,9)
    for edge,sign in ((T[:,0,0],-1),(T[:,-1,5],1)):
        p=np.vstack((edge,edge[0]))
        radial=nz(p[:,[0,2]]-[7.,-4.])
        def skirt(u,v):
            t=v if sign>0 else 1.-v
            r=t*(3.2+1.1*np.sin(31*u*2*pi)+.52*np.cos(73*u*2*pi))
            y=p[:,1:2]*(1.-t)-1.5*t
            return np.stack([p[:,:1]+sign*r*radial[:,:1],y,p[:,2:3]+sign*r*radial[:,1:]],-1)
        S=grid(skirt,nu,3)
        S[:,3:6]*=np.where(S[:,4:5]<0,-1.,1.)
        j=np.arange(nu-1)[:,None,None]+np.array([0,1,1,0,1,0])
        t=np.arange(2)[None,:,None]+np.array([0,0,1,0,1,1])
        S=_uv(S,(p[j,6]*(1.-t*.5 if sign>0 else t*.5)).ravel(),
              np.broadcast_to(p[j,7],(nu-1,2,6)).ravel(),0.)
        ranges.append(S.reshape(nu-1,-1,9)[np.maximum(p[:-1,1],p[1:,1])>-.02].reshape(-1,9))
    return np.concatenate(ranges)

def _disk(name,fn,*more):
    """Heavy meshes are kept beside the film between runs, keyed by this source."""
    import hashlib,os,pickle
    here=os.path.dirname(os.path.abspath(__file__))
    key=hashlib.md5(b''.join(open(os.path.join(here,f),'rb').read() for f in ('gong.py','jia.py','sets.py','zhen.py','film3_a.py','film3_h.py')+more)).hexdigest()[:12]
    f=os.path.join(here,'..','st',f'mesh_{name}_{key}.pkl')
    if os.path.exists(f):
        try: return pickle.load(open(f,'rb'))
        except Exception: pass
    d=fn()
    if os.path.isdir(os.path.dirname(f)):
        q=f+f'.{os.getpid()}'
        pickle.dump(d,open(q,'wb'),4)
        os.replace(q,f)
    return d

def _far(s):
    return _group(s,_disk('ridge',_far_items))+_group(s,_disk('far',lambda:_far_items(9)))

def _far_items(part=0):
    import zhen
    A=[]
    if part in (1,2,3): return [(m,V) for V,m in jia.merge(zhen.marks()[part-1])]
    r=np.random.default_rng(1947)
    if part==0: A.append((57,_ranges()))
    if part==0: return [(57,_uv_any(A[0][1]))]
    for i,(x,z,w,h,n) in enumerate(((-23,-47,14,5,6),(36,44,16,3.7,5),(69,-20,11,4.2,7),(-97,37,11,4.,4))):
        _knoll(A,x,z,w,h,r)
        _tower(A,x,z,h-.5,n,i*91.1)
    for x,z,n in ((2,-40,6),(44,-34,5),(-34,-28,4),(9,39,6),(-33,35,5),(52,24,3)):
        A.extend(zhen.island(x,z,n*6+5,10.4,.815,int(abs(x)+abs(z))))
        for j in range(n):
            xx=x+(j-(n-1)/2)*6+r.uniform(-.23,.23)
            zz=z+r.uniform(-1.25,1.25)
            _house(A,xx,.781,zz,r.choice([3.04,5.28])+r.uniform(-.18,.27),r.uniform(4.22,5.22))
    d={}
    for m,V in A:
        V=np.asarray(V,'f4')
        d.setdefault(m,[]).append(np.column_stack((V,V[:,:3])) if V.shape[1]==6 else V)
    return [(m,np.concatenate(v)) for m,v in d.items()]

def _uv_any(V):
    V=np.asarray(V,'f4')
    return np.column_stack((V,V[:,:3])) if V.shape[1]==6 else V

def far(s, season, t, lights=0., marks=(1,2,3), off=None):
    """The same skysill through all seasons. Snow, haze and tone come from pal.
    marks: 1 the pavilion at the end of the water, 2 the gallery, 3 its lotus leaves, gone in winter (zhen.py)."""
    if off is not None:                      # the same town seen from a place off the canal: the ridges stay round the lens, the town lies at off
        O=far(s,season,t,lights,())
        return O[:1]+[(v,m,place(off)@M,*o) for v,m,M,*o in O[1:]]
    if marks:
        more=[]
        for k in [k for k in marks if k!=3 or season!='winter']: more+=[(v,m,I4,k==2) for v,m in _cache(s,('far',k),lambda:_group(s,_disk('far%d'%k,lambda:_far_items(k),'film3_a.py','film3_c.py')))]
        return far(s,season,t,lights,())+more
    return [(v,m,I4,False,dict(burn=float(lights))) if m==58 else (v,m,I4,False)
            for v,m in _cache(s,'far',lambda:_far(s))]

def birds(s, t, t0, a, b, n=9):
    """An uneven skein of teal. The leader crosses a and b at 6 m/s."""
    def bird():
        def wing(u,v):
            tip=np.sqrt(np.maximum(0.,1.-u**3))
            z=.010-.24*u**2.9+(.040+.047*np.sin(pi*u))*tip*(1.-2.*v)
            return np.stack([.492*u,.080*np.sin(pi*u)-.052*u**3-.024*v**2,z],-1)
        feathers=[grid(wing,14,5)]
        for j in range(5):
            p=np.array([.303+.025*j,.059-.011*j,-.05-.023*j])
            q=np.array([.383+.023*j,-.04-.010*j,-.22-.019*j])
            feathers.append(beam(p,q,.027,.007))
        core=[_oval((0,0,0),(.048,.049,.161),10),_oval((0,.031,.143),(.033,.036,.045),9),
              tube([(0,.025,.16),(0,.02,.23)],[.021,.003],6),
              tube([(0,.008,-.12),(0,.017,-.23)],[.031,.009],6)]
        return _mesh(s,np.concatenate(feathers)),_mesh(s,np.concatenate(core))
    wing,body=_cache(s,'bird',bird)
    d=np.subtract(b,a)
    e=nz(d)
    travel=6.*(t-t0)
    M=place(np.asarray(a)+e*travel,math.atan2(d[0],d[2]),rx=-math.asin(float(e[1])))
    O=[]
    for i in range(n):
        j=(i+1)//2
        bank=.16*sin(t*.97+i*2.82)
        flap=16.48*(t-t0)+4.82*i
        glide=kit.sm(-.5,.4,cos(t*1.72+.8*i))
        s1=(-1)**i*j*(1.08+.053*sin(i*16.83))
        offset=(s1+.13*sin(t+i)*min(1,i),.393*sin(2.4*i)+.072*sin(t+2*i)*min(1,i),-j*1.39-.55*sin(i*4.35))
        B=M@place(offset,ry=.042*sin(t*.72+i),rz=bank,k=.86+.126*cos(4*i))
        O.append((body,56,B,False))
        beat=.16+(.07+.58*glide)*sin(flap)
        for sign in (-1,1):
            O.append((wing,56,B@place((0,0,0),rz=sign*beat,k=(sign,1,1)),False))
    return O

def _bridge(A,winter):
    """A stone humpback. One clear circular bore with a stepped bank ramp,
    a smaller flood arch and a continuous parapet over both spans."""
    def top(z):
        u=np.asarray(z)+4.55
        return 4.15-np.where(u<0,.078,.0103)*u*u
    # The high shore abutment meets the rear path before the garden wall.
    spans=[(-4.55,3.2,39),(6.85,1.73,23)]
    west,east=-10.94,12.93
    for center,r,n in spans:
        def soffit(u,v):
            a=v*pi
            return np.stack((24.45+3.1*u,r*np.sin(a),center+r*np.cos(a)),-1)
        A.append((99,grid(soffit,3,n*4+1)))
        for side in (-1,1):
            bx=26+1.55*side
            def face(u,v):
                a=u*pi
                z=center+r*np.cos(a)
                return np.stack([0*z+bx,r*np.sin(a)*(1-v)+top(z)*v,z],-1)
            A.append((99,grid(face,n*4+1,2)))
            for j in range(n):
                def voussoir(u,v):
                    a=(j+.018+u*.964)*pi/n
                    g=np.interp(v,[0,.12,.27,.78,.92,1],[.0,.0,.045,.324,.365,.365])
                    d=np.interp(v,[0,.12,.27,.78,.92,1],[-.016,.052,.087,.087,.056,-.015])
                    return np.stack([bx+d*side,(r+g)*np.sin(a),center+(r+g)*np.cos(a)],-1)
                A.append((99,grid(voussoir,5,6)))
            a=np.linspace(0,pi,n*4+1)
            for k in (.011,.408,.493):
                P=np.stack([bx+.042*side+0*a,(r+k)*np.sin(a),center+(r+k)*np.cos(a)],1)
                A.append((99,tube(P,.032 if k>.1 else .018,7)))
        for bx in (24.84,27.16):
            a=np.linspace(0,pi,n*4+1)
            A.append((99,tube(np.stack([bx+0*a,(r+.052)*np.sin(a),center+(r+.052)*np.cos(a)],1),.058,9)))
    for a,b in [(west,-7.75),(-1.35,5.12),(8.58,east)]:
        for x in (24.45,27.55):
            def face(u,v):
                z=a+(b-a)*u
                return np.stack([0*z+x,top(z)*v,z],-1)
            A.append((99,grid(face,41,2)))
        for z in (a,b):
            if z in (west,east):
                A.append((99,box((26,top(z)*.5,z),(3.1,top(z),.09))))
        for side in (-1,1):
            for d,y,k in ((.18,.135,.30),(.127,.33,.12),(.065,.49,.19)):
                A.append((99,box((26+side*(1.55+d*.5),y,(a+b)*.5),(d+.018,k,b-a-.012))))
    for z1,z2 in zip(np.linspace(west,east,81)[:-1],np.linspace(west,east,81)[1:]):
        z=(z1+z2)*.5
        h=top(z)
        A.append((99,box((26,h-.133,z),(3.094,.375,z2-z1+.003))))
        if winter:A.append((1,box((26,h+.068,z),(3.15,.039,z2-z1))))
    for side in (-1,1):
        A.extend((m,V) for m,V in jia.parapet(top,26+side*1.486,west+.1,east-.1,side,winter))
        a=np.linspace(west,east,139)
        A.append((99,tube(np.stack((a*0+26+side*1.60,top(a)-.10,a),-1),.085,8)))

def _creepers(A):
    def top(z):
        u=np.asarray(z)+4.55
        return 4.15-np.where(u<0,.078,.0103)*u*u
    O=[]
    for side in (-1,1):
        for a,b,n,l,k in ((-9.5,-5.6,30,2.3,1),(-3.4,2.6,64,1.7,2),(2.8,5.2,34,2.5,3),(8.2,12.5,26,1.8,4)):
            B,q=jia.creeper(top,26+side*1.60,a,b,side,k*31+side+7,n,l)
            A.extend(B)
            O.append(q)
    return [(kit.Sn.LEAF,np.concatenate(O),2)]

def _gallery(A):
    A.append((3,box((13.5,.48,-10.46),(16.3,.936,2.56))))
    for x in range(6,22,3):
        A.append((3,_round(x,0,-9.44,[(.94,.22),(1.02,.22),(1.10,.162),(1.15,.153)],1,14)))
        A.append((9,tube([(x,1.14,-9.44),(x,3.88,-9.44)],.116,16)))
        for y,w,h,d in ((3.37,.293,.12,.29),(3.535,.49,.195,.31),(3.7,.64,.16,1.17)):
            A.append((9,box((x,y,-9.44),(w,h,d))))
        for sign in (-1,1):
            A.append((9,beam((x,3.12,-9.44),(x+sign*.58,3.64,-9.44),.087,.114)))
        A.append((9,beam((x,3.56,-9.44),(x,4.24,-12.91),.15,.166)))
        if x==21:continue
        for y,w,h in ((1.32,.279,.087),(1.496,.052,.045),(3.28,.072,.048)):
            A.append((9,box((x+1.5,y,-9.44),(2.94,h,w))))
        for i in range(1,16):
            xx=x+i*.1875
            A.append((9,box((xx,3.423,-9.44),(.035,.262,.04))))
            if i%3==0: A.append((9,box((xx,1.242,-9.44),(.068,.51,.067))))
    for y,w,h,z in ((3.666,.226,.235,-9.44),(3.78,.105,.138,-8.91)):
        A.append((9,box((13.5,y,z),(16.36,h,w))))
    def roof(u,v):
        return np.stack([5.09+16.82*u,3.878+.355*v**1.73+.21*abs(2*u-1)**9,-8.65-4.37*v],-1)
    V=grid(roof,42,12)
    A.append((57,_uv(V,V[:,0],V[:,2],4)))
    for x in np.arange(5.12,21.91,.183):
        v=np.linspace(0,1,8)
        P=roof(0*v+(x-5.09)/16.82,v)
        A.append((9,tube(P,.037,7)))
        A.append((9,beam(P[0]-[0,.062,0],P[2]-[0,.062,0],.064,.072)))
    for z in (-8.694,-12.908):
        u=np.linspace(0,1,61)
        A.append((9,tube(roof(u,0*u+(-8.65-z)/4.37),.06,9)))
    # The transverse beams used to end in air above the rear aisle.
    for x in range(6,22,3):
        A.append((3,box((x,1.02,-12.52),(.40,.22,.40))))
        A.append((9,box((x,2.61,-12.52),(.18,3.08,.18))))
        for side in (-1,1):
            A.append((9,beam((x,3.54,-12.52),(x+side*.54,4.03,-12.52),.08,.10)))
    A.append((9,box((13.5,4.055,-12.52),(16.28,.19,.22))))
    for x in (5.12,21.88):
        v=np.linspace(0.,1.,12)
        p=roof(0*v+(x-5.09)/16.82,v)-[0,.09,0]
        for a,b in zip(p,p[1:]): A.append((9,beam(a,b,.095,.18)))

def _willows(A):
    """Drooping groups of twigs on shared crooked scaffold branches."""
    r=np.random.default_rng(245)
    P=[]
    for x,z,scale in [(-11.7,-10.91,1.04),(31.2,-10.33,1.15),(-7.2,12.73,1.1),
                      (7.75,12.45,1.05),(20.15,12.61,.96),(35.14,12.54,1.22)]:
        root=np.array([x,.89,z])
        front=1 if z<0 else -1
        snow_rng=np.random.default_rng(2246+int(abs(x)*10))
        def branch(b,radii,n):
            A.append((22,trees.skin(b,radii,n,r,.14)))
            A.extend((26,V) for V in trees.snowcap(b,radii,snow_rng))
        T=trees.limb(root,[.15,.96,front*.14],2.56*scale,r,26,kink=.39,up=.07)
        branch(T,np.linspace(.163,.061,len(T))+.035*np.exp(-np.arange(len(T))*.32),14)
        for k in range(9):
            a=k*2.399+x
            out=np.array([cos(a),0,sin(a)*.65+front*.38])
            limb=T[11+k*7%15]
            main=trees.limb(limb,out+[0,1.01,0],scale*r.uniform(1.94,2.82),r,22,.44,-1.04)
            branch(main,np.linspace(.062,.007,len(main)),8)
            for j in range(6):
                f=int(r.integers(7,21))
                tip=trees.limb(main[f],out+r.uniform(-.60,.60,3)+[0,.66,0],r.uniform(.56,1.31),r,10,.48,-.81)
                A.append((22,tube(tip,np.linspace(.020,.003,10),5)))
                for at in (5,9):
                    top=tip[at]
                    length=min(r.uniform(.92,2.69),top[1]-.96)
                    b=out*r.uniform(.11,.47)+r.normal(0,.15,3)
                    u=np.linspace(0.,1.,14)[:,None]
                    Q=top+b*(1.-np.exp(-u*8))+u**1.42*[.128,-length,.034]
                    Q+=u*np.sin(13*u+b[0]*5)*[.034,.014,.017]
                    A.append((22,tube(Q,.0085-.0074*u[:,0],4)))
                    P.extend(Q[1:])
                    P.extend(.5*(Q[:-1]+Q[1:]))
    if not P: return []
    n=len(P)
    D=r.normal(0,.42,(n,3))+[.09,-1,.01]
    O=kit.Sn.rows(np.asarray(P),D,r.normal(size=(n,3)),r.uniform(.105,.20,n),r.uniform(.018,.046,n),r.random((n,4)))
    return [(kit.Sn.LEAF,O,2)]

def _du(s):
    A,I=_disk('du',_du_items)
    return _group(s,A),[(s.inst(v,o),m) for v,o,m in I]

def _east_quay():
    """Turn the last four shop fronts round the corner of the south bank."""
    A=[]
    # The long slabs end at 75, the cross street starts at 75.5.
    for z,d in ((19.,14.),(-17.,14.)):
        A.append((3,box((75.25,.20,z),(.58,1.46,d))))
    for z in (12.,-9.85):
        A.append((99,box((75.08,.35,z),(.82,1.48,.48))))
    # Stagger the eaves. Leave a little court behind the willow at x=66.
    for i,(x,z,w,h,d,turn) in enumerate((
            (62.2,16.4,4.65,3.38,4.1,0),
            (69.7,17.8,5.3,5.32,4.4,0),
            (79.4,13.1,4.6,3.23,4.2,-pi/2),
            (79.6,19.5,5.1,5.08,4.7,-pi/2),
            (65.7,24.1,5.4,5.75,4.6,0),
            (72.4,25.2,4.9,3.46,4.1,0),
            (73.2,-13.9,4.6,3.42,4.0,0))):
        A.extend(jia.house(x,.925,z,w,h,d,turn,seed=401+i,gable=True,ribs=False))
    # A low garden wall facing the towpath, with a break for the side lane.
    for a,b,z in ((64.66,67.,15.65),(72.5,76.8,16.35)):
        A.append(jia._wall(((a+b)/2,1.74,z),(b-a,1.68,.30),a,.90,1.68))
        for q in (-1,1):
            A.append((9,box(((a+b)/2,2.64,z+q*.14),(b-a+.08,.14,.35),q*.32)))
    # A shoulder in front of the distant ranges. All four margins descend
    # below ground/water, including the return behind the transverse street.
    def shoulder(u,v):
        x,z=59+44*v,11+34*u
        fall=np.sin(pi*u)*np.sin(pi*v)
        h=3.8+3.4*_noise(x/6,z/6,412)+1.2*_noise(x/1.8,z/1.8,413)
        y=-.56+h*fall**1.35*np.clip((x-74+.32*(z-26))/9,0,1)
        return np.stack([x,y,z],-1)
    V=grid(shoulder,70,88)
    A.append((57,_uv(V,np.clip(V[:,1]/7,0,1),V[:,1]*0,0.)))
    return A

def _other_quays():
    # Keep the broad openings at the steps and the descending rain camera.
    A=[]
    for i,(x,z,w,h,yaw) in enumerate((
            (-79.4,13.2,4.65,4.63,pi/2),(-72.,16.5,5.,3.48,0),
            (-65.6,17.7,5.4,5.36,0),(-56.,16.4,4.68,3.27,0),
            (-49.1,17.5,5.2,5.17,0),(-60.1,24.1,5.5,5.77,0),
            (-51.8,25.4,4.8,3.65,0),(-36.2,25.2,5.,3.6,0),
            (6.25,17.9,4.5,3.34,0),(19.6,17.46,5.,4.92,0),
            (36.85,18.6,4.47,3.19,0))):
        A.extend(jia.house(x,.926,z,w,h,4.12,yaw,seed=540+i,gable=True,ribs=False))
    for a,b,z in ((-63,-58.48,16.5),(-46.46,-45.14,15.9),(-34.9,-30.55,17.6),
                  (-8.9,-3.1,17.6),(15.,17.,16.1),(22.35,24.12,16.4),(39.26,40.94,17.1)):
        A.extend(jia.turned(jia.garden_wall(0,b-a,0,24),pi,np.array([b,0,z])))
    for z,d in ((19.,14.),(-17.,14.)):
        A.append((3,box((-75.25,.20,z),(.58,1.46,d))))
    for z in (12.,-9.85):
        A.append((99,box((-75.08,.35,z),(.82,1.48,.48))))
    # Free-standing quay walls behind the coping need a solid backing.
    # Leave the existing low courses as they are under DIVE and CAM18.
    for a,b in ((-75.,-45.1),(-40.9,-26.6),(-22.8,-3.),(20.5,75.)):
        A.append((3,box(((a+b)/2,.80,12.06),(b-a,.53,.27))))
    return A

def _du_items(view='all'):
    A=[]
    # The far bank is cut at x=-43 by the side stream that comes in opposite the pavilion (film3_a, shot 03).
    for x,w,z in ((0.,150.,-24.),(17.05,115.9,26.),(-60.05,29.9,26.)):
        A.append((3,box((x,.21,z),(w,1.45,28))))
    import zhen
    north=A[:1]
    L=[]
    for a,b,z,f,sd in ((-75.,-27.6,-9.62,1,61),(29.6,31.5,-9.62,1,62),(56.5,75.,-9.62,1,68),(-75.,-45.1,12.,-1,63),(-40.9,-26.6,12.,-1,67),(-26.6,16.6,12.,-1,64),(16.6,33.,12.,-1,65),(33.,46.,12.,-1,64),(46.,75.,12.,-1,69)):
        B,q=zhen.shore(a,b,z,f,sd,rocks=sd!=64)
        if sd==64: q=q[np.minimum(q[:,2],q[:,2]+q[:,11])>11.62]          # a lens skims this reach in 20
        A.extend(B); L.append(q)
        if z<0: north.extend(B)
    mark=len(A)
    B,q=zhen.shore(31.5,56.5,-9.01,1,66,-.15)
    A.extend(B)
    L.append(q)
    A.append((3,box((44,.50,-10.99),(25,1.,3.8))))
    import film3_h
    film3_h.gallery(A)                       # the walk with the tablets, east of the bridge
    north.extend(A[mark:])
    A.extend(zhen.stream())
    # Staggered waterways beyond the moon wall. No exposed end of quay.
    for side in (-1,1):
        mark=len(A)
        for j,xx in enumerate((33.45,40.1,46.9,53.2,60.,67.1)):
            _house(A,side*xx,.928,-13.5-.76*(j%3)-(3.9 if side>0 and j<4 else 0.),(4.96,3.42,5.86)[(j+side)%3],5.08)
            hole=xx-2.99
            A.append((9,tube([(side*hole,-.22,-9.0),(side*hole,1.22,-9.0)],.093)))
        north.extend(A[mark:])
        for xx,zz,turn in ((35.,-7.68,-.61),(46.,8.84,.80),(55.,-7.57,-.59)):
            if side<0 and zz<0: continue            # the pavilion stands there
            if side>0: xx,zz=((64.,-7.4),(58.,9.3),(54.,-7.3))[(35.,46.,55.).index(xx)]      # out of the way of the shots east of the bridge
            # The skiffs lie outside both traffic lanes, well back in the mist.
            yaw=rot(0,turn*side,0)
            def skiff(u,v):
                x=2*u-1
                y=.161+.255*x**4-.39*np.sin(v*pi)
                return np.stack([x*2.66,y,.56*(1-x**4)*(2*v-1)],-1)@yaw.T+[side*xx,0,zz]
            def hood(u,v):
                return np.stack([u*2.24-1.28,.149+1.16*np.sin(pi*v)**.64,.56*np.cos(v*pi)],-1)@yaw.T+[side*xx,0,zz]
            A.extend([(9,grid(skiff,24,11)),(9,grid(hood,3,26))])
            for xu in (.05,.95):                 # a curtain at both ends, or the open hood and its reflection read as a figure 8
                mid=np.array([xu*2.24-1.28,.16,0.])@yaw.T+[side*xx,0,zz]
                A.append((9,grid(lambda u,v,xu=xu,mid=mid:mid+(hood(xu+0*u,v)-mid)*u[...,None]*.985,3,26)))
            for xu in (.0,.48,1.):
                v=np.linspace(.0,1.,21)
                A.append((9,tube(hood(v*0+xu,v),.035,6)))
            # A dark narrow deck and a sculling oar show the direction of
            # the skiff even when one looks straight along the canal.
            def plank(u,v):
                x=2*u-1
                return np.stack([x*2.66,.161+.255*x**4,.56*(1-x**4)*(2*v-1)],-1)@yaw.T+[side*xx,0,zz]
            A.append((9,grid(plank,24,3)))
            for v0 in (0.,1.):
                a=np.linspace(0,1,25)
                A.append((9,tube(plank(a,0*a+v0),.034,6)))
            for line,radius in (([[-1.82,.20,0],[-1.82,1.51,0]],.029),
                                ([[-1.37,1.02,.18],[-1.82,.68,0],[-2.83,-.19,-.41]],.028)):
                A.append((9,tube(np.asarray(line)@yaw.T+[side*xx,0,zz],radius,7)))
        # The canal bends away behind a street that faces down the water.
        A.append((3,box((side*82.,.21,1.),(13.,1.45,50.))))
        A.extend(jia.turned(jia.revet(-11.,12.6,0.,.6,83+side)[0],-side*pi/2,np.array([side*75.4,0.,0.])))
        for j,(zz,h,w) in enumerate(((-7.6,5.3,4.9),(-2.5,3.5,4.6),(2.4,5.7,4.8),(7.4,3.8,4.7))):
            A.extend(jia.house(side*79.3,.93,zz,w,h,4.4,-side*pi/2,seed=31+j+7*side))
    # Capping stones and slipways break up the parallel banks.
    for x in (-16.86,.05,15.03,31.9):
        for i in range(5):
            A.append((3,box((x,.36-i*.081,11.88-.337*i),(3.131,.934-i*.162,.406))))
    r=np.random.default_rng(25)
    for i in range(-7,10):
        if i not in (-7,-5,-4,-1,1,3,4,6):
            _house(A,6.23*i,.928,r.uniform(15.65,18.75),r.choice((3.34,4.83,5.66)),r.uniform(4.49,5.23))
    for i in range(-7,10):
        yy=r.uniform(-29.4,-26.6)
        H=r.choice((3.32,5.14,5.62))
        w=r.uniform(4.5,5.36)
        if i not in (-1,0,1):
            mark=len(A)
            _house(A,6.3*i-1.15,.93,yy,H,w)
            north.extend(A[mark:])
        q=(6.3*i-3.14,.93,r.uniform(24.,26.),r.choice((3.43,5.19,6.15)),r.uniform(4.49,5.22))
        if i not in (-7,-6,-4,-3): _house(A,*q)          # the lane the camera comes down in the rain
    # Select whole objects, never individual triangles. E/F supply their own
    # landing and bridge, while the opening shots need just the north shore.
    I=[]
    if view=='north':
        A=north
        B,O=jia.waterfront()
        A.extend(B)
        _gallery(A)
        A.extend(zhen.shore(24.2,29.6,-9.62,1,482,rocks=False)[0])
        A.extend(zhen.shore(-2.62,2.62,-9.62,1,483,rocks=False)[0])
        A.append(jia._wall((0,2.592,-13.2),(12.9,3.35,.48),17,.92,3.35))
        A.append((9,box((0,4.32,-13.2),(13.35,.19,.76))))
        L=[O]+[q for q in L if q[0,2]<0]
    else:
        if view=='all':
            _bridge(A,True)
            _gallery(A)
            I=_creepers(A)
            B,O=jia.waterfront()
            A.extend(B)
            L.insert(0,O)
        A.extend(_east_quay())
        A.extend(_other_quays())
    I.append((kit.Sn.LEAF,np.concatenate(L),2))
    d={}
    for m,V in A:
        V=np.asarray(V,'f4')
        d.setdefault(m,[]).append(np.column_stack((V,V[:,:3])) if V.shape[1]==6 else V)
    return [(m,np.concatenate(v)) for m,v in d.items()],I

def du(s, season):
    """Stone landing and bridge. Call far separately. Share geometry even
    between the reflection and main passes when they have different seasons.
    """
    def build():
        _,_,_,_,_,tr,ts,near,distant=sets.ferry_arr()
        st,sn,wall,wood,rim=jia.gatewall()
        tr,ts,near,distant=map(jia.clear,(tr,ts,near,distant))
        # Bend both low branches back over the bank in the same coordinates
        # for wood, flowers and snow. No cut ends and a clear landing lane.
        def bank(V):
            X=V.copy()
            k=np.maximum(X[:,2]+9.8,0)
            X[:,2]=-9.8+np.minimum(X[:,2]+9.8,0)+1.16*np.tanh(k/1.16)
            X[:,0]+=np.sign(X[:,0])*k*.59
            X[:,1]+=k*.34
            return X
        tr,near,distant=map(bank,(tr,near,distant))
        base=[(s.mesh(V),m) for V,m in ((st,3),(wall,5),(wood,9),(rim,23),(tr,22))]
        ice=[(s.mesh(sn),26),(s.mesh(bank(ts)),26)]
        return base,ice,near,distant
    base,ice,near,distant=_cache(s,'landing',build)
    city,leaves=_cache(s,'canal',lambda:_du(s))
    I=[]
    if season=='winter':
        M=base+ice+city
    else:
        M=base+[(v,m) for v,m in city if m not in (1,26)]
        I.extend((v,34 if season=='autumn' else m) for v,m in leaves)
        if season in ('spring','pear'):
            def spring():
                return [(s.inst(trees.flower_far(),jia.bloom(P)),21) for P in (near,distant[::3])]
            I+=_cache(s,'buds',spring)
        else:
            def summer():
                return [(s.inst(sets.LEAFM,np.concatenate((near,distant[::3]))),34)]
            I+=_cache(s,'leaves',summer)
    import lian,zhen
    W,L=zhen.willows(s,season)
    return [(v,m,I4,True) for v,m in M]+lian.hang(s,season)+W,I+L

# Inscriptions: the handwriting of a calligrapher (Yuji Syuku, OFL), old forms.
# The same mask drives the carving, its reflection and the ink on the paper.
OLDFORM=dict(zip('见风铜锁乔画东与桥边','見風銅鎖喬畫東與橋邊'))

def _stroke_mask(ch,px,r,font='YujiSyuku-Regular.ttf',size=.95,turn=0.,wide=1.):
    import words
    from PIL import Image,ImageDraw,ImageFont
    m=max(640,2*px)
    im=Image.new('L',(m,m),0)
    if font=='xing':
        import shi
        a=shi.char(ch,m,size)
    else:
        f=ImageFont.truetype(words.D+'font/'+font,int(size*m))
        ImageDraw.Draw(im).text((.5*m,.5*m),OLDFORM.get(ch,ch),font=f,fill=255,anchor='mm')
        a=np.asarray(im).astype('f4')/255
    if turn or wide!=1.:                      # the same character is never written twice alike
        M=cv2.getRotationMatrix2D((m/2,m/2),turn,1.)
        M[0]=M[0]*wide+[0,0,(1-wide)*m/2]
        a=cv2.warpAffine(a,M,(m,m),flags=cv2.INTER_AREA)
    # Dry hairs open where the brush leaves the paper; the body stays solid.
    k=m/640.
    depth=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5)/k
    n=lambda y,x:cv2.resize(r.random((y,x)).astype('f4'),(m,m),interpolation=cv2.INTER_CUBIC)
    hair=.62*n(34,230)+.38*n(150,190)
    M=cv2.getRotationMatrix2D((m/2,m/2),24,1.25)
    hair=cv2.warpAffine(hair,M,(m,m),borderMode=cv2.BORDER_REFLECT)
    dry=np.clip((.40-hair)*7.,0,1)*np.clip((n(7,7)-.56)*5.,0,1)
    a*=1.-.72*dry*np.clip(1.6-depth/14.,0,1)
    a=cv2.GaussianBlur(a,(0,0),.7*k)
    return cv2.resize((a.clip(0,1)*255).astype('u1'),(px,px),interpolation=cv2.INTER_AREA)

def ink(s, text, rows=7, px=196, font='YujiSyuku-Regular.ttf', size=.95):
    """GL red-channel texture. First character at upper right, explicit
    newlines start columns. The same mask drives carving and ink absorption.
    """
    rows,px=max(int(rows),1),int(px)
    def build():
        lines=text.splitlines() if '\n' in text else [text[i:i+rows] for i in range(0,len(text),rows)]
        lines=lines or [' ']
        h=max(1,max(map(len,lines)))
        img=np.zeros((px*h,px*len(lines)),np.uint8)
        for i,line in enumerate(reversed(lines)):
            for j,ch in enumerate(line):
                if ch.isspace():continue
                r=np.random.default_rng(3207+ord(ch))
                img[j*px:(j+1)*px,i*px:(i+1)*px]=_stroke_mask(ch,px,r,font,size)
        tex=s.c.texture((img.shape[1],img.shape[0]),1,img[::-1].copy().tobytes())
        tex.build_mipmaps()
        tex.filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
        tex.repeat_x=tex.repeat_y=False
        tex.anisotropy=8.
        return tex
    return _cache(s,('ink',text,rows,px,font),build)

