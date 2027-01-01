"""Register living() to the actual advancing silk within the existing overlap.

In hecheng.py use 'from join_scroll import ink_over' and, in the t<18.0
branch only, change the outer lerp(a, ..., m) to ink_over(t, a, ..., m).
The images are already graded to the same tone here. No new frame reads.

Each pair is the inverse projection measured from a 24 x 15 grid of material
coordinates. Units are pixels at 1920 x 1080. The basis is triangular, in
ascending order of degree and then ascending power of Y. Only the incoming
layer moves with the scroll. At the landing the native projection takes over.
"""
import numpy as np
from scipy.ndimage import map_coordinates

OFFSETS = {
    423: [[0.0006, 35.3348, 0.0022, 0.134, 0.1327, -0.0, -2.6169, 0.0145, 0.2032, 0.0, -0.0898, -0.6382, -0.0, 0.0562, 0.0], [-0.0388, -0.0013, 20.0144, 0.0633, 0.0778, 0.1018, -0.002, -1.687, 0.0118, 0.1128, 0.0352, -0.0539, -0.4193, 0.0, 0.0354]],
    424: [[0.0001, 30.3281, 0.0002, 0.0138, 0.3862, 0.0, -2.5856, 0.0015, 0.1924, 0.0, -0.0091, -0.6839, -0.0, -0.0333, 0.0], [-0.0139, 0.0001, 17.1967, -0.0093, 0.008, 0.2487, -0.0004, -1.6781, 0.0012, 0.1098, 0.0603, -0.0055, -0.4408, 0.0, -0.0185]],
    425: [[-0.0005, 25.4698, -0.0018, -0.1053, 0.556, -0.0, -2.5713, -0.0113, 0.1069, 0.0, 0.0692, -0.7113, 0.0, -0.0854, 0.0], [0.0098, -0.0026, 14.4684, -0.0788, -0.062, 0.3481, 0.004, -1.6757, -0.0092, 0.0612, 0.084, 0.0421, -0.4537, -0.0, -0.0501]],
    426: [[-0.0011, 20.6776, -0.0037, -0.223, 0.5941, -0.0, -2.5636, -0.0238, 0.0008, 0.0, 0.1451, -0.7101, 0.0, -0.0892, 0.0], [0.0358, -0.0091, 11.7797, -0.145, -0.1323, 0.3692, 0.0109, -1.6756, -0.0194, -0.0005, 0.106, 0.089, -0.4518, -0.0, -0.0524]],
    427: [[-0.0017, 15.8928, -0.0057, -0.3393, 0.5176, -0.0, -2.551, -0.036, -0.0778, 0.0, 0.2185, -0.6838, 0.0001, -0.0561, 0.0], [0.0637, -0.0191, 9.0929, -0.2069, -0.2027, 0.3226, 0.0199, -1.6726, -0.0294, -0.0457, 0.126, 0.1349, -0.4368, 0.0, -0.0323]],
    428: [[-0.0022, 11.0772, -0.0077, -0.454, 0.3853, -0.0, -2.5264, -0.048, -0.1045, 0.0, 0.2895, -0.645, 0.0001, -0.0094, 0.0], [0.0901, -0.0322, 6.385, -0.2631, -0.2729, 0.2449, 0.0309, -1.6635, -0.0391, -0.0598, 0.1437, 0.1798, -0.4155, 0.0, -0.0043]],
    429: [[-0.0028, 6.2237, -0.0096, -0.5671, 0.2637, 0.0, -2.4882, -0.0597, -0.082, -0.0, 0.358, -0.6077, 0.0001, 0.0285, 0.0], [0.1121, -0.0479, 3.6537, -0.3127, -0.3427, 0.1765, 0.0432, -1.6473, -0.0486, -0.0451, 0.1588, 0.2236, -0.3953, 0.0, 0.0179]],
}
def _offset(p,x,y):
    # Evaluate using Horner's rule to bound peak memory.
    return (p[0]+x*(p[1]+x*(p[3]+x*(p[6]+x*p[10])))+
            y*(p[2]+x*(p[4]+x*(p[7]+x*p[11]))+
               y*(p[5]+x*(p[8]+x*p[12])+y*(p[9]+x*p[13]+y*p[14]))))

def ink_over(t,a,b,m):
    """Same mix factor and same cut time as picture(). Float HxWx3 in/out."""
    f=int(round(t*24.))
    if f not in OFFSETS or f>=430 or m<=0.:return a*(1.-m)+b*m
    h,w=a.shape[:2]
    px,py=OFFSETS[f]
    X=np.arange(w,dtype=np.float32)[None,:]
    Y=np.arange(h,dtype=np.float32)[:,None]
    x=(X+.5)*(2./w)-1.
    y=(Y+.5)*(2./h)-1.
    col=X+_offset(px,x,y)*(w/1920.)
    row=Y+_offset(py,x,y)*(h/1080.)
    # Retain the photographed silk in the as-yet uncovered strips.
    edge=np.minimum(np.minimum(col,w-1-col),np.minimum(row,h-1-row))
    alpha=m*np.clip((edge+.5)/(max(1.,w/960.)),0.,1.)
    out=np.empty_like(a)
    for k in range(a.shape[2]):
        layer=map_coordinates(b[...,k],(row,col),order=3,mode='nearest')
        out[...,k]=a[...,k]+alpha*(layer-a[...,k])
    return out
