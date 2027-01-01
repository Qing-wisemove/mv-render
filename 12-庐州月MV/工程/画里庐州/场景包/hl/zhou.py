"""Back project the c13 render, then turn the camera round the fold.
Coordinates start at top left on silk, screen y increases downwards.
The lens moves. The cloth never moves in this shot.
"""
# Constants are from muhua.py, including both original integer roundings.
HU = (3878*.5-1029.)/1800
HV = (2181*.5+1009.)/3000
LREF = 28.9745667627
ALPHA0 = .1158771111
DP = .66*(3878/1800)*LREF/36
# During registration the optical centre is directly over (HU,HV).
# The upper end of the painting already hangs over the other side of the
# bend. Its depth and its specular response are present from the start.
def axial(f):
    # degrees, centre along bridge-moon chord, axial distance, lens, aperture, lateral bias
    keys=[(96,85.75,.080,DP-.024,57.,11.,.003666),
          (102,85.37,.1057,DP-.031,65.,11.,.003666),
          (104,85.405,.103,DP-.030,66.89,11.,.003666),
          (107,84.21,.108,DP-.031,68.28,11.,.00357),
          (114,80.35,.147,1.138,66.5,11.,.002),
          (122,75.60,.239,1.258,62.,11.5,-.003),
          (133,69.06,.399,1.456,57.6,12.,-.006),
          (145,61.98,.480,1.563,54.8,12.,-.0045),
          (153,57.32,.487,1.594,54.,12.,-.0024),
          (160,53.36,.496,1.601,53.74,12.,.0005),
          (165,50.51,.569,1.555,54.22,11.,.0050),
          (170,47.80,.748,1.385,55.,10.,.0168),
          (175,45.64,.924,.975,56.,8.0,.0348),
          (180,44.35,.995,.544,58.3,6.6,.04255),
          (182.55,43.91,1.,.492,58.1,6.3,.04298),
          (184,43.72,1.,.498,58.,5.8,.04298),
          (187,43.50,1.,.514,58.,5.5,.04298)]
    return rail(f,keys)
def room_marks(f):
    tilt,g,D,ln,ap,x=axial(f)
    if f<=104 and 'outer_path' in globals():
        i=int(f)
        t=f-i
        v=FOCUS46[i+6]*(1.-t)+FOCUS46[i+7]*t
        tilt=87.-(v[3]-ALPHA0)
        ln=v[4]
    a=radians(tilt)
    d=Y*cos(a)-Z*sin(a)
    top=Y*sin(a)+Z*cos(a)
    p=A(place(HU,HV))
    p[2]+=.0008
    q=A(place(*HJ['moon'][:2]))
    q[2]+=.0008
    q[1]-=float(.0040*sin(.565*9+.2*5+.4)+.0016*sin(.565*23+.2*11)+.0030*sin(8.8)*sin(pi*.2*1.7))
    start=p+DP*A([0.,-sin(TILT),cos(TILT)])
    target=(1.-g)*p+g*q
    target[0]=x
    origin=target-D*d
    # Take the incoming optical centre exactly for the first few frames,
    # then orbit the aimpoint. Do not change screen speed at the crossover.
    k=e5(104,108,f)
    origin=start*(1-k)+origin*k
    if 104.<f<112.:
        # Move the optical centre parallel to the sensor, without changing
        # the tilt or the perspective of the bridge. Match the first
        # derivative at both ends as the two camera paths come together.
        j=(f-104.)/8.
        r=place(.50,.709)
        point=A(r)+Z*(.0008+.0011*sin(.5*14+.709*37))
        a=point-origin
        old=.5-(a@top)*ln/20.25/(a@d)
        b=(.61262*(1.-3*j*j+2*j**3)+.64170*(3*j*j-2*j**3)
            -.0038*8*j*(1.-j)**2+.00539*8*j*j*(j-1.))
        origin=origin+top*((b-old)*20.25*(a@d)/ln)
    D=float((target-origin)@d)
    return origin,d,top,ln,D,ap

