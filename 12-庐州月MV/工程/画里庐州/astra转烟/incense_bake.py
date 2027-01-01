"""Optional off-line bake. Run with Blender's bundled Python (numpy, openvdb).

Lengths in metres. The origin is the hot tip of the coal. In the overlapping
handles, step 128 of the censer is step 0 of the paper. No Blender context,
physics cache, working-directory convention or random frame access needed.
"""
from pathlib import Path
import os
import math
import numpy as np
from numpy.lib.format import open_memmap

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'plume'
FPS = 24
SUB = 6
DT = 1 / (SUB * FPS)
LIFE = 2.30


def smooth(a,b,x):
    u = np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)


def source():
    # Three laminae across the heated orifice, with the mass concentrated
    # along the core. Adjacent parcels are released at different sub-times.
    u = np.linspace(-1,1,57,dtype='f')
    v = np.array([-.8,0,.75],dtype='f')
    s,t = np.meshgrid(u,v)
    m = (1-s*s)**1.4 * (1-.87*t*t)
    return np.stack([s.ravel()*.0044,t.ravel()*.0020,
                     np.zeros(s.size,'f')]), m.ravel()/m.sum()


def vortices():
    # Pairs shed alternately from opposite sides of the jet. Their axes
    # precess as they rise. Compact Gaussian cores keep the strain finite.
    r = np.random.default_rng(83)
    eddies = []
    for i in range(-37,8):
        birth = .233*i + r.uniform(-.055,.055) - .045
        a = r.uniform(-.75,.75) + (i%2)*math.pi
        b = r.uniform(-.54,.54)
        axis = np.array([math.sin(a),-math.cos(a),b])
        axis /= np.linalg.norm(axis)
        radius = r.uniform(.012,.026)
        eddies.append((birth,axis,radius,r.uniform(7,16),a))
    return eddies


def field(P,heat,time,eddies):
    x,y,z = P
    rise = np.maximum(0,z)
    # Hot core and entrainment. The wider, cooling plume expands radially.
    lift = .091 + .081*heat + .017*np.exp(-rise*26)
    spread = 3.7*np.exp(-rise*13)
    breeze = smooth(.004,.075,rise)
    u = x*spread + breeze*(.021*math.sin(4.8*time+.28)+.015*np.sin(38*z+3*time))
    v = y*spread + breeze*(.019*math.cos(5.5*time+1.1)+.012*np.sin(51*z-2*time))
    w = lift + .007*np.sin(56*x+35*y+time*6)*breeze
    # Vortex method: integrate the solenoidal velocity omega x r * K(r^2)
    # of each rising core, including its out-of-plane component.
    for birth,axis,radius,strength,az in eddies:
        age = time-birth
        if not 0 < age < 1.75:
            continue
        h = .039 + age*.111
        rad = radius*(.74+.60*age)
        a = az + .56*age
        dx = x-(.011+.009*age)*math.cos(a)-.008*math.sin(3*time+h*18)
        dy = y-(.012+.008*age)*math.sin(a)-.006*math.sin(4*time+1)
        dz = z-h
        ax,ay,az0 = axis
        dot = dx*ax+dy*ay+dz*az0
        rr = dx*dx+dy*dy+dz*dz-.70*dot*dot
        k = strength*smooth(0,.32,age)*smooth(1.75,.68,age)
        omega = k*np.exp((-.66/(rad*rad))*rr)
        u += omega*(ay*dz-az0*dy)
        v += omega*(az0*dx-ax*dz)
        w += omega*(ax*dy-ay*dx)
    return np.stack([u,v,w])


def simulate(first,last,emit):
    # Lagrangian transport, explicit midpoint. Subdivision in material
    # coordinates after transport avoids diffusing away the folded edges.
    coal,mass = source()
    n = int(LIFE/DT)
    pos = np.zeros((3,n,coal.shape[1]),'f')
    birth = np.arange(n,dtype='f') * -DT
    heat = np.exp(birth[:,None]*1.18).astype('f')
    eddies = vortices()
    for step in range((first-56)*SUB, last*SUB+1):
        t = (step-128*SUB)*DT
        pos[:,1:] = pos[:,:-1]
        p = pos[:,1:]
        k1 = field(p,heat[:-1],t-DT,eddies)
        p += DT*field(p+.5*DT*k1,heat[:-1],t-.5*DT,eddies)
        a = .62*math.sin(3.6*t+.5)+.42*math.cos(8.1*t)
        c,s = math.cos(a),math.sin(a)
        pos[0,0] = coal[0]*c-coal[1]*s+.00075*math.sin(9*t)
        pos[1,0] = coal[0]*s+coal[1]*c+.00065*math.cos(11*t)
        pos[2,0] = coal[2]
        if step%SUB == 0 and step//SUB >= first:
            emit(step//SUB, pos.copy(), -birth, mass)


def deposit(P,weights,origin,shape,dx):
    # Conservative cloud-in-cell deposition at all eight neighbours.
    q = P.reshape(3,-1)/dx - np.asarray(origin,dtype='f')[:,None]
    idx = np.floor(q).astype('i')
    rem = q-idx
    ok = ((idx>=0)&(idx<np.array(shape)[:,None]-1)).all(0)
    i,j,k = idx[:,ok]
    a,b,c = rem[:,ok].astype('f')
    weights = weights.ravel()[ok]
    ny,nz = shape[1:]
    base = (i*ny+j)*nz+k
    data = np.zeros(np.prod(shape),'f')
    for di,xi in ((0,1-a),(ny*nz,a)):
        for dj,yj in ((0,1-b),(nz,b)):
            m = weights*xi*yj
            np.add.at(data,base+di+dj,m*(1-c))
            np.add.at(data,base+di+dj+1,m*c)
    return data.reshape(shape)


def blur(x,n=1):
    for _ in range(n):
        for k in range(x.ndim):
            a = x.swapaxes(0,k)
            a[1:-1] = (a[2:]+a[:-2]+2*a[1:-1])*.25
    return x


def savegrid(f,density,dx,origin):
    import openvdb as vdb
    CACHE.mkdir(exist_ok=True)
    grid = vdb.FloatGrid()
    grid.name = 'density'
    grid.gridClass = vdb.GridClass.FOG_VOLUME
    grid.transform = vdb.createLinearTransform(dx)
    grid.saveFloatAsHalf = True
    grid.copyFromArray(np.ascontiguousarray(density,'f'),tuple(map(int,origin)),.0004)
    grid.pruneInactive()
    file = CACHE / ('smoke_%03d.vdb'%f)
    # The Windows OpenVDB binding opens narrow filenames.
    old = os.getcwd()
    try:
        os.chdir(CACHE)
        vdb.write(file.name,grid)
    finally:
        os.chdir(old)
    print('%3d   %7d active    %6.0f KiB   peak %.3f'%(f,grid.activeVoxelCount(),file.stat().st_size/1024,density.max()),flush=True)


def parcel_mass(f,pos,age,mass):
    t = (f-128)/24
    # A pulse of hotter incense leaves the ember just before the move.
    # Concentration is carried by material age, never by a screen mask.
    ignition = t-age
    pulse = np.exp(-((ignition+.89)/.235)**2)
    amount = (.77+.15*np.sin(ignition*6)+.08*np.cos(ignition*13))*(1+2.1*pulse)
    amount *= smooth(2.26,1.25,age)*smooth(.314,.202,pos[2].mean(1))
    return amount[:,None]*mass[None,:]*.0000022


def mist(f,pos,weight):
    # Light diffused by the unresolved aerosol in and between the laminae.
    dx = .00245
    bounds = [.216,.192,.222]
    shape = np.ceil(np.array(bounds)/dx).astype(int)
    origin = -(shape//2)
    origin[2] = int(.029/dx)
    weight = weight/dx**3
    d = blur(deposit(pos,weight,origin,shape,dx),2)
    # A small fraction of the aerosol mixes down below tracer resolution.
    # Deposit on a second, coarser lattice and prolong trilinearly.
    m = 5
    coarse = blur(deposit(pos,weight/m**3,origin//m,shape//m+3,dx*m),3)
    for dim in range(3):
        q = (np.arange(shape[dim])+origin[dim]%m)/m
        i = q.astype(int)
        a = (q-i).astype('f')
        x = coarse.swapaxes(0,dim)
        coarse = (x[i]+(x[i+1]-x[i])*a[:,None,None]).swapaxes(0,dim)
    d = d*.57 + coarse*.43
    savegrid(f,d,dx,origin)


TRACERS = None
FORMAT = [('p','<i2',(3,)),('thickness','<f2'),('lamp','u1'),('moon','u1')]


def bake(f,pos,age,mass):
    CACHE.mkdir(exist_ok=True)
    weight = parcel_mass(f,pos,age,mass)
    # Keep the high-frequency laminae as material coordinates. For a thin
    # sheet, the optical depth is mass / area / abs(dot(normal,ray)).
    # Quantize *after* computing strain and storing the subframe velocity.
    n = len(age)
    P = np.moveaxis(pos,0,-1).reshape(n,3,57,3)
    du,dv = np.gradient(P,axis=(0,2))
    area = np.linalg.norm(np.cross(du,dv),axis=3)
    tau = weight.reshape(area.shape)/np.maximum(area,1.e-8)
    tau *= smooth(0,.004,P[...,2])*smooth(.31,.214,P[...,2])
    # Integrate illumination from lamp and moon along their incident rays.
    # A coarse shadow grid is sufficient for both extended sources.
    grid = (80,72,92)
    origin = np.array([-40,-36,-1])
    pitch = .0038
    mass3 = blur(deposit(pos,weight/pitch**2,origin,grid,pitch),2)
    sun = np.cumsum(mass3[:,::-1,:],axis=1)[:,::-1,:]
    lamp = np.cumsum(mass3,axis=0)
    idx = np.moveaxis(np.clip(np.rint(P/pitch-origin),0,np.array(grid)-1).astype(int),-1,0)
    # Incoming light at each tracer, carried into the second set.
    x,y,z = np.moveaxis(P,-1,0)
    side = smooth(-.037,.055,x+.37*y+.005*np.sin(z*69))
    k = 1.1+6.5*smooth(.016,.105,z)
    warm = (1.-.76*side)*np.exp(-k*lamp[tuple(idx)])*(.72+.28*np.cos(37*y+z*21))
    cool = (.30+.72*side)*np.exp(-k*sun[tuple(idx)])*(.84+.16*np.cos(62*x-38*z))
    # The central and leeward laminae are resolved by Cycles as thin sheets. All three
    # contribute to the dispersed fraction and to extinction of both lights.
    if f<=140:
        key = TRACERS[f]
        roi = np.s_[:184,1:3]
        key['p'] = np.rint((P[roi]-[0,0,.15])*80000)
        key['thickness'] = tau[roi]
        key['lamp'] = np.rint(warm[roi]*240)
        key['moon'] = np.rint(cool[roi]*240)
    if 124<=f<=133:
        mist(f,pos,weight)


if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    TRACERS = open_memmap(CACHE/'tracers.npy',mode='w+',dtype=FORMAT,shape=(141,184,2,57))
    simulate(0,140,bake)
    TRACERS.flush()
