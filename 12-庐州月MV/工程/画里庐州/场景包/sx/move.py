"""Motion expressed in original 24 fps frame coordinates. No previous-frame state."""
import math
import numpy as np

def smooth(a,b,f):
    x=min(1.,max(0.,(f-a)/(b-a)))
    return x*x*x*(10+x*(6*x-15))

def look(D,pan=0.,tilt=0.):
    a=math.atan2(D[0],D[1])+pan
    b=math.asin(D[2])+tilt
    return (math.sin(a)*math.cos(b), math.cos(a)*math.cos(b), math.sin(b))

def leave(f,E,D,lens,focus,stop):
    if f<=24: return E,D,lens,focus,stop
    # A small step away from the nearest post, then past it across the opening.
    a=smooth(24,98,f)
    b=smooth(91,153,f)
    c=smooth(152,245,f)
    d=smooth(214,301,f)
    dx=-.208*a+.520*b-.120*c+.116*d
    E=E+np.array([dx,.075*d,.095*smooth(132,285,f)])
    D=look(D,-.011*c,.037*smooth(114,278,f))
    k=smooth(50,133,f)
    focus=focus*(1-k)+k*(3.2-1.55*smooth(156,264,f)+6.0*smooth(249,288,f))
    return E,D,lens,focus,stop+9.2*k+1.8*smooth(168,254,f)

def integral(a,b,f):
    """Integral of smootherstep. Velocity, acceleration and jerk join continuously."""
    t=(f-a)/(b-a)
    if t<0:return 0.
    if t>1:return f-(a+b)*.5
    return (b-a)*t**4*(2.5+t*(-3+t))

def size_at(f):
    # Integrate a single bell of logarithmic velocity. Near the hand-off there is
    # still a half percent of movement per frame. The handles keep travelling.
    if f>430:return math.exp(.005*16*(1-math.exp(-(f-430)/16)))
    def bell(t):return integral(378,401,t)-integral(407,424,t)
    start=.1728
    v0=.005
    strength=(-math.log(start)-v0*52.)/bell(430.)
    return math.exp(v0*(f-430.)+strength*(bell(f)-bell(430.)))

def enter(f,E,D,lens,focus,stop,bx,by,swing,u):
    # Read the right-hand column first; go on over the page as he looks up.
    hold=smooth(251,298,f)*(1.-smooth(323,374,f))
    E=E+hold*np.array([.161,-.065,.062])
    focus+=hold*.195
    stop+=hold*3.9
    # Let the eye lower a few centimetres while the head starts up, keeping
    # the bottom of the page clear without a late whip-tilt to the cross beam.
    E[2]-=.042*smooth(302,325,f)*(1.-smooth(325,370,f))
    D=look(D,-.009*hold,-.025*smooth(253,298,f)*(1.-smooth(300,383,f)))
    if f<378:return E,D,lens,focus,stop
    w=smooth(378,389,f)
    flat=smooth(386,423,f)
    # The precisely identified rectangle of w_scroll.png, before projection.
    width=.74*(1290./1500.)
    h=(1083.6665+1290*9/32)/2400.*1.184
    an=swing(u)+.0045*math.sin(f/24.*1.25)
    theta=.16;ca=math.cos(theta);sa=math.sin(theta)
    target=np.array([bx-sa*h*math.sin(an),by+ca*h*math.sin(an),3.085-h*math.cos(an)])
    # The slight residual bow of the paper is taken up by gravity as it hangs.
    front=np.array([-sa*math.cos(an),ca*math.cos(an),math.sin(an)])
    d0=np.array(D)
    d=(1.-flat)*d0+flat*front;d=d/np.linalg.norm(d)
    k=smooth(381,421,f)
    lens=(1.-w)*lens+w*(29.3+12.7*k)
    depth=width*lens/(36.*size_at(f))
    # Keep a little of the original off-axis framing until clear of the jamb.
    right=np.array([ca,sa,0.])
    move=target-depth*d+depth*(.050*right+np.array([0.,0.,-.009]))*(1.-smooth(378,418,f))
    return (1-w)*E+w*move,d,lens,(1.-w)*focus+w*depth,stop+2.4*flat
