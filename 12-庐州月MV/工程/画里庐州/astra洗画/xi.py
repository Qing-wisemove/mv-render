#!/usr/bin/env python3
"""洗画 • finite-volume film, damp cloth, three families of mobile grains.

python xi.py                         # four texture sequences, preview and proof
python xi.py _test_xi/study --study  # quick motion test, no sequence writes

The material coordinates run from the top of the hanging silk to the free
edge. Speeds are in cloth lengths / second. One film unit is 0.125 mm.
Pigment loads are masses per unit area, *not* concentration or colour values.
"""
import os
for _key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
             'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[_key] = '1'
os.environ['NUMBA_NUM_THREADS'] = '4'

import argparse
import json
import math
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

set_num_threads(4)
HERE = Path(__file__).resolve().parent
JIT = dict(parallel=True, fastmath=True, cache=True)
FPS, COUNT, SEED = 24, 267, 391740
MAPS = ('shui', 'shi', 'juan', 'se')
MOMENTS = (0, 36, 82, 94, 102, 113, 128, 148, 166, 184, 211, 266)
FILM_SCALE = 64.0
UNIT_MM = .125
CAP = .186


def ss(a, b, x):
    f = np.clip((x-a)/(b-a), 0., 1.)
    return f*f*(3.-2.*f)


def noise(rng, size, nx, ny=None):
    w, h = size
    ny = max(3, round(nx*h/w)) if ny is None else ny
    a = rng.standard_normal((ny, nx), dtype=np.float32)
    return ndi.zoom(a, (h/ny, w/nx), order=3, mode='reflect')


def resize(a, size, mode=Image.Resampling.BILINEAR):
    if a.shape[::-1] == size:
        return a
    return np.asarray(Image.fromarray(a).resize(size, mode), dtype='f')


def read_art(folder, study):
    with Image.open(folder/'hua.png') as im:
        full = im.size
        size = (540, round(540*im.height/im.width)) if study else (im.width//2, im.height//2)
        a = np.asarray(im.convert('RGB').resize(size, Image.Resampling.LANCZOS), 'f')/255.
    with Image.open(folder/'bai.png') as im:
        if im.size != full:
            raise ValueError('bai.png must be registered at the full size of hua.png')
        if im.mode.startswith('I'):
            wax = np.asarray(im, 'f')/65535.
        else:
            wax = np.asarray(im.convert('L'), 'f')/255.
        wax = resize(wax, size, Image.Resampling.BOX)
    w, h = size
    rng = np.random.default_rng(SEED)
    tooth = noise(rng, size, 57)*.39 + noise(rng, size, 180)*.29
    fibre = (noise(rng, size, w//2, 58)*.32 + noise(rng, size, 83, h//2)*.22
             + .42*rng.standard_normal((h,w), dtype='f'))
    r, g, b = a.transpose(2,0,1)
    under = folder/'hua_mo.png'
    if under.is_file():
        with Image.open(under) as im:
            if im.size != full:
                raise ValueError('Unregistered hua_mo.png. Omit this optional file for new artwork.')
            bone = np.asarray(im.convert('RGB').resize(size, Image.Resampling.LANCZOS), 'f')/255.
    else:
        # A dark fine line stays bound to the fibres even without a supplied key.
        l = .25*r+.60*g+.15*b
        line = np.maximum(0., ndi.gaussian_filter(l, w*.005)-l)
        carbon = ss(.36, .10, l)*ss(.25, .01, np.maximum(abs(r-g),abs(g-b))) + 2.7*line
        silk = np.array((.807,.753,.641),'f')+.015*(tooth+fibre)[:,:,None]
        bone = a + (silk-a)*(1.-np.clip(carbon,0.,1.))[:,:,None]
    fixed = (.106 + .048*np.tanh(tooth*1.7) + .034*fibre).clip(.028,.28)
    delta = (bone-a)*(1.-fixed[:,:,None])
    # Dull cinnabar on the bridge is redder than its surroundings but dark.
    # Do not treat the warm bare silk, the gilded windows or the moon as red.
    red = ss(.003, .064, r-g)*ss(.031,.013, g-b)*ss(.59,.34,g)
    red = np.maximum(red, ss(.12,.27,r-g)*ss(.65,.45,g))
    cool = ss(.002,.065,g-r)
    green = ss(-.022,.038,g-b+.012*noise(rng,size,9)+.006*tooth)
    lift = np.abs(delta).max(axis=2)
    load = (.12*ss(.001,.08,lift)+1.14*lift+.13*cool)*(.96+.12*np.tanh(fibre+tooth))
    load *= 1.-wax
    masses = np.stack((load*(1.-red)*green, load*(1.-red)*(1.-green),
                       red*(.18+1.65*ss(.0,.061,r-g)+load)*(1.-wax)), -1)
    # Reconstruction of the dry plate uses the fraction of
    # each original hue still present. The binding texture is stationary.
    delta *= (1.-wax[:,:,None])
    a8 = np.rint(a*255.).astype('u1')
    return size, a8, delta.astype('f'), wax, masses.astype('f'), fibre


def rain(size, sub):
    """Fixed impact times and a time-varying incoming volume flux at the hem."""
    w,h = size
    rng = np.random.default_rng(SEED+4)
    events = [
        (0., .333,.68,.0165,3.38), (.36,.593,.085,.0139,3.1),
        (.53,.594,.084,.0096,2.8),(.76,.205,.322,.0106,2.80),
        (1.07,.795,.414,.0142,3.5), (1.19,.562,.063,.0166,3.58),
        (1.44,.339,.678,.009,1.6), (1.73,.344,.118,.0168,3.34),
        (1.96,.170,.294,.013,2.8), (2.20,.167,.284,.011,3.2),
        (2.36,.793,.395,.012,2.7)]
    for _ in range(96):
        t = 1.18+2.94*rng.random()**.37
        events.append((t,rng.uniform(.014,.986),.54*rng.random()**2+.032,
                       rng.uniform(.0031,.0115),rng.uniform(1.15,3.15)))
    for _ in range(94):
        t = rng.uniform(3.55,5.83)
        events.append((t,rng.random(),rng.uniform(.03,.545),
                       rng.uniform(.003,.0087),rng.uniform(1.14,2.75)))
    impacts = {}
    for t,x,y,r,m in sorted(events):
        k = round(t*sub*FPS)
        # A compact cap and a slightly oblique crown. Continuation drops can
        # fall into the same furrow left by the earlier impacts.
        for j in range(1+int(r>.007)*rng.integers(1,4)):
            a = rng.uniform(0.,math.tau)
            R = w*r*(.24 if j else 1.)
            cx = w*x+(j>0)*r*w*1.83*math.cos(a)
            cy = h*y+(j>0)*r*w*1.83*math.sin(a)
            r0,r1 = max(0,int(cy-2*R)),min(h,int(cy+2*R)+1)
            c0,c1 = max(0,int(cx-2*R)),min(w,int(cx+2*R)+1)
            Y,X = np.mgrid[r0:r1,c0:c1].astype('f')
            d = np.hypot((X+.5-cx+.12*(Y+.5-cy))/R, (Y+.5-cy)/R*.87)
            cap = np.maximum(1.-d*d*.65,0.)**1.5+.23*np.exp(-((d-1.05)*6)**2)
            impacts.setdefault(k,[]).append((slice(r0+1,r1+1),slice(c0+1,c1+1),
                                               cap*m*(.44 if j else 1.)))
    rate = sub*FPS
    t = np.arange(0, 6.91, 1/rate, dtype='f')[:,None]
    x = (np.arange(w, dtype='f')[None,:]+.5)/w
    wave = noise(rng,(w,len(t)),7,18)
    riv = noise(rng,(w,len(t)),28,35)
    start = (3.48+.13*noise(rng,(w,3),6)[0]+.066*noise(rng,(w,4),22)[0]
             +.225*(.5+.5*np.cos(x*10.2))**2).clip(3.46,4.05)
    stop = 5.90+.23*noise(rng,(w,3),6)[1]+.10*noise(rng,(w,4),19)[1]
    q = ss(start,start+.28,t)*ss(stop+.63,stop-.26,t)
    q *= .64+.20*ss(3.75,4.25,t)+.12*np.cos(8.6*t-7*x+wave)
    q *= np.exp(.265*wave+.31*riv+.105*noise(rng,(w,len(t)),56,62))
    # Intermittent thin streams precede the flood and run after the bulk.
    for i in range(26):
        u, wait = rng.uniform(.025,.98), rng.uniform(2.68,3.68)
        width = rng.uniform(.003,.015)
        q += (.36*np.exp(-((x-u)/width)**2)*ss(wait,wait+.126,t)*ss(wait+.69,wait+.25,t))
    return impacts, q.astype('f')*(h/rate)


@njit(cache=True,fastmath=True)
def relax(psi, locked, count, omega):
    """Harmonic stream function on grid vertices with constant wax contours."""
    h,w = psi.shape
    for _ in range(count):
        biggest = 0.
        for j in range(1,h-1):
            for i in range(1,w-1):
                if locked[j,i]:
                    continue
                change = .25*(psi[j,i-1]+psi[j,i+1]+psi[j-1,i]+psi[j+1,i])-psi[j,i]
                psi[j,i] += omega*change
                biggest = max(biggest,abs(change))
        if biggest<.00006:
            break


def turn(solid):
    # The curl of a scalar stream function has zero net flux per cell. On
    # the four sides of a wax cell the stream function is constant, so the
    # imposed through-flow cannot end in a pile on the first blocked row.
    h,w = solid.shape
    locked = ndi.maximum_filter(np.pad(solid,((0,1),(0,1))),2)
    label,n = ndi.label(locked,np.ones((3,3)))
    psi = np.zeros((h+1,w+1),'d')
    for k,box in enumerate(ndi.find_objects(label),1):
        y,x = np.nonzero(label[box]==k)
        psi[box][y,x] = x.mean()-x
    relax(psi,locked,round(1.32*w),2./(1.+math.pi/w))
    return -np.diff(psi,axis=0), 1.+np.diff(psi,axis=1)


def material(size, wax, fibre):
    """Local slope, cross-fall, obstacle tangents, pore and binding variations."""
    w,h = size
    rng = np.random.default_rng(SEED+1)
    y = (np.arange(h,dtype='f')[:,None]+.5)/h
    a = resize(wax,size)
    solid = a >= .42
    dist = ndi.distance_transform_edt(~solid).astype('f')
    lateral, vertical = turn(solid)
    edge = np.exp(-dist/(.006*w))
    bend = np.exp(-((y-.567)/.026)**2)
    hollow = np.exp(-((y-.563-.013*noise(rng,size,9,5)-.006*noise(rng,size,28,9))
                      /(.023+.012*np.tanh(noise(rng,size,13,11))))**2)
    hollow *= .52+.47*np.tanh(noise(rng,size,14,8)+.6*noise(rng,size,27,24))
    angle = np.deg2rad(84.-78.7*ss(.517,.584,y))
    gravity = .685*np.sin(angle)**.405
    var = (noise(rng,size,14,16)+.59*noise(rng,size,35,30)
           +.35*noise(rng,size,87,91))
    crease = noise(rng,size,42,12)
    drag = np.tanh(.68*var+.38*crease)
    side = (noise(rng,size,8,11)*.048+noise(rng,size,22,27)*.041
            +noise(rng,size,48,61)*.025+.014*noise(rng,size,111,124))
    side += (.012+.062*bend)*noise(rng,size,13,19)
    rate = gravity*(1.+.204*drag)*(1.-.62*edge)*(1.-.065*bend-.14*hollow)
    # Thickness of the lens at the contact line, capillary pinning, hollows.
    rough = noise(rng,size,77)+.62*noise(rng,size,157)+.39*resize(fibre,size)
    pits = np.clip(.43+.21*rough-.11*crease+.17*drag,.015,1.25)
    pin = np.clip(.38+.13*rough+.17*var,.06,.93)
    tack = np.exp(np.clip(.36*var+.46*noise(rng,size,41)+.33*rough,-1.6,1.5))
    # A weak gust across the wet side. The phases travel with the current.
    wake = .056*noise(rng,size,14,20)+.036*noise(rng,size,39,34)
    gust = .056*noise(rng,size,14,20)+.036*noise(rng,size,39,34)
    x = (np.arange(w,dtype='f')[None,:]+.5)/w
    # Taper imposed cross-fall to zero at a selvage. There is no sink there.
    selvage = ss(0.,.033,np.minimum(x,1.-x))
    side *= selvage
    wake *= selvage
    gust *= selvage
    fields = np.zeros((h+2,w+2,13),'f')
    fields[1:-1,1:-1] = np.stack((rate,side+lateral[:,1:],pin,pits,tack,edge,
                                   hollow, ~solid,side+lateral[:,:-1],vertical[1:],
                                   vertical[:-1],wake, gust),-1)
    fields[-1,1:-1,7] = 1.  # open lower edge
    return fields


@njit(**JIT)
def pressure(q, damp, mat, drives, dxdt, t):
    """Overdamped film. Bounded Nusselt mobility and a discrete Laplace pressure.

    All ghosts are empty. No exterior cell is a donor. A small disjoining
    pressure favours a bead over arbitrarily thin films on dry fibres.
    """
    h,w = q.shape[0]-2,q.shape[1]-2
    for j in prange(1,h+1):
        phase = 9.7*t-18.*j/h-18.*max(0.,j/h-.55)
        wind,veer = math.cos(phase),math.sin(phase)
        for i in range(1,w+1):
            d = q[j,i,0]
            if d < 1.e-7:
                drives[j,i,0] = 0.
                drives[j,i,1] = 0.
                continue
            s = damp[j,i]
            lap = q[j,i-1,0]+q[j,i+1,0]+q[j-1,i,0]+q[j+1,i,0]-4.*d
            p = math.log1p(d)-.051*lap/(1.+d)-(.298*(1.-s)+.052*mat[j,i,5])*d/(.08+d)
            p += .51*max(0.,p-1.63)
            # At the front the advancing contact angle adds drag. Once thick,
            # the rim can overcome the local pinning force and outrun its tail.
            m = d/(d+.065)*(.32+.68*d/(d+.31))*(.87+.13*s)
            pin = mat[j,i,2]
            resistance = (.56+.43*pin)*(1.-.96*damp[j+1,i])
            resistance /= (1.+q[j+1,i,0]*1.6)*(1.+d*d*.129)
            drift = (wind*mat[j,i,11]+veer*mat[j,i,12])*(1.-mat[j,i,5])
            # A volume limiter alone does not bound the derivative of h*u(h).
            # Reserve part of the CFL budget for mobility and curvature BEFORE
            # multiplying by mobility, especially on fast diagonal wax flanks.
            cross = max(0.,mat[j,i,1]+drift)+max(0.,-mat[j,i,8]-drift)
            along = max(0.,mat[j,i,9])+max(0.,-mat[j,i,10])
            speed = min(mat[j,i,0],.658/(dxdt*(cross+along)+1.e-10))
            drives[j,i,0] = p
            drives[j,i,1] = m*dxdt
            drives[j,i,2] = speed
            drives[j,i,3] = speed*(1.-resistance)*mat[j,i,9]
            drives[j,i,4] = drift


@njit(**JIT)
def shares(drives, mat, out):
    """Four fractions of one donor volume. A capped outgoing sum leaves a
    nonnegative residual even at the nose of a stream hitting wax head-on."""
    h,w = drives.shape[0]-2,drives.shape[1]-2
    for j in prange(1,h+1):
        for i in range(1,w+1):
            m = drives[j,i,1]
            if m == 0.:
                out[j,i,0],out[j,i,1],out[j,i,2],out[j,i,3] = 0.,0.,0.,0.
                continue
            speed,v = drives[j,i,2],drives[j,i,3]
            p = drives[j,i,0]
            # Capillary spreading. The footprint is more
            # mobile across the sheet than against the downward current.
            gust = drives[j,i,4]
            l = max(0.,-speed*(mat[j,i,8]+gust)+.057*(p-drives[j,i-1,0]))*mat[j,i-1,7]
            r = max(0., speed*(mat[j,i,1]+gust)+.057*(p-drives[j,i+1,0]))*mat[j,i+1,7]
            d = max(0., v+.020*(p-drives[j+1,i,0]))*mat[j+1,i,7]
            a = max(0.,-speed*mat[j,i,10]+.020*(p-drives[j-1,i,0]))*mat[j-1,i,7]
            m = min(m, .934/(l+r+d+a+1.e-12))
            out[j,i,0],out[j,i,1] = l*m, r*m
            out[j,i,2],out[j,i,3] = d*m, a*m


@njit(**JIT)
def transport(q, dst, f, lost):
    """Gather face fluxes. Identical coefficients carry water, malachite,
    azurite and cinnabar. The only external face is measured independently."""
    h,w = q.shape[0]-2,q.shape[1]-2
    for j in prange(1,h+1):
        for i in range(1,w+1):
            c = 1.-f[j,i,0]-f[j,i,1]-f[j,i,2]-f[j,i,3]
            l,r,d,a = f[j,i-1,1], f[j,i+1,0], f[j-1,i,2], f[j+1,i,3]
            for k in range(4):
                dst[j,i,k] = (q[j,i,k]*c + q[j,i-1,k]*l + q[j,i+1,k]*r
                              + q[j-1,i,k]*d + q[j+1,i,k]*a)
    for i in range(1,w+1):
        for k in range(4):
            lost[i-1,k] += q[h,i,k]*f[h,i,2]


@njit(**JIT)
def exchange(q, wet, mat, attached, silt, exposure, dt, vapour):
    """Water absorbed by silk becomes immobile. Only the flowing fraction
    erodes the ground. Residual grains settle as the carrier disappears."""
    h,w = q.shape[0]-2,q.shape[1]-2
    for j in prange(1,h+1):
        evaporated = 0.
        for i in range(1,w+1):
            d = q[j,i,0]
            old = wet[j,i]
            if old+d <= 0.:
                continue
            pits = mat[j,i,3]
            rate = (4.5+3.1*pits)*d/(.062+d)
            drink = min(d, CAP*(1.-old)*dt*rate)
            w1 = old+drink/CAP
            ev = dt*.005*w1
            wet[j,i] = w1-ev
            d -= drink
            air = min(d, dt*.017*d/(d+.012))
            evaporated += CAP*ev+air
            d -= air
            q[j,i,0] = d
            if d<=1.e-6:
                for k in range(3):
                    silt[j,i,k] += q[j,i,k+1]
                    q[j,i,k+1] = 0.
                continue
            # The dose is the integral of local contact and shear. No frame
            # number is used to start/stop a reaction or to bleach a pixel.
            shear = d/(.30+d)*(.62+mat[j,i,0]*.79)
            active = shear*w1*(.48+.52*w1)
            age = exposure[j,i]+active*dt
            exposure[j,i] = age
            binder = mat[j,i,4]
            fold = mat[j,i,6]
            catch = ((.046+1.16*pits*pits+1.21*fold)/(.37+1.14*d)
                     + 3.45/(1.+d*d*68.) + .06/(d+.001))
            scour = .82*shear*d/(.83+d)*(1.-.72*fold)
            for k in range(3):
                if k == 0:
                    rate,delay,fall = 7.18,.0,1.
                elif k == 1:
                    rate,delay,fall = 4.12,.032,.78
                else:
                    rate,delay,fall = 2.82,.406,.58
                u = min(1., max(0., (age*binder**.5-delay)*7.))
                cut = rate*active*dt*binder*u*u*(3.-2.*u)
                lift = attached[j,i,k]*cut/(1.+cut)
                attached[j,i,k] -= lift
                bed = silt[j,i,k]
                pickup = bed*min(1.,dt*scour)
                floating = q[j,i,k+1]+lift+pickup
                settled = floating*min(1.,dt*catch*fall)
                silt[j,i,k] = bed+settled-pickup
                q[j,i,k+1] = floating-settled
        vapour[j-1] += evaporated


@njit(**JIT)
def wick(wet, tmp, mat, mu):
    """Symmetric pairwise diffusion along and across the threads."""
    h,w = wet.shape[0]-2,wet.shape[1]-2
    for j in prange(1,h+1):
        for i in range(1,w+1):
            s = wet[j,i]
            across = (mat[j,i-1,7]*(wet[j,i-1]-s)+mat[j,i+1,7]*(wet[j,i+1]-s))
            along = mat[j-1,i,7]*(wet[j-1,i]-s)
            if j<h:
                along += mat[j+1,i,7]*(wet[j+1,i]-s)
            tmp[j,i] = s+mat[j,i,7]*mu*(.74*across+along)


class Grains:
    """Discrete coarse fraction of the two minerals. A packet is drawn out
    of the original bound mass once, before any flow. It is initially held,
    then moves at subcell precision until caught by a pore or exported."""
    def __init__(self, attached):
        rng = np.random.default_rng(SEED+9)
        g,b = attached[:,:,0],attached[:,:,1]
        pick = rng.random(g.shape,dtype='f') < .41
        y,x = np.nonzero(pick & (g+b>.025))
        k = (rng.random(len(y))*(g[y,x]+b[y,x])>g[y,x]).astype('i')
        amount = attached[y,x,k]*rng.uniform(.43,.79,len(y)).astype('f')
        attached[y,x,k] -= amount
        self.held = np.zeros_like(attached)
        self.held[y,x,k] = amount
        self.aloft = np.zeros_like(attached)
        # Centre coordinates, species, mass, release threshold, remaining
        # settling exposure, slip factor, state (0 bound / 1 moving / 2 done).
        self.p = np.zeros((len(y),8),'f')
        self.p[:,0] = x+rng.uniform(-.41,.41,len(y))
        self.p[:,1] = y+rng.uniform(-.41,.41,len(y))
        self.p[:,2],self.p[:,3] = k,amount
        self.p[:,4] = attached[y,x,k]*rng.uniform(.08,.91,len(y))
        self.p[:,5] = rng.exponential(1.,len(y))+.025
        self.p[:,6] = rng.uniform(.78,.985,len(y))


@njit(cache=True,fastmath=True)
def move_grains(p, held, q, f, mat, attached, bed, lost, batch, dt):
    # Serial scatter keeps coincident landings deterministic. During one
    # chemistry interval, use the most recent conservative face speeds.
    bottom = q.shape[0]-1
    for n in range(len(p)):
        if p[n,7]>1.5:
            continue
        x,y,k = p[n,0],p[n,1],int(p[n,2])
        i,j = int(x+.5),int(y+.5)
        if p[n,7]<.5:
            if attached[j,i,k]>p[n,4]:
                continue
            held[j,i,k] = 0.
            p[n,7] = 1.
        slip,amount = p[n,6],p[n,3]
        for _ in range(batch):
            u = slip*(f[j,i,1]-f[j,i,0])
            v = slip*(f[j,i,2]-f[j,i,3])
            a,b = x+u,y+v
            c,r = int(a+.5),int(b+.5)
            if r>=bottom:
                lost[i-1,k+1] += amount
                p[n,7] = 2.
                break
            if mat[r,c,7]>.5 and q[r,c,0]>.001:
                x,y,i,j = a,b,c,r
            elif mat[j,c,7]>.5 and q[j,c,0]>.001:
                x,i = a,c
            else:
                break
        if p[n,7]>1.5:
            continue
        d = q[j,i,0]
        trap = .07+1.65*mat[j,i,3]**2+1.74*mat[j,i,6]
        p[n,5] -= dt*(trap/(.27+d)+.09/(.002+d))
        if d<.002 or p[n,5]<=0.:
            bed[j,i,k] += amount
            p[n,7] = 2.
        p[n,0],p[n,1] = x,y


@njit(cache=True,fastmath=True)
def scatter_grains(p, q, aloft):
    """Normalized bilinear splats. Dry taps and wax get exactly zero mass."""
    aloft.fill(0.)
    for n in range(len(p)):
        if p[n,7]!=1.:
            continue
        x,y,k = p[n,0],p[n,1],int(p[n,2])
        i,j = int(x),int(y)
        a,b = x-i,y-j
        v0 = (1.-a)*(1.-b)*(q[j,i,0]>.001)
        v1 = a*(1.-b)*(q[j,i+1,0]>.001)
        v2 = (1.-a)*b*(q[j+1,i,0]>.001)
        v3 = a*b*(q[j+1,i+1,0]>.001)
        mass = p[n,3]/(v0+v1+v2+v3)
        aloft[j,i,k] += v0*mass
        aloft[j,i+1,k] += v1*mass
        aloft[j+1,i,k] += v2*mass
        aloft[j+1,i+1,k] += v3*mass


class Wash:
    def __init__(self, size, wax, masses, fibre):
        w,h = self.size = size
        self.sub = max(6,6*math.ceil(h*1.03/(FPS*6)))
        self.dt = 1./(FPS*self.sub)
        self.mat = material(size,wax,fibre)
        self.drops, self.inlet = rain(size,self.sub)
        self.q = np.zeros((h+2,w+2,4),'f')
        self.dst,self.f = (np.zeros_like(self.q) for _ in range(2))
        self.drives = np.zeros((h+2,w+2,5),'f')
        self.wet,self.tmp,self.exposure = (np.zeros(self.q.shape[:2],'f') for _ in range(3))
        self.initial = np.zeros((h+2,w+2,3),'f')
        for k in range(3):
            self.initial[1:-1,1:-1,k] = resize(masses[:,:,k],size,Image.Resampling.BOX)
        self.initial *= self.mat[:,:,7:8]
        self.attached = self.initial.copy()
        self.grains = Grains(self.attached)
        self.silt = np.zeros_like(self.initial)
        self.lost = np.zeros((w,4),np.float64)
        self.vapour = np.zeros(h,np.float64)
        self.feed = 0.
        self.origin = self.initial.sum((0,1),dtype='d')
        self.impact(0)

    def impact(self, step):
        for y,x,d in self.drops.get(step,()):
            splash = d*self.mat[y,x,7]
            self.q[y,x,0] += splash
            self.feed += splash.sum(dtype='d')

    def advance(self, frame):
        w,h = self.size
        batch = self.sub//6
        grains = self.grains
        for n in range(1,self.sub+1):
            step = (frame-1)*self.sub+n
            if step < len(self.inlet):
                top = self.inlet[step]*self.mat[1,1:-1,7]
                self.q[1,1:-1,0] += top
                self.feed += top.sum(dtype='d')
            pressure(self.q,self.wet,self.mat,self.drives,h*self.dt,step*self.dt)
            shares(self.drives,self.mat,self.f)
            transport(self.q,self.dst,self.f,self.lost)
            self.q,self.dst = self.dst,self.q
            if n % batch == 0:
                exchange(self.q,self.wet,self.mat,self.attached,self.silt,
                         self.exposure,self.dt*batch,self.vapour)
                move_grains(grains.p,grains.held,self.q,self.f,self.mat,self.attached,
                            self.silt,self.lost,batch,self.dt*batch)
            self.impact(step)
        wick(self.wet,self.tmp,self.mat,min(.24,.145*(h/750)**2))
        self.wet,self.tmp = self.tmp,self.wet
        scatter_grains(grains.p,self.q,grains.aloft)

    def balance(self, frame):
        def total(a):
            return np.array([a[:,:,k].sum(dtype='d') for k in range(a.shape[2])])
        free, bed, bound, out = total(self.q), total(self.silt), total(self.attached), self.lost.sum(0)
        bound += total(self.grains.held)
        free[1:] += total(self.grains.aloft)
        moisture = CAP*self.wet.sum(dtype='d')
        error = free[1:]+bed+bound+out[1:]-self.origin
        de = free[0]+moisture+out[0]+self.vapour.sum()-self.feed
        d = self.q[1:-1,1:-1,0]
        return dict(frame=frame, seconds=frame/FPS, fed=self.feed, water=free[0],
                    absorbed=moisture, evaporated=self.vapour.sum(), runoff=out[0],
                    water_error=de/max(1.,self.feed), max_film=float(d.max()),
                    wet_fraction=float(np.mean(self.wet[1:-1,1:-1]>.4)),
                    initial=self.origin.tolist(), bound=bound.tolist(), settled=bed.tolist(),
                    suspended=free[1:].tolist(), exported=out[1:].tolist(),
                    relative_error=(error/np.maximum(1.,self.origin)).tolist())


# ------- Texture reconstruction. No history blending or timed dissolves.
@njit(**JIT)
def sample_weights(mat, wax):
    """Bilinear footprint, omitting solid taps. Resolve the final edge again
    from the original mask, including the narrow open gaps in the railings."""
    h,w = wax.shape
    sy,sx = (mat.shape[0]-2)/h,(mat.shape[1]-2)/w
    iy = np.empty(h,np.int32)
    ix = np.empty(w,np.int32)
    for i in range(w):
        ix[i] = int((i+.5)*sx+.5)
    weights = np.zeros((h,w,4),'f')
    for j in prange(h):
        y = (j+.5)*sy+.5
        row = int(y)
        iy[j] = row
        b = y-row
        for i in range(w):
            if wax[j,i]>=.5:
                continue
            c = ix[i]
            a = (i+.5)*sx+.5-c
            f0 = (1.-a)*(1.-b)*mat[row,c,7]
            f1 = a*(1.-b)*mat[row,c+1,7]
            f2 = (1.-a)*b*mat[row+1,c,7] if row+1<mat.shape[0]-1 else 0.
            f3 = a*b*mat[row+1,c+1,7] if row+1<mat.shape[0]-1 else 0.
            z = 1./max(f0+f1+f2+f3,1.e-9)
            weights[j,i,0],weights[j,i,1] = f0*z,f1*z
            weights[j,i,2],weights[j,i,3] = f2*z,f3*z
    return iy,ix,weights


@njit(**JIT)
def pack(q, wet, initial, attached, silt, held, aloft, buf):
    for j in prange(1,q.shape[0]-1):
        for i in range(1,q.shape[1]-1):
            buf[j,i,0],buf[j,i,1] = q[j,i,0],wet[j,i]
            for k in range(3):
                remaining = attached[j,i,k]+held[j,i,k]
                buf[j,i,2+k] = max(0.,initial[j,i,k]-remaining)/max(1.e-9,initial[j,i,k])
                buf[j,i,5+k] = silt[j,i,k]
                buf[j,i,8+k] = q[j,i,1+k]+aloft[j,i,k]


@njit(inline='always')
def byte(x):
    return min(255,max(0,int(255.*x+.5)))


def lut():
    s = np.linspace(0.,1.,256)
    inv = np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
    u = np.linspace(0.,1.,65536)
    fwd = np.where(u<=.0031308,12.92*u,1.055*u**(1/2.4)-.055)
    return inv.astype('f'),np.rint(255*fwd).astype('u1')


@njit(inline='always')
def encode(tab, v):
    return tab[min(65535,max(0,int(v*65535.+.5)))]


@njit(**JIT)
def plates(buf, iy, ix, weights, original, diff, masses, fibre, tab):
    h,w = iy.size,ix.size
    film = np.empty((h,w),np.uint16)
    wet = np.empty_like(film)
    cloth = np.empty((h,w,3),np.uint8)
    water = np.empty_like(cloth)
    for j in prange(h):
        s = np.empty(11,np.float32)
        y = iy[j]
        for i in range(w):
            x = ix[i]
            a,b,c,d = weights[j,i,0],weights[j,i,1],weights[j,i,2],weights[j,i,3]
            for k in range(11):
                s[k] = (a*buf[y,x,k]+b*buf[y,x+1,k]+c*buf[y+1,x,k]+d*buf[y+1,x+1,k])
            film[j,i] = int(min(65535.,65535.*s[0]/FILM_SCALE+.5))
            wet[j,i] = int(min(65535.,65535.*s[1]+.5))
            g,b,r = masses[j,i,0],masses[j,i,1],masses[j,i,2]
            opened = (s[2]*g+s[3]*b+s[4]*r)/max(1.e-9,g+b+r)
            # Sediment is a distinct layer, able to land on a clean thread or
            # on top of an ink stroke. Optical weighting is not used by the PDE.
            g,b,r = s[5],s[6],s[7]*2.8
            load = g+b+r
            stain = 1.-math.exp(-load*max(.18,1.45+.69*fibre[j,i]))
            ink = stain/max(load,1.e-9)
            for k in range(3):
                clean = original[j,i,k]/255.+opened*diff[j,i,k]
                if k == 0:
                    grain = g*.24+b*.205+r*.566
                elif k == 1:
                    grain = g*.425+b*.346+r*.238
                else:
                    grain = g*.365+b*.445+r*.173
                cloth[j,i,k] = byte(clean*(1.-stain)+grain*ink)
            # Premultiplied in *linear light*. The three palette entries have
            # the same component sum (.36), so alpha survives in an RGB file.
            g,b,r = s[8],s[9],s[10]*7.1
            load = g+b+r
            a = .989/(.51+load)
            water[j,i,0] = encode(tab,a*(.042*g+.032*b+.304*r))
            water[j,i,1] = encode(tab,a*(.184*g+.129*b+.035*r))
            water[j,i,2] = encode(tab,a*(.134*g+.199*b+.021*r))
    return film,wet,cloth,water


@njit(inline='always')
def smooth(lo, hi, x):
    u = max(0.,min(1.,(x-lo)/(hi-lo)))
    return u*u*(3.-2.*u)


@njit(**JIT)
def shade(film, damp, silk, water, inv, tab):
    """Small material proof with fixed raking window light in UV space."""
    h,w = film.shape
    out = np.empty((h,w,3),np.uint8)
    norm = FILM_SCALE/65535.
    for j in prange(h):
        y = (j+.5)/h
        table = smooth(.512,.59,y)
        fold = math.exp(-((y-.557)/.033)**2)
        u,v = max(0,j-1),min(h-1,j+1)
        for i in range(w):
            x = (i+.5)/w
            l,r = max(0,i-1),min(w-1,i+1)
            d = norm*film[j,i]
            s = damp[j,i]/65535.
            shine = smooth(.015,.22,d)
            dx = (float(film[j,r])-float(film[j,l]))*norm*w/540.
            dy = (float(film[v,i])-float(film[u,i]))*norm*w/540.
            # A shallow refraction and two soft lobes of a single window.
            gx,gy = 2.1*dx/(1.+.44*d),3.05*dy/(1.+.42*d)
            mag = gx*gx+gy*gy
            z = 1./math.sqrt(1.+mag)
            nx,ny = gx*z,gy*z
            angle = .083+.048*table+.12*x
            pane = math.exp(-30.*(nx-.39+.16*x)**2-13.*(ny+angle)**2)
            glint = math.exp(-46.*(nx-.43+.13*x)**2-29.*(ny+.30)**2)
            rim = (1.-z)*(.17+.52*nx-.34*ny)
            spec = shine*max(-.018,.003+.073*pane+.215*glint+.29*rim)
            refr = .006*w*d/(1.2+d)
            ii = min(w-1,max(0,int(i+.5+nx*refr)))
            jj = min(h-1,max(0,int(j+.5+ny*refr)))
            a = inv[water[j,i,0]]
            b = inv[water[j,i,1]]
            c = inv[water[j,i,2]]
            through = max(0.,1.-(a+b+c)/.36)
            spec *= 1.+.88*through*(1.-s)
            window = math.exp(-1.7*(x-.31)**2-2.7*(y-.24)**2)
            light = .77+.29*window-.079*table-.095*fold
            light *= 1.-.39*(x-.5)**2-.23*(y-.47)**2
            for k in range(3):
                reflect = inv[silk[jj,ii,k]]*(1.-s*(.344-.035*k))
                body = (reflect*through+inv[water[j,i,k]])*(1.-.39*shine*(1.-z))
                value = light*(body+spec*(.86+.07*k))*(1.+(.93-k)*(.055*table-.021))
                out[j,i,k] = encode(tab,value)
    return out


class Surface:
    def __init__(self, sim, art):
        _,self.source,self.diff,wax,self.mass,self.fibre = art
        self.weights = sample_weights(sim.mat,wax)
        self.buf = np.zeros((*sim.wet.shape,11),'f')
        self.inv,self.tab = lut()

    def sample(self,sim):
        pack(sim.q,sim.wet,sim.initial,sim.attached,sim.silt,
             sim.grains.held,sim.grains.aloft,self.buf)
        maps = plates(self.buf,*self.weights,self.source,self.diff,self.mass,self.fibre,self.tab)
        pic = Image.fromarray(shade(*maps,self.inv,self.tab))
        size = (540,2*round(270*pic.height/pic.width))
        if pic.size != size:
            pic = pic.resize(size,Image.Resampling.LANCZOS)
        return maps,pic


def encoder():
    path = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not path:
        import imageio_ffmpeg
        path = imageio_ffmpeg.get_ffmpeg_exe()
    return path


def movie(path, size):
    w,h = size
    return subprocess.Popen([
        encoder(),'-nostdin','-loglevel','error','-y','-threads','1',
        '-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24',
        '-s:v',f'{w}x{h}','-r',str(FPS),'-i','pipe:0','-an',
        '-c:v','libx264','-threads','1','-preset','veryfast','-tune','zerolatency',
        '-x264-params','threads=1:lookahead_threads=1:sync-lookahead=0',
        '-vf','scale=out_color_matrix=bt709','-colorspace','bt709',
        '-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',
        '-crf','15','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)


def film_codes(film, colour):
    # RGB and scalar plates have different transfer curves. If the carrier
    # rounds below half an LSB but its grains are still visible, reserve the
    # first nonzero height code. This does not feed back into the simulation.
    visible = colour[:,:,0] | colour[:,:,1] | colour[:,:,2]
    tiny = (film==0) & (visible!=0)
    if not tiny.any():
        return film
    out = film.copy()
    out[tiny] = 1
    return out


def write_maps(out, frame, maps):
    for key,a in zip(MAPS,maps):
        if key=='shui':
            a = film_codes(a,maps[3])
        Image.fromarray(a).save(out/key/f'f{frame:04d}.png',compress_level=1)


def contact(path, examples):
    bg = (22,29,30)
    tw = 354
    th = round(tw*examples[0].height/examples[0].width)
    gap,bar,margin = 12,36,24
    sheet = Image.new('RGB',(tw*4+gap*3+2*margin,(th+bar)*3+margin+8),bg)
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('consola.ttf',16)
    except OSError:
        font = ImageFont.load_default(16)
    for k,(f,pic) in enumerate(zip(MOMENTS,examples)):
        x,y = margin+k%4*(tw+gap),margin+k//4*(th+bar)
        sheet.paste(pic.resize((tw,th),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+2,y+th+7),f'{f/FPS:05.2f} s',font=font,fill=(198,191,166))
        draw.text((x+tw-48,y+th+7),f'{f:04d}',font=font,fill=(138,157,154))
    sheet.save(path,quality=94,subsampling=0)


def render(out, folder, study=False, grid=None):
    start = time.perf_counter()
    art = read_art(folder,study)
    w,h = art[0]
    gw = grid or min(w,270 if study else 720)
    sim = Wash((gw,round(gw*h/w)),*art[3:])
    surf = Surface(sim,art)
    out.mkdir(exist_ok=True,parents=True)
    if not study:
        for key in MAPS:
            (out/key).mkdir(exist_ok=True)
    print(f'{COUNT} frames at {FPS} fps | grid {sim.size}, {sim.sub} steps/frame | '
          f'output {w} x {h} | 4 solver + 1 PNG + 1 encoder',flush=True)
    proc = movie(out/'向.mp4',(540,2*round(270*h/w)))
    pending,examples,audit = [],[],[]
    try:
        with ThreadPoolExecutor(max_workers=1) as writer:
            for frame in range(COUNT):
                if frame:
                    sim.advance(frame)
                maps,pic = surf.sample(sim)
                if not study:
                    if len(pending)>=2:
                        pending.pop(0).result()
                    pending.append(writer.submit(write_maps,out,frame,maps))
                proc.stdin.write(pic.tobytes())
                if frame in MOMENTS:
                    examples.append(pic)
                row = sim.balance(frame)
                audit.append(row)
                if frame%24==0 or frame==COUNT-1:
                    print(f"{frame:3d}  wet {row['wet_fraction']:.3f}   "
                          f"runoff {row['runoff']/row['fed']:.3f}   "
                          f"elapsed {time.perf_counter()-start:.2f} s",flush=True)
            for job in pending:
                job.result()
    finally:
        proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError(f'FFmpeg returned {code}')
    contact(out/'看样.jpg',examples)
    elapsed = time.perf_counter()-start
    report = dict(grid=sim.size, texture_size=(w,h), fps=FPS, frames=COUNT, substeps=sim.sub,
                  ink_key=(folder/'hua_mo.png').is_file(), film_unit_mm=UNIT_MM,
                  max_mm=UNIT_MM*FILM_SCALE, elapsed_s=elapsed, s_per_frame=elapsed/COUNT,
                  pigment_order=['malachite','azurite','cinnabar'], ledger=audit)
    (out/'balance.json').write_text(json.dumps(report,ensure_ascii=False,indent=1,
                                               allow_nan=False),encoding='utf-8')
    error = max(abs(v) for entry in audit for v in entry['relative_error'])
    peak = max(entry['max_film'] for entry in audit)
    print(f'Peak {peak*UNIT_MM:.4f} mm | max pigment error {error:.3g} | '
          f'{elapsed:.2f} s, {elapsed/COUNT:.3f} s/frame',flush=True)
    if peak>FILM_SCALE or error>1.e-4 or max(abs(r['water_error']) for r in audit)>1.e-4:
        raise RuntimeError('Check the ledger for film clipping or unexplained mass loss.')


def main():
    p = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('out',nargs='?',type=Path,default=HERE,help='output directory')
    p.add_argument('--input',type=Path,default=HERE,help='directory with hua.png, bai.png and optional hua_mo.png')
    p.add_argument('--study',action='store_true',help='small motion study without PNG sequences')
    p.add_argument('--grid',type=int,help='solver grid width, shared by all three motions')
    args = p.parse_args()
    render(args.out,args.input,args.study,args.grid)


if __name__ == '__main__':
    main()
