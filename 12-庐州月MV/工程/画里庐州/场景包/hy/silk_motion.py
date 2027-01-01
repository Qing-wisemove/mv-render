"""Metric conventions for the wet moon. Arrays are in mm, x right in the
painting (left from outdoors), y toward the courtyard, z up. The yarn coordinate
system has its origin on the unperturbed silk opposite A0 in an.py."""
import numpy as np
from math import pi
PITCH=.70
SIDE=144                     # 100.8 mm square at the centre of the moon
SPAN=PITCH*SIDE
RECT=84.                      # square for the orthographic mask in millimetres
NANG=256
TH=np.arange(NANG)*2*pi/NANG
NORM=np.stack((np.cos(TH),np.sin(TH)),axis=1)
def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)

def base(x,z):
    u=.565+x/660.
    v=.20-z/1100.
    return -4*np.sin(u*9+v*5+.4)-1.6*np.sin(u*23+v*11)

def atang(arr,a):
    return np.interp(a%(2*pi),np.r_[TH,2*pi],np.r_[arr,arr[0]])

def lattice():
    z,x=np.mgrid[-SIDE//2:SIDE//2+1,-SIDE//2:SIDE//2+1]*PITCH
    return x,z

def cells():
    w=SIDE+1
    i=np.arange(w*w).reshape(w,w)[:-1,:-1].ravel()
    # alternate the bias direction to keep the drape symmetric
    a=(i&1).astype(bool)
    return np.stack((np.where(a,i,i+1),np.where(a,i+w,i),
                     np.where(a,i+w+1,i+w)),axis=1),np.stack((
                     np.where(a,i,i+1),np.where(a,i+w+1,i+w),
                     np.where(a,i+1,i+w+1)),axis=1)

def radius(f):
    return 4.12

def capsule(points,tip,axis,r=4.12):
    """Shortest vector to the medial axis of a finite, round-ended rod."""
    rel=points-(tip-axis*r)
    a=np.clip((rel*axis).sum(-1,keepdims=True),-190.,0.)
    d=rel-a*axis
    length=np.sqrt((d*d).sum(-1,keepdims=True)+1e-10)
    return d/length,np.maximum(r-length,0.)

def handle():
    """Smooth a hand-drawn arc by distance. The wrist checks on the first
    touch. After the next push the butt bears on the upper selvage, sweeps
    round it and leaves behind the upper rim. No time integration in Blender."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    from scipy.ndimage import gaussian_filter1d
    # Centre of the round end at its most outward point. First touch f10.
    # The small varying angle makes the shaft lean on the loaded edge.
    ts=np.arange(80.)
    A=np.array([[0, 8.1,-43.,-5.9],[4,4.8,-27,-4.3],[8,1.45,-10.4,-1.55],
        [10.5,.1,-.40,-.5],[13.7,-.65,6.4,.16],[15.1,-.54,7.20,.22],
        [18.8,.15,1.2,-.45],[20,.29,1.8,-.65],[24,-.08,8.35,-.24],
        [27,-.35,12.4,.11],[28,-.4,13.85,.68]])
    pre=PchipInterpolator(A[:,0],A[:,1:],axis=0)
    knots=np.array([[-.4,13.85,.68],[-2.55,16.6,6.7],[-5.9,18.6,14.45],
        [-9.0,18.8,18.4],[-12.5,18.4,16.4],[-17.6,17.7,7.7],
        [-17.55,17.45,-3.7],[-14.3,16.35,-12.5],[-7.,15.55,-20.2],
        [-.5,15.6,-21.5],[8.,16.15,-19.4],[14.8,17.4,-13.8],
        [17.8,17.2,-5.7],[17.4,16.8,5.1],[14.2,16.45,13.0],
        [8.3,15.6,19.54],[2.6,13.55,21.7],[.25,10.6,21.65]])
    lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(knots,axis=0),axis=1))]
    c=CubicSpline(lens,knots,axis=0,bc_type='natural')
    q=c(np.linspace(0,lens[-1],2001))
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    end=57.
    # arclength reparameterisation with a small variation of the pressure
    u=np.clip((ts-28)/(end-28),0,1)
    u+=.0018*np.sin(u*2*pi)+.00052*np.sin(6*pi*u)
    out=np.stack([np.interp(u*dist[-1],dist,row) for row in q.T],axis=1)
    out[:28]=pre(ts[:28])
    aft=PchipInterpolator([57,59,62,66,76,80],[knots[-1],[-3.5,3,23.6],
        [-5.5,-10.4,26.6],[-9.9,-27.,31.6],[-14,-63.,42.4],[-15,-74.,44.6]],axis=0)
    out[58:]=aft(ts[58:])
    out=gaussian_filter1d(out,.56,axis=0,mode='nearest')
    # slopes dx/dy and dz/dy. A little more side is visible as it comes out.
    g=PchipInterpolator([0,11,18,26,33,39,47,53,59,69,79],
          [[-.30,.21],[-.31,.20],[-.257,.16],[-.181,.096],[-.175,.088],
           [-.175,.088],[-.175,.088],[-.175,.088],[-.175,.088],[-.202,.11],[-.22,.12]],axis=0)(ts)
    out+=smooth(17,27,ts)[:,None]*np.array([-2.82,0,1.48])[None]
    g+=.0012*out[:,[0,2]]*smooth(11,25,ts)[:,None]
    ax=np.stack([g[:,0],ts*0+1,g[:,1]],1)
    ax/=np.linalg.norm(ax,axis=1)[:,None]
    # The reference point is on the axis at the furthest axial station.
    # Include the offset of the silk from the window plane only at draw time.
    vel=np.linalg.norm(np.diff(out,axis=0),axis=-1)*24
    print('sweep length %.3f mm, peak speed %.3f mm/s, f%d'%(dist[-1],vel.max(),vel.argmax()+1))
    far=np.linalg.norm(np.diff(out-190*ax,axis=0),axis=1)*24
    print('butt and far end',vel.max(),far.max(),far.argmax())
    assert max(vel.max(),far.max())<=120.
    return out,ax
