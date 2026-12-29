"""The cover. 0-9: the bare branch, and in the water the rose which it still carries. 10-19: the rose which the butterflies build."""
from wind import *
import flood,verse,cane,butterfly,tones,flora,lake,acting
from flora import unit
def mirror(k):
    """k 0: the picture; 1: the same world as the water sees it, with the rose, sharp and the right way up (it is turned over and laid into the reflection afterwards)."""
    t=160.;up=k%2==1;s=lake.now(t,.95,0.,.62);s.under=[];s.fog=[];s.sprays=[];s.solid=True;s.house=0.;s.ghost=0.;s.mirage=1.;s.t=t
    tones.tone(s,'silver','violet',.10);s.aurora=.26;s.velvet=.45;s.light=V(-.62,.44,.62) if up else V(-.50,.52,.70);s.key=(1.,.88,.82);s.power=1.12;s.ex*=.92
    D=3.5;hy=.16;el=.288;X=-.74;H=V(X,hy+D*el+.09,0.);s.sun=V((X-.02)/D,el,-1.);P=V(X+1.00,-.03,-.35)
    w=cane.draw(s,P,H,V(-1.,0.,.22),bright=1.20);C=w(1.)[0]
    n0=len(s.groups[0]);s.rose(C+V(-.03,-.17,.08),1,.585,unit(V(.10,-.06,.98))[0],turn=.5,key=81,n=340,openness=.84,bright=.98)
    if not up:s.under+=[np.asarray(q) for q in s.groups[0][n0:]];del s.groups[0][n0:]
    n=64;(a,b,c,d,e,f,*_),(Xx,Y,Z,_)=seeds(n,9901)
    if not up:s.petals(np.stack([X+.4+3.0*(a-.5)*(1+b),.006+.01*c,-3.0*b+1.3],1),1,.040+.032*d,9902,rpy=(tau*e,1.46+.05*Y,tau*f),bright=.80,spread=.05,metal=.2,close=True)[:,10]=.75
    B=np.array([(C[0]+.02,C[1]+.235,.05),(X-.66,1.42,.15),(X+.56,1.60,-.1),(X-1.22,.86,.35),(X+.98,1.05,.2),(X-.10,1.86,-.2),(X-1.62,1.55,-.3)]);F=np.array([(-.55,.40,.55),(.8,.30,.35),(-.75,-.15,.45),(.7,.55,.15),(-.8,.35,.35),(.3,-.6,.45),(.8,-.15,.25)])
    butterfly.flock(s,B,F,np.array([.135,.120,.110,.125,.095,.085,.080]),9905,bright=1.9,open_=np.array([.70,.42,.62,.50,.80,.45,.35]))
    if up:s.groups[0][-1]=s.groups[0][-1][~((np.abs(s.groups[0][-1][:,0]-C[0])<.20)&(s.groups[0][-1][:,1]>C[1]+.1))]
    s.look(V(.0,-hy if up else hy,D),V(.0,-hy if up else hy,0.),66,.0004,.0006,0.);s.focus=D;s.murk=(0.,1.,0.)
    if up:s.water=0.
    return s
def built(k):
    import funeral as fu
    t=(201.9,202.4,203.0)[k%3];s=fu.compose(t);E,A=np.asarray(s.eye,float),np.asarray(s.at,float);f=unit(A-E)[0];r=unit(np.cross(f,V(0,1,0)))[0];C=fu.heart(t);d=3.35;E2=C-f*d+r*.95+V(0,.05,0);s.look(E2,E2+f*d+V(0,-.03,0),50,.0014,.0016,0.);s.focus=d-.3;s.rings[:]=0;return s
def quiet(k):
    """Morning mist, one bare branch, one butterfly; in the still water the same branch in flower. 0 the picture, 1 the reflection the right way up, 2 and 3 the same two without anything in them."""
    t=246.;up=k%2==1;bare=k>=2;s=lake.now(t,0.,0.,0.);s.under=[];s.fog=[];s.sprays=[];s.solid=True;s.house=0.;s.ghost=0.;s.mirage=1.;s.t=t
    s.dawn=1.;s.key=(1.,.93,.90);s.sun=V(-1.5,.30,-1.);s.light=V(-.55,.55,.63);s.velvet=.5;s.mood=(.80,.62,1.40,0.);s.power=1.;s.city=0.
    D=5.0;hy=.17;X=-.72;P=V(X+.74,-.03,-.25);H=V(X-.10,1.02,.05)
    if not bare:
        w=cane.draw(s,P,H,V(-1.,0.,.22),bright=.62);C=w(1.)[0]
        if up:s.rose(C+V(-.034,-.085,.05),1,.292,unit(V(-.50,-.30,.81))[0],turn=.9,key=81,n=340,openness=.66,bright=1.06)
        else:butterfly.flock(s,np.array([(C[0]+.05,C[1]+.200,.05)]),np.array([(-.60,.40,.45)]),np.array([.105]),9905,bright=1.45,open_=np.array([.78]))
    if up:s.water=0.
    s.look(V(.0,-hy if up else hy,D),V(.0,-hy if up else hy,0.),41,.0003,.0004,0.);s.focus=D;s.murk=(0.,1.,0.);return s
def concert(k):
    """The violin of roses in the ring of the eclipse, played by the two blue hands; petals fall from it, and butterflies come. k%4: moment, k//4: tone."""
    import overture as o
    t=(9.6,10.4,11.5,13.1)[k%4];s=flood.dress(o.play(t),t);C=V(-.20,1.60,.05);E=(V(.22,.80,3.90),V(.40,1.0,3.85))[(k//4)%2];d=unit(C-E)[0];s.sun=V(d[0]/-d[2]+.012,.252,-1.);s.eclipse=.96
    tones.tone(s,'silver','violet',(.42,.42)[(k//4)%2]);s.aurora=.80;s.galaxy=.75;s.city=.0;s.murk=(0.,1.,0.);s.power=1.08;s.ex*=1.04
    n=30;(a,b,c,e,f,g,*_),(X,Y,Z,_)=seeds(n,9950);th=tau*(np.arange(n)*.61803%1.);r=1.15+1.25*b;P=C+np.stack([1.35*r*np.cos(th),.80*r*np.sin(th)+.10,.55*Z-.15],1);ok=(P[:,1]>.30)&(np.hypot((P[:,0]-C[0])/1.12,(P[:,1]-C[1])/.42)>1.);F=np.stack([-np.sin(th)+.3*X,.55*np.cos(th)+.25,.35+.3*Z],1)
    butterfly.flock(s,P[ok],F[ok],(.055+.050*c**1.5)[ok],9951,bright=1.8,open_=(.25+.75*e)[ok])
    s.look(E,E+V(d[0]/-d[2]+.075,.115,-1.)*4.,50,.0009,.0012,0.);s.focus=float(np.linalg.norm(C-E))-.1;return s
def poster(t):
    k=int(t);s=concert(k-40) if k>=40 else quiet(k-20) if k>=20 else mirror(k) if k<10 else built(k-10);return s if k>=40 else flood.dress(s,s.t)
