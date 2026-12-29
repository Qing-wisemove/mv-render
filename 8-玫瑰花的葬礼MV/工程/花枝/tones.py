"""One colour for every part of the film: the night, and the two lights which hang in it."""
from wind import *
T=dict(silver=((.58,.82,1.72,.88),(.03,.15,.50),(.34,.47,.78)),
       wine=((1.25,.40,.44,.90),(.42,.035,.075),(.92,.40,.095)),
       rain=((.42,.92,1.50,.80),(.03,.16,.26),(.13,.30,.40)),
       teal=((.30,1.02,1.32,.88),(.008,.25,.33),(.78,.50,.18)),
       deep=((.24,1.05,.92,.90),(.008,.24,.17),(.16,.40,.24)),
       violet=((.62,.50,1.55,.70),(.02,.20,.80),(.72,.018,.105)))
def tone(s,a,b=None,k=0.):
    m,p,q=T[a]
    if b is not None:m,p,q=[tuple(mix(np.array(x),np.array(y),float(k))) for x,y in zip(T[a],T[b])]
    s.mood,s.aurA,s.aurB=m,p,q
def filigree(s,t,C,ages,key,k=1.,v=1.,width=.0042):
    """Rings of light on the water, thin as gold thread and never whole: they open, lengthen and go out."""
    for i,x in enumerate(ages):
        if not 0<x<5.5:continue
        for j in range(3):
            R=(.16+.95*v*max(0.,x-.16*j)**.86);a_=k*(1-.28*j)*np.exp(-.62*x)*float(S(0.,.12,x-.16*j))
            if a_<.02 or x<.16*j:continue
            n=int(10+5*R);(a,b,c,d,*_),_r=seeds(n,key+31*i+7*j);th0=tau*(np.arange(n)+.5*a)/n+.11*t*(1 if j%2 else -1);ln=tau/n*(.35+.55*b)
            for q in range(n):
                h=a_*(.25+1.1*max(0.,sin(2.1*t+tau*c[q])))
                if h>.03:
                    th=th0[q]+ln[q]*np.linspace(-.5,.5,9);r=R*(1+.012*np.sin(5*th+3*t+j));s.trails.append((np.stack([C[0]+r*np.cos(th),0*th+.012,C[2]+r*np.sin(th)],1),2,width*(1+.35*R),1.7*h))
def glitter(s,t,P,amp,key,size=.034,hue=8,low=.02):
    """Light broken up on moving water: small flat strokes which flash one after another. amp: how much light lies on each place."""
    n=len(P);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);far=np.linalg.norm(P-np.asarray(s.eye,float),axis=1);tw=np.maximum(0.,np.sin((3.2+3.6*c)*t+tau*a))**3*(.35+.65*(.5+.5*np.sin((1.1+.8*d)*t+tau*b)));L=np.clip(amp,0,2.)*tw;m=L>low
    if not m.any():return
    Q=P[m]+np.stack([.05*np.sin(.9*t+tau*a),.010+.006*b,.03*np.cos(.8*t+tau*c)],1)[m];z=size*(.35+.8*e[m]**2)*(.10+.100*np.minimum(far[m],13.))*np.minimum(1.,.35+L[m])*(.16+.84*S(.62,.14,(s.eye[1]-Q[:,1])/far[m]))      # seen from above such a stroke is only a point
    face=np.arctan2(s.eye[0]-Q[:,0],s.eye[2]-Q[:,2]);s.petals(Q,hue,z,key+1,rpy=(face,1.555+0*face,pi/2+.10*X[m]),bright=.6+2.0*L[m],spread=.10,metal=.1,close=True)[:,10]*=.4
