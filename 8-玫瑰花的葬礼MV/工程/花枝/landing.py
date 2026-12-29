"""回信 · 雨打旧印，97.031 <= t < 105.812. Coordinates in bridge metres."""
from functools import lru_cache
from math import sin, cos, pi
import numpy as np
from wind import S, V, seeds

# Tread zero is the highest. The inlay projects 2 mm beyond the upper riser.
def _height(j):
    return -.155*(j+1)


@lru_cache(None)
def _shape(key, cup):
    """The actual 56 x 13 close mesh in petal.vert, before orientation."""
    seed=(key*.26893)%1.
    a,r=np.meshgrid(np.arange(56)*(2*pi/56),np.maximum(.003,np.arange(14)/13))
    a,r=a.ravel(),r.ravel()
    f,g=np.sin(a),np.cos(a)
    x=g*r*(.9+.27*f)
    y=f*r*(1.01+.10*f)-.122*np.exp(-30*g*g)*np.maximum(f,0)**8*r
    scallop=1+r*r*(.033*np.sin(6*a+65.25*seed)+.018*np.sin(13*a+22*seed))
    x*=scallop
    y*=scallop
    z=cup*(.39*x*x+.14*y*y-.21*r**5*S(-.18,.9,y))
    z+=.049*r*r*np.sin(a*5+seed*70)+.055*y*np.sin(x*4+seed*38)+(seed-.5)*x*y*.40
    return x*(.91+.18*seed),y,z


def _rest(s,j,x,z,col,r,roll,key,hit=0.,last=False):
    if hit>=1.:return
    # The wet petal rocks off one lip, flips and blows sideways as it dwindles.
    # The last one goes the same way, but its stem clings for half a beat.
    cup=.81 if last else .69
    lift=sin(pi*hit)
    scale=r*(1.-S(.15,.995,hit))
    if scale<.0001:return
    ph=1.43-(.30 if last else .0)-.68*lift
    roll+=hit*(1.37 if last else .95)
    u,v,w=_shape(key,cup)
    low=np.min(cos(ph)*(sin(roll)*u+cos(roll)*v)+sin(ph)*w)
    y=_height(j)+.004-scale*low+lift*(.073 if last else .034)
    x+=(.15 if last else .054)*hit
    z+=.016*lift
    s.hero((x,y,z),col,scale,(0.,ph,roll),
           bright=(1.63 if last else 1.21 if col else .82)*(1.-.45*hit),
           key=key,cupping=cup,metal=.42)


def _tracks(s,t):
    # Two people walking at different strides. Every red print is erased just
    # before the pursuing blue reaches its tread. Nothing red grows back here.
    for j in range(17,0,-1):
        drift=.058*sin(.52*j-.23)
        for c in (0,1):
            side=2*c-1
            hit=S(0.,.335,t-(98.03+(17-j)*.28)) if c else 0.
            if hit>=1.:continue
            x=drift+side*(.292+.041*(-1)**j+.022*sin(j*3.38+c))
            z=1.665+.33*j+.014*sin(2.56*j+.7*c)
            key=307+4*j+2*c
            _rest(s,j,x,z,c,.094+.008*cos(1.67*j+c),
                  side*(.29+.46*sin(j*1.04)),key,hit)
            if (j+c)%3:
                _rest(s,j,x+side*.176,z+.025,c,.041+.005*sin(j),side*1.3+.31*j,key+1,hit)
    # A single ruby on the very last tread. The blue track ends one step below.
    _rest(s,0,.222,1.665,1,.108,-.39+.057*sin((t-103.)*6.),
          503,S(104.47,104.94,t),True)


def _lead(t):
    # Braking over two steps, with matching first derivatives at the join.
    if t<98.03:
        return 17.64+1.-np.exp((t-98.03)/.28)
    start=102.48
    if t<=start:
        return 17.64-(t-98.03)/.28
    u=min(1.,(t-start)/.94)
    return 17.64-(start-98.03+.94*u*(1.-.5*u))/.28


def _climb(index):
    # Round the transition from the lower horizontal landing to the slope.
    h=2.711-.155*index
    return -2.711+.5*(h+np.sqrt(h*h+.0064))


def _reach(t):
    j=_lead(t)
    pause=S(102.79,103.49,t)
    reach=S(103.95,105.16,t)
    after=S(105.20,105.812,t)
    z=1.665+.33*j+.026*(1.-reach)-.021*reach-.119*after
    x=-.239+.043*sin(.52*j)+.462*reach-.134*after
    y=_climb(j)+.188-.089*pause-.177*reach+.077*sin(reach*pi)+.205*after
    return V(x,y,z)


def _pursuit(s,t):
    j=_lead(t)
    pause=S(102.70,103.57,t)
    reach=S(103.95,105.16,t)
    after=S(105.20,105.812,t)
    # A loose tapered spiral. Tilt the whole plume along the flight, leaving
    # its tip clear of the step noses. Its leading petal detaches to reach.
    n=206
    (a,b,c,d,e,f,g,h,_,_),_=seeds(n,518)
    u=(np.arange(n)+a*.3)/n
    length=.97-.22*pause
    radius=(.113+.039*np.sin(5.*u))*(.64+.36*b)*(1.-.78*u**3)
    phase=2.399963*np.arange(n)+.32*c+t*1.31+3.*u+.32*np.sin(5.*u+t*3.1)
    along=.205+length*u-.057*reach
    x=-.284+.043*sin(.52*j)+radius*np.cos(phase)-.125*u-.11*after
    z=1.665+.33*j+along
    y=.183+_climb(j+along/.33)+.80*radius*np.sin(phase)+.027*np.sin(t*3.75-7*u)
    y+=.096*after+.013*pause
    # A fixed local neighbourhood is sufficient because z is strictly ordered.
    # Budget radius for both scalloped tips, even during the final compression.
    points=np.stack([x,y,z],1)
    gap=np.full(n,.062)
    for off in range(1,18):
        delta=points[off:]-points[:-off]
        distance=np.sqrt(np.einsum('ij,ij->i',delta,delta))
        gap[off:]=np.minimum(gap[off:],distance)
        gap[:-off]=np.minimum(gap[:-off],distance)
    size=np.minimum((.019+.007*e)*(1.-.57*u**2),gap*.366)
    s.petals(points,0,size,518,bright=.94,spin=.55,metal=.49,spread=0.)
    p=_reach(t)
    s.hero(p,0,.069+.012*pause,(-.48+.52*reach,.46+.65*reach,-.86+.24*sin(t*3.)),
           bright=1.17,key=621,cupping=.77,metal=.52)


def stairs(s,t):
    s.nightcity()
    s.bridge=True
    s.water=0.
    s.power=.89
    s.gilt=.03
    s.citywarm=0.
    s.ex=1.
    s.rain=.53+.15*S(103.95,104.60,t)-.18*S(104.69,105.41,t)
    j=_lead(t)
    if t<99.958:
        # Look down the paired traces first, then follow the surviving colour.
        u=(t-97.031)/2.927
        s.fade=.65+.35*S(97.031,97.59,t)
        s.look((-.19+.17*u,2.62-.37*u,12.02-1.92*u),(.0,-1.77+.59*u,5.95-1.52*u),
               47.-7.*u,.004,.0026)
    elif t<102.885:
        u=(t-99.958)/2.927
        # Track at the same speed as the erasure. Keep the red on screen right.
        z=1.665+.33*j
        y=-.155*j
        s.look((1.15-.43*u,y+1.49-.24*u,z+1.46-.19*u),
               (.023,y-.042,z-.093),35.-3.*u,.009,.004)
    else:
        # Hold on the missed touch, then follow the first upward movement.
        u=(t-102.885)/2.927
        creep=S(0.,.77,u)
        lift=S(105.24,105.812,t)
        s.look((.04+.087*creep,.721-.152*creep,2.911-.317*creep),
               (-.041+.137*creep,-.012-.025*creep+.071*lift,1.726-.018*lift),
               35.-4.2*creep,.010,.004)
        s.focus=float(np.linalg.norm(s.eye-V(.22,-.103,1.665)))
    _tracks(s,t)
    _pursuit(s,t)
    return s
