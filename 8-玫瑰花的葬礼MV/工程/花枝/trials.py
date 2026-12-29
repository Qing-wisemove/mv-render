"""Look tests for the new rose. Not used by the film."""
from wind import *
from track import ride
from residue import night
import flora
def look(t):
    s=night(Shot(t));s.water=0.;s.metro=0.;s.galaxy=.9;s.eclipse=.0;s.keep=.2
    s.sun=V(-.75,.55,.12);s.key=(1.,.80,.74);s.cold=.5;s.velvet=.5;s.dust=.2
    k=int(t);C=V(0.,2.,0.)
    if k==0:s.rose(C,1,1.,(.0,.55,.84),n=340);s.look((0,2.9,3.4),(0,2.38,.35),38,.002,.002);s.focus=3.
    if k==1:s.rose(C,1,1.,(0,1.,0),n=340);s.look((0,2.75,3.6),(0,2.40,0),38,.002,.002)
    if k==2:s.rose(C,1,1.,(0,1.,0),n=340);s.look((.5,5.2,1.6),(0,2.3,0),38,.002,.002)
    if k==3:flora.stand(s,(0,-.2,0),(.1,2.35,.1),.62,lean=(.12,-.25,.62));s.look((1.1,2.0,4.9),(0,1.45,0),37,.002,.002)
    if k==4:s.rose(C,0,1.,(.2,.6,.8),n=340);s.look((0,2.9,3.4),(0,2.38,.35),38,.002,.002)
    if k==5:
        for i,o in enumerate((0.,.35,.7,1.)):s.rose(C+V(-2.4+1.6*i,0,0),1,.8,(0,.8,.6),openness=o,n=340,key=60+i)
        s.look((0,3.2,6.3),(0,2.3,0),36,.002,.002)
    return s

from prelude import scene as opening
import hands,violin
def grip(t):
    s=night(Shot(t));s.water=0.;s.galaxy=.8;s.eclipse=0.;s.sun=V(-.62,.70,.45);s.key=(1.,.80,.74);s.velvet=.6;k=int(t)
    s.look((0,2.05,2.2),(0,2.,0),36,.001,.001);C=V(0,2,0)
    if k<4:
        N=[V(0,1,0),V(0,.75,.65),V(0,.2,1),V(0,1,-.4)][k];d=V(1,-.18,0)
        x=np.linspace(-.9,.9,2);flora.stalk(s,[C-d*.9,C-d*.3,C+d*.3,C+d*.9],.014,1.,74,5,4.,1.15)
        hands.on_stick(s,C,d,N,1.5,key=2000,t=t)
    elif k<6:
        M=violin.turn((-.1,.5)[k-4],-.14,-.52);O=V(-.2,1.3,-.2);violin.plates(s,M,O,1.)
        g=violin.body();g=g[g[:,13]<0];w=lambda q:O+1.42*(np.asarray(q)-V(0,.62,0))@M.T
        violin.put(s,w(g[:,:3]),g[:,3:6]@M.T,g[:,6:9]@M.T,g[:,9]*1.42,g[:,10],g[:,11],g[:,12],951,g[:,13])
        hands.on_neck(s,w((0,1.0,violin.board(1.)+.012)),M@V(0,1,0),M@V(0,0,1),.8*1.42,0.,key=2100,t=t)
        s.look((0,2.0,2.4),(.15,1.75,0),36,.001,.001)
    return s
import prelude as _p
def closehand(t):
    """The left hand from the hall side, near."""
    s=_p.scene(t);M,O=_p.pose(t);c=_p.world(M,O,V(.03,1.20,.04));s.look(c+V(.10,.42,1.15),c+V(0,-.03,0),34,.002,.001);return s
def houselook(t):
    """The empty set: 0 cold wide, 1 cold low, 2 warm wide, 3 warm front halfway, 4 looking up, 5 cold from the door."""
    k=int(t);s=night(Shot(t));s.water=1.;s.city=0.;s.galaxy=.8;s.eclipse=.30;s.sun=V(.10,.52,-1.);s.key=(.62,.80,1.);s.velvet=.5;s.dust=.5;s.horizon=(.010,.030,.050);s.sky=(.003,.010,.018)
    s.house=[0.,0.,60.,7.,0.,0.][k];s.core=(0.,1.5,-1.);s.moonI=1.
    s.chill=1. if k not in (2,) else 0.
    [lambda:s.look((-1.6,1.25,7.2),(.4,2.35,-6.),52,.001,.001),lambda:s.look((1.9,.35,3.4),(-.6,1.9,-6.),58,.001,.001),lambda:s.look((-1.6,1.25,7.2),(.4,2.35,-6.),52,.001,.001),lambda:s.look((0.,1.4,7.6),(0,2.5,-6.),50,.001,.001),lambda:s.look((-.6,.6,1.4),(.8,5.2,-5.),66,.001,.001),lambda:s.look((0.,.9,8.0),(0.,2.7,-10.),46,.001,.001)][k]()
    import bed;d=np.linalg.norm((bed.plants()[:,:3]-np.array(s.core))*[1,.9,.8],axis=1);bed.grow(s,S(0.,2.2,s.house-d))
    return s
from verse import scene as verse
import verse as _v
verse_CUTS=_v.CUTS
verse=_v.scene
import reel as _r
film=_r.scene
film_CUTS=_r.CUTS
def moods(t):
    """0-2 under water: night looking up, sideways, dawn. 3-5 the new morning. 6 petal hues."""
    k=int(t);s=night(Shot(t));s.sun=V(-.02,.36,-1.);s.eclipse=.9;s.city=0.;s.galaxy=1.
    if k<3:
        s.below=1.;s.water=0.;s.dust=.8;s.dawn=1. if k==2 else 0.
        [lambda:s.look((0,-2.5,0),(.3,2.,-1.6),62,.001,.001),lambda:s.look((0,-6.,3),(0,-5.6,-6.),60,.001,.001),lambda:s.look((0,-3.,2),(.2,0.,-2.),62,.001,.001)][k]();s.rose((0.4,-1.,-2.) if k!=1 else (0,-5.7,-1.),1,.4,(0,.4,.9),n=200)
    elif k<6:
        s.dawn=1.;s.eclipse=0.;s.sun=V(.30,.10,-1.);s.key=(1.,.80,.62);s.light=(.4,.5,.3);s.city=0.
        [lambda:s.look((0,.7,5),(0,1.4,-3),50,.001,.001),lambda:s.look((-5,1.6,17),(0,2.6,2),46,.001,.001),lambda:s.look((0,6.,4),(0,0,-1),50,.001,.001)][k-3]()
        if k==4:
            import bed;s.house=0.;s.core=(0,1.5,0);bed.grow(s,0.)
        else:s.rose((0,1.0,0),1,.5,(0,.5,.85),n=340)
    else:
        s.look((0,1.6,4.2),(0,1.4,0),44,.001,.001);s.eclipse=0.;s.water=1.;s.light=(-.4,.8,.5)
        for i,h in enumerate((0,1,2,5,6,7,8)):s.petals(np.array([[-1.8+.6*i,1.5,0]]),h,.24,40+i,rpy=(np.zeros(1),np.zeros(1),np.zeros(1)),close=True)
        s.rose((-.9,.55,0),1,.5,(0,.3,.95),n=340);s.rose((.9,.55,0),1,.5,(0,.3,.95),n=340,bright=1.5)
    return s
def signs(t):
    """0-3 the house which exists only in the lake, 4-5 butterflies."""
    import flood,bed,butterfly
    k=int(t);s=flood.night_(100.+t,0.,.0 if k<2 else .8,.3);s.t=100.+t
    if k==0:s.look((0,2.2,40),(0,1.2,0),46,.001,.001)
    elif k==1:s.look((9,5.5,34),(1,-1.5,6),46,.001,.001)
    elif k==2:s.look((3,9,14),(-.5,0,4),50,.001,.001)
    elif k==3:s.look((1.2,1.6,9),(-.3,.2,0),50,.001,.001);bed.grow(s,0.)
    else:
        s.look((0,1.6,4.5 if k==4 else 9.),(0,1.5,0),44,.001,.001);n=9 if k==4 else 260;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,5);th=tau*a;r=.5+(1. if k==4 else 3.4)*b;P=np.stack([r*np.cos(th),1.5+.9*Y*(.5 if k==4 else 1.),r*np.sin(th)],1);F=np.stack([-np.sin(th),.25*Z,np.cos(th)],1);butterfly.flock(s,P,F,.20 if k==4 else .11*(.6+.8*c),77)
        s.rose((0,1.5,0),1,.42,(0,.3,.95),n=340)
    return flood.dress(s,100.+t)
def handlook(t):
    """Nine moments: 0-4 one full change of bow, 5-8 the left hand over three notes."""
    import overture,lake,flood
    k=int(t);T=(8.60,8.95,9.23,9.55,9.95,9.10,9.35,9.80,10.05)[k];s=overture.play(T);M,O=overture.pose(s.t)
    if k<5:q=overture.world(M,O,np.array([0.,overture.CONTACT,.18]));g=s.silk[0][0][0];s.look(np.array([-1.25,1.30,2.35]),mix(np.asarray(g),q,.30),34,.001,.001)
    else:q=overture.world(M,O,np.array([.02,1.18,.09]));s.look(q+np.array([.55,.42,1.45]),q+np.array([0.,-.10,0.]),34,.001,.001)
    s.focus=float(np.linalg.norm(s.eye-s.at));return flood.dress(s,s.t)
def poster(t):
    import poster as p
    return p.poster(t)
