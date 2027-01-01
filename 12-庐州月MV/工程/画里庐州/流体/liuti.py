#!/usr/bin/env python3
"""Render 16-bit monochrome ink plates (white is dense). CPU only.

Example: python liuti.py zihua preview 1920 --mask mask.png --preview

Internal coordinates and velocities use frame widths and frame widths/second,
with y increasing downwards. The collocated 640 x 360 grid stores fluctuations
about an imposed through-flow. FFT projection is periodic, with buffer strips
that damp outgoing perturbations. Dye has independent, open boundaries.
Separate optical sections and material samples follow the resolved flow.
All random draws are made during initialization, never per output frame.
"""
import argparse
import math
import os
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image
from scipy import fft, ndimage
from numba import njit, prange, set_num_threads

set_num_threads(8)
JIT = dict(parallel=True, fastmath=True, cache=bool(os.getenv("NUMBA_CACHE_DIR")))
W, H = 640, 360
ASPECT = H / W
SEED = 271828
NAMES = ("yan", "zihua", "yunkai", "mohe")
DURATION = (7, 4, 9, 6)
PREROLL = (6, 0, 2.5, 0)
GATE = .8  # crop the cloud plate out of a larger domain, allowing flow past camera
PORT_X, PORT_Y = (.5 + .12*GATE), (.5 - .2*GATE)*ASPECT


@njit(inline="always")
def ramp(lo, hi, v):
    u = min(1., max(0., (v - lo) / (hi - lo)))
    return u * u * (3. - 2. * u)


@njit(inline="always")
def linear(a, x, y):
    h, w = a.shape
    x = min(max(x, 0.), w - 1.00001)
    y = min(max(y, 0.), h - 1.00001)
    i, j = int(x), int(y)
    f, g = x - i, y - j
    return ((1. - g) * ((1. - f) * a[j, i] + f * a[j, i+1])
            + g * ((1. - f) * a[j+1, i] + f * a[j+1, i+1]))


@njit(inline="always")
def cubic(a, b, c, d, t):
    return b + 0.5*t*((c-a) + t*((2*a - 5*b + 4*c - d) + t*(3*(b-c) - a + d)))


@njit(inline="always")
def sample4(a, x, y):
    """Catmull-Rom reconstruction. Constant extrapolation at the viewport."""
    h, w = a.shape
    x = min(max(x, 0.), w - 1.00001)
    y = min(max(y, 0.), h - 1.00001)
    i, j = int(x), int(y)
    f, g = x-i, y-j
    l, r = max(0, i-1), min(w-1, i+2)
    u, b = max(0, j-1), min(h-1, j+2)
    return cubic(cubic(a[u,l], a[u,i], a[u,i+1], a[u,r], f),
                 cubic(a[j,l], a[j,i], a[j,i+1], a[j,r], f),
                 cubic(a[j+1,l], a[j+1,i], a[j+1,i+1], a[j+1,r], f),
                 cubic(a[b,l], a[b,i], a[b,i+1], a[b,r], f), g)


class Projector:
    """Periodic Helmholtz projection. Eliminate Fourier pressure mode by mode."""
    def __init__(self):
        k = fft.rfftfreq(W).astype('f')[None, :]
        l = fft.fftfreq(H).astype('f')[:, None]
        k2 = k*k + l*l
        k2[0, 0] = 1
        self.xx, self.xy, self.yy = l*l/k2, -k*l/k2, k*k/k2
        # Suppress the two ambiguous Nyquist lines and the uniform drift.
        for m in (self.xx, self.xy, self.yy):
            m[H//2, :] = 0
            m[:, -1] = 0

    def __call__(self, v):
        a = fft.rfft2(v, workers=4)
        x = a[0]*self.xx + a[1]*self.xy
        a[1] = a[0]*self.xy + a[1]*self.yy
        a[0] = x
        return fft.irfft2(a, workers=4, overwrite_x=True)


def eddies(rng, bands):
    """Divergence-free initial conditions from a band-limited stream function."""
    x = fft.rfftfreq(W, 1/W)[None, :]
    y = fft.fftfreq(H, 1/W)[:, None]
    k2 = x*x + y*y
    v = np.zeros((2, H, W), 'f')
    for freq, speed in bands:
        stream = fft.rfft2(rng.standard_normal((H, W))) * np.exp(-0.5*k2/(freq*freq))
        vel = fft.irfft2(np.stack((1j*y*stream, -1j*x*stream)))
        v += vel * (speed/vel.std())
    return v


@njit(**JIT)
def traces(v, offsets, curl, dt):
    """Midpoint characteristics in both directions on the flow mesh."""
    a, b = v[0], v[1]
    step = dt * W
    for j in prange(H):
        up, dn = (j-1) % H, (j+1) % H
        for i in range(W):
            l, r = (i-1) % W, (i+1) % W
            curl[j,i] = 0.5 * (b[j,r] - b[j,l] - a[dn,i] + a[up,i])
            dx, dy = a[j,i]*0.5*step, b[j,i]*0.5*step
            offsets[0,j,i] = -step * linear(a, i-dx, j-dy)
            offsets[1,j,i] = -step * linear(b, i-dx, j-dy)
            offsets[2,j,i] = step * linear(a, i+dx, j+dy)
            offsets[3,j,i] = step * linear(b, i+dx, j+dy)


@njit(**JIT)
def momentum(q, new, offsets, curl, ink, wind0, wind1, args, mode):
    """Advect velocity relative to the carrier, then apply forces before projection."""
    dt, drag, eps, buoy, kick, phase = args
    ca, sa = kick*math.cos(phase), kick*math.sin(phase)
    for j in prange(H):
        y = (j + .5) / H
        up, dn = (j-1) % H, (j+1) % H
        gain = 1.
        if mode == 0:
            gain = 1. - ramp(.25, .54, y)
        elif mode == 3:
            gain = ramp(0., .12, y)
        sponge = 1. - ramp(.0, .055, min(y, 1.-y))
        for i in range(W):
            l, r = (i-1) % W, (i+1) % W
            gx = abs(curl[j,r]) - abs(curl[j,l])
            gy = abs(curl[dn,i]) - abs(curl[up,i])
            c = eps * curl[j,i] / math.sqrt(gx*gx + gy*gy + 1.e-13)
            x0, y0 = i + offsets[0,j,i], j + offsets[1,j,i]
            a, b = sample4(q[0], x0, y0), sample4(q[1], x0, y0)
            ax = gy*c + ca*wind0[0,j,i] + sa*wind1[0,j,i]
            ay = -gx*c + ca*wind0[1,j,i] + sa*wind1[1,j,i] + buoy*ink[j,i]
            edge = 1. - ramp(0., .04, min(i, W-1-i)/W)
            damping = 1. / (1. + dt*(drag + 6.*max(edge,sponge) + 16.*(1.-gain)))
            new[0,j,i] = damping * (a + dt*gain*ax)
            new[1,j,i] = damping * (b + dt*gain*ay)


@njit(**JIT)
def predict(d, tmp, offsets, repeat):
    h, w = d.shape
    s, sy = w/W, h/H
    for j in prange(h):
        y = (j+.5)/sy-.5
        for i in range(w):
            x = (i+.5)/s-.5
            a = i + s*linear(offsets[0], x, y)
            b = j + sy*linear(offsets[1], x, y)
            if not repeat and (a < -.5 or a > w-.5 or b < -.5 or b > h-.5):
                tmp[j,i] = 0.
            else:
                tmp[j,i] = sample4(d, a, b)


@njit(**JIT)
def correct(d, tmp, out, offsets, repeat, decay, mu):
    """MacCormack reverse error compensation and source-cell extrema limiter."""
    h, w = d.shape
    s, sy = w/W, h/H
    for j in prange(h):
        y = (j+.5)/sy-.5
        for i in range(w):
            x = (i+.5)/s-.5
            a = i + s*linear(offsets[0], x, y)
            b = j + sy*linear(offsets[1], x, y)
            p, q = min(max(0, int(a)), w-2), min(max(0, int(b)), h-2)
            d0, d1, d2, d3 = d[q,p], d[q,p+1], d[q+1,p], d[q+1,p+1]
            lo, hi = min(d0,d1,d2,d3), max(d0,d1,d2,d3)
            if not repeat and (a < -.5 or a > w-.5 or b < -.5 or b > h-.5):
                out[j,i] = 0.
            elif lo == hi:
                out[j,i] = decay * lo
            else:
                u = i + s*linear(offsets[2], x, y)
                v = j + sy*linear(offsets[3], x, y)
                f = tmp[j,i] + .5*(d[j,i] - sample4(tmp,u,v))
                # Isotropic diffusion of the predictor, then limit the correction.
                if 0 < i < w-1 and 0 < j < h-1:
                    f += mu*(tmp[j-1,i]+tmp[j+1,i]+tmp[j,i-1]+tmp[j,i+1]-4.*tmp[j,i])
                out[j,i] = decay * min(hi, max(lo, f))


class Dye:
    def __init__(self, w, h):
        self.d = np.zeros((h,w), 'f')
        self.tmp = np.empty_like(self.d)
        self.out = np.empty_like(self.d)

    def move(self, offsets, mode, dt):
        decay = math.exp(-dt*(.19, .75, .0, .055)[mode])
        predict(self.d, self.tmp, offsets, mode == 2)
        correct(self.d, self.tmp, self.out, offsets, mode == 2, decay, .032*dt)
        self.d, self.out = self.out, self.d


def noise(rng, w, h, freq):
    """Random spline control values for initial material or an emitter only."""
    nx, ny = max(3, round(freq)), max(3, round(freq*h/w))
    a = rng.standard_normal((ny, nx), dtype=np.float32)
    return ndimage.zoom(a, (h/ny, w/nx), order=3, mode="reflect")


def load_mask(path, w, h):
    with Image.open(path) as im:
        if im.mode.startswith("I;16") or im.mode == 'I':
            a = np.asarray(im, dtype='f') / 65535.
        else:
            a = np.asarray(im.convert("L"), dtype='f') / 255.
    if a.shape != (h,w):
        a = np.array(Image.fromarray(a).resize((w,h), Image.Resampling.LANCZOS))
    return a.clip(0., 1.)


def cloud(rng, w, h):
    a = noise(rng,w,h,5) + .59*noise(rng,w,h,12) + .19*noise(rng,w,h,24)
    b = noise(rng,w,h,9) + .37*noise(rng,w,h,22) + .12*noise(rng,w,h,47)
    c = noise(rng,w,h,17) + .22*noise(rng,w,h,37) + .10*noise(rng,w,h,86)
    a += .09 * c
    base = .08 + .30*(1+np.tanh(a*1.8)) + .13*(1+np.tanh(b*2.4))
    rims = .17*np.exp(-23*a*a) + .105*np.exp(-46*b*b) + .09*np.exp(-25*c*c)
    return (base + rims + .053*c).clip(0,1)


@njit(**JIT)
def wind(v, q, t, mode):
    """Background through-flows. Y-dependent horizontal shear has zero divergence."""
    for j in prange(H):
        y = (j+.5)/H
        u, b = 0., 0.
        if mode == 0:
            draft = .013*math.tanh((t-3.4)*.7)
            sway = .005*math.sin(2.53*t+3.*y) + .003*math.cos(3.8*t-4.*y)
            u = (.38+.62*ramp(.8,.44,y))*sway
            u += ramp(.62,.25,y)*(.049*math.sin(3.25*t-4*y) + draft)
            b = -.137
        elif mode == 1:
            u, b = .143 + .017*math.sin(8*y+2*t), -.143
        elif mode == 2:
            u = -.013
        else:
            b = .057 + .032*ramp(1.,4.,t)
        for i in range(W):
            v[0,j,i] = q[0,j,i] + u
            v[1,j,i] = q[1,j,i] + b


@njit(**JIT)
def vortex(v, x, y, size, strength):
    """A Gaussian stream function, differentiated analytically."""
    j0, j1 = max(0,int((y-4.6*size)*W)), min(H, int((y+4.6*size)*W)+1)
    i0, i1 = max(0,int((x-4.6*size)*W)), min(W, int((x+4.6*size)*W)+1)
    for j in prange(j0,j1):
        dy = ((j+.5)/W-y)/size
        for i in range(i0,i1):
            dx = ((i+.5)/W-x)/size
            f = strength * math.exp(-.5*(dx*dx+dy*dy))
            v[0,j,i] -= f*dy
            v[1,j,i] += f*dx


@njit(**JIT)
def depth_flow(v, w0, w1, depth, t, speed):
    # Each optical section samples a slightly different, still solenoidal flow.
    a, b = depth*speed*math.cos(.79*t), depth*speed*math.sin(.79*t)
    for j in prange(H):
        for i in range(W):
            v[0,j,i] += a*w0[0,j,i]+b*w1[0,j,i]
            v[1,j,i] += a*w0[1,j,i]+b*w1[1,j,i]


@njit(**JIT)
def opening(v, flux, radius):
    """Clear inflow through a small transverse port. Outside it v_r = Q / (2*pi*r)."""
    for j in prange(H):
        y = (j+.5)/W - PORT_Y
        for i in range(W):
            x = (i+.5)/W - PORT_X
            r2 = x*x+y*y
            f = flux / max(.009**2, r2)
            # Cancel the prevailing wind close to the opening with a return flow.
            scale = .11+radius
            s = (r2/(scale*scale))**2
            g = .013 * math.exp(-s)
            v[0,j,i] += f*x + g*(1.-4.*y*y*r2/scale**4)
            v[1,j,i] += f*y - g*(4.*x*y*r2/scale**4)


@njit(**JIT)
def clear_water(d, t, dt):
    h, w = d.shape
    for j in prange(int(h*.31), int(h*.37)+1):
        y = (j+.5)/h*ASPECT-PORT_Y
        for i in range(int(w*.58), int(w*.61)+1):
            x = (i+.5)/w-PORT_X
            r = math.sqrt(x*x+y*y)
            d[j,i] *= math.exp(-dt*140.*ramp(.0,.38,t)*ramp(.011,.005,r))


@njit(**JIT)
def incense(d, t):
    h, w = d.shape
    depth = .93*ASPECT
    for j in prange(int(.90*h), int(.94*h)):
        y = (j+.5)/h*ASPECT
        age = (depth-y)/.137
        if -.012 <= age < .080:
            u = t - age
            mid = .50 + .00022*math.sin(3.7*u) + .00015*math.sin(8.1*u)
            sigma = .00087*(1.+.045*math.sin(7.3*u))
            for i in range(int(.49*w), int(.51*w)+1):
                x = ((i+.5)/w-mid) / sigma
                s = .91*math.exp(-.5*x*x)*ramp(-.007,.007,age)
                d[j,i] = max(d[j,i], s*ramp(.08,.036,age))


@njit(**JIT)
def carry_mist(p, offsets, dt, t, first, per_step):
    """Track the scatterers at different depths across a rising sheet.

    Use a stratified emitter in time and depth. Each sample stays on its own
    characteristic, even when the sheet folds back over itself in projection.
    """
    for k in prange(len(p)):
        z = p[k,2]
        if first <= k < first+per_step:
            age = dt*((k-first+.5)/per_step)
            u = t-age
            x = .50 + .00022*math.sin(3.7*u) + .00015*math.sin(8.1*u) + .00063*z
            y = .93*ASPECT
            p[k,0] = x + age/dt*linear(offsets[2],x*W-.5,y*W-.5)/W
            p[k,1] = y + age/dt*linear(offsets[3],x*W-.5,y*W-.5)/W
        else:
            x, y = p[k,0], p[k,1]
            if y < -.005 or x < 0. or x > 1.:
                continue
            a = ramp(.56,.33,y/ASPECT)
            b = ramp(.445,.22,y/ASPECT)
            # A tilted cross-section through the resolved velocity. Depth
            # variation is gentle at the stem and grows as the sheet entrains air.
            i = (x + .034*z*a)*W - .5
            j = (y + .019*p[k,3]*a)*W - .5
            dx = linear(offsets[2],i,j)/W
            dy = linear(offsets[3],i,j)/W
            dx += dt*(a*.017*z + b*.024*math.sin(3.4*t+15*y+4.6*z))
            dy += dt*(a*.011*p[k,3] + b*.018*math.cos(2.6*t-9*y+2.8*z))
            p[k,0], p[k,1] = x+dx, y+dy


@njit(cache=bool(os.getenv("NUMBA_CACHE_DIR")), fastmath=True)
def splat(p,h,w,t,mode):
    """Deterministic line-of-sight integration, without concurrent scatter writes."""
    a = np.zeros((h,w),np.float32)
    for k in range(len(p)):
        if mode != 0 and p[k,3] > t:
            continue
        x, y = p[k,0]*w-.5, p[k,1]*h/ASPECT-.5
        if 0 <= x < w-1 and 0 <= y < h-1:
            i,j = int(x),int(y)
            f,g = x-i,y-j
            weight = 1.
            if mode != 0:
                age = t-p[k,3]
                weight = p[k,4]
                if mode == 1:
                    weight *= ramp(.0,.125,age)*math.exp(-1.29*age)
                if mode == 3:
                    weight *= ramp(.0,.123,age)*math.exp(-.59*age)
            a[j,i] += (1.-f)*(1.-g)*weight
            a[j,i+1] += f*(1.-g)*weight
            a[j+1,i] += (1.-f)*g*weight
            a[j+1,i+1] += f*g*weight
    return a


class Mist:
    def __init__(self,dt):
        self.dt = dt
        self.count = max(1,round(48*dt*6144))
        self.index = 0
        self.p = np.zeros((math.ceil(6/dt)*self.count,4),'f')
        self.p[:,1] = -1
        z = 2*((.5+np.arange(len(self.p))*.618033988749895) % 1.)-1.
        self.p[:,2] = z
        self.p[:,3] = np.sin(3.7*z)

    def move(self, offsets, t):
        carry_mist(self.p,offsets,self.dt,t,self.index,self.count)
        self.index = (self.index+self.count) % len(self.p)

    def expose(self, d):
        h,w = d.shape
        m = splat(self.p,h,w,0.,0)
        m = ndimage.gaussian_filter(m, max(.64,w*.00081),mode='nearest')
        m *= .137*w * w*.00252 * self.dt / self.count
        y = ((np.arange(h,dtype='f')+.5)/h)[:,None]
        f = np.clip((.55-y)/.29,0.,1.)
        f = f*f*(3.-2.*f)
        optical = d*(1.62-1.48*f) + m*(.39+6.15*f+1.8*f*f)
        return -np.expm1(-optical)


@njit(**JIT)
def carry_sheet(p, offsets, t, dt, tilt):
    """Advect a folded material surface through the flow, including partial births."""
    for k in prange(len(p)):
        x, y, z, birth = p[k,0],p[k,1],p[k,2],p[k,3]
        if birth >= t or x < 0. or x > 1. or y < 0. or y > ASPECT:
            continue
        i = (x+tilt*z)*W - .5
        j = (y+tilt*(1.43*z*z-.48))*W - .5
        part = min(1.,(t-birth)/dt)/W
        p[k,0] = x + part*linear(offsets[2],i,j)
        p[k,1] = y + part*linear(offsets[3],i,j)


@njit(**JIT)
def seed_sheet(p, height, wet, release_time, mode):
    for k in prange(len(p)):
        x, y = p[k,0],p[k,1]/ASPECT
        a = linear(height,x*height.shape[1]-.5,y*height.shape[0]-.5)
        p[k,2] = math.tanh(.87*a)
        if mode == 1:
            p[k,3] = .130+linear(release_time,x*release_time.shape[1]-.5,y*release_time.shape[0]-.5)
        else:
            p[k,3] = -2.5
            p[k,4] = .58+.53*math.tanh(1.4*linear(wet,x*wet.shape[1]-.5,y*wet.shape[0]-.5))


class Sheet:
    """Subpixel scattering detail. Each row is (x, y, depth, birth time, mass).

    Adjacent material samples can cross in projection. The folds add light
    according to projected mass, independent of how long a shot has run.
    """
    def __init__(self, mode, shape, letters=None):
        self.mode = mode
        h,w = self.shape = shape
        rng = np.random.default_rng(SEED+105+mode)
        self.sigma = max(.66,.00076*w)
        if mode == 3:
            count = 200000
            self.p = np.zeros((count*len(DROPS),5),'f')
            u = np.linspace(.13,1.59,count,dtype='f')
            z = 2*((np.arange(count)*.61803398875) % 1)-1.
            for n,(x,start,span,speed,bend) in enumerate(DROPS):
                p = self.p[n*count:(n+1)*count]
                r = .014+span*(1.-np.exp(-.83*u))*.87
                phi = 3.25*z+np.sin(6.*u+17.*x)
                p[:,0] = x+bend*u+r*(.54*np.sin(phi)+.12*np.cos(8.*u+z))
                p[:,1] = -.012+.208*u-.020*u*u+r*(.27*np.cos(phi)-.35)
                p[:,2] = z
                p[:,3] = start+u/speed
                p[:,4] = (span/.1)**1.3*(.6+.32*np.sin(6.*u+z*4.5))
            self.scale = .0048*w*h/ASPECT/count
            return
        height = noise(rng,W,H,10)+.38*noise(rng,W,H,22)+.13*noise(rng,W,H,46)
        if mode == 1:
            mask, tear, _ = letters
            idx = np.flatnonzero(mask>.0001)
            count = min(80,max(1,round(2200000/max(len(idx),1))))
            self.p = np.zeros((len(idx)*count,5),'f')
            p = self.p
            p[:,0] = (np.repeat(idx%w,count)+rng.random(len(p),dtype='f'))/w
            p[:,1] = (np.repeat(idx//w,count)+rng.random(len(p),dtype='f'))/h*ASPECT
            p[:,4] = np.repeat(mask.ravel()[idx],count)
            self.scale = .84/count
            self.sigma = max(self.sigma,2.2/math.sqrt(count))
            seed_sheet(p,height,height,tear,mode)
        else:
            # Stratify in material coordinates once, before the pre-roll.
            nx,ny = 2560,1440
            p = self.p = np.zeros((nx*ny,5),'f')
            p[:,0] = (np.tile(np.arange(nx),ny)+rng.random(len(p),dtype='f'))/nx
            p[:,1] = (np.repeat(np.arange(ny),nx)+rng.random(len(p),dtype='f'))/nx
            self.scale = .42*w*h/len(p)
            self.sigma = max(.96,w*.00093)
            seed_sheet(p,height,noise(rng,W,H,9),height,mode)

    def move(self, offsets, t, dt):
        carry_sheet(self.p,offsets,t,dt,(0.,.012,.020,.010)[self.mode])

    def expose(self,t):
        h,w = self.shape
        m = splat(self.p,h,w,t,self.mode)
        m = ndimage.gaussian_filter(m,self.sigma,mode='nearest')
        return np.log1p(self.scale*m)


@njit(**JIT)
def unbind(src, mask, tear, fibers, dt, t):
    h, w = src.shape
    for j in prange(h):
        for i in range(w):
            src[j,i] = 0.
            a = mask[j,i]
            if a > .0001:
                u = t - tear[j,i]
                if 0 < u < .46+dt:
                    amount = ramp(0.,.46,u) - ramp(0.,.46,u-dt)
                    burst = ramp(.105,.186,u) - ramp(.105,.186,u-dt)
                    src[j,i] = a*(2.05*amount + 4.05*burst)*fibers[j,i]


@njit(**JIT)
def integrate_release(d, src, offsets):
    """Integrate over the swept stroke so thin brush edges don't strobe at high CFL."""
    h, w = d.shape
    sx, sy = w/W, h/H
    for j in prange(h):
        y = (j+.5)/sy-.5
        for i in range(w):
            x = (i+.5)/sx-.5
            dx = sx*linear(offsets[0], x, y)
            dy = sy*linear(offsets[1], x, y)
            n = 1 + int(max(abs(dx),abs(dy))*.94)
            a = 0.
            for k in range(n):
                v = (k+.5)/n
                a += linear(src, i+v*dx, j+v*dy)
            if a > 0.:
                d[j,i] += (1.-d[j,i]) * (1.-math.exp(-a/n))


@njit(**JIT)
def characters(d, b, c, mask, tear, t):
    h, w = d.shape
    a = np.empty_like(d)
    fade = ramp(3.7, 2.72, t)
    for j in prange(h):
        for i in range(w):
            stuck = mask[j,i]*(1.-ramp(.0,.42,t-tear[j,i]))
            smoke = 1.-math.exp(-1.65*d[j,i]-.54*b[j,i]-.44*c[j,i])
            a[j,i] = fade*(stuck + (1.-stuck)*smoke)
    return a


# x, arrival time, asymptotic span, velocity multiplier, lateral bias
DROPS = ((.47, .0, .120, 1.03, -.009), (.169,.41,.082, .92, .014),
         (.773,.80,.110, 1.16,.019), (.931,1.52,.050,.89,-.006),
         (.322,1.35,.063,1.06,-.006), (.61,2.12,.076,.97,.018),
         (.038,1.82,.055,.87,-.01))


@njit(**JIT)
def jet(v, x, y, sigma, speed):
    """Divergence-free trailing feed: curl of a tapered Gaussian jet."""
    i0, i1 = max(0,int((x-4.6*sigma)*W)), min(W,int((x+4.6*sigma)*W)+1)
    for j in prange(0,min(H,max(0,int(y*W)))):
        s = min(1.,max(0.,(y-(j+.5)/W)/(2.5*sigma)))
        a = speed*s*s*(3.-2.*s)
        b = speed*6.*s*(1.-s)/2.5
        for i in range(i0,i1):
            dx = ((i+.5)/W-x)/sigma
            f = math.exp(-.5*dx*dx)
            v[0,j,i] += b*dx*f
            v[1,j,i] += a*(1.-dx*dx)*f


@njit(**JIT)
def drops(d, feeder, table, t, depth):
    h, w = d.shape
    for i in prange(w):
        x = (i+.5)/w
        for n in range(table.shape[0]):
            x0, start, span, speed, bend = table[n]
            age = t-start - .046*abs(depth)
            if age < 0.:
                continue
            u = age*speed*(1.+.069*depth)
            x0 += (.003+.011*ramp(.32,1.3,u))*depth
            a = x0 + .008*math.sin(5.*u+31*x0) + .022*ramp(.3,2.,u)*math.sin(2.8*u+19*x0)
            dx = x-a
            pulse = (.34+.15*math.sin(21.*x0))*math.exp(-((u-.31)/.165)**2)
            size = .005 + .067*span + span*(pulse+.69*ramp(.42,1.61,u)+1.03*ramp(1.19,4.06,u))
            if abs(dx) > 2.2*size:
                continue
            row = (u*0.115 + .038*n +.022*depth)*w
            f = linear(feeder, i, row)
            z = dx / size
            s = (.46 + .39*f)*math.exp(-.81*z*z*z*z)
            s *= ramp(0.,.055,u)*(.76+.21*math.cos(u*8.7+n))
            for j in range(max(2,int(.012*w))):
                y = (j+.5)/w
                d[j,i] = max(d[j,i], s*ramp(.012,.003,y))
            if u < .43:
                cy = -.016 + .202*u
                rad = .011+.036*span+.009*ramp(0.,.34,u)
                for j in range(0, int(.107*w)):
                    r = math.sqrt(((j+.5)/w-cy)**2 + (x-x0)**2)
                    d[j,i] = max(d[j,i], .77*ramp(rad,rad*.65,r)*ramp(.43,.17,u))


def letter_data(path, w, h):
    mask = load_mask(path,w,h)
    rng = np.random.default_rng(SEED+19)
    x = (np.arange(w,dtype='f')+.5)/w
    tear = (.253+2.06*x + .133*noise(rng,w,h,8) + .068*noise(rng,w,h,22)
            + .047*noise(rng,w,h,53) + .021*noise(rng,w,h,103))
    grain = noise(rng,w,h,27) + .33*noise(rng,w,h,59) + .12*noise(rng,w,h,151)
    fibers = .042 + 2.73*np.exp(-56*grain*grain) + .156*(1.+np.tanh(grain*2.5))
    return mask, np.maximum(tear,.4), fibers


class Solver:
    def __init__(self, mode, width, height, mask):
        self.mode = mode
        rng = np.random.default_rng(SEED+mode)
        self.project = Projector()
        bands = (
            [(4,.022), (9,.025), (20,.013), (37,.006)],
            [(3,.022), (8,.031), (17,.024), (36,.013), (67,.006)],
            [(3,.029), (7,.021), (14,.009), (30,.004), (54,.0015)],
            [(3,.012), (9,.013), (20,.0075), (43,.005)]
        )[mode]
        self.wind0, self.wind1 = eddies(rng,bands), eddies(rng,bands)
        self.q = self.wind0.copy()
        if mode == 0:
            self.q[:,H//2:] = 0
            self.q = self.project(self.q)
        self.tmp = np.empty_like(self.q)
        self.v = np.empty_like(self.q)
        self.offsets = np.empty((4,H,W), 'f')
        self.curl = np.empty((H,W), 'f')
        self.crop = (slice(None),slice(None))
        if mode == 2:
            padx, pady = round(width*.125),round(height*.125)
            width, height = width + 2*padx, height + 2*pady
            self.crop = (slice(pady,-pady),slice(padx,-padx))
        self.ink = Dye(width,height)
        self.mist = None
        # The independent buoyancy tracer keeps the motion resolution-independent.
        self.tracer = Dye(W,H)
        # Auxiliary optical sections account for self-overlap of translucent ink.
        self.layers = [self.ink]
        self.depths = [0.]
        if mode != 2:
            self.layers.append(self.tracer)
            self.depths.append(0.)
        if mode != 0:
            for z in (-1.,1.):
                self.layers.append(Dye(width,height))
                self.depths.append(z)
        if mode == 1:
            self.letters = [letter_data(mask,*layer.d.shape[::-1]) for layer in self.layers[:2]]
            self.shedding = [(x, rng.uniform(.17,.43), rng.uniform(.010,.033),
                              rng.uniform(.078,.167)*rng.choice([-1,1]))
                             for x in np.linspace(.02,.98,46)]
        if mode == 2:
            for layer in self.layers:
                layer.d = cloud(rng,width,height)
            self.rolls = [(i*math.tau/15+rng.uniform(-.13,.13),rng.uniform(.011,.026),
                           (-1)**i*rng.uniform(.013,.036),rng.uniform(.87,1.09))
                          for i in range(15)]
        if mode == 3:
            self.table = np.array(DROPS)
            self.feeders = []
            for n,layer in enumerate(self.layers):
                w = layer.d.shape[1]
                gen = np.random.default_rng(SEED+99+max(0,n-1))
                m = noise(gen,w,w,15) + .53*noise(gen,w,w,37) + .24*noise(gen,w,w,83)
                self.feeders.append(np.tanh(m*1.7))
        if mode != 0:
            self.sheet = Sheet(mode,(height,width),self.letters[0] if mode == 1 else None)

    def carrier(self, t, depth=0.):
        mode, v = self.mode, self.v
        wind(v, self.q, t, mode)
        if depth:
            depth_flow(v,self.wind0,self.wind1,depth,t,
                       (0.,.52,.081+.31*ramp(.3,-1.5,t),.66)[mode])
        if mode == 0:
            # Vortex shedding from either flank of the warming column.
            for k in range(6):
                a = (t+.18) % .88 + k*.88
                side = 1 if (math.floor((t+.18)/.88)-k) % 2 else -1
                x = .5 + side*(.019+.011*a) + .012*math.sin(t+a)
                y = .269-.088*a
                r = .019+.012*a
                vortex(v,x,y,r,side*.130*ramp(0.,.54,a)*ramp(3.6,1.6,a))
                if 1.2 < a < 3.6:
                    # Smaller rolls on the outer folds only, leaving the stem intact.
                    amp = .089*side*ramp(1.2,1.85,a)*ramp(3.6,2.72,a)
                    vortex(v,x-.032*side,y+.009,.016,-amp)
                    vortex(v,x+.018*side,y-.034,.020,amp*.76)
        elif mode == 1:
            for x, y, size, spin in self.shedding:
                age = t-(.27+2.06*x)
                if -.12 < age < 1.3:
                    amp = spin*ramp(-.12,.16,age)*ramp(1.3,.57,age)
                    vortex(v,x+.15*age,y-.136*age,size,amp)
        elif mode == 2 and t > 0.:
            # Integrate the area flux through the inlet. R*R' is Q/(2*pi).
            rmax = GATE*.205*(1.+depth*.086)
            k = .225 * t**1.39
            rad = rmax*(1.-math.exp(-k))
            rate = rmax*1.39*k*math.exp(-k)/t
            opening(v,rad*rate,rad)
            for theta, size, spin, scale in self.rolls:
                a = theta + .12*depth + .15*math.sin(.82*t+4.*theta)
                x, y = PORT_X+rad*scale*math.cos(a), PORT_Y+rad*scale*math.sin(a)
                vortex(v,x,y,size,spin*ramp(.67,2.95,t))
        elif mode == 3:
            for x0, start, span, speed, bend in DROPS:
                age = (t-start-.046*abs(depth))*speed*(1.+.069*depth)
                if age <= 0.:
                    continue
                x0 += (.003+.011*ramp(.32,1.3,age))*depth
                a = min(age, 3.6)
                x = x0+bend*a
                y = -.012 + .208*a - .020*a*a
                r = .014+span*(1.-math.exp(-.83*a))*(.87+.06*depth)
                strength = (.164+.024*math.sin(18*x0+a*4))*ramp(.0,.14,a)*ramp(3.52,1.89,age)
                if strength > 0:
                    vortex(v,x-r,y,r,strength)
                    vortex(v,x+r,y,r,-strength)
                    jet(v,(x0+x)*.5,y-.24*r,.018+.54*r,.086*ramp(3.1,1.28,age))

    def step(self, t, dt):
        mode = self.mode
        if mode == 1 and (t <= .4 or t-dt >= 3.7):
            return
        self.carrier(t-.5*dt)
        traces(self.v,self.offsets,self.curl,dt)
        # decay, vorticity confinement rate, buoyant acceleration, stirring, phase
        params = ((.59, 2.1, -.39, 1.32, t*1.67),
                  (.50, 1.95, -.16, 1.46, t*1.36),
                  (.64 if t < 0 else .91, .97, 0., .47 if t < 0 else .106, t*.59),
                  (.64, 1.83, .284, 1.02, t*1.27))[mode]
        momentum(self.q,self.tmp,self.offsets,self.curl,self.tracer.d,
                 self.wind0,self.wind1,(dt,*params),mode)
        if mode == 0:
            if self.mist is None:
                self.mist = Mist(dt)
            self.mist.move(self.offsets,t)
        else:
            self.sheet.move(self.offsets,t,dt)
        for n,layer in enumerate(self.layers):
            if self.depths[n]:
                self.carrier(t-.5*dt,self.depths[n])
                traces(self.v,self.offsets,self.curl,dt)
            layer.move(self.offsets, mode, dt)
            if mode == 0:
                incense(layer.d,t)
            elif mode == 1:
                unbind(layer.tmp,*self.letters[int(n==1)],dt,t)
                integrate_release(layer.d,layer.tmp,self.offsets)
            elif mode == 2:
                if t > 0:
                    clear_water(layer.d,t,dt)
            else:
                drops(layer.d,self.feeders[n],self.table,t,self.depths[n])
        self.q = self.project(self.tmp)

    def frame(self, t):
        if self.mode == 0:
            return self.mist.expose(self.ink.d)
        if self.mode == 1:
            if t <= .4:
                return self.letters[0][0].copy()
            if t >= 3.7:
                return np.zeros_like(self.ink.d)
        m = self.sheet.expose(t)
        if self.mode == 1:
            return characters(.55*self.ink.d+m,self.layers[2].d*.65,
                              self.layers[3].d*.65,*self.letters[0][:2],t)
        if self.mode == 2:
            a,b,c = (l.d[self.crop] for l in self.layers)
            return -np.expm1(-1.19*a*a-.67*b*b-.61*c*c-m[self.crop])
        return -np.expm1(-1.41*self.ink.d-.66*self.layers[2].d-.58*self.layers[3].d-m)


def save_frame(d, path, size):
    if d.shape[::-1] != size:
        im = Image.fromarray(d).resize(size, Image.Resampling.LANCZOS)
        d = np.asarray(im)
    a = np.rint(np.clip(d,0.,1.)*65535.).astype(np.uint16)
    Image.fromarray(a).save(path, compress_level=1)


def render(name, directory, width, fps=24, preview=False, mask=None):
    start = time.perf_counter()
    mode = NAMES.index(name)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    n = round(DURATION[mode]*fps)
    stride = 6 if preview else 1
    w = round(width/4) if preview else width
    h = round(w*ASPECT)
    # Keep thin sources resolved even for small proxies. A same-size input mask
    # on a final render stays pixel-exact through the entire still section.
    dw = max(w, (1280,960 if preview else w,960,960)[mode])
    dh = round(dw*ASPECT)
    sub = math.ceil(47.95/fps)
    dt = 1./(fps*sub)
    sim = Solver(mode,dw,dh,mask)
    print(f"{name}   {w}x{h}   {fps:g} fps   {n} frames, save every {stride}   "
          f"{sub} substeps   8 threads", flush=True)
    for s in range(-round(PREROLL[mode]/dt),0):
        sim.step((s+1)*dt,dt)
    print(f"  setup and pre-roll {time.perf_counter()-start:.2f} s", flush=True)
    pending = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for frame in range(n):
            if frame:
                for s in range(sub):
                    sim.step(((frame-1)*sub+s+1)*dt, dt)
            if frame % stride == 0:
                if len(pending) >= 3:
                    pending.pop(0).result()
                path = directory / f"f{frame:04d}.png"
                pending.append(pool.submit(save_frame,sim.frame(frame/fps),path,(w,h)))
            if int((frame+1)/fps) > int(frame/fps):
                print(f"  {frame+1}/{n} frames    elapsed {time.perf_counter()-start:.2f} s", flush=True)
        for future in pending:
            future.result()
    print(f"  done in {time.perf_counter()-start:.2f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', metavar='NAME', choices=NAMES, help=', '.join(NAMES))
    parser.add_argument('outdir', metavar='OUTDIR', type=Path)
    parser.add_argument('width', metavar='WIDTH', type=int, help='full-size pixel width (16:9)')
    parser.add_argument('--fps', type=float, default=24., help='output frame rate (default 24)')
    parser.add_argument('--preview', action='store_true', help='quarter dimensions, save every sixth frame')
    parser.add_argument('--mask', type=Path, help='zihua grayscale mask, white is ink')
    a = parser.parse_args()
    if not math.isfinite(a.fps) or a.fps < 1 or a.width < 16:
        parser.error('FPS must be at least 1 and WIDTH at least 16.')
    if a.name == 'zihua' and (a.mask is None or not a.mask.is_file()):
        parser.error('zihua requires --mask FILE (white is ink).')
    render(a.name,a.outdir,a.width,a.fps,a.preview,a.mask)


if __name__ == '__main__':
    main()
