"""Only send through 试渲. Local times in seconds, separate from film edit."""
import sys
from math import pi, sin, cos
import numpy as np
import kit
import gong as g
from kit import V3 as v

def board_at(d):
    y=.22+.028*(kit.sm(0.,.14,d)-kit.sm(1.16,1.31,d))
    return v(.55+sin(.15)*d,y,-8.52+cos(.15)*d)

def scene(s,t):
    season=('winter' if t<3 else 'spring' if t<6 else 'autumn' if t<9 else 'pear')
    M,I=g.du(s,season)
    p=v(1.2,0,-6.75)
    eye=v(5+.9*t,2.1,7.7)
    at=v(.0,1.4,-8.)
    fov=.76
    ap=.006
    she=None
    two=False
    U=[]
    if t<6:
        d=min(max((t-3)*.65,0.),1.80)
        if t>=3: M+=g.tiny(s,'she',board_at(d),.15,t,d)
        M+=g.tiny(s,'he',g.HE,0.,t)
        U=[kit.umb((.145,2.30,-8.33),.072,.18)]
        if t>=3:
            eye=v(5.3+.65*(t-3),2.22,2.6)
            at=v(.21,1.07,-7.1)
            fov=.42
    elif t<9:
        p=v(23.6+1.4*(t-6),0,-4.55)
        she=1.
        two=t>=7.5
        eye=p+v(-2.8+.71*(t-6),1.09,2.7)
        at=p+v(-1.71,.87,.56)
        fov=.64
        ap=.011
    else:
        p=v(20.+t-9,0,-4.55)
        eye=v(12+t-9,.63,-4.55+1.5*sin(t-9))
        at=v(26,1.9,-4.55)
        she=.9
        fov=.74
    M+=g.boat(s,p,0,t,lamp=1.,she=she,two=two,plank=1. if 3<=t<6 else 0)
    M+=g.far(s,season,t,.6)+g.birds(s,t,1,(-12,5,-14),(20,6,-25))
    return dict(pal=season,eye=eye,at=at,fov=fov,ap=ap,sr=9.,things=M,inst=I,umbs=U,
                snow=.46 if t<3 else 0,water=dict(rk=.35),draw=[g.water_light(g.lamp_at(p,0),1.)])

def study(s,t):
    wide=t>=15
    u=t-15 if wide else t-12
    d=max(0.,min(1.8,u*.65))
    P=v(-1.64+d,0.,-.09)
    M=g.tiny(s,'she',P,pi*.5,t,d)+g.tiny(s,'he',(.79,0,-.07),-1.19,t)
    eye=v(2.4-1.25*u,1.01,5.3) if not wide else v(-2+u,2.3,26.)
    at=v(0,.88,0)
    ground=s.set('gstage',lambda:([(kit.box((0,-.098,0),(48,.2,4)),3)],[]))[0]
    M+=[(mesh,m,kit.I4,True) for mesh,m in ground]
    pal=dict(kit.PAL['pear'],fogK=.008) if wide else 'pear'
    return dict(pal=pal,eye=eye,at=at,ap=.005,fov=.76 if wide else .417,things=M,inst=[],umbs=[],water=dict(rk=.22))

def night(s,t):
    u=t-18
    p=v(2+.46*u,0,-4.55)
    eye=p+v(-6+1.33*u,.85+.15*sin(2.*u),4.87)
    at=p+v(-2.12,.24,.33)
    fov=.63
    if t>=22:
        eye=p+v(-3.6+1.04*(t-22.),1.17+.05*(t-22.),.89)
        at=g.lamp_at(p,.0)
        fov=.76
    M,I=g.du(s,'winter')
    pal=dict(kit.PAL['winter'],skA=v(.22,.27,.35),fogK=.015,skyE=v(.52,.6,.78),
              upC=v(.44,.58,.66),dnC=v(.13,.14,.23),sunE=v(.83,.95,1.2))
    M+=g.boat(s,p,0,t,she=1.,two=t>=20)
    M+=g.far(s,'winter',t,.42)
    return dict(pal=pal,eye=eye,at=at,fov=fov,ap=.005,focus=g.lamp_at(p,.0),
                things=M,inst=I,umbs=[],water=dict(rk=.42),draw=[g.water_light(g.lamp_at(p,.0),1.6)])

def hills(s,t):
    season='winter' if t<26 else 'spring' if t<28 else 'autumn'
    M=g.far(s,season,t,.75)
    I=[]
    a=(t-24)*.48
    eye=v(10*cos(a),4.+2.9*sin(a),9*sin(a))
    at=v(-18+5*sin(a),6,-38)
    if t>=28:
        m,I=g.du(s,season)
        M+=m
        eye=v(-5+1.48*(t-28),9+5*(t-28),6-5*(t-28))
        at=v(19,3,-6.)
        M+=g.boat(s,(12,0,-4.55),0,t,she=1.)
    M+=g.birds(s,t,25.,(-18,10,-25),(0,7,-12))
    return dict(pal=season,eye=eye,at=at,fov=.58 if t<28 else .86,ap=.007,things=M,inst=I,umbs=[],water=dict(rk=.23))

def carving(s,t):
    # The stage's own recessed stele surface uses the very same mask.
    s.cv=g.ink(s,'人生若只如初见何事秋风悲画扇' if t<33 else '如初相见',rows=7,px=308)
    b=s.set('g/tablet',lambda:([(kit.box((.5,.5,0),(1.,1.,1.)),32)],[]))[0][0][0]
    M=kit.place((-.59,.41,-2.3),k=(1.18,3.38,.19))
    eye=v(-1.25+.5*(t-30),1.85,3.32) if t<31 else v(-.5+.24*(t-31),2.59,-.53)
    at=v(0,2.1,-2.2) if t<31 else v(.16,2.91,-2.2)
    if t>=33:
        eye=v(-.39+.23*(t-33),2.39,2.54-.24*(t-33))
        at=v(0,2.04,-2.2)
    stones,_=s.set('g/base',lambda: ([(kit.box((0,.183,-2.2),(1.63,.454,.76)),3),
        (kit.box((0,.357,-2.2),(1.414,.127,.54)),3),(kit.box((0,3.8,-2.2),(1.37,.135,.34)),3),
        (kit.box((0,2.22,-3.41),(32,5.04,.24)),5),(kit.box((0,-.103,-2.),(30,.22,16)),3)],[]))
    return dict(pal='autumn',eye=eye,at=at,fov=.77,ap=.003,sr=3.,
                things=[(b,32,M,True)]+[(v0,m,kit.I4,True) for v0,m in stones],inst=[],umbs=[])

def crossing(s,t):
    u=t-34
    p=v(1.2,0,-6.75)
    d=.65*min(max(u-.5,0),1.8/.65)
    P=board_at(d)
    pal=dict(kit.PAL['spring'],skA=v(.88,.72,.68),glow=v(1.9,1.14,.65),
             sun=v(-.44,.25,-.86),skyE=v(1.11,.99,1.02),fogK=.008)
    eye=v(1.07+.392*u,4.69-.379*u,-12.48+.49*u)
    at=v(1.01,.92,-7.4)
    M,I=g.du(s,'spring')
    M+=g.tiny(s,'he',g.HE,.37,t)
    M+=g.tiny(s,'she',P,.15,t,d)
    M+=g.far(s,'spring',t,.68)+g.boat(s,p,0,t,plank=1.)
    M+=g.birds(s,t,34.,(-22,7,-17),(1,5,-24),n=7)
    U=[kit.umb((.159,2.269,-8.27),.032,.16)]
    return dict(pal=pal,eye=eye,at=at,fov=1.05,ap=.007,focus=P,things=M,inst=I,umbs=U,water=dict(rk=.31),
                draw=[g.water_light(g.lamp_at(p,0),1.21)])

def _rest():
    # Only visible water and the six step treads. Two mm above each surface.
    r=np.random.default_rng(273)
    x,z=r.uniform([-9.,-8.],[23.,8.],(10700,2)).T
    patch=np.sin(.58*x+1.67*z)+np.sin(.49*x-z*2.7)
    good=(patch>.68)&(z> -7.92)&((z> -3.71)|(z< -5.38)|(x<2.94))
    water=np.stack((x,np.full(len(x),.002),z),1)[good]
    i=r.integers(0,6,1550)
    step=np.stack((r.uniform(-2.17,2.17,len(i)),.055+.18*i,-8.-.34*i-r.uniform(.033,.30,len(i))),1)
    step=step[(step[:,2]<-8.62)|(abs(step[:,0]-.32)>.88)]
    P=np.concatenate((step,water))
    return P,np.tile([0,1.,0],(len(P),1)),1.

def _bough(s,season):
    def build():
        W,S,F=kit.trees.tree((8.04,.939,12.45),77,3.55,.105,lean=(.41,1,-.21),scaffolds=4,
            reach=[[(8.46,2.46,12.),(8.77,3.22,10.42),(9.45,3.27,8.67),
                    (9.34,2.89,7.73),(9.96,2.79,6.72),(11.,2.91,6.24)]])
        w,sn,f=kit.trees.tree((16.91,.945,12.53),64,3.92,.136,lean=(-.27,1,-.33),scaffolds=4,
            reach=[[(16.39,2.96,11.05),(15.98,3.38,9.26),(15.06,3.04,7.39),(14.51,3.52,5.92),
                    (14.56,3.37,4.51),(15.54,3.13,3.36),(15.85,2.78,2.77)]])
        wood=np.concatenate([W,w])
        if season=='winter': return [(wood,22),(np.concatenate([S,sn]),26)],[]
        return [(wood,22)],[(kit.trees.flower(),np.concatenate([F,f]),21)]
    m,i=s.set(('g_bough',season),build)
    return [(v,k,g.I4,True) for v,k in m],i

def quay(s,t):
    spring=t>=42
    season='spring' if spring else 'winter'
    u=t-38.
    pal=dict(kit.PAL[season],fogK=.0077,fogM=.65,skA=v(.74,.63,.60) if spring else v(.42,.506,.617),
             sun=v(-.46,.25,-.86),glow=v(1.64,.96,.54) if spring else v(.52,.47,.41),
             skyE=v(1.056,.918,.899) if spring else v(1.02,1.207,1.429),expo=1.06)
    p=v(6.21+1.115*u,0,-4.55)
    M,I=g.du(s,season)
    m,i=_bough(s,season)
    M+=m
    I+=i
    eye=v(11.57+1.40*u,2.11-.35*u+.040*u*u,9.56-.69*u)
    at=v(2.43+.40*u+.076*u*u,1.04-.04*u,-7.42+.337*u)
    if spring:
        H=p+v(1.03,.22,.08)
        U=[kit.umb(H+v(.271,2.15,.061),.092,1.1)]
        M+=g.tiny(s,'he',H,1.14,t)
        M+=g.tiny(s,'she',H+v(.49,0,-.277),-.50,t)
    else:
        H=g.HE
        U=[kit.umb((.106,2.35,-8.28),.092,.08)]
        M+=g.tiny(s,'he',H,.42,t)
    M+=g.far(s,season,t,.39)+g.boat(s,p,0,t,she=None if spring else 1.)
    M+=g.birds(s,u,.5,(-31,8.,-19),(-5.,6.5,-31.),7)
    q=dict(pal=pal,eye=eye,at=at,focus=H+v(.2,.91,.16),fov=.781+.039*u,ap=.029,
           things=M,inst=I,umbs=U,sr=11.,water=dict(rk=.41),draw=[g.water_light(g.lamp_at(p,0),1.53)])
    if spring:
        q.update(org=(9.4,0.,.0),falls=[('haitang',.103,1.)],carpets=[('g/rest',_rest,'haitang',1.)],
                 dry=(p[0]-3.2,p[0]+3.2,p[2]-.79,p[2]+.79),dryY=2.61,tint=(.94,.659,.688),tintk=.64)
    else:
        q.update(snow=.76,sdry=(-.3,1.1,-8.93,-7.69),dryY=2.25)
    return q

SHOTS=([(i,scene) for i in (0,3,6,7.5,9)]+[(12,study),(15,study),(18,night),(20,night),(22,night),
    (24,hills),(26,hills),(28,hills),(30,carving),(31,carving),(33,carving),(34,crossing),
    (38,quay),(42,quay)])

def check_motion():
    """Geometry regression checks, independent of exposure and camera."""
    D=np.linspace(0.,3.15,3151)
    feet=np.array([g._stride(float(d)) for d in D])
    z,y=feet[:,:,0],feet[:,:,1]
    assert np.all(np.isfinite(feet)) and y.min()>=0 and y.max()<.07
    assert np.allclose(feet[[0,1800,3150]],0.,atol=1.e-8)
    assert np.all(np.min(y,axis=1)<1.e-10)
    support=(y[:-1]==0)&(y[1:]==0)
    slip=np.diff(z+D[:,None],axis=0)
    assert np.max(np.abs(slip[support]))<1.e-8
    assert np.max(np.abs(slip))<.0036
    # No visible discontinuity on the turn at the end of the gangway.
    assert np.max(np.abs(np.diff(y,axis=0)))<.001
    for yaw in [0.,-.5,pi/2,pi]:
        p=np.array([1.20,.01,-6.75])
        actual=g.lamp_at(p,yaw)
        expected=(kit.place(p,yaw)@np.r_[g.LAMP,1.])[:3]
        assert np.allclose(actual,expected)
    assert (6.75+.706+.033)<7.72-.10
    # Gangway in its local coordinates. Body root stays on the usable wood.
    samples=np.array([board_at(d) for d in np.linspace(.13,1.17,105)])
    offset=samples-np.array([.725,.248,-7.37])
    assert (np.abs(offset@np.array([cos(.16),0.,-sin(.16)]))<.012).all()
    assert abs(board_at(1.8)[1]-g.DECK)<1e-7
    assert set('人生若只如初见何事秋风悲画扇相')<=set(g._BRUSH)

if __name__=='__main__':
    check_motion()
    kit.run(SHOTS,sys.argv[1:])

