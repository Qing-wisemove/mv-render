"""Three scenes played by the two hands: the last petal (49.28-61.02, one take), the vigil (87.17-97.03) and the farewell (from 236.7)."""
from wind import *
from functools import lru_cache
import flood,verse,bed,flora,butterfly,cane,acting,ripple,tones,eighth
from flora import unit
Pose=acting.pose
def Ry(a):return np.array([[cos(a),0.,sin(a)],[0.,1.,0.],[-sin(a),0.,cos(a)]])
def _S(a,b,t):return float(S(a,b,t))
def breathe(t,k=0.,amp=.010):return V(amp*sin(.83*t+k),amp*1.3*sin(1.27*t+1.7*k),amp*sin(.71*t+2.*k))
# ------------------------------------------------------------------------------------------ poses
H0=verse.CANE[1]                                                             # the empty calyx
def bowl(t,close=0.,open_=0.,O=(0.,0.,0.),key=0):
    """Two hands held together like a bowl, seen by the one they belong to: palms up, little fingers side by side, finger ends away from us and rising."""
    out=[];O=np.asarray(O,float)
    for g in (-1,1):                                                         # -1 the hand on our left: a left hand, palm up
        F=V(-g*(.40-.10*open_),.20+.10*close-.12*open_,-.86);B=V(g*(.52+.16*close),-.82,-.02);q=[(.12+.16*close-.10*open_+.012*sin(1.9*t+i+g),.30+.26*close-.22*open_,.22+.16*close-.16*open_) for i in range(4)]
        out.append(Pose(O+V(g*(.142+.040*open_),-.040,.075),F,B,1.0,q,[(-.080,-.060,-.040),(-.122,.000,-.052),(-.132,.058,-.066)],right=g>0,spread=.50+.5*open_,key=2000 if g<0 else 2100,arm=V(g*.46,-.24,.86)))
    return out
def rest(t):
    """After the music: they hang where the instrument was, empty."""
    return [Pose(V(-.92,1.14,.40),V(.30,-.38,-.80),V(.10,.90,-.36),1.0,[(.26,.42,.26),(.32,.50,.30),(.34,.54,.32),(.30,.50,.30)],[(-.080,-.070,-.045),(-.112,-.006,-.070),(-.104,.052,-.094)],right=False,key=2000,arm=V(-.42,.10,.90)),
            Pose(V(.18,1.20,.42),V(-.30,-.40,-.80),V(-.10,.90,-.38),1.0,[(.24,.40,.25),(.30,.48,.29),(.33,.52,.31),(.30,.48,.30)],[(-.080,-.070,-.045),(-.112,-.006,-.070),(-.104,.052,-.094)],right=True,key=2100,arm=V(.42,.10,.90))]
# ------------------------------------------------------------------------------------------ 49.28 - 61.02   the last petal, in one take
DROP,CATCH,SLIP,WATER=52.60,55.05,58.55,60.80
SEAT=H0+V(-.013,-.435,.115)                                                  # where the petal comes to rest
def dry(s,t):
    """A few dry petals lie on the water round the root."""
    n=150;(a,b,c,d,e,f,g,h,*_),(X,Y,Z,_)=seeds(n,7250);r_=.5+7.*a**.8;th=tau*b+.012*t;s.petals(np.stack([r_*np.cos(th),.003+.003*c,r_*np.sin(th)],1),np.where(h<.8,6.,1.),.034+.040*d,7251,rpy=(tau*e+.05*t,1.50+.05*Y,tau*f),bright=.46,spread=.1,metal=.12,close=True)[:,10]*=.4
def spring(t):
    """The branch is let go of by its last petal and swings, less and less."""
    w=t-DROP;d=.060*np.exp(-.95*w)*sin(6.6*w) if w>0 else -.030*_S(51.6,DROP,t);return V(.45*d,d,.12*d)
def petal(t):
    """Place and attitude of the petal: normal and tip. It comes down like a leaf: from side to side, always leaning into its own way, slower and slower."""
    hang=H0+V(-.013,-.150,.075);sw=.05*sin(1.1*t)
    if t<DROP:
        k=_S(51.2,DROP,t);return hang+spring(t)+V(.3*sw,-.012*k,0),V(.62+sw,.16,.77),V(.05+sw,-1.,.16)
    if t<CATCH:
        u=(t-DROP)/(CATCH-DROP);e=u*(1.25-.25*u);A=.150*S(0.,.22,u)*(1-u)**.75;ph=2*pi*1.30*u;x=A*sin(ph);v=cos(ph)*(1-u)**.75*S(0.,.22,u);k=_S(0.,.45,u);hang=hang+spring(DROP)
        P=mix(hang,SEAT,e)+V(x,.020*cos(2*ph)*(1-u)*u*2,.045*sin(pi*u));lie=_S(.80,1.,u);n=mix(V(.62,.16,.77),V(-.75*v,1.,.30),k);return P,mix(n,V(.06,1.,.20),lie),mix(mix(V(.05,-1.,.16),V(-.80,-.55*v,.45),k),V(-.72,.10,.68),lie)
    br=breathe(t,0.,.005)
    if t<SLIP:return SEAT+br*(1-_S(SLIP-.4,SLIP,t)),V(.06,1.,.20),V(-.72,.10,.68)
    w=t-SLIP;f=min(1.,w/(WATER-SLIP));y=mix(SEAT[1],.012,.25*f+.75*f**1.7);air=1-f;v=cos(3.1*w)
    return V(SEAT[0]+.070*sin(3.1*w)*S(0.,.5,w),y,SEAT[2]+.02*w),V(.06-.42*v*S(0.,.6,w)*(.35+.65*air),1.,.20),V(-.72,.10-.25*v*S(0.,.6,w),.68)
def lost(t):
    """44.345-61.02. Alone. The two hands let go of the shape of the music and wait under the branch, palms up. The last petal comes down into them. Then the hands cannot hold together any more; they fall, petal by petal, with the red one among them, into the lake."""
    s=verse.base(t,1.);s.house=0.;s.solid=True;s.mirage=0.;s.city=0.;s.dust=.35;tones.tone(s,'silver','wine',_S(44.6,49.,t));s.mood=(*s.mood[:3],.90);dry(s,t);s.light=V(-.42,.80,.44);s.key=tuple(mix((.62,.82,1.),(1.,.78,.58),_S(44.6,49.,t)));s.power=1.08;s.eclipse=.42*_S(47.,44.6,t);s.murk=(0.,1.,0.);s.aurora=1.05*_S(44.8,49.,t);s.galaxy=.8
    P_,H_,h_=verse.CANE;cane.draw(s,P_,H_+spring(t),h_,bright=.92)
    import players;k0=_S(44.9,47.8,t);LP=players.band().pianist(min(t,44.34));R0=[acting.blend(players.world(a,players.PAST),b,k0,.02) for a,b in zip((LP['hands'][0],LP['hands'][1]),rest(t))]
    give=.016*sin(pi*_S(CATCH-.05,CATCH+1.1,t))*np.exp(-1.2*max(0.,t-CATCH));close=.40*_S(CATCH-.1,CATCH+1.6,t);R1=[acting.move(h_,V((-.030,.030)[k_],0,0)) for k_,h_ in enumerate(bowl(t,close,.25,SEAT+V(0.,-.050-give,-.080)))]
    for g,(a,b) in enumerate(zip(R0,R1)):                                    # both hands, palms up, under it; then they come apart, slowly, from the finger ends
        h=acting.blend(a,b,_S(48.4+.2*g,51.6+.2*g,t),-.10);h=acting.move(h,breathe(t,0.,.005) if t>CATCH else breathe(t,g,.006));acting.draw(s,h,t,(2000,2100)[g],1.,wind=V((-.7,.7)[g],.12,-.3));acting.weave(s,t,7300+40*g,dies=(56.3,60.6,('sink',.9)),n=760)
    s.ex*=.15+.85*_S(44.34,45.5,t)                                         # the light of that day has just gone out
    n=2600;(a,b,c,d,*_),_r=seeds(n,7260);r_=.5+30.*a**1.7;th=pi*(1.5+1.1*(b*2-1));G=np.stack([-.4+r_*np.cos(th),0*a,r_*np.sin(th)*.95+1.],1);tones.filigree(s,t,(SEAT[0]-.2,0.,SEAT[2]+.1),[t-x for x in (47.1,49.3,51.5,53.0,58.6,59.6,60.4)],7270,.75,.9);tones.glitter(s,t,G,.55*_S(46.,50.,t)*np.exp(-((G[:,0]-.10*G[:,2]+.6)/(1.4+.26*r_))**2),7262)
    P,N,T=petal(t);x=flora.lay(s,P[None],unit(N),unit(T),1.,np.full(1,.118),1304,1.06);x[0,3]=.118;x[0,10]=flora.code_(.66);x[0,11]=2.6
    if t>WATER-.05:
        for d in (0.,.16,.40):s.ring(P[0],P[2],t-WATER-d,.75)
    acting.film(s,t,((44.345,1.85,1.22,3.85,-.32,1.10,.10,45.),(47.4,1.45,1.22,3.30,-.34,1.04,.12,45.),(50.6,.80,1.30,2.65,-.42,.93,.12,44.),(53.2,.15,1.28,2.15,-.49,.84,.13,42.),(55.4,-.35,1.20,1.85,-.50,.73,.15,41.),(57.6,-.66,1.06,1.80,-.50,.62,.16,41.),(59.4,-.60,.72,1.85,-.49,.36,.18,42.),(61.02,-.44,.42,1.90,-.48,.05,.20,43.)),dof=.0030,lens=.0022)
    return s
# ------------------------------------------------------------------------------------------ 23.856 - 26.783   the title
def title(t):
    """The branch over black water. Above: an empty calyx and one petal. Below, in the same place: the rose as it was, and the lit house."""
    import lake
    u=t-23.856;s=lake.now(t,0.,0.,.5);s.aurora=.45;tones.tone(s,'silver');bed.grow(s,0.);s.mirage=_S(-.4,1.,u);s.ex*=1.12;s.light=V(-.50,.62,.58);s.key=(1.,.86,.76);D=V(15.35,0.,12.0)
    w=cane.draw(s,D+V(.95,-.02,-.42),D+V(.06,.86,.05),V(-1.,0.,.25),bright=.95,key=9500);H=w(1.)[0];verse.last(s,.05*sin(1.1*t),at=H)
    n0=len(s.groups[0]);k=_S(.10,1.35,u);s.rose(H+V(-.03,-.10,.05),1,.46*k+.001,unit(V(-.32,-.30,.90))[0],turn=.5,key=81,n=340,openness=.55+.45*k,bright=1.55);s.under+=[np.asarray(g) for g in s.groups[0][n0:]];del s.groups[0][n0:]
    n=46;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9001);s.petals(np.stack([D[0]-.2+2.4*X,.02+.01*c,D[2]-.6+1.9*Z],1),np.where(e<.45,6.,1.),.075*(.6+.6*d),9002,rpy=(tau*f+.05*t,1.48+.05*Y,tau*g),bright=.48,spread=.05,metal=.1,close=True)[:,10]*=.45
    acting.film(s,t,((23.856,17.25,1.22,16.75,13.85,.10,11.1,46.),(25.3,17.05,1.18,16.55,13.85,.10,11.1,46.),(26.783,16.86,1.14,16.36,13.85,.10,11.1,46.)),dof=.0012,lens=.0016,focus=4.8);return s
# ------------------------------------------------------------------------------------------ 26.783 - 37.76   a hundred weeks later he comes back
HOMEWARD=((26.783,20.5,4.6,43.,7.5,.0,23.,46.),(29.6,9.4,3.9,26.5,1.4,-.1,8.5,47.),(32.2,2.7,2.35,11.4,-.05,.55,.6,46.),(34.4,.95,1.32,4.35,-.45,.92,.12,44.),(36.3,-.08,1.03,1.95,-.51,.955,.15,40.),(37.76,-.497,.970,.292,-.503,.968,.150,40.))
@lru_cache(8)
def _behind(g,n,key,tl):
    """Where a petal is when it sets out: behind the one who comes home, on his left or on his right, so that it enters the picture by flying past him."""
    (a,b,c,d,*_),(X,Y,Z,_)=seeds(n,key);q=np.array([acting.rail(x,HOMEWARD) for x in tl]);E=q[:,:3];f=unit(q[:,3:6]-E);r=unit(np.cross(f,V(0,1,0)));return E-f*(.5+2.6*a)[:,None]+r*(g*(1.1+2.6*b**1.3))[:,None]+V(0,1,0)*(-.7+1.9*c)[:,None]
def home(t):
    """One flight: over the lake, over the lit house in the water, down to the branch which still stands there, and into its last petal."""
    import lake
    s=lake.now(t,.45*_S(28.,32.,t),.30*_S(33.,28.,t),.6);tones.tone(s,'silver','wine',_S(26.6,30.4,t));s.aurora=.95*_S(26.6,30.,t);bed.grow(s,0.);s.light=V(-.46,.70,.44);s.key=(1.,.80,.60);cane.draw(s,*verse.CANE,bright=.86);dry(s,t);near=_S(34.4,37.3,t);sw=.05*sin(1.1*t)*(1-.7*near);verse.last(s,sw,alive=1.+.35*near)
    if t<33.6:lake.wind_(s,t,(-14.,24.,.15,4.6,-4.,42.),(-4.4,-.15,-5.4),1100,9011,.080*_S(33.4,31.,t),gust=.8,low=.7,near=1.6)
    # two hands, put together out of what flies with him, on both sides of the last petal; they do not dare to touch it
    k=_S(31.6,35.2,t);dare=_S(34.6,36.2,t)
    if t>28.6:
        for g in (-1,1):
            X_=-.505;O=mix(V(X_+g*1.10,.42,.44),V(X_+g*.47,.745,.225),k)+V(-g*.050*dare,.012*dare,0.);h=Pose(O,V(-g*.90,.40,-.05),V(g*.36,.90,.20),1.02,[(.16-.05*dare+.02*sin(1.6*t+i+g)+.05*i*(1-dare),.36-.10*dare+.03*i,.22) for i in range(4)],[(-.080,-.070,-.040),(-.112,-.004,-.074),(-.104,.052,-.100)],right=g>0,spread=.55,key=2000 if g<0 else 2100,arm=V(g*.84,-.48,.16))
            acting.draw(s,acting.move(h,breathe(t,g,.006)),t,2000 if g<0 else 2100,1.,wind=V(g*.7,-.1,-.2));acting.weave(s,t,7200+40*(g>0),born=(32.3,34.7,('trail',lambda n,key,tl,g=g:_behind(g,n,key,tuple(tl)))),quick=1.5)
    acting.film(s,t,HOMEWARD,dof=.0022,lens=.002);s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------------------------------------ 67.10 - 73.616   the dress: sparks fall on the red and stay there as small flowers
def frock(t):
    """Still inside the house of that day: it must not stand on the lake of today."""
    import grasp
    s=grasp.sparkfall(t);s.solid=True;s.house=60.;s.core=(0.,1.5,5.);bed._grow(s,1.,0.,1.);acting.film(s,t,((67.10,1.55,3.10,1.55,.42,2.25,-1.15,50.),(68.8,1.15,3.05,1.05,.42,2.45,-1.05,48.),(70.3,.72,2.75,1.35,.40,2.30,-.95,46.),(72.0,-.10,2.05,3.30,.22,1.95,-1.1,45.),(73.616,-.55,1.55,4.75,.12,1.80,-1.2,44.)),dof=.0016,lens=.002);return s
# ------------------------------------------------------------------------------------------ 73.616 - 79.47   buried
DOWNTO=((73.616,3.9,6.6,24.4,.0,-.3,8.4,46.),(76.2,2.2,6.5,21.6,.0,-.2,7.6,46.),(78.6,1.5,5.0,16.2,.0,.0,4.6,45.),(80.6,2.3,2.9,10.4,.0,.25,1.2,43.),(82.6,2.55,1.15,5.2,.0,.45,.0,42.),(84.6,1.85,.55,3.35,.0,.46,.0,43.),(86.6,.20,.95,3.15,.0,.34,.0,45.),(88.6,-1.45,2.05,3.00,.0,.16,.0,48.),(90.7,-1.05,3.75,2.15,.0,.05,.10,50.),(92.6,.65,3.10,2.75,.0,.08,.0,48.),(94.4,.85,1.55,2.95,.0,.34,.0,45.),(95.9,.10,.80,2.25,.0,.56,.0,42.),(97.03,-.22,.66,1.92,.0,.60,.0,42.))
def blanket(s,t):
    """Every petal which comes down stays; the lake is covered by exactly those which one sees falling. Then the rain soaks them and they go under, one after another."""
    n=11500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9081);far=62.*b**1.5;z=22.5-far;x=(a-.5)*(13.+1.35*far)+.5*X;ctr=np.hypot(x/5.4,(z-5.)/16.);patch=.5+.25*np.sin(.55*x+1.7*np.sin(.27*z))+.25*np.sin(.41*z-.8*np.sin(.5*x))
    td=74.0+4.6*(.26*patch+.40*c+.34*np.clip(1.15-ctr,0,1));w=t-td;fall=np.maximum(0.,-w);v=1.75+.5*h;y=.020+.022*c+np.where(w<0,v*fall,0.);sw=S(0.,.5,fall)
    P=np.stack([x+(.30*np.sin(2.1*fall+tau*e)+.12*np.sin(3.7*fall+tau*g))*sw,y,z+.24*np.cos(1.8*fall+tau*f)*sw],1);dist=np.linalg.norm(P-np.asarray(s.eye,float),axis=1)
    soak=np.maximum(0.,t-(79.0+3.0*(.55*h+.45*np.clip(np.hypot(x,z)/26.,0,1))));under_=S(1.3,.1,soak)
    lie=S(.35,0.,fall);tone=(.16+.62*np.clip(patch,0,1)**1.4)*(.70+.6*h)*np.exp(-far/48.);lamp_=S(.20,.34,np.hypot(x,z))
    s.petals(P,1.,(.125+.0052*far)*(.75+.5*h)*(y<8.6)*S(.9,2.2,dist)*S(60.,30.,far+16.*(c-.5)+6.*np.sin(.21*x))*under_*lamp_,9082,rpy=(tau*f+.8*fall,mix(.9*np.sin(2.4*fall+tau*g),1.47+.05*Y,lie),tau*g+.6*fall),bright=np.where(fall>0,np.maximum(tone,.55),mix(tone,.55*tone,1-under_)),spread=.06,metal=.16,close=True)[:,10]*=.62
    q=np.flatnonzero((soak>.1)&(soak<1.4)&(np.arange(n)%47==0)&(far<34.))[:60];A=np.linspace(0,tau,26)
    for k in q:s.trails.append((np.stack([x[k]+.42*soak[k]**.8*np.cos(A),0*A+.012,z[k]+.42*soak[k]**.8*np.sin(A)],1),0,.008,.40*float(1-soak[k]/1.4)))
def cover(t):
    """73.616-79.47. The whole rose comes down on the lake as petals and lies down over the house in the water, until its last lamp is covered."""
    import lake
    s=lake.now(t,0.,0.,.45);bed.grow(s,0.);acting.film(s,t,DOWNTO,dof=.0006,lens=.0006);out=_S(77.0,79.0,t);s.mirage=1.-out;s.ghost=1.-out;s.key=tuple(mix(V(.98,.94,.96),V(.60,.76,1.),_S(77.6,79.4,t)));s.light=mix(V(-.55,.72,-.25),V(-.40,.82,.42),_S(77.6,79.4,t));s.ex*=mix(1.10,1.,out);s.power=mix(1.,.72,_S(77.6,79.4,t))
    for g in getattr(s,'under',None) or []:g[:,3]*=1.-out
    P_,H_,h_=verse.CANE;cane.draw(s,P_+V(-.02,0,-.35),H_+V(.02,.03,-.42),h_,bright=.55);s.murk=(60.,150.,.25);blanket(s,t);return s
# ------------------------------------------------------------------------------------------ 79.47 - 97.03   what is left burning, and those who dance round it
LAMP=V(0.,.004,0.)
def lamp(s,t,P,flame,R=.118,sway=0.):
    """A rose lamp like those of the prelude: a cup of red petals round one flame."""
    n=13;a=np.arange(n)*2.39996+.25*sway;q=np.arange(n)/(n-1.);R_=np.stack([np.cos(a),0*a,np.sin(a)],1);up=mix(1.15,.42,q)[:,None];r=R*mix(.34,.80,q)
    flora_=s.petals(P+R_*r[:,None]+V(0,1,0)*(R*mix(.46,.26,q))[:,None],1.,R*mix(.60,.86,q),7401,rpy=flora.face(-R_*up+V(0,.72,0),R_*.62+V(0,1,0)*up),bright=.42+.95*flame*mix(1.,.62,q),spread=.03,metal=.2,close=True);flora_[:,10]=.62
    h=R*(.55+.55*flame)*(1+.07*sin(17*t)+.05*sin(29.*t));c=P+V(.010*sin(7.3*t),R*.52,0.)
    if flame>.01:
        v=np.linspace(0,1,14);s.trails.append((c+np.column_stack([.012*np.sin(9*t-3*v)*v,h*v,.010*np.cos(8*t-3*v)*v]),2,.050*flame**.5,1.7*flame))
        if getattr(s,'fog',None) is None:s.fog=[]
        s.fog.append(np.array([[*(c+V(0,h*.45,0)),R*2.1,2.,.62*flame],[*(c+V(0,h*.3,0)),R*5.6,2.,.24*flame]]))
    return c
def dance(t,c):
    """The butterflies round the flame. Three circles which turn against each other like a slow waltz: a low one, a wide one, and one which climbs out of the middle and opens. With every bar all of them breathe."""
    bar=(t-DRUM0)/2.927;br=.5-.5*np.cos(tau*bar);shut=_S(92.6,95.3,t);out=max(0.,t-95.72);P=[];F=[];Z_=[];K=[]
    for k,(n,r0,y0,w0) in enumerate(((84,.62,.30,.95),(120,1.22,.62,-.66),(132,.30,.30,1.25))):
        (a,b,d,e,f,g,*_),(X,Y,Z,_)=seeds(n,7480+3*k);t_in=80.8+1.1*k+4.2*b;w=np.maximum(0.,t-t_in);come=1-np.exp(-.62*w);sg=np.sign(w0)
        if k<2:th=tau*(np.arange(n)+.6*a)/n+w0*(t-84.)+.10*np.sin(1.3*t+tau*e);r=r0*(1+.20*br*(1 if k==0 else -1))*(1+.09*X);y=y0+.19*np.sin(2*th-1.1*t)+.065*Y;climb=0*a;vy=.30*np.cos(2*th-1.1*t)
        else:
            u=(a+.085*(t-80.))%1.;th=tau*(np.floor(3*b)/3.+1.35*u)+w0*.55*(t-84.)+.16*X;r=.24+(1.00+.30*br)*u**1.7+.05*Y;y=.34+1.45*u+.05*Z;vy=.75+0*a
        r=r*(1-.52*shut);y=mix(y,.26+.72*(y-.26),shut);r=r+(1-come)*(5.6+2.*d);y=y+(1-come)*(1.2+1.6*g)
        Q=c+np.stack([r*np.cos(th),y+.030*np.sin(5.*t+tau*f),.86*r*np.sin(th)],1);H=np.stack([-np.sin(th)*sg,vy*.6,.86*np.cos(th)*sg],1)-((1-come)*.9)[:,None]*np.stack([np.cos(th),0*a+.2,np.sin(th)],1)
        if out>0:q=1-np.exp(-1.1*out);Q=Q+np.stack([(.9*np.cos(th)+.5*X)*out*(.5+q),(.55+.6*d)*out+.35*out*out,(.5*np.sin(th)-1.3)*out],1);H=H*(1-q)+q*V(0,.8,-1.)
        z=(.052+.026*d)*S(0.,.25,w)*(S(0.,.06,u)*S(1.,.86,u) if k==2 else 1.);P.append(Q);F.append(H);Z_.append(z);K.append(np.exp(-np.linalg.norm(Q-c,axis=1)/.9))
    return np.concatenate(P),np.concatenate(F),np.concatenate(Z_),np.concatenate(K)
DRUM0=83.35
def vigil(t):
    """79.47-97.03. The rain takes the petals down; one of them has kept a flame. Blue butterflies come out of the dark and dance round it until the day. Its last spark draws the first line of the staff."""
    u=t-87.17;pale=_S(90.2,95.4,t);s=verse.base(t,1.);s.sprays=[];s.house=0.;s.solid=True;s.mirage=0.;s.aurora=.30*_S(83.,86.,t)+.55*_S(91.,94.5,t);s.dust=.05;s.rain=.80*_S(79.6,81.8,t)*(1-_S(91.6,94.6,t));s.city=0.;s.eclipse=0.;s.galaxy=.25+.6*_S(90.,92.5,t)-.55*pale
    s.sky=tuple(mix((.0012,.004,.011),(.010,.020,.052),pale));s.horizon=tuple(mix((.004,.012,.024),(.070,.090,.100),pale));tones.tone(s,'rain','teal',pale);s.murk=tuple(mix(V(60.,150.,.25),V(9.,60.,.25),_S(79.5,82.,t)));s.velvet=.45;acting.film(s,t,DOWNTO,dof=mix(.0006,.0032,_S(80.5,84.,t)),lens=mix(.0006,.0024,_S(80.5,84.,t)))
    if t<83.6:blanket(s,t)
    if t<82.4:                                                               # it is still the same night as over the petals
        import lake
        q0=lake.now(t,0.,0.,.45);m_=_S(79.47,82.3,t);s.mood=tuple(mix(np.array(q0.mood),np.array(s.mood),m_));s.sky=tuple(mix(np.array(q0.sky),np.array(s.sky),m_));s.horizon=tuple(mix(np.array(q0.horizon),np.array(s.horizon),m_));s.galaxy=mix(q0.galaxy,s.galaxy,m_)
    burn=(.86+.10*sin(2.1*t)*sin(.7*t))*mix(1.,.40,_S(91.5,95.6,t));out=_S(95.98,95.72,t);flame=max(0.,burn*out)*_S(78.8,80.6,t);P=LAMP+V(.015*sin(.6*t),.006*sin(1.6*t),.012*cos(.5*t))
    c=lamp(s,t,P,flame,sway=.10*sin(.4*t));s.key=tuple(mix((.60,.76,1.),(1.,.62,.30),flame*.85*_S(79.5,82.5,t)));s.light=mix(V(-.40,.82,.42),V(-.10,.30,1.),.0);s.power=.62+.42*flame+.25*pale
    # the branch of the day before bends over it; the light runs out on the water, and every drop near it strikes gold
    P_,H_,h_=verse.CANE;cane.draw(s,P_+V(-.02,0,-.35),H_+V(.02,.03,-.42),h_,bright=.55+.35*flame)
    n=2400;(a,b,*_),_r=seeds(n,7445);r_=.22+6.*a**1.6;th=tau*b;G=np.stack([r_*np.cos(th),0*a,.75*r_*np.sin(th)],1);tones.glitter(s,t,G,1.05*flame*np.exp(-r_/1.25)*_S(80.,82.,t),7446)
    q=np.arange(int((t-80.2)/.37)-14,int((t-80.2)/.37)+1);q=q[q>=0]
    for k in q:
        x=t-80.2-.37*k-.2*((k*.618)%1.);rr=.30+1.15*((k*.7548)%1.);th=tau*((k*.5698)%1.)
        if x>0:tones.filigree(s,t,(rr*cos(th),0.,.7*rr*sin(th)),[2.2*x],7447+int(k)%97,.75*flame*np.exp(-.7*rr)*s.rain/.8+.0,.42,.0030)
    m=64;(a,b,c_,d,e,f,*_),(X,Y,Z,_)=seeds(m,7484);sp=2.6+1.6*d;x=((a*9.-sp*t*.55)%9.)-4.5;yy=.10+1.5*b**1.6+.16*np.sin(1.7*t+tau*e);z=-2.4+3.4*c_;s.petals(np.stack([x,yy,z],1),1,(.026+.020*f)*S(4.5,3.2,np.abs(x))*_S(81.,83.6,t)*(1-_S(90.,93.,t))*.8*S(.5,1.1,np.linalg.norm(np.stack([x,yy,z],1)-s.eye,axis=1)),7485,spin=2.6,bright=.85,metal=.2,close=True)
    # what flies at night comes to the light, and dances
    eighth.rose_of_light(s,t,c,flame,max(0.,t-95.9))
    # rain: rings on the water all round, none under the hands; drops break on the back of the upper hand
    wet=s.rain/.80
    if wet>.02:
        n=90;(a,b,c_,d,e,f,*_),_r=seeds(n,7420);per=.8+.8*d;age=((t/per+c_)%1.)*per;life=np.floor(t/per+c_);x=(np.mod(a+.618*life,1.)-.5)*(2.4+5.*b);z=1.4-6.2*b**1.3;A=np.linspace(0,tau,40);ok=np.hypot(x,z)>.20
        for k in np.flatnonzero(ok&(age<.75)&(np.arange(n)<n*wet)):
            r=.02+.20*age[k]**.8;s.trails.append((np.stack([x[k]+r*np.cos(A),0*A+.010,z[k]+r*np.sin(A)],1),0,.0055,.42*(1-age[k]/.75)*float(S(0.,.05,age[k]))))
    # the last spark: up from the wick, then away to both sides as one golden line
    if t>95.72:
        w=t-95.72;y=c[1]+.05+.62*(1-np.exp(-1.5*w));x=.05*sin(3.*w)*np.exp(-w);G=V(x,y,0.);k=_S(95.72,95.9,t);s.fog.append(np.array([[*G,.050,2.,.95*k],[*G,.17,2.,.30*k]]))
        r=_S(96.25,97.03,t)**1.6;v=np.linspace(-1,1,90)
        if r>.004:s.trails.append((np.column_stack([x+v*5.2*r,y+.010*np.sin(9*v+8*t)*(1-r),0*v-1.2*np.abs(v)*r]),2,.016,1.15))
        n=26;(a,b,c_,d,e,f,*_),(X,Y,Z,_)=seeds(n,7440);q=np.maximum(0.,w-.3*a);s.petals(c+np.stack([.05*X+.10*X*q,.05+(.18+.22*b)*q,.05*Z+.10*Z*q],1),8,.006*S(0.,.1,q)*S(1.1,.4,q),7441,bright=3.,close=True)
    return s
# ------------------------------------------------------------------------------------------ 143.863 - 152.645   the lamps are sent away
DARK=154.74                                                                  # 'one small drop of rain'
def adrift(t):
    """How long the lamp has been on its way, how far it is, and where."""
    push=min(max(0.,t-146.55),6.6);go=lambda w:.62*(w-(1-np.exp(-1.1*w))/1.1)+.10*(1-np.exp(-2.5*w));dz=min(go(push),2.95+.25*(1-np.exp(-max(0.,go(push)-2.95)*4)));sway=.10*sin(.8*push)*_S(0.,2.,push);return push,dz,V(sway,.006+.005*sin(1.7*t),.62-dz)
def fan_(s,t,P,dz,flame):
    # the fan: the water keeps the lines of its way
    if dz>.05:
        for i in range(-9,10):
            if i==0:continue
            m=26;v=np.linspace(0,1,m);l=min(dz,2.2+.0*i)*(1-.03*abs(i));x=P[0]+(i/9.)*(.05+.62*v**.86*l)+.012*np.sin(7*v*l+2.2*t+i);z=P[2]+.06+v*l;q=.62*flame*(1-_S(152.6,156.6,t))*(.40+.60*abs(sin(1.9*i+.7*t)))
            for a_ in range(5):
                k=slice(a_*5,a_*5+6);s.trails.append((np.stack([x[k],0*x[k]+.012,z[k]],1),2,.0036+.0010*a_,q*(1-.19*a_)))
    n=2600;(a,b,*_),_r=seeds(n,7512);r_=.2+7.*a**1.6;th=tau*b;G=np.stack([P[0]+r_*np.cos(th),0*a,P[2]+r_*np.sin(th)],1);tones.glitter(s,t,G,1.0*flame*np.exp(-r_/1.5)*(1-_S(153.,156.5,t)),7513,size=mix(.020,.012,_S(148.,152.5,t)))
def drops_(s,t,P):
    if s.rain>.02:
        q=np.arange(int((t-150.)/.21)-16,int((t-150.)/.21)+1);q=q[q>=0]
        for k in q:
            x_=t-150.-.21*k-.15*((k*.618)%1.);rr=.10+1.7*((k*.7548)%1.)**1.4;th=tau*((k*.5698)%1.);C=(P[0]+rr*cos(th),0.,P[2]+rr*sin(th))
            if x_>0:tones.filigree(s,t,C,[2.0*x_],7520+int(k)%97,.9*np.exp(-.8*rr)*s.rain/.8,.36,.0026)
            if 0<x_<.35 and rr<.8:s.sprays.append((V(*C)+V(0,.01,0),.010,.40,float(x_),7430.+k%50))
def farewell(t):
    """143.863-158.50. Two hands give one lamp to the lake. There is no other light. It draws a fan of gold behind it, the rain finds it, and one single drop puts it out."""
    s=verse.base(t,1.);s.house=0.;s.solid=True;s.mirage=0.;tones.tone(s,'deep');s.aurora=1.0*_S(143.9,146.5,t)*(1-.75*_S(150.5,156.,t));s.dust=.04;s.city=0.;s.eclipse=0.;s.galaxy=.75*(1-.8*_S(150.,155.,t));s.velvet=.45;s.murk=(16.,90.,.25);s.light=V(-.30,.80,.50);s.fog=[];s.sprays=[]
    s.rain=.80*_S(149.9,152.0,t);sink=0.;gone=max(0.,t-DARK)
    push,dz,P=adrift(t);wet=_S(150.5,155.,t);flame=(.95+.05*sin(3.1*t)-.38*wet*(.6+.4*sin(7.3*t)*sin(2.9*t)))*_S(143.5,144.0,t)*(1.+.35*_S(153.6,154.4,t))*(_S(DARK+.10,DARK-.02,t));lamp(s,t,P,flame,sway=.2*push+.5*sink)
    if s.fog:s.fog[-1][:,5]*=mix(1.,.52,_S(148.5,152.5,t))                      # the nearer we come the quieter its glow
    s.key=tuple(mix((.55,.90,.86),(1.,.66,.34),.55*flame));s.power=.72+.30*flame
    # the hands stay behind it: they only push, with the finger ends, and stay open
    away=_S(146.2,147.6,t);fol=min(dz,.20)
    for g in (-1,1):
        h=Pose(V(g*(.215+.050*away),.105+.03*sin(.9*t+g)-.018*(1-away),.905-.9*fol+.10*away),V(-g*(.40-.10*away),-.05,-.90),V(g*.24,.95,.05),1.0,[(.10+.02*sin(1.3*t+i)+.05*i*(1-away),.20,.13) for i in range(4)],[(-.085,-.070,-.035),(-.130,-.006,-.050),(-.142,.052,-.066)],right=g>0,spread=.7+.3*away,key=2000 if g<0 else 2100,arm=V(g*.42,.16,.88))
        acting.draw(s,acting.move(h,breathe(t,g,.004)),t,2000 if g<0 else 2100,1.,wind=V(g*.4,.05,.4),warm=flame*np.exp(-.9*dz),lamp=P+V(0,.12,0));acting.weave(s,t,7550+40*(g>0),born=(143.75,145.6,('wind',float(g))),dies=(147.5,149.5,('sink',1.7)),quick=.75)
    fan_(s,t,P,dz,flame)
    # red petals lie on the dark water; one sees them only while the light goes by
    m=520;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,7516);Q=np.stack([(a-.5)*9.+.05*np.sin(.5*t+tau*c),.005+.012*c,1.6-7.6*b],1);near=np.exp(-np.hypot(Q[:,0]-P[0],Q[:,2]-P[2])/.85);s.petals(Q,1,(.034+.034*d)*S(.10,.22,np.hypot(Q[:,0]-P[0],Q[:,2]-P[2])),7517,rpy=(tau*e+.05*t,1.44-.28*f,tau*f),bright=.16+1.15*near*flame,spread=.06,metal=.2,close=True)[:,10]=.75
    drops_(s,t,P)
    for d in (0.,.35):s.ring(0.,.62,t-146.50-d,.7)
    # the drop: a thread of light from very high, straight into the flame
    v=(t-(DARK-.62))/.62
    if 0<v<1.02:y1=9.*(1-v*v)+.08;s.trails.append((np.stack([np.full(8,P[0]),y1+np.linspace(0,.55,8),np.full(8,P[2])],1),0,.0055,1.6))
    if gone>0:
        for d in (0.,.16,.40,.75):s.ring(P[0],P[2],gone-d,1.3-.3*d)
        tones.filigree(s,t,(P[0],0.,P[2]),[1.5*gone],7431,.9*np.exp(-1.2*gone),1.3);s.sprays.append((V(P[0],.05,P[2]),.030,.75,gone,7437.)) if gone<.7 else None
        v=np.linspace(0,1,9);o=min(gone,1.6);s.fog.append(np.column_stack([P[0]+.05*np.sin(3*o+5*v),.12+.55*o*v,P[2]+.04*np.cos(3*o+4*v),.030+.07*o*v,.9+0*v,.16*(1-v)*np.exp(-.9*gone)]))
    s.ex*=1-.965*_S(DARK-.02,DARK+.42,t)
    acting.film(s,t,((143.863,.62,.70,2.15,.0,.20,.52,42.),(145.6,.40,.56,1.95,.0,.16,.36,42.),(147.4,.22,.48,1.72,-.02,.13,-.35,43.),(149.4,-.42,.44,.95,.02,.10,-.95,43.),(151.2,-.72,.36,-.60,.05,.11,-1.96,42.),(153.0,-.20,.34,-1.10,.05,.10,-2.50,38.),(154.74,.16,.31,-1.52,.04,.10,-2.64,34.)),dof=.0026,lens=.0022);return s
# ------------------------------------------------------------------------------------------ 155.40 - 178.27   the night, and one star
STAR0,STAR1=161.35,163.75
ARRIVE=((154.74,.16,.31,-1.52,.04,.10,-2.64,34.),(155.9,.24,.40,-1.38,.05,.05,-2.75,37.),(157.1,1.15,.62,-.10,.20,.45,-3.6,44.),(158.5,1.95,.85,6.2,.95,1.25,-4.2,50.),(160.1,4.3,1.05,18.8,2.9,3.2,.5,53.),(161.5,6.3,1.30,28.6,4.3,4.4,11.0,52.),(163.9,6.7,2.10,30.5,2.9,1.2,14.5,48.),(167.28,4.8,3.0,22.0,.7,-.1,9.5,46.),(170.2,3.2,2.5,13.8,.0,.1,3.2,46.),(173.4,1.75,1.75,6.6,-.32,-.05,.2,44.),(176.0,.85,1.40,4.10,-.36,-.10,.45,43.),(178.27,.55,1.30,3.60,-.34,-.14,.60,43.))
def night_sky(s,t):
    """No light is left, and one begins to see: the whole sky, and the whole sky again in the lake."""
    see=_S(155.45,158.8,t);tones.tone(s,'deep');s.light=V(-.46,.70,.44);s.galaxy=mix(.55,1.9*see,1-_S(165.,170.,t)) if t<170. else .55;s.aurora=.85*_S(163.2,169.5,t);s.ex*=.05+.95*_S(155.40,157.6,t);s.velvet=.45;s.key=(.62,.92,.84);s.mood=(*s.mood[:3],mix(.55,s.mood[3],_S(163.,168.,t)));firmament(s,t,_S(155.7,159.4,t)*_S(168.5,164.8,t))
def firmament(s,t,k):
    """Stars one could count, and a river of them across the sky; the still lake has them all a second time."""
    if k<.01:return
    n=4200;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,8040);az=-2.0+4.0*a;el=.035+1.10*b**1.25;D=np.stack([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)],1)
    river=c<.60;u=-1.35+2.7*a;ax_=unit(V(.52,.50,-.69))[0];q0=unit(V(-.62,.16,-.77))[0];q1=unit(q0-ax_*(q0@ax_)*0)[0];side=unit(np.cross(q1,ax_))[0];R=np.cos(u)[:,None]*unit(q1+ax_)[0]+np.sin(u)[:,None]*unit(ax_-q1)[0]+side*(.085*X*(1+.5*np.sin(3*u)))[:,None];D=np.where(river[:,None],unit(R),D);up=D[:,1]>.03
    mag=np.where(river,.10+.13*e**4,.12+.24*e**8);tw=.72+.28*np.sin((1.6+3.2*d)*t+tau*f);P=np.asarray(s.eye,float)*(1,0,1)+D*76.;face=np.arctan2(-D[:,0],-D[:,2]);s.petals(P,np.where(f<.80,2.,np.where(f<.92,8.,0.)),mag*tw*k*up*S(.03,.12,D[:,1]),8041,rpy=(face,-np.arcsin(np.clip(D[:,1],-1,1)),tau*f),bright=(1.9+2.6*e**6)*tw,spread=.04,metal=.05,close=True)
def star(s,t):
    """It falls from the top of the sky into the far end of the lake."""
    v=(t-STAR0)/(STAR1-STAR0)
    if 0<v<1.35:
        A_,B_=V(15.,21.,-6.),V(1.6,.03,17.5);f=lambda x:mix(A_,B_,np.clip(x,0,1)[:,None]**1.7)+np.stack([0*x,2.2*np.sin(pi*np.clip(x,0,1)),0*x],1)
        for k,(l,w_,b_) in enumerate(((.05,.060,3.2),(.16,.040,1.6),(.34,.020,.75))):
            x=np.linspace(max(0.,v-l),min(v,1.),22)
            if v-l<1.:s.trails.append((f(x),2,w_*S(1.35,1.,v),b_*float(S(0.,.08,v)*S(1.3,1.,v))))
        if v<1.:H=f(np.array([v]))[0];z_=_S(.55,.0,v);s.fog.append(np.array([[*H,.30+.42*z_,2.,.95],[*H,1.2+1.0*z_,2.,.30]]));n=90;(a,b,c,d,*_),(X,Y,Z,_)=seeds(n,8020);x=v-.40*a;Q=f(np.maximum(x,0))+np.stack([X,Y,Z],1)*(.03+.30*a)[:,None];s.petals(Q,8,.030*(1-a)*(x>0),8021,spin=4.,bright=4.6*(1-.6*a),spread=.1,close=True)
    w=t-STAR1
    if 0<w<6.:
        for d in (0.,.3,.7,1.3):s.ring(1.6,17.5,w-d,2.6-.5*d)
        tones.filigree(s,t,(1.6,0.,17.5),[.8*w,.8*(w-.5),.8*(w-1.1)],8025,1.3,2.6,.014);s.fog.append(np.array([[1.6,.06,17.5,1.1+1.4*min(w,1.),2.,.75*np.exp(-1.5*w)]]));n=70;(a,b,c,d,*_),(X,Y,Z,_)=seeds(n,8027);th=tau*a;vy=1.1+1.7*b;y=vy*w-1.9*w*w;s.petals(np.stack([1.6+np.cos(th)*(.2+.8*c)*w,np.maximum(y,0.),17.5+np.sin(th)*(.2+.8*c)*w],1),8,.024*(.5+d)*(y>0),8028,spin=3.,bright=4.,spread=.1,close=True)
def drifting(s,t):
    """Red petals lie among the stars."""
    n=620;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,8030);x=8.-15.*a+.10*np.sin(.4*t+tau*c);z=47.-34.*b;Q=np.stack([x,.006+.012*c,z],1);far=np.linalg.norm(Q-np.asarray(s.eye,float),axis=1);k=_S(155.6,157.6,t)*_S(171.,167.,t);s.petals(Q,1,(.050+.045*d)*(1+.03*far)*S(.5,1.2,far)*k,8031,rpy=(tau*e+.04*t,1.44-.28*f,tau*f),bright=.62,spread=.06,metal=.2,close=True)[:,10]=.75
def wish(t):
    """154.74-167.28, one take. The drop puts the lamp out and rings over the lake; inside the ring the water is full of stars. He goes back over them, the sky lights up as well, and the brightest star, which was the flame, comes down."""
    import lake
    s=lake.now(t,0.,0.,.55);s.under=[];s.fog=[];s.sprays=[];acting.film(s,t,ARRIVE,dof=mix(.0026,.0008,_S(155.5,158.,t)),lens=mix(.0022,.0010,_S(155.5,158.,t)));old=_S(157.6,154.74,t);w=t-DARK;push,dz,L_=adrift(t);C=L_*V(1,0,1)
    tones.tone(s,'deep');s.light=mix(V(-.46,.70,.44),V(-.30,.80,.50),old);s.power=mix(1.,.72,old);s.galaxy=mix(.55,1.9,_S(156.8,160.2,t))*(1-.60*old)*(1.+0*t) if t<165. else mix(.55,1.9,1-_S(165.,170.,t));s.aurora=.30*old+.85*_S(163.2,169.5,t);s.velvet=.45;s.key=tuple(mix((.62,.92,.84),(.55,.90,.86),old));s.mood=(*s.mood[:3],mix(.90,mix(.55,.90,_S(163.,168.,t)),1-old));s.ex*=1-.34*_S(0.,.35,w)*_S(158.4,155.6,t);s.rain=.80*_S(156.0,154.74,t)
    eighth.stars(s,t,DARK,C,_S(168.5,164.8,t));eighth.wave(s,t,DARK,C);eighth.spark(s,t,STAR0+.05);star(s,t);drifting(s,t)
    if t<164.:                                                               # the lamp which has gone out, and the petals round it: the ring gives them light of another kind
        fl_=_S(DARK+.16,DARK-.02,t);lamp(s,t,L_,1.10*fl_,sway=.2*push);(s.fog[-1].__setitem__((slice(None),5),s.fog[-1][:,5]*.52) if fl_>.01 else None);s.key=tuple(mix(np.array(s.key),(1.,.66,.34),.55*fl_));s.power+=.32*fl_;fan_(s,t,L_,dz,1.10*_S(DARK+.85,DARK-.05,t)) if w<.9 else None;drops_(s,t,L_);R=eighth.ring_r(t,DARK);m=520;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,7516);Q=np.stack([(a-.5)*9.+.05*np.sin(.5*t+tau*c),.005+.012*c,1.6-7.6*b],1);r=np.hypot(Q[:,0]-C[0],Q[:,2]-C[2]);on=S(.1,-.6,r-R);s.petals(Q,1,(.034+.034*d)*S(.10,.22,r)*S(.3,.8,np.linalg.norm(Q-s.eye,axis=1)),7517,rpy=(tau*e+.05*t,1.44-.28*f,tau*f),bright=.16+.62*on+.9*np.exp(-((r-R)/.4)**2)*np.exp(-.4*w),spread=.06,metal=.2,close=True)[:,10]=.75
        for d in (0.,.16,.40,.75):s.ring(C[0],C[2],w-d,1.3-.3*d)
        if w<.7:s.sprays.append((V(C[0],.05,C[2]),.030,.75,w,7437.))
    if t>STAR1:ruin(s,t)
    else:s.ghost=0.;s.house=0.;s.solid=True;s.mirage=.031+.55*_S(154.9,156.2,t)*_S(163.6,161.,t)
    cane.draw(s,*verse.CANE,bright=.90);dry(s,t);s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------------------------------------ 167.28 - 189.76   above the water nothing; in the water everything
def water_house(s,warm,core=(0.,1.5,20.)):
    """The house in the reflection only, lit as far as warm metres from core; its roses open with the light."""
    import types
    s.mirage=1.;s.solid=True;s.house=warm;s.core=core
    if getattr(s,'under',None) is None:s.under=[]
    q=types.SimpleNamespace(eye=np.asarray(s.eye,float)*(1,-1,1),at=np.asarray(s.at,float)*(1,-1,1),fov=min(110.,s.fov+14.),t=s.t,groups=[[],[]]);bed._grow(q,verse.reached(s),0.,1.);s.under+=q.groups[0]
def ember(t):
    """The light of the star under the water: along the drowned house, from its far end to the branch."""
    u=np.clip((t-STAR1)/(172.2-STAR1),0,1);u=u*u*(3-2*u)*.6+.4*u;return mix(V(1.6,.35,17.5),H0+V(-.02,-.09,.05),u)+V(1.05*sin(7.5*u)*sin(pi*u),.55*sin(4.6*u)*sin(pi*u),0.)
@lru_cache(None)
def _passes():
    T=np.linspace(STAR1,172.2,120);return T,np.array([ember(x) for x in T])
def ruin(s,t,k=1.):
    """The house of that summer in the water. It is dark; where the light goes by the roses catch it, one after another, and stay red."""
    water_house(s,60.);s.house=0.;come=_S(STAR1,STAR1+2.2,t);s.mirage=.031+.969*_S(STAR1,STAR1+3.0,t);s.ghost=.62*k*come
    if t<186.8:s.key=(.62,.92,.84)
    T,E=_passes()
    for g in s.under:
        G_=np.round(g[:,[0,1,2,8]].astype(float),3);u=np.mod(np.sin(G_[:,:3]@np.array([127.1,311.7,74.7]))*43758.5453,1.);zi=np.interp(-(g[:,2]+1.4*(u-.5)),-E[:,2],T);tp=np.where(g[:,2]>E[0,2],STAR1+.10*(g[:,2]-E[0,2]),zi)+.12*np.abs(g[:,0]-.5)+.5*u;x=t-tp;on=S(0.,.9,x);flash=np.exp(-np.maximum(0.,x-.3)/.7)*S(0.,.3,x);calm=1-.42*_S(176.,181.,t)
        red=(g[:,7]==1.);g[:,7]=np.where(red,1.,5.);g[:,3]*=np.where(u<.16,0.,1.)*k*come*(.62+.38*on+.12*flash);g[:,9]*=np.where(red,.10+(.72*calm)*on+1.7*flash,.10+.34*on*calm+.5*flash)
    if STAR1<t<173.4:
        n=54;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7995);lag=.55*a*b;q_=_S(STAR1,STAR1+.6,t)*_S(173.3,172.3,t);Q=np.array([ember(max(STAR1,t-x)) for x in lag])+np.stack([X,Y,Z],1)*(.03+.42*a**1.2)[:,None];q=Shot(t);q.petals(Q,8,(.060*(1-a)**2+.012)*q_,7996,spin=3.,bright=5.*(1-.6*a),spread=.1,close=True);s.under+=q.groups[0]
def below(s,H,open_,t,broken=0.,bright=1.55):
    """The rose which is not there: it hangs from the same calyx, but only in the water. broken: the picture has been touched."""
    n0=len(s.groups[0]);g=s.rose(H+V(-.02,-.09,.05),1,.10+.36*open_,unit(V(-.10,-.42,.90))[0],turn=.5+.05*sin(.5*t),key=81,n=340,openness=.12+.88*open_,bright=bright)
    if broken>0:
        import corolla
        g=s.groups[0][-1];q=corolla.rows(g);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(len(g),7600);w=np.maximum(0.,broken-.55*(1-q)-.25*a);k=1-np.exp(-1.5*w);g[:,:3]+=np.stack([.85*X*k+.25*w*(b-.5),.30*Y*k+.20*w*(c-.4),.75*Z*k],1);g[:,4]+=w*(b-.5)*1.6;g[:,5]+=w*(c-.5)*1.4;g[:,3]*=S(2.6,.9,w)*(1-.35*k);g[:,9]*=1-.5*k
    s.under+=[np.asarray(g) for g in s.groups[0][n0:]];del s.groups[0][n0:]
@lru_cache(None)
def _streak():
    n=2200;(a,b,*_),_r=seeds(n,7991);r_=.5+26.*a**1.5;return np.stack([-.4+.18*r_+(b-.5)*(1.+.34*r_),0*a,-.2+r_*.95],1)
def recall(t):
    """167.28-178.27. The branch stands bare in the empty lake. In the water the lamps come on one by one, and on the branch in the water the rose opens."""
    import lake
    s=lake.now(t,0.,0.,.55);s.under=[];s.fog=[];s.sprays=[];acting.film(s,t,ARRIVE,dof=mix(.0008,.0016,_S(168.,176.,t)),lens=mix(.0010,.0018,_S(168.,176.,t)));night_sky(s,t);star(s,t);drifting(s,t)
    ruin(s,t);tones.glitter(s,t,_streak(),.8*_S(170.,173.,t),7990);cane.draw(s,*verse.CANE,bright=.90);dry(s,t);below(s,H0,_S(171.6,175.6,t),t);s.murk=(0.,1.,0.);return s
TOUCH=182.35
BLOOM,DRUM=187.75,190.70                                                      # the music climbs step by step; the drums come back
SWAY=((178.27,.55,1.30,3.60,-.34,-.14,.60,43.),(180.4,.42,1.14,3.10,-.28,-.18,.70,42.),(182.6,.32,1.02,2.80,-.24,-.20,.78,41.),(185.4,.36,1.12,3.10,-.28,-.08,.55,42.),(187.9,.70,.98,3.45,-.38,.55,.12,43.),(190.3,.95,1.42,3.05,-.45,1.28,.22,42.),(193.0,.45,1.74,2.35,-.43,1.54,.42,41.),(196.2,-1.05,1.92,2.45,-.43,1.60,.45,41.),(199.2,-1.40,2.36,3.05,-.43,2.17,.42,42.),(202.4,-.35,2.42,3.70,-.44,2.50,.36,43.),(205.4,1.25,2.45,3.60,-.46,2.46,.25,43.),(208.6,2.00,3.60,3.10,-.47,2.50,.20,43.),(211.4,.85,3.65,3.60,-.47,2.47,.20,43.),(213.6,-.05,2.65,4.65,-.47,2.38,.05,45.),(216.4,.10,1.5,5.7,-.48,2.05,-.5,49.),(219.6,-.05,1.02,4.90,-.40,1.20,-.1,46.),(223.4,.40,.98,4.05,-.12,.86,.05,44.),(227.6,.72,1.12,3.95,-.08,1.05,.0,44.))
def dusk(s,t):
    """The sky of the last chorus. It opens while the music climbs."""
    q=_S(186.8,190.2,t);tones.tone(s,'deep','violet',q);s.key=tuple(mix(V(.62,.92,.84),V(.90,.86,.96),q));s.light=mix(V(-.46,.70,.44),V(-.46,.62,.62),q);s.galaxy=mix(.55,.70,q);s.sun=V(-.06,.33,-1.);s.velvet=.45;s.eclipse=.95*_S(188.6,192.6,t);s.city=.40*_S(188.6,192.,t);s.aurora=.8*_S(167.3,171.,t)*_S(187.2,184.,t)*.85/.8+1.05*_S(187.8,191.6,t)
def lamps(s,t):
    """The lamps which went down to the bed come up again, ring after ring outwards, one ring for every step of the music; from above they are a rose."""
    F,K=garden();(a,b,c,*_),_r=seeds(len(F),8510);on=BLOOM+.05+(DRUM-BLOOM)*np.minimum(K,8.)/8.*.98+.35*np.maximum(0.,K-8.)+.10*a;off=213.6+4.6*(1-np.clip(K/9.5,0,1))+.8*b
    beat=(t-DRUM)/.73175;glow=0.
    if 0<beat<31:x=2.05*(beat%4.)-1.;glow=np.exp(-((K-x*1.45)/1.0)**2)*float(S(0.,1.,beat))            # and with every bar one slow wave of light goes out through it
    stage=1-.45*_S(193.6,197.5,t);lit=S(0.,.55,t-on)*S(.5,0.,t-off)*(.80+.55*glow+1.0*np.exp(-np.maximum(0.,t-on)/.55))*stage      # the golden rose has the stage first, then the red one
    lampfield(s,t,F,lit,8511,up=S(-.45,.55,t-on))
def reach(t):
    """178.27-189.76. He bends down to it. One finger touches the water, the picture breaks, and the lamps go out."""
    import lake
    s=lake.now(t,0.,0.,.55);s.under=[];s.fog=[];s.sprays=[]
    if t>186.8:dusk(s,t)
    else:tones.tone(s,'deep');s.aurora=.85*_S(167.3,171.,t)*_S(187.2,184.,t);s.light=V(-.46,.70,.44);s.galaxy=.55;s.velvet=.45
    acting.film(s,t,SWAY,dof=mix(.0022,.0044,_S(186.,189.7,t)),lens=mix(.002,.0034,_S(186.,189.7,t)))
    w=max(0.,t-TOUCH);ruin(s,t);tones.glitter(s,t,_streak(),.8*_S(186.5,183.,t),7990);cane.draw(s,*verse.CANE,bright=.90);dry(s,t);below(s,H0,1.,t,.75*w);s.ghost=.62*_S(188.0,184.2,t);s.mirage=1.-_S(187.6,189.7,t)
    for g in s.under:g[:,3]*=s.ghost/.62
    eighth.carry(s,t)
    # one hand, palm down, the first finger longest; it hesitates above the surface
    d=_S(178.4,181.2,t);last=_S(181.5,TOUCH,t);up=_S(184.6,188.2,t);F=V(-.62,-.62-.10*last,-.30);O=mix(V(1.02,1.22,1.80),V(.215,.262,1.500),d)+V(-.030*last+.42*up,-.058*last+.34*up,-.015*last+.25*up);curl=.35*_S(TOUCH+.25,185.4,t)
    q=[(.10+.30*curl,.16+.40*curl,.10+.25*curl)]+[(.34+.05*i+.2*curl+.02*sin(1.3*t+i),.52+.06*i+.15*curl,.30) for i in range(3)]
    h=Pose(O,F,V(-.30,.80,-.42),1.02,q,[(-.080,-.070,-.045),(-.108,-.006,-.076),(-.098,.050,-.104)],right=True,spread=.55,key=2000,arm=V(.66,.66,.34));acting.draw(s,acting.move(h,breathe(t,0.,.004*(1-last))),t,2000,1.,wind=V(.5,.5,.3));acting.weave(s,t,7650,born=(178.6,180.7,('wind',1.)),dies=(185.6,188.6,('up',V(.55,.55,-.35))),quick=.8)
    T=h['J'][0][-1]
    for j,(a,b) in enumerate(((0.,1.2),(.22,.9),(.55,.7),(1.4,.6),(2.3,.45))):s.ring(T[0],T[2],w-a,b) if w>a else None
    s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------------------------------------ 189.76 - 227.6   the sky opens: out of the dark come thousands of blue butterflies, each with a red petal, and build the rose; then they take it with them
@lru_cache(None)
def grain():
    n=7400;(a,b,c,d,e,f,*_),(X,Y,Z,W)=seeds(n,7700);return n,a,b,c,d,e,f,X,Y,Z
def on_rose(g,idx,d,v):
    import grasp
    P=grasp.surface(g,idx,d,v);A=grasp.surface(g,idx,np.clip(d+.03,-1.2,1.2),v)-P;B=grasp.surface(g,idx,d,np.minimum(1.02,v+.03))-P;bad=~np.isfinite(P+A+B).all(1)
    if bad.any():P[bad]=np.asarray(g)[np.asarray(idx)[bad],:3];A[bad]=(1,0,0);B[bad]=(0,1,0)               # the rolled heart has no surface of its own
    return P,unit(np.cross(A,B)),unit(B)
def heart(t):return V(-.49,mix(1.42,2.42,_S(195.5,201.3,t))+.03*sin(.8*t),-.05)
def bough(t):
    """The great rose on an empty shot: where every one of its petals is at time t."""
    import corolla
    q=Shot(t);sk=_S(207.4,212.0,t);turn=.5+.10*(t-200.)*_S(200.,206.,t)+.9*_S(206.8,213.5,t);ax=unit(mix(V(.10,.20,.97),V(.05,.66,.75),sk))[0];op=.70+.20*_S(200.8,202.6,t)+.10*sk
    q.rose(heart(t),1,1.0+.07*_S(201.2,201.7,t)*_S(203.2,201.7,t),ax,turn=turn,key=81,n=340,openness=op,bright=.60);g=q.groups[0][0];w=corolla.rows(g);g[:,3]*=1+.26*sk*np.clip((w-.45)/.55,0,1)**1.3;return g,w,ax
def lampfield(s,t,F,lit,key,bright=1.,up=None):
    n=len(F);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);Q=F+np.stack([.10*np.sin(.4*t+tau*a),.004+.006*np.sin(1.3*t+tau*b),.08*np.cos(.37*t+tau*e)],1);far=np.linalg.norm(Q-s.eye,axis=1);near=S(.8,1.6,far);size=(.078+.020*d)*(1+.011*np.maximum(0,far-8.))*near;seen=S(19.,14.,far)                # so far off only the light of a lamp can be seen
    if up is not None:size=size*S(0.,.8,up);Q[:,1]-=.16*(1-up)**2;seen=seen*(up>.01)
    ix=np.flatnonzero(seen>.02)
    for q in range(5):
        th=tau*(q/5.+a[ix]);R=np.stack([np.cos(th),0*th,np.sin(th)],1);s.petals(Q[ix]+R*(size[ix]*.55)[:,None]+V(0,.55,0)*size[ix][:,None],1,size[ix]*seen[ix]*.82,key+1+q,rpy=flora.face(unit(-R*.75+V(0,.66,0)),unit(R*.66+V(0,.75,0))),bright=.24+1.10*lit[ix],spread=.08,metal=.2,close=True)
    s.petals(Q+V(0,1.0,0)*size[:,None],8,size*.50*S(0.,.2,lit),key+8,rpy=(np.arctan2(s.eye[0]-Q[:,0],s.eye[2]-Q[:,2]),.1+0*a,.12*np.sin(5*t+tau*b)),bright=(1.4+2.3*lit)*bright,spread=.1,metal=.1,close=True)
    k=lit*near>.02
    if k.any():s.fog.append(np.column_stack([Q+V(0,1.05,0)*size[:,None],size*(3.3+.02*far),2.+0*a,np.clip(.48*lit,0,1.)])[k])
@lru_cache(None)
def shoal():
    n=620;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,8500);r_=3.0+34.*a**1.5;th=pi*(1.5+1.15*(b*2-1));P=np.stack([r_*np.cos(th)*1.15,0*a,r_*np.sin(th)*.95+1.],1);ok=np.ones(n,bool)
    for k in range(1,n):q=((P[:k][ok[:k]]-P[k])**2).sum(1);ok[k]=len(q)==0 or q.min()>(.36+.012*r_[k])**2
    return P[ok]
@lru_cache(None)
def garden():
    """Every lamp of the lake: x,z and the ring it belongs to. The first ones lie along the edges of the petals of one great rose; the rest are strewn round it."""
    P=[];K=[];R_=(1.35,2.15,3.15,4.4,5.95,7.85,10.2,13.0);N_=(3,5,5,8,8,8,13,13)
    for k,(R,n) in enumerate(zip(R_,N_)):
        for j in range(n):
            u=np.linspace(-1,1,400);w=pi/n*1.42;th=tau*j/n+2.39996*k+w*u;rr=R*(.76+.30*(1-np.abs(u)**2.7)**(1/1.6)+.05*u);p=np.stack([rr*np.cos(th),rr*np.sin(th)],1)
            # a petal goes under its neighbour: only what lies outside the next one is seen
            d=(th-(tau*(j+1)/n+2.39996*k)+pi)%tau-pi;hid=np.abs(d)<w;v=np.clip(d/w,-1,1);p=p[~(hid&(rr<R*(.76+.30*(1-np.abs(v)**2.7)**(1/1.6)+.05*v)))]
            if len(p)<3:continue
            l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);st=.27+.020*R;q=np.arange(st*.5,l[-1],st);P.append(np.stack([np.interp(q,l,p[:,0]),np.interp(q,l,p[:,1])],1));K+=[k+.35*((j*.618)%1.)]*len(q)
    P=np.concatenate(P);K=np.array(K);ok=np.ones(len(P),bool)
    for i in range(1,len(P)):ok[i]=((P[:i][ok[:i]]-P[i])**2).sum(1).min()>.17**2
    P,K=P[ok],K[ok];F=np.stack([P[:,0]-.49,0*K,P[:,1]-.05],1);W=shoal();w=np.hypot(W[:,0]+.49,W[:,2]+.05);m=w>14.6;return np.concatenate([F,W[m]]),np.concatenate([K,8.+.10*(w[m]-14.6)])
def swirl(P,C,ang):
    c,s_=np.cos(ang),np.sin(ang);D=P-C;return C+np.stack([D[:,0]*c-D[:,2]*s_,D[:,1],D[:,0]*s_+D[:,2]*c],1)
@lru_cache(None)
def order():
    """When every one of the 340 petals is laid: the heart first, one by one, quicker and quicker, and the wide outer ones last, each with its own place in the music."""
    g,w,_=bough(200.);n=len(g);k=np.argsort(np.argsort(w))/(n-1.);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7801);ta=191.3+11.2*k**.86+.25*a;big=k>.72;beat=.36588;ta=np.where(big,190.70+np.round((ta-190.70)/beat)*beat+.03*b,ta);return ta,3.5+1.1*b,k,(a,b,c,d,e,f),(X,Y,Z)
def path(i,t,Q=None):
    """Where petal i is: it leaves the lake, goes up and round in one long turn, and comes home. Returns place, progress 0..1."""
    ta,fl,k,(a,b,c,d,e,f),(X,Y,Z)=order();C=heart(t);G=bough(min(t,219.))[0][i,:3] if Q is None else Q;D=G-C;rf=np.hypot(D[:,0],D[:,2]);tf=np.arctan2(D[:,2],D[:,0]);u=np.clip((t-ta[i]+fl[i])/fl[i],0,1);q=u*u*(3-2*u)*.65+.35*u*(2-u);r0=2.0+3.1*c[i]**.8;h=1-q
    r=mix(r0,rf,q)+.42*np.sin(pi*u)*(.4+d[i]);th=tf-h*(3.3+1.2*e[i]);y=mix(-.03+0*u,G[:,1],q**.85)+.62*np.sin(pi*u)**1.3*(.35+f[i]);return np.stack([C[0]+r*np.cos(th),y,C[2]+.92*r*np.sin(th)],1),u
def risen(s,t):
    """188-213. The picture in the lake was broken into petals. They come out of the water one by one, and blue butterflies take hold of them and carry them to their places, until the rose which was only in the water hangs in the air."""
    if t<187.4:return
    ta,fl,k,(a,b,c,d,e,f),(X,Y,Z)=order();n=len(ta);g,wr,ax=bough(min(t,219.));N_=n-1;C=heart(t);E=np.asarray(s.eye,float)
    # ---- small petals come up out of the lake in one long turn and weave every great petal, from its root to its rim
    P,u=path(np.arange(n),t,g[:,:3]);gone=S(.8,.0,t-(213.45+4.9*(1-wr)**.85));body=g.copy();whole=S(.10,1.55,t-ta);body[:,3]*=.97*whole*gone;lay=np.exp(-np.maximum(0.,t-ta-1.3)/.55)*(t>=ta+1.3);body[:,9]*=(1.05+.62*S(202.6,204.5,t))*(1+.55*lay);s.groups[0].append(body[(body[:,3]>.004)])
    ng=9600;(ga,gb,gc,gd,ge,gf,*_),(GX,GY,GZ,_)=seeds(ng,7700);gi=np.minimum(N_,(n*((np.arange(ng)*.61803)%1.)**.72).astype(int));side_=(gb-.5)*1.92;top=.5+.5*(1-np.abs(side_)**2.9)**(1/2.9);v=1-top+(2*top-1)*np.sqrt(np.clip(gc,.02,1));tg=ta[gi]+1.15*v+.30*ga;fg=2.7+1.5*ge;ug=np.clip((t-tg+fg)/fg,0,1);m=(ug>0)&(t-tg<1.35)
    if m.any():
        ga,gb,gc,gd,ge,gf,GX,GY,GZ,gi,side_,v,tg,ug=[x[m] for x in (ga,gb,gc,gd,ge,gf,GX,GY,GZ,gi,side_,v,tg,ug)];Q,QN,QT=on_rose(g,gi,side_,v);D=Q-C;q=ug*ug*(3-2*ug)*.75+.25*ug*(2-ug);hh=1-q;ax=np.asarray(ax,float)
        # a galaxy which lies in the plane of the flower: it turns inwards from all sides, a little behind it, so that the flower itself is always free to be seen
        e1=unit(np.cross(V(0,1,0),ax))[0];e2=np.cross(ax,e1);a1,a2,a3=D@e1,D@e2,D@ax;r_=mix(2.3+3.4*gf**.7,np.hypot(a1,a2),q);ph_=np.arctan2(a2,a1)-hh*(3.5+.7*ge)-.22*np.sin(5*np.arctan2(a2,a1))*hh;dep=mix(-.5-1.3*ga,a3,q**.75)+.05*np.sin(2.4*t+tau*gb)*np.minimum(1.,3*hh)
        R=C+(r_*np.cos(ph_))[:,None]*e1+(r_*np.sin(ph_))[:,None]*e2+dep[:,None]*ax
        free=np.minimum(1.,2.6*hh);NM=unit(QN+(1.1*free)[:,None]*np.stack([GX,GY,GZ],1));TT=unit(QT+(1.1*free)[:,None]*np.stack([GZ,GX,GY],1)+.01);dl=np.linalg.norm(R-E,axis=1);past=np.maximum(0.,t-tg)
        s.petals(R,1,.043*(.70+.60*gd)*S(0.,.12,ug)*S(-.03,.05,R[:,1])*S(1.35,.55,past)*mix(S(.7,1.7,dl),1.,S(.9,1.,ug)),7720,rpy=flora.face(NM,TT),bright=(.55+.65*v)*(1+.35*free)*(1+.9*np.exp(-past/.25)*(past>0)),spread=.07,metal=.18,close=True)[:,10]=.60
    for i in np.flatnonzero((t-ta+fl>0)&(t-ta+fl<1.5))[:26]:                 # where they come out of the lake the water closes behind them
        x=t-ta[i]+fl[i];p,_=path(np.array([i]),ta[i]-fl[i]+.02);tones.filigree(s,t,(p[0,0],0.,p[0,2]),[1.5*x],7805+int(i)%50,.55,.34,.0026)
    # ---- gold breaks from the rim of a petal in the moment it is laid
    m=1500;(a1,b1,c1,d1,e1,f1,*_),(X1,Y1,Z1,_)=seeds(m,7812);j=(np.arange(m)*.61803%1.*n).astype(int);x=t-ta[j]-1.25;on=(x>0)&(x<2.6)
    if on.any():
        j=j[on];x=x[on];sd=((b1-.5)*1.8)[on];Q,QN,_=on_rose(g,j,sd,.5+.5*(1-np.abs(sd)**2.9)**(1/2.9)-.01);q=1-np.exp(-1.5*x);Q=Q+QN*(.10*q)[:,None]+np.stack([X1[on]*.16*q,Y1[on]*.12*q-.05*x*x,Z1[on]*.16*q],1);s.petals(Q,8,.0052*(.4+c1[on])*S(0.,.10,x)*S(2.6,.8,x)*S(.3,.8,np.linalg.norm(Q-E,axis=1)),7813,spin=4.,bright=3.6,spread=.1,close=True)
    # ---- the butterflies: two or three hold every petal by its rim; when it is laid they let go and circle
    m=430;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,7730);stay=e<.09;leave=(~stay)&(e>.50);wide=np.flatnonzero(k>.34);ix=wide[((np.arange(m)*.61803)%1.*len(wide)).astype(int)];L,LN,LT=on_rose(g,ix,(b-.5)*1.5,np.where(stay,.985,.85));tj=189.9+10.5*a**.8;sd=np.where(d<.5,-1.,1.);side=C+np.stack([sd*(4.5+3.5*f),.1+2.6*c,-3.5+4.5*b],1);rel=np.maximum(0.,t-tj);v=S(0.,4.2,rel)
    ph=tau*a*7.+(.40+.30*d)*(t-200.);ro=1.55+1.55*b**1.1;inc=.55*(c-.5);orb=C+np.stack([ro*np.cos(ph),.55*Y.clip(-1.6,1.6)+inc*ro*np.sin(ph)+.10*np.sin(2.4*t+tau*f)-.60*S(.2,1.,np.sin(ph)),ro*np.sin(ph)],1);home=np.where(stay[:,None],L+LN*.012+LT*.02,orb);Q=mix(side,home,v[:,None])+np.stack([.30*np.sin(2.1*t+tau*b),.34*np.sin(1.7*t+tau*c),.24*np.cos(1.9*t+tau*f)],1)*((1-v)*v*4)[:,None]
    o=np.maximum(0.,rel-6.5)*leave;Q=Q+np.stack([(1.0*sd+.5*X)*o,(.28+.42*d)*o+.10*o**2,-(.6+.8*c)*o],1);tl=213.2+3.6*f+1.*c;z=np.maximum(0.,t-tl)*(~leave);Q=swirl(Q,C,.5*z)+np.stack([(.6*X+.4*sd)*(1-np.exp(-.6*z)),(.75+.7*d)*z+.16*z*z,-(.35+.5*e)*z],1)
    vel=np.stack([-np.sin(ph),.25*np.cos(2.4*t+tau*f),np.cos(ph)],1);toC=home-side;Fd=np.where((v>.92)[:,None]&stay[:,None],LT,mix(unit(toC+1e-6)+.35*np.stack([np.sin(1.3*t+tau*a),.6*np.cos(1.1*t+tau*c),0*a],1),vel,v[:,None]));Fd=np.where((z>0)[:,None]|(o>.3)[:,None],np.stack([.5*X+.5*sd*leave,.7+0*a,-.7+0*a],1),Fd);rest=stay*(v>.9)*(z<=0);op=np.where(rest,.55+.45*np.sin(1.1*t+tau*c),.10+1.2*(.5+.5*np.sin((8.+3*b)*t+tau*a)))
    butterfly.flock(s,Q,Fd,(.046+.030*d)*S(0.,.4,rel)*(z<7.)*(o<8.)*S(1.0,2.2,np.linalg.norm(Q-E,axis=1)),7731,bright=2.5,open_=op)
def leaving(t):
    """213.45 on: half of the rose goes up into the light, the other half comes down on the lake and stays there."""
    tb=min(t,219.);g,wr,ax=bough(tb);C=heart(tb);n,a,b,c,d,e,f,X,Y,Z=grain();N_=len(g)-1;idx=np.minimum(N_-1,(N_*((np.arange(n)*.61803)%1.)**.80).astype(int));side=(b-.5)*1.92;top=.5+.5*(1-np.abs(side)**2.9)**(1/2.9);v=1-top+(2*top-1)*np.sqrt(np.clip(c,.02,1));Q,NN,T=on_rose(g,idx,side,v);qq=idx/(N_-1.)
    ts=213.45+4.9*(1-qq)**.85+.9*e;z=np.maximum(0.,t-ts);rise=f<.52;q=1-np.exp(-1.3*z);y0=np.maximum(.05,Q[:,1]);zw=(-.30+np.sqrt(.09+1.0*y0))/.50;lies=np.where(rise,0.,np.maximum(0.,z-zw))
    away=swirl(Q,C,.55*z)+np.stack([(.9*X+.5*(Q[:,0]-C[0]))*q,(.50+.75*d)*z+.24*z*z,(.7*Z-.4)*q-.55*z],1);zf=np.minimum(z,zw);far=1-np.exp(-.42*lies);an=np.arctan2(Q[:,2]-C[2]+.4*Z,Q[:,0]-C[0]+.4*X);down=Q+np.stack([(.75*X+.35*(Q[:,0]-C[0]))*q+.16*np.sin(1.9*zf+tau*a)+np.cos(an)*(.3+3.4*c)*far,-(.30*z+.25*z*z),(.55*Z+.25)*q+np.sin(an)*(.3+3.0*c)*far],1);down[:,1]=np.maximum(down[:,1],.006+.006*c);R=np.where(rise[:,None],away,down)
    wet=(~rise)*S(-.05,.10,z-zw);free=np.minimum(1.,z*1.5);NM=unit(NN+(.9*free)[:,None]*np.stack([X,Y,Z],1));NM=unit(mix(NM,np.stack([.16*X,1+0*X,.16*Z],1),wet[:,None]));TT=unit(T+(.9*free)[:,None]*np.stack([Z,X,Y],1)+.01);keep=np.where(rise,z<9.,np.where(e<.40,1.,S(2.4,.6,lies)));return R,NM,TT,.047*(.75+.55*d)*(z>0)*keep*(1+.35*S(0.,3.,lies)),((.42+.72*v**1.5)*(1-.25*(1-qq))+.30*free),lies,(~rise)&(e<.40)
def scattered(s,t,push=0.):
    """What came down of the rose lies on the lake until the end. push: the rings of the bow drive it outwards into a wreath."""
    R,NM,TT,z,br,lies,stay=leaving(t);m=z>1e-4
    if t>227.:m&=stay
    if push>0:D=R-V(-.2,0,.5);rr=np.hypot(D[:,0],D[:,2])+1e-6;R=R+D*(np.where(rr<4.3,4.3+.55*rr-rr,2.36*np.exp(-(rr-4.3)/1.6))*push/rr)[:,None]*np.array([1.,0.,1.])
    s.petals(R[m],1,(z*S(.45,1.2,np.linalg.norm(R-np.asarray(s.eye,float),axis=1)))[m],7720,rpy=flora.face(NM[m],TT[m]),bright=(br*(1+.8*np.exp(-lies/.35)*(lies>0)))[m],spread=.06,metal=.18,close=True)[:,10]=.70
def compose(t):
    """189.76-227.6, one take from the broken picture to the first light."""
    import lake
    full=_S(200.6,202.4,t);pale=_S(221.6,227.6,t);s=lake.now(t,0.,0.,.70);s.solid=True;s.house=0.;s.mirage=0.;s.under=[];s.fog=[];s.sprays=[];dusk(s,t);s.eclipse*=1-_S(218.5,222.5,t);s.city*=1-pale;s.galaxy=.70*(1-pale)
    s.aurora=(s.aurora+.45*full)*(1-_S(214.,223.,t))
    if pale>0:s.mood=(*mix(V(.62,.50,1.55),V(.80,.62,1.40),pale),.70);s.key=tuple(mix((.90,.86,.96),(1.,.82,.72),pale))
    s.dust=.12*full*(1-pale);s.gilt=.10*full*(1-pale);s.dawn=.55*pale**1.6;s.sun=mix(V(-.06,.33,-1.),V(.30,.10,-1.),_S(219.5,222.5,t));s.rain=.65*_S(220.4,221.8,t)*_S(226.6,224.8,t);C=heart(t)
    acting.film(s,t,SWAY,dof=mix(.0044,.0018,_S(200.,206.,t)),lens=mix(.0034,.002,_S(200.,206.,t)))
    w=cane.draw(s,*reed(t)[:3],bright=.80+.25*pale);dry(s,t)
    g,wr,ax=bough(min(t,219.));N_=len(g)-1;eighth.carry(s,t)
    if 201.3<t<206.:
        for q in range(4):s.ring(C[0],C[2],t-201.35-.25*q,1.5-.2*q)
    tones.filigree(s,t,(C[0],0.,C[2]),[1.1*(t-x) for x in (190.70+2.927*np.arange(8)) if 0<t-x<5.],7815,.95*S(214.,212.,t)+.001,1.7,.0046)
    if t>213.4:scattered(s,t)
    # ---- her dress: gold rain in the lake, and every spark which touches the red stays there as a flower
    if t>202.6:
        s.fw=3 if t<214.5 else 0;s.fw_under=True;s.ft=t-202.55;u=t-(204.05+.73175*np.array([0.,1.,2.,3.,4.,6.]));gl=float(np.sum(np.exp(-((u-.09)/.30)**2)));s.key=tuple(mix(s.key,(1.30,.78,.42),min(1.,.8*gl)));s.power=1.05+.45*gl
    m=1700;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,7740)
    if t>206.6:
        ix,sd,t1=eighth.dress_hem(m,N_);K,CN,CT=on_rose(g,ix,sd,eighth.rim(sd)-.004-.016*c);k=S(0.,.55,t-t1);z=np.maximum(0.,t-(213.45+4.9*(1-ix/(N_-1.))**.85+.5*e));K=K+CN*.012+np.stack([.6*X*(1-np.exp(-z)),(.45+.5*d)*z+.2*z*z,-.5*z],1);sz=.0092*(.50+1.1*e**2)*k*(z<6.);U=unit(np.cross(CN,V(.3,.8,.2)));W_=np.cross(CN,U)
        for j in range(5):
            th=tau*j/5.+tau*f;D=U*np.cos(th)[:,None]+W_*np.sin(th)[:,None];s.petals(K+D*(sz*.62)[:,None],2.,sz*.62,7742+j,rpy=flora.face(unit(CN+.25*D),D),bright=.84,spread=.16,metal=.55,close=True)[:,10]=.30
        s.petals(K+CN*(sz*.12)[:,None],8,sz*.24,7749,rpy=flora.face(CN,U),bright=1.9,spread=.04,close=True)
    # ---- morning: the hand which will need it finds the branch
    if t>216.:players_of_nothing(s,t)
    if s.rain>.02:
        m=80;(a,b,c,d,*_),_r=seeds(m,7760);per=.8+.8*d;age=((t/per+c)%1.)*per;life=np.floor(t/per+c);x=(np.mod(a+.618*life,1.)-.5)*(3.+5.*b);zz=2.2-7.*b**1.2;A=np.linspace(0,tau,40)
        for j in np.flatnonzero((age<.75)&(np.arange(m)<m*s.rain/.65)):
            r_=.02+.20*age[j]**.8;s.trails.append((np.stack([x[j]+r_*np.cos(A),0*A+.010,zz[j]+r_*np.sin(A)],1),0,.0055,.40*(1-age[j]/.75)*float(S(0.,.05,age[j]))))
    s.murk=(0.,1.,0.);return s
def hands_stick(s,*a,**k):
    import hands
    return hands.on_stick(s,*a,**k)
# ------------------------------------------------------------------------------------------ 105.812 - 119.40   the footbridge: a hand walks it on two fingers, holds out a rose, and nobody is there
WALK=106.45;STEP=.36588;PACE=.262;X0=-1.95;EDGE=.62;DECK=2.10
def wire(x,j,t):
    """String j of the bridge at x: stretched, a little slack, and giving way under a step."""
    x=np.asarray(x,float);slack=_S(112.4,114.2,t);return np.stack([x,DECK-.050*np.cos(.55*x)-.9*slack*(1+.2*j)*S(-5.5,EDGE,x)**2+.004*np.sin(7.*x+9.*t+j)*(1-slack),np.full(x.shape,(j-2)*.085)],-1)
def stride(t):
    """Hips and the two feet. Even steps are the first finger, odd ones the second."""
    n=(t-WALK)/STEP;stop=8.;m=min(max(n,0.),stop);hip=X0+PACE*(m-.35*S(stop-1.2,stop,n)*0.)+.10;feet=[]
    for f in (0,1):
        k=np.floor((m-f)/2.)*2+f;q=(m-k)/2.                                  # this foot landed on step k; q runs through one full cycle
        if m<f:k,q=float(f)-2.,.999
        a=_S(.50,1.0,q);x=X0+PACE*(k+2.*a);land=min(k+2.*(q>=.999),stop)
        x=min(x,X0+PACE*(stop-(1 if (int(stop)-f)%2 else 0)));lift=.062*sin(pi*a) if 0<a<1 else 0.;feet.append((x,lift))
    return hip+.012*sin(2*pi*m),m,feet
def walker(t):
    hip,m,feet=stride(t);y=DECK+.232+.010*cos(2*pi*m)-.018*_S(108.9,109.5,t);O=V(hip,y,.055);F=unit(V(.10,-1.,.02))[0];B=unit(V(1.,.10,.12))[0];B=unit(B-F*(B@F))[0];U=-np.cross(F,B);tips=[]
    for (x,l),z in zip(feet,(.085,.0)):
        d=float(wire(np.array([x]),2+(z>.05),t)[0,1]);tips.append(V(x,d+.014+l,z))
    tips+=[O+F*.115-B*.075+U*.020,O+F*.085-B*.070+U*.070];import hands
    return acting.take(hands.hand,O,U,F,B,.90,None,[(-.075,-.055,-.050),(-.070,.020,-.085),(-.020,.055,-.105)],tips=np.array(tips),spread=.5,key=2100,k=1.,bright=1.45,t=t,arm=V(-.42,.88,.10))
def token(s,P,ax,R,t,op=.62,bright=1.15,stem=True):
    """The red rose which was never given."""
    s.rose(P,1,R,ax,turn=.48,key=3820,n=207,openness=op,bright=bright)
    if stem:
        a=unit(-np.asarray(ax,float))[0];flora.stalk(s,(P,P+a*.12+V(.010,0,0),P+a*.26+V(-.012,.0,.006),P+a*.40),.0075,1.,40,7800,5.,.80);flora.leaflet(s,P+a*.17,unit(V(.7,.3,.4))[0],V(0,1.,.2),.085,7805,1.,5.,bright=.70)
def slow(t,a=112.5,b=114.3,k=.10):
    """The clock of the rain: from a to b time runs slower and slower, and then almost stands."""
    if t<=a:return t
    x=min(1.,(t-a)/(b-a));L=b-a;I=L*(x**3-.5*x**4)+max(0.,t-b);return t-(1-k)*I
APART=113.25
def unfold(t,P,ax,R,op,bright):
    """The rose hangs in the air and all its petals let go of each other, the outer ones a little before the inner ones, every one on a wide slow curve. Nothing falls any more."""
    import corolla
    q=Shot(t);q.rose(P,1,R,ax,turn=.48,key=3820,n=207,openness=op,bright=bright);g=q.groups[0][0];w=corolla.rows(g);n=len(g);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7890)
    z=np.maximum(0.,t-APART-1.5*(1-w)-.25*a);go=z*z/(z+1.6);D=g[:,:3]-P;out=unit(D+R*.35*np.stack([X,.55*Y,Z],1)+R*.10*np.asarray(ax,float));r=R*(.95+.85*b)*go*(.55+.45*np.exp(-.16*go))
    th=.20*go*(1 if True else -1);Q=D+out*r[:,None];co,si=np.cos(th),np.sin(th);Q=np.stack([Q[:,0]*co-Q[:,2]*si,Q[:,1]+.012*np.sin(.9*t+tau*c)*np.minimum(go,1.),Q[:,0]*si+Q[:,2]*co],1);g[:,:3]=P+Q
    g[:,4]+=(.55*X+.20)*go*.55;g[:,5]+=.50*Y*go*.55;g[:,6]+=.70*Z*go*.55;g[:,3]*=1+.30*S(0.,3.,go)*(1-.5*w);g[:,9]*=1+.28*S(0.,2.,go);return g
def crossing(t):
    """105.812-119.40, one take."""
    import staff
    s=verse.base(t,1.);s.house=0.;s.solid=True;s.mirage=0.;tones.tone(s,'teal');s.aurora=1.05*_S(105.8,108.,t)*(1-.45*_S(112.8,115.,t)-.55*_S(117.6,119.3,t));s.dust=.05;s.city=.45*_S(113.,106.,t);s.eclipse=.40*_S(114.,109.,t);s.galaxy=.75;s.velvet=.5;s.fog=[];s.sprays=[];s.light=V(-.42,.72,.56);s.key=(1.,.86,.72);s.gilt=.10;wet=_S(110.2,111.4,t)*_S(113.7,112.4,t);s.rain=.65*wet
    dim=1-_S(112.2,113.9,t)
    acting.film(s,t,((105.812,-2.30,2.50,1.55,-1.62,2.20,.04,42.),(107.6,-.70,2.44,1.62,-.52,2.22,.05,42.),(109.6,.72,2.46,2.05,.62,2.28,.08,43.),(111.6,1.05,2.40,2.50,.72,2.20,.10,43.),(113.2,1.62,1.62,2.05,1.24,1.62,.16,42.),(115.0,1.72,1.52,1.28,1.29,1.43,.20,40.),(117.0,1.06,1.62,1.02,1.30,1.42,.20,41.),(118.5,1.22,1.92,.95,1.30,1.42,.20,41.),(119.40,1.30,2.02,.98,1.30,1.42,.20,41.)),dof=.0022,lens=.002)                              # first of all: everything below keeps clear of the lens
    # five strings, and a rung for every step
    if dim>.01:
        x=np.linspace(-9.,EDGE,150)
        for j in range(5):
            p=wire(x,j,t);s.trails.append((p,2,.014,.95*dim))
            c=x[-1]+np.linspace(0,.30,14);fr=np.linspace(0,1,14);q=wire(np.full(14,EDGE),j,t)+np.stack([.22*fr,-.26*fr**1.6*(1+.2*j),.05*(j-2)*fr+.012*np.sin(7*fr+3*t+j)],1);s.trails.append((q,2,.010,.8*dim*1.))          # the bridge ends here
        for k in range(-26,10):
            a=X0+PACE*k;P=wire(np.full(2,a),2,t);P[0]=wire(np.array([a]),0,t)[0];P[1]=wire(np.array([a]),4,t)[0];on=.30+.0*k
            age=t-(WALK+k*STEP) if k>=0 else 9.;hit=np.exp(-age/.5) if age>=0 else 0.;s.trails.append((mix(P[0],P[1],np.linspace(0,1,8)[:,None]),2,.010+.006*hit,(on+1.5*hit)*dim))
            if age>=0:                                                      # what stays on every stair: one petal of hers, one of his
                for sd,hue in ((0,1.),(4,0.)):
                    h_=(k*37+sd*11)%7/7.;gone=max(0.,t-112.2-.10*((k*13+sd)%9));e=wire(np.array([a]),sd,t)[0]+V(0,.016-1.1*gone*gone*.5,(.04 if sd else -.04));sz=.040*(S(0.,.25,age) if k>=0 else 1.)*S(1.3,.7,gone)
                    if sz>.001:s.petals(e[None],hue,sz,7810+k*2+sd,rpy=(np.array([6.*h_]),np.array([1.35-.5*gone]),np.array([4.*h_+gone])),bright=1.1+1.6*hit,spread=0.,close=True)
    # the walker
    away=_S(112.6,114.0,t);h=walker(t)
    if away<1:acting.draw(s,acting.move(h,breathe(t,1.,.004)*_S(108.8,109.6,t)+V(-.5,.3,-.1)*away),t,2100,1.,wind=V(-.6,.4,.1));acting.weave(s,t,7820,born=(105.75,106.75,('wind',-1.)),dies=(112.5,113.9,('wind',-1.)),quick=.55)
    # the other hand brings the rose, holds it out over the end of the bridge, waits, and lets it go
    c=_S(107.2,109.3,t);LET=112.02;wait=_S(109.3,110.0,t)*(1-_S(LET,LET+.3,t));P=mix(V(-.55,3.55,.10),V(1.12,2.40,.12),c)+V(.05*_S(109.6,111.2,t),-.045*_S(110.2,LET,t),0)+breathe(t,.5,.006);ax=unit(mix(V(-.10,.98,.20),V(.34,.86,.38),c))[0]
    loose=_S(LET-.08,LET+.22,t)-.55*_S(112.6,113.6,t);G=P-ax*.22;F=unit(V(.70,-.66,-.06))[0];B=unit(V(.62,.70,.30))[0]
    k=_S(107.0,107.7,t)*(1-_S(113.0,114.1,t));grab=Pose(G-F*.118+B*.094,F,B,.90,[(.62-.42*loose,.80-.50*loose,.42-.22*loose),(.66-.42*loose,.86-.52*loose,.46-.24*loose),(.72-.42*loose,.92-.52*loose,.50-.24*loose),(.76-.42*loose,.92-.50*loose,.50-.22*loose)],[(-.070,-.055,-.060),(-.058,.030,-.104),(-.012-.05*loose,.088,-.106)],right=True,spread=.35,key=2000,arm=V(-.70,.70,.10))
    if t>106.6:acting.draw(s,acting.move(grab,V(-.6,.35,.1)*_S(112.9,114.1,t)),t,2000,1.,wind=V(-.7,.2,.1));acting.weave(s,t,7860,born=(107.1,108.3,('wind',-1.)),dies=(112.4,113.8,('up',V(-1.2,.75,-.5))),quick=.7)
    HANG=V(1.30,1.42,.20)
    if t<LET:
        if t>107.0:token(s,P,ax,.120*k,t)
    else:                                                                    # it falls, and falls slower, and stays in the air
        fl=t-LET;e_=1-(1+1.75*fl)*float(np.exp(-1.75*fl));R0=V(1.17,2.355,.12);Q=mix(R0,HANG,e_)+V(0,.006*sin(1.1*t),0);n_=unit(mix(ax,V(.16,.72,.66),_S(LET,115.2,t))+V(.22*sin(2.2*fl)*np.exp(-.9*fl),0,0))[0];st=1-_S(112.02,112.75,t)
        if st>.02:
            a_=unit(-np.asarray(n_,float))[0];flora.stalk(s,(Q,Q+a_*.12*st,Q+a_*.26*st,Q+a_*.40*st),.0075*st,1.,40,7800,5.,.80);flora.leaflet(s,Q+a_*.17*st,unit(V(.7,.3,.4))[0],V(0,1.,.2),.085*st,7805,1.,5.,bright=.70)
        s.groups[0].append(unfold(t,Q,n_,.120,.62+.26*_S(LET,115.,t),1.15))
    b_=_S(112.6,114.4,t);s.power=getattr(s,'power',1.)*(1+.55*b_);s.light=mix(np.asarray(s.light,float),V(.10,.45,.88),b_)      # the light comes from where we stand: one can see into every petal
    # love is like a rain: red petals come down with it
    if wet>.01:
        n=520;(a,b,c_,d,e,f,*_),(X,Y,Z,_)=seeds(n,7870);tq=slow(t);yy=6.5*((c_-tq*(.24+.10*d))%1.);x=1.+(a-.5)*13.+.3*np.sin(1.7*tq+tau*e);z=2.2-9.*b;R=np.stack([x,yy+.02,z],1);s.petals(R,1,(.030+.030*d)*_S(110.2,111.4,t)*(1-_S(117.2,119.0,t))*S(0.,.3,yy)*S(6.4,5.6,yy)*S(1.,2.,np.linalg.norm(R-s.eye,axis=1)),7871,rpy=(tau*a+2.1*tq*(.5+d),tau*b+1.7*tq*(.4+e),tau*f),bright=.95,metal=.2,close=True)
        m=70;(a,b,c_,d,*_),_r=seeds(m,7880);per=.8+.8*d;age=((t/per+c_)%1.)*per;life=np.floor(t/per+c_);x=1.2+(np.mod(a+.618*life,1.)-.5)*(3.+5.*b);z=2.-7.*b**1.2;A=np.linspace(0,tau,40)
        for j in np.flatnonzero((age<.75)&(np.arange(m)<m*wet)):
            r_=.02+.20*age[j]**.8;s.trails.append((np.stack([x[j]+r_*np.cos(A),0*A+.010,z[j]+r_*np.sin(A)],1),0,.0055,.40*(1-age[j]/.75)*float(S(0.,.05,age[j]))))
    acting.film(s,t,((105.812,-2.30,2.50,1.55,-1.62,2.20,.04,42.),(107.6,-.70,2.44,1.62,-.52,2.22,.05,42.),(109.6,.72,2.46,2.05,.62,2.28,.08,43.),(111.6,1.05,2.40,2.50,.72,2.20,.10,43.),(113.2,1.62,1.62,2.05,1.24,1.62,.16,42.),(115.0,1.72,1.52,1.28,1.29,1.43,.20,40.),(117.0,1.06,1.62,1.02,1.30,1.42,.20,41.),(118.5,1.22,1.92,.95,1.30,1.42,.20,41.),(119.40,1.30,2.02,.98,1.30,1.42,.20,41.)),dof=.0022,lens=.002);s.murk=(20.,90.,.30);return s
# ------------------------------------------------------------------------------------------ 158.50 - 167.28   on the bed of the lake
def weeds(s,t,F=-5.60,key=8000,n=30,clear_=(0.,0.),k=1.,lamp_=None):
    """Water weed on the bed: tufts of long ribbons, which bend with one slow swell."""
    (a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);P=[];N=[];T=[];L=[];B=[]
    for i in range(n):
        r_=1.35+3.9*b[i];th=tau*a[i];x,z=clear_[0]+r_*cos(th)*1.2,clear_[1]+r_*sin(th)*.85-.7
        if z>1.2:continue
        for j in range(5):
            q=(j-2)*.5+.3*X[i];h=(.45+1.25*c[i]**1.3)*(1-.13*abs(j-2))*k;u=(np.arange(7)+.5)/7;sw=(.30*u**1.6)*h*sin(.72*t+.8*x+.5*z+.4*j)+.16*h*u**1.4*q+.05*h*np.sin(5*u-1.6*t+j);sz=.10*h*u*(j-2)*.6;p=np.stack([x+.03*q+sw,F-.02+h*(u-.10*u**2),z+sz],1);t_=unit(np.gradient(p,axis=0));P.append(p);T.append(t_);N.append(unit(np.cross(t_,np.array([.25*(j-2),.1,1.]))[:]*1.+np.array([0,0,.6])));L.append(np.full(7,h/7*.86)*(1.08-.35*u));B.append((.20+.30*e[i])*(.55+.75*u))
    if not P:return
    P,N,T,L,B=[np.concatenate(v) for v in (P,N,T,L,B)];g=flora.lay(s,P,N,T,5.,L,key+3,1.);g[:,3]=L;g[:,9]=B if lamp_ is None else B*(.42+3.4*lamp_[1]*np.exp(-np.linalg.norm(P-lamp_[0],axis=1)/.95));g[:,10]=flora.code_(.17);g[:,11]=2.6
def bed_(s,t,F=-5.60,key=8300,net=1.):
    """Mud, pebbles and shells, and the net of light which the surface throws on them."""
    n=420;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);x=(a-.5)*11.;z=3.2-9.5*b;sz=.030+.085*c**3;s.petals(np.stack([x,F+.012+.35*sz,z],1),np.where(d<.7,6.,7.),sz,key+1,rpy=(tau*e,1.25+.25*Y,tau*f),bright=.34+.34*d,spread=.1,metal=.05,close=True)[:,10]=1.1
    u=np.linspace(0,1,26);m=46;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,key+5)
    for i in range(m):
        cx=(a[i]-.5)*9.+.25*sin(.5*t+6*b[i]);cz=2.4-7.5*b[i]+.2*cos(.43*t+5*a[i]);an=tau*c[i]+.35*sin(.35*t+7*d[i]);l=.5+.8*e[i];w=(u-.5)*l;px=cx+w*cos(an)+.10*np.sin(7.*w+1.6*t+9*f[i]);pz=cz+w*sin(an)+.10*np.cos(6.*w-1.3*t+8*d[i]);g=.5+.5*sin(1.1*t+tau*f[i]);s.trails.append((np.stack([px,0*u+F+.030,pz],1),0,.020+.016*g,.30*g*g*net))
def seabed(t):
    """158.50-167.28. The lamp comes down through the water, still alight. Its light opens like a fan over the weeds, the mud and all the red which lies there. It settles; the flame goes out, and one spark leaves it and goes up."""
    import ripple
    F=ripple.FLOOR;s=verse.base(t,1.);del s.house;s.deep();s.gilt=0.;s.dust=.45;s.eclipse=0.;s.city=0.;s.galaxy=0.;s.fog=[];s.sprays=[];s.trails=getattr(s,'trails',[]);s.light=V(-.35,.90,.28);s.key=(.46,.92,.80);s.ex*=1.12;s.power=.86;n0=len(s.trails);ripple.lakebed(s,76.);del s.trails[n0:];s.groups[0][:]=[g for g in s.groups[0] if not (g[:,7]==3.).all()]
    Y0=F+.03;LAND_=162.6;u=np.clip((t-157.9)/(LAND_-157.9),0,1);e_=u*(1.35-.35*u);P=V(.42*sin(5.6*u+.4)*(1-u)**.8,mix(F+3.45,Y0,e_),.10+.26*sin(4.2*u)*(1-u))
    flame=(.92+.08*sin(6.1*t))*_S(166.1,164.3,t);lp=P+V(0,.10,0);bed_(s,t,net=.35);weeds(s,t,F,lamp_=(lp,flame));lamp(s,t,P,flame,sway=2.2*u)
    s.fog.append(np.array([[*lp,.85,2.,.17*flame]]))
    # the fan: long rays on the mud, dark where a weed stands in the way, turning as the lamp turns
    hgt=max(.12,lp[1]-F);m=34
    for i in range(m):
        th=tau*i/m+.55*u*3.+.10*sin(.7*t+i);d_=.5+.5*sin(5.*th+1.3)*sin(3.*th+.8*t);r0,r1=.24+.50*hgt,1.2+1.6*hgt+1.5*((i*.618)%1.);k=flame*(.10+.75*d_**1.5)*np.exp(-.55*hgt)
        for a_ in range(4):
            v=np.linspace(a_/4.,(a_+1)/4.,4);R_=mix(r0,r1,v);s.trails.append((np.stack([lp[0]+R_*np.cos(th),0*v+F+.035,lp[2]+R_*.8*np.sin(th)],1),2,.012+.011*a_,.50*k*(1-.24*a_)))
    # the others of those years: cold, half in the mud. The light goes over them and they are red for a moment
    n=78;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7900);r_=.55+5.2*b**1.1;th=tau*a;Q=np.stack([r_*np.cos(th),Y0-.02+0*a,-.4+r_*.8*np.sin(th)-1.2*b],1);near=flame*np.exp(-np.linalg.norm(Q-lp,axis=1)/1.05);size=.080*(.8+.3*d);tilt=np.stack([.34*X,1+0*X,.34*Z],1)
    for q in range(5):
        th_=tau*(q/5.+c);R=np.stack([np.cos(th_),0*th_,np.sin(th_)],1);s.petals(Q+R*(size*.55)[:,None]+tilt*(size*.50)[:,None],np.where(e<.7,1.,7.),size*.82,7910+q,rpy=flora.face(unit(-R*.75+tilt*.66),unit(R*.66+tilt*.75)),bright=.13+1.55*near,spread=.08,metal=.15,close=True)
    n=420;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7925);Q=np.stack([(a-.5)*8.,F+.02+.02*c,2.4-6.5*b],1);s.petals(Q,1,.030+.034*d,7926,rpy=(tau*e,1.42-.35*f,tau*f),bright=.12+1.5*flame*np.exp(-np.linalg.norm(Q-lp,axis=1)/.95),spread=.06,metal=.15,close=True)[:,10]=.8
    m=170;(a,b,c,d,e,*_),_r=seeds(m,7940);Q=np.stack([(a-.5)*6.,F+((b*4.4+.12*t*(.5+d))%4.4),(c-.5)*5.-.6],1);s.fog.append(np.column_stack([Q,.006+.020*d,.5+.4*e,(.08+.10*e)+.45*flame*np.exp(-np.linalg.norm(Q-lp,axis=1)/.6)]))
    if LAND_<t<LAND_+2.2:                                                   # mud rises where it came to rest
        w=t-LAND_;m=26;(a,b,c,d,*_),_r=seeds(m,7946);th=tau*a;R_=.10+.55*(1-np.exp(-1.3*w))*(.5+.6*b);s.fog.append(np.column_stack([P[0]+R_*np.cos(th),F+.03+.16*c*(1-np.exp(-1.6*w)),P[2]+R_*np.sin(th),.05+.13*(1-np.exp(-w))*np.ones(m),.7+0*a,.13*np.exp(-1.1*w)*np.ones(m)]))
    # when it dies one spark leaves it and goes up
    if t>165.5:
        w=t-165.5;G=V(P[0]+.10*sin(3*w),Y0+.12+1.1*w**1.6,P[2]);s.fog.append(np.array([[*G,.13,2.,.95],[*G,.50,2.,.34]]));s.petals(G[None],8,.016,7985,bright=5.,spread=0.,close=True)
    acting.film(s,t,((158.5,-.35,F+2.75,3.05,.08,F+2.75,.2,45.),(160.4,.55,F+1.35,2.65,.06,F+1.10,.1,46.),(162.2,.72,F+.52,2.05,.0,F+.26,.0,46.),(164.2,.20,F+.58,2.20,.0,F+.28,-.2,47.),(167.28,-.05,F+1.25,3.10,.0,F+1.45,-.4,48.)),dof=.0022,lens=.002);s.murk=(3.6,13.,.60);s.murkC=(.002,.022,.026);return s
# ------------------------------------------------------------------------------------------ 227.6 - 259.0   morning: he plays, and there is no violin
TAKE,BEGIN,OPEN,DOWN=226.55,228.65,246.05,247.10
LAST=248.6                                                                   # how long the bow arm goes on moving
C0,C1,KS=V(-.10,1.46,.0),V(-.18,1.20,.12),.70
def score(t):return 6.298+(min(t,LAST)-BEGIN)*.88                                # the melody of the prelude, bow for bow
@lru_cache(4096)
def _air(q):
    """Both hands and the bow as they were with the violin, taken from the prelude at time q, made as large as the hands are here."""
    import overture as o,hands,violin
    M,O=o.pose(q);L=violin.L;beta=o.bowing(q);tl=o.arm(q);xd=np.array([-cos(tl),.03,sin(tl)]);xd/=np.linalg.norm(xd);zd=np.array([sin(tl),0.,cos(tl)]);p0=np.array([0.,violin.CONTACT,.182]);end=o.world(M,O,p0-1.18*beta*xd+.013*zd);way=M@xd;at=lambda u:end+u*L*way
    R=acting.take(hands.on_stick,at(.115),at(.135)-at(.095),M@zd,1.02*L,beta=beta,change=o.turnover(q),wrist=.30*float(np.clip((o.bowing(q+.05)-o.bowing(q-.05))*2.6,-1,1)),key=2000,t=q,bright=1.55)
    w=lambda p:o.world(M,O,np.asarray(p,float));vb=o.vibrato(q);pl=o.stops(q);mean=float((pl[:,0]*np.array([-1.,-.3,.4,1.])).sum());tips=[]
    for i,(d,st,se) in enumerate(pl):
        y=1.42-1.02*(1-2**(-se/12.));l=1-d;tips.append(w((((st-1.5)*.0125+.004)+.012*l,y+.0080*vb*d+.004*l,violin.board(y)+.010+.027*l*(1.+.12*sin(1.7*q+.8*i)))))
    N=acting.take(hands.on_neck,w((.0,1.205,violin.board(1.205)+.012)),M@V(0,1,0),M@V(0,0,1),1.02*L,0.,tips=tips,spread=.62,rock=.060*vb-.055*mean+.018*sin(.9*q),key=2100,t=q,bright=1.55)
    f=lambda p:C1+KS*(np.asarray(p)-C0);return acting.resize(R,KS,C0,C1),acting.resize(N,KS,C0,C1),f(end),way
def air(t):return _air(round(score(t)*96.)/96.)
def reed(t):
    """The branch: standing in the lake, taken out of it, used as a bow, dropped, afloat. Root, calyx, side of the hook."""
    P,H,h=verse.CANE;ln=float(np.linalg.norm(H-P))
    if t<TAKE:return P,H,h,0.
    R,N,e,way=air(max(t,BEGIN));P1=e-.10*way;H1=P1+ln*way;h1=V(0,.35,1.)
    if t<OPEN:
        k=_S(TAKE,BEGIN,t);b=mix(P,P1,k)+V(0,.10*sin(pi*k),.10*sin(pi*k));d=unit(mix(unit(H-P)[0],way,k))[0];return b,b+ln*d,mix(h,h1,k),k
    Pw,Hw=V(.62,.026,.62),V(-.80,.030,.30);d=unit(Hw-Pw)[0];u=min(1.,(t-OPEN)/(DOWN-OPEN));age=max(0.,t-DOWN);b=mix(P1,Pw,u)*V(1,0,1)+V(0,mix(P1[1],Pw[1],u*u),0);dd=unit(mix(way,d,S(0.,1.,u)))[0];b=b+V(.03*age**.8*.4,.006*sin(1.4*age)*(age>0)-.05*exp_(-3.*age)*sin(7.*age)*(age>0),.012*age);return b,b+ln*dd,mix(h1,V(.2,.02,1.),u),1.
def exp_(x):return float(np.exp(x))
def grips(t):
    """Right and left hand at time t, from the moment they are formed until they are gone."""
    import hands
    P,H,h,k=reed(min(t,OPEN-.01));w=cane.place(P,H,h);A=unit(w(cane.at(np.array([.13])))[0]-w(cane.at(np.array([.07])))[0])[0];Q=w(cane.at(np.array([.10])))[0]
    R,N,e,way=air(max(t,BEGIN));k=_S(TAKE,BEGIN,t);Q=w(cane.at(np.array([.125])))[0];A=unit(w(cane.at(np.array([.15])))[0]-w(cane.at(np.array([.10])))[0])[0]
    r=eighth.wrap(Q,A,mix(V(.30,.42,.86),R['M'][:,2],k),1.0,close=_S(224.9,226.3,t),arm=unit(mix(V(-.80,.22,.42),R['A'],k))[0]);l=N
    if t<BEGIN:l=acting.move(N,V(.22,-.30,.20)*(1-_S(225.6,BEGIN,t)))
    return r,l
def players_of_nothing(s,t):
    """The two hands of the morning, on whatever shot is being made."""
    if t<220.5:return
    for g,h in enumerate(grips(t)):
        acting.draw(s,acting.move(h,breathe(t,g,.004)),t,(2000,2100)[g],1.,wind=V((-.5,.5)[g],.1,.3));acting.weave(s,t,8700+40*g,born=((222.0,224.0)[g],(224.0,226.0)[g],('wind',(-1.,1.)[g])))
GOES=(242.75,241.95)                                                         # the wings open on the skin first; the bow hand begins a little later than the other
@lru_cache(None)
def _road():
    n=3400;(a,b,c,*_),(X,Y,Z,_)=seeds(n,8060);z=6.5-46.*a**1.5;off=(b-.5)*(2.6+.34*(9.-z));return np.stack([.30*(9.-z)*.82-1.55+off,0*a,z],1),off
@lru_cache(None)
def going(g):return eighth.Going(lambda x:acting.move(grips(x)[g],breathe(x,g,.004)),GOES[g],key=7950+10*g)
def dawn(t):
    """227.6-259.0. He plays the melody of the beginning once more, on nothing, with the bare branch for a bow. He plays to the last bar, and while he plays the hands go: from the finger ends, as butterflies. When there are no fingers left to hold it the branch falls into the lake."""
    import lake,types,overture as o
    s=lake.now(t,0.,0.,0.);s.under=[];s.fog=[];s.sprays=[];s.solid=True;s.house=0.;s.mirage=0.
    s.key=(1.,.82,.72);s.dawn=.55+.45*_S(227.6,232.5,t);s.sun=V(.30,.10+.035*_S(230.,259.,t),-1.);into=_S(227.6,232.6,t);s.light=mix(V(-.46,.62,.62),V(.42,.52,-.30),into);s.velvet=mix(.45,.5,into);s.fade=_S(259.,257.46,t);s.mood=(.80,.62,1.40,.70*(1-into));sun=unit(s.sun)[0]
    acting.film(s,t,((227.6,.72,1.12,3.95,-.08,1.05,.0,44.),(229.8,.10,1.05,3.05,-.16,1.12,.08,43.),(232.4,-1.35,1.18,2.35,-.20,1.16,.08,44.),(235.6,-.80,1.34,2.12,-.17,1.18,.10,44.),(238.8,.55,1.30,2.30,-.14,1.17,.08,44.),(242.0,.95,1.05,2.85,-.11,1.16,.05,45.),(244.9,.30,1.00,3.30,-.06,1.22,-.10,45.),(247.6,.02,1.30,4.40,.04,1.22,-.8,47.),(251.6,.08,2.6,7.0,.12,1.05,-2.6,47.),(259.0,.55,5.0,11.4,.30,1.70,-4.0,46.)),dof=.0016,lens=.002)
    P,H,h,_k=reed(t);cane.draw(s,P,H,h,bright=1.05);dry(s,t);
    for g in (0,1):
        G_=going(g) if t>GOES[g]-.4 else None;x=G_.gone(t) if G_ else 0.;hd=None
        if x<1.05:
            hd=acting.move(grips(t)[g],breathe(t,g,.004));acting.draw(s,hd,t,(2000,2100)[g],1.-_S(.72,1.02,x),wind=V((-.6,.6)[g],.1,.2),gone=x)
            if t<227.7:acting.weave(s,t,8700+40*g,born=((222.0,224.0)[g],(224.0,226.0)[g],('wind',(-1.,1.)[g])))
        if G_:G_.draw(s,t,sun,hd)
    # the sun comes over the hills: a road of gold on the water, wider with every bar, and light in the mist
    G,off=_road();rise=_S(230.,252.,t);tones.glitter(s,t,G,(.35+1.05*rise)*_S(229.,234.,t)*_S(258.5,255.5,t)*np.exp(-(off/(.55+.075*(9.-G[:,2])*(1+.8*rise)))**2),8061,size=.030)
    n=30;(a,b,c,d,e,*_),_r=seeds(n,8064);s.fog.append(np.column_stack([(a-.5)*46.+.25*(t-230.)*(b-.4),.35+.9*c*c,-13.-15.*b,3.6+3.4*d,.35+.4*e,(.022+.030*e)*_S(229.,238.,t)]))
    eighth.bells(s,t)
    # no sound: but the lake under the bow answers every stroke, and what still flies comes to listen
    if BEGIN-.2<t<OPEN+2.5:
        N=(o.NOTES[:,0]-6.298)/.88+BEGIN
        for x in N[(N>=BEGIN-.01)&(N<OPEN)]:
            if 0<=t-x<2.2:
                for d in (0.,.22):s.ring(-.12,.12,t-x-d,1.0-.35*(d>0))
        A=np.linspace(0,tau,70);x0=N[N<=t];
        if len(x0):
            for q in range(3):
                z=t-x0[-1]-.16*q;r_=.12+.95*z
                if 0<z<1.5:s.trails.append((np.stack([-.12+r_*np.cos(A)*1.2,0*A+.010,.12+r_*np.sin(A)],1),2,.008,.8*float(1-z/1.5)))
    scattered(s,t,_S(229.,245.,t))                                           # and drive what is left of the rose outwards, into a wreath
    m=44;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,8800);cm=S(0.,3.2,t-227.4-2.6*a);aw=np.maximum(0.,t-243.6-3.0*b);ph=tau*a+(.34+.22*d)*t;r_=mix(13.,1.05+1.5*b,cm);Q=V(-.15,1.35,-.15)+np.stack([r_*np.cos(ph),.95*(c-.42)*1.6+.14*np.sin(1.9*t+tau*e)+(1-cm)*1.2,.75*r_*np.sin(ph)-.2],1)+np.stack([.5*aw*sun[0]+.2*X*aw,.55*aw+.03*aw**2,-.75*aw],1);F=np.stack([-np.sin(ph),.3*np.cos(1.9*t+tau*e),.75*np.cos(ph)],1);F=np.where((aw>0)[:,None],np.stack([.3+.3*X,.5+0*a,-.8+0*a],1),F);butterfly.flock(s,Q,F,(.050+.030*f)*(cm>0)*(aw<15.)*S(.6,1.2,np.linalg.norm(Q-s.eye,axis=1)),8801,bright=1.7)
    if t>DOWN-.1:
        age=t-DOWN;T=H
        for d in (0.,.18,.45,.9):s.ring(-.10,.45,age-d,1.1-.2*d)
        for x_,p_ in ((1.,1.),(.55,.8),(.1,.6)):s.sprays.append((mix(P,T,x_)*V(1,0,1),.12*p_,1.05*p_,age,90.+3*x_)) if 0<age<1.6 else None
    s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------------------------------------ 61.02 - 73.616   the petal goes through the water, and in the water it is still that day
HOME=H0+V(.0,-.03,.13);BACK=64.55
PLUCK=V(-1.05,.06,.80)                                                       # the hands take the flower off the branch and carry it to the front, clear of the wood
def plucked(t):return _S(65.9,68.7,t)
def under(t):
    """One take. The petal falls out of the present into the lit house, back on to the branch it came from; the rose is whole; the sparks of the fireworks stay on it as small flowers; a ring closes; it bursts."""
    import players,corolla,grasp
    s=players.room(t,1.,(-.4,4.4,.2),1.2+36.*_S(61.0,63.4,t));bed.grow(s,verse.reached(s));s.ex*=1.10;tones.tone(s,'wine');s.fog=[];s.dust=.12;s.light=V(-.42,.62,.66)
    acting.film(s,t,((61.02,-.30,5.06,1.66,-.48,4.63,.20,42.),(62.5,.45,3.55,2.55,-.46,3.15,.20,45.),(64.3,.42,1.62,2.35,-.49,1.20,.12,44.),(66.0,.15,1.42,2.10,-.46,1.12,.15,43.),(68.2,.75,1.72,2.35,-.40,1.18,.20,43.),(70.4,.10,1.86,2.40,-.39,1.20,.22,43.),(72.2,-.55,1.62,2.65,-.39,1.24,.20,43.),(73.616,-.10,1.30,3.20,-.40,1.32,.10,44.)),dof=.0020,lens=.002);fw_=plucked(t);s.eye=s.eye+PLUCK*fw_*(1.,0.,.62);s.at=s.at+PLUCK*fw_*(1.,0.,.62)
    if t>62.9:s.fw=3;s.ft=1.62+(t-63.55)
    beat=float(sum(np.exp(-max(0.,t-x)/.32)*(t>x) for x in (63.9,64.6,65.35,66.1,67.1,67.8,68.55,69.3,70.05,70.8)));s.power=1.02+.22*min(1.6,beat);s.gilt=.10+.12*min(1.5,beat)
    cane.draw(s,*verse.CANE,bright=1.0)
    # the flower: a bud which lacks one petal, then whole, then as wide as a dress
    o=_S(BACK-.1,67.0,t);sk=_S(67.1,70.6,t);tw=.5+.16*max(0.,t-67.)*_S(67.,69.,t);up=_S(64.7,66.9,t);ax=unit(mix(V(.12,.10,.98),V(.03+.05*sin(.9*t),.90,.42),up))[0];pk=plucked(t);C=HOME+V(.0,.010*sin(1.1*t)+.10*sin(pi*pk),.0)+PLUCK*pk;Rr=mix(.115,.30,o)+.34*sk;OPN=mix(mix(.12,.88,o),.40+.17*_S(68.4,72.2,t),up);burst=max(0.,t-72.62)
    q=Shot(t);q.rose(C,1,Rr,ax,turn=tw,key=81,n=340,openness=OPN,bright=.60+.24*up+.09*beat);g=q.groups[0][0];w=corolla.rows(g);g[:,3]*=1+.30*sk*np.clip((w-.5)/.5,0,1)**1.3
    if t<BACK:g[int(np.argmin(np.abs(w-.93))),3]*=.02                          # the gap it left
    if burst>0:
        (a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(len(g),7960);z=np.maximum(0.,burst-.28*(1-w)-.10*a);E=np.asarray(s.eye,float);g[:,3]*=S(.42,.10,z)
    g[:,11]+=.21*(g[:,11]<.56);s.groups[0].append(g)
    # the petal itself
    if t<BACK+.05:
        u=np.clip((t-61.02)/(BACK-61.02),0,1);k=u*u*(3-2*u)*.45+.55*u;P=mix(V(-.45,4.62,.20),HOME+V(.10,.10,.03),k)+V(.34*sin(5.2*u)*(1-u)*u*2.6,0.,.22*sin(4.1*u)*(1-u)*u*3.);N=unit(mix(V(.05+.7*sin(6.3*u),1.,.02+.6*sin(5.1*u)),ax+V(.5,.3,0),S(.78,1.,u)))[0];T=unit(mix(V(-.72,.0,.68),V(.5,.8,.1),S(.70,1.,u)))[0];x=flora.lay(s,P[None],N[None],T[None],1.,np.full(1,.118),1304,1.30);x[0,3]=.118*(1-.25*_S(.85,1.,u));x[0,10]=flora.code_(.66);x[0,11]=2.6
        s.fog.append(np.array([[*P,.34,2.,.16]]))
    elif t<BACK+1.2:
        for d in range(3):                                                    # it is whole again: light runs through it
            z=t-BACK-.12*d;r_=.10+.75*z;a_=np.linspace(0,tau,60);U=unit(np.cross(ax,V(0,1,0)))[0];V_=np.cross(ax,U)
            if z>0:s.trails.append((C+r_*(np.cos(a_)[:,None]*U+np.sin(a_)[:,None]*V_),2,.012,.9*float(S(1.0,.0,z))))
    # sparks come down through the open roof and stay on it
    N_=len(g)-1;m=1500;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,7740);q2=Shot(t);q2.rose(C,1,Rr,ax,turn=tw,key=81,n=340,openness=OPN);G=q2.groups[0][0];w2=corolla.rows(G);G[:,3]*=1+.30*sk*np.clip((w2-.5)/.5,0,1)**1.3;E=np.asarray(s.eye,float);eighth.carried(s,t,G,burst,E)
    if t>66.6:
        ix,sd,t1=eighth.hem(m,N_);Q,QN,QT=on_rose(G,ix,sd,eighth.rim(sd)-.006-.018*c)                 # along the rims only, and only where a light has been put down
        k=S(0.,.55,t-t1);z=np.maximum(0.,burst-.15*e);Q=Q+QN*(.010*np.sign((QN*(E-Q)).sum(1)+1e-6))[:,None]+np.stack([1.2*X*z,1.0*Y*z+.4*z,2.6*z+1.*Z*z],1)
        U=unit(np.cross(QN,V(.3,.8,.2)));W_=np.cross(QN,U);sz=.0044*(.55+1.1*e**2)*k*(.55+.75*sk)*S(.85,.4,z)
        for j in range(5):
            th=tau*j/5.+tau*f;D=U*np.cos(th)[:,None]+W_*np.sin(th)[:,None];s.petals(Q+D*(sz*.62)[:,None],2.,sz*.62,7742+j,rpy=flora.face(unit(QN+.25*D),D),bright=.80,spread=.16,metal=.55,close=True)[:,10]=.30
        s.petals(Q+QN*(sz*.12)[:,None],8,sz*.24,7749,rpy=flora.face(QN,U),bright=1.9,spread=.04,close=True)
    # the blue petals of his hands have come down through the lake with the red one. They gather under the rose, and are his two hands again, and lift it
    def rain_(n,key,t_):
        (a,b,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);v=np.clip((t_-60.75-1.25*a)/(3.4+.8*b),0,1);y=5.5-(5.5-.62-.9*d)*(v*(1.35-.35*v));r_=.22+.85*f**.8;th=tau*e+.55*v*(1.+b);return np.stack([-.47+r_*np.cos(th)*(1-.25*v)+.10*np.sin(2.1*t_+tau*b),y,.24+r_*np.sin(th)*.8+.08*np.cos(1.8*t_+tau*d)],1)
    for gg,h in enumerate(eighth.lotus(t,C,*eighth.held(t))):
        acting.draw(s,acting.move(h,breathe(t,0.,.004)),t,(2000,2100)[gg],1.,wind=V((-.6,.6)[gg],.1,.2));acting.weave(s,t,7970+40*gg,born=(64.5,66.5,('sky',rain_)),dies=(72.6,73.6,('up',V((-.9,.9)[gg],.7,1.2))),n=620)
    # the whole flower comes at us
    if burst>0:
        n,a,b,c,d,e,f,X,Y,Z=grain();j=np.minimum(N_-1,(N_*((np.arange(n)*.61803)%1.)).astype(int));vv=.25+.7*np.sqrt(c);Q,QN,QT=on_rose(G,j,(b-.5)*1.8,vv);z=np.maximum(0.,burst-.30*(1-j/(N_-1.))-.10*a);k=1-np.exp(-3.*z);E=np.array([-1.15,1.30,3.7]);D=E-Q;Q=Q+D*(z*(.30+1.05*d))[:,None]*.95+np.stack([1.3*X*z,1.0*Y*z+.25*z,.5*Z*z],1)
        s.petals(Q,1,.052*(.7+.7*d)*S(0.,.06,z),7967,rpy=flora.face(unit(QN+(2.*k)[:,None]*np.stack([X,Y,Z],1)),np.stack([Z,X,Y],1)+.01),bright=.95,spread=.06,metal=.2,close=True)[:,10]=.55
    n=260;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,7968);y=5.6*((c-t*(.05+.03*d))%1.);s.petals(np.stack([(a-.5)*7.+.3*np.sin(t+tau*e),y,3.4-10.*b],1),1,(.024+.026*f)*S(0.,.4,y)*S(5.6,5.0,y)*S(.55,.95,np.hypot((a-.5)*7.+.3*np.sin(t+tau*e)-C[0],3.4-10.*b-C[2])),7969,spin=1.2,bright=.9,metal=.25,close=True)
    return s
