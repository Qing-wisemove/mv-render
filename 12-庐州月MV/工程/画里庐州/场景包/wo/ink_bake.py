"""Bake the supplied brush mask if the production zihua sequence is absent.

This is only an asset-build tool (numpy + Pillow). The shot files need
only Blender. Pigment lives in sheet space, with a third coordinate for its
height. Deposit its projected mass in the original pair of ink materials.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

root = Path(__file__).resolve().parent
out = root/'plume'/'ink'
out.mkdir(exist_ok=True, parents=True)
mask = np.asarray(Image.open(root/'zihua_mask.png').convert('L'))
H,W = mask.shape
r = np.random.default_rng(3429)


def ss(a,b,x):
    t = np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


# A stratified sampling of the actual ink, including its antialiasing.
iy,ix = np.nonzero(mask)
weight = np.repeat(mask[iy,ix],4).astype('f')/1020
dx,dy = np.meshgrid([-.25,.25],[-.25,.25])
x0 = (np.repeat(ix,4)+np.tile(dx.ravel(),len(ix))).astype('f')
y0 = (np.repeat(iy,4)+np.tile(dy.ravel(),len(ix))).astype('f')
z0 = r.uniform(0,1,len(x0)).astype('f')
right = x0>985
# Time in frames of the original 96-frame cache. First the top of the
# narrow column, then the wide one. Only the paper itself remains at 95.
onset = np.where(right,28.60,np.where(x0<790,33.5,22.95)).astype('f') + np.where(x0<790,.006,.015)*y0
onset += 1.95*np.sin(x0*.019+y0*.014)+1.3*np.cos(x0*.046-y0*.008)+.9*z0


def vector(x,y,z,t):
    # A sum of shears with curl, with successively smaller eddies.
    a = (y+z*.67)*.017 + t*.102
    b = (x-z*.77)*.017 - t*.059
    c = (x+y+z*.3)*.029 - t*.114
    d = (x-y-z*.4)*.044 + t*.102
    u = 3.05*np.cos(a)+1.82*np.sin(c)+.87*np.cos(d)+.57*np.cos(.084*y+.22*t)
    v = -4.7+3.68*np.sin(b)-1.82*np.sin(c)+.87*np.cos(d)+.6*np.sin(.102*x-.05*t)
    w = 1.12+.75*np.sin(.032*x+.045*y+t*.13)
    u += .77*np.sin(.053*y+.038*z+.07*t)+.24*np.cos(.157*(y+z)-.25*t)
    v += .83*np.sin(.058*x-.025*z-.09*t)+.19*np.sin(.164*(x-z)+.21*t)
    return np.stack([u,v,w])


def splat(x,y,m):
    i = np.floor(x).astype('i')
    j = np.floor(y).astype('i')
    a,b = x-i,y-j
    valid = (i>=0)&(i<W-1)&(j>=0)&(j<H-1)
    base = (j*W+i)[valid]
    d = np.zeros(W*H,'f')
    for di,wi in ((0,1-a),(1,a)):
        for dj,wj in ((0,1-b),(W,b)):
            np.add.at(d,base+di+dj,(m*wi*wj)[valid])
    return d.reshape(H,W)


def store(g,p,age,landing=False):
    x,y,z = p
    if landing:
        keep = (1-.43*ss(0,14,age))
    else:
        keep = ss(40.,10.,age)*ss(91,71,g)
    d = splat(x,y-z*.25,weight*keep)
    a = np.clip(d,0.,1.)
    # Separate turbulent wisps from pigment still bound to the fibres.
    core = np.asarray(Image.fromarray((255*a).astype('uint8')).filter(ImageFilter.GaussianBlur(.67)),dtype='f')/255
    soft = np.asarray(Image.fromarray((np.minimum(d,1.6)*159).astype('uint8')).filter(ImageFilter.GaussianBlur(2.6)),dtype='f')/159
    dry = ss(22,7,age) if landing else ss(15,1,age)
    k = float(np.average(dry))
    value = (core*(.68+.39*k)+soft*(.63-.58*k))
    Image.fromarray(np.rint(255*np.clip(value,0.,1.)).astype('uint8')).save(out/('f%04d.png'%g),compress_level=3)


def bake():
    source = np.stack((x0,y0,z0))
    pos = source.copy()
    # Follow the draught backwards from the fibres to the cooling incense.
    # The soot in this solution lands on exactly the same brush samples that
    # lift again below, with zero velocity at the instant of deposition.
    for g in range(22,5,-1):
        age = np.maximum(0,22-g+1.45*np.sin(x0*.012+y0*.013))
        if g<21:
            h = 2.4*ss(0,8,age)
            k = vector(*pos,g)
            pos += h*vector(*(pos+.5*h*k),g-.5)
        if True:
            store(g,pos,age,True)
    pos = source.copy()
    for g in range(23,96):
        age = np.maximum(0,g-onset)
        h = 1.56*ss(0,5,age)*(1.+.068*(z0-.5))
        k = vector(*pos,g)
        pos += h*vector(*(pos+.5*h*k),g+.5)
        store(g,pos,age)


if __name__=='__main__':
    bake()
