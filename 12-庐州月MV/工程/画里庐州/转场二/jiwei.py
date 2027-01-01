"""The lens over the painter's silk, shared by the brush pass and the joining script. World: picture height = 1, x to the right 0..16/9, y = -down, z up."""
import math
AS=16/9
def _e5(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def lens_at(t):
    """eye, forward, right, up (unit vectors), lens in mm on a 36 mm wide film. t in seconds from the first touch of the brush.
    It begins at the near left corner of the table looking down at about 60 degrees, and by t = 2.05 stands exactly over the picture and frames it."""
    u=_e5(.95,2.05,t);p=math.radians(60+30*u);w=math.radians(17*(1-u));d=2.72+(3.2-2.72)*u;l=50+(36*3.2/AS-50)*u;tx=AS/2+.02*(1-u);ty=-.5-.02*(1-u);f=(math.sin(w)*math.cos(p),math.cos(w)*math.cos(p),-math.sin(p));r=(math.cos(w),-math.sin(w),0.);up=(r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]);return (tx-f[0]*d,ty-f[1]*d,-f[2]*d),f,r,up,l
