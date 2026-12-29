"""The last letter. The last flower leaves a small place open for a different colour."""
from wind import *
from act1 import home,air,fireworks

def heli(s,t):
    if t<178.987:
        import promise
        return promise.reverse(s,t)
    elif t<184.841:
        u=(t-178.987)/5.854
        s.deep()
        s.look((-.29+.68*u,-1.9-.62*u,2.62),(-.046,-.11+.52*u,.0),45,.009,.006,-14.*u)
        s.sun=V(.17,1.,-.97)
        s.cluster((-.66,-.72-u*.74,.21),0,.57,tail=1.12,n=960,ang=.34)
        s.cluster((.54,.83+u*2.51,-.94),1,.46,tail=1.6,n=915,ang=-1.68,side=-1,speed=.66)
        s.stream([(-1.36,-1.76,.32),(-.21,-.64,.0),(-.4,.59,.47),(.47,1.+u*.86,-.41)],0,n=666,size=.031,wd=.086,speed=.27)
    else:
        u=(t-184.841)/(189.65-184.841)
        s.deep()
        s.sun=V(-.11,1.,-.27)
        s.look((.096*cos(5*u),-2.+2.07*u,.162-.08*u),(.0,.82,0.),58,.009,.004,-16.*u)
        for c,d in [(0,1),(1,-1)]:
            n=1720
            (a,b,e,f,g,h,j,k,l,m),(xx,yy,zz,w)=seeds(n,122+c)
            th=(b*6.33+3.07*t)*d
            y=(-1.9+3.15*b+1.51*u)
            r=np.maximum(.375,.47+.72*b+.09*xx+.09*np.sin(t+e*2.))
            P=np.stack([r*np.cos(th),y,r*np.sin(th)],1)
            s.petals(P,c,.046,122+c,spin=.72,metal=.46)
        s.flash=.66*S(.918,1.,u)
    return s
def vessel(s,t):
    home(s,t)
    if t<196.549:
        u=(t-189.65)/(196.549-189.65)
        s.ex=.85;s.gilt=.16;s.moon=.067
        s.look((-.78+1.24*u,.32+2.84*S(.18,1.,u),3.95-1.37*u),(.0,.905-.55*u,.0),38,.009,.004,-5.*sin(u*pi))
        s.flash=.41*(1.-S(0.,.074,u))
        n=2780
        (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,91)
        u0=S(.12,1.,u-.12*d)
        start=arc(n,91,t*.41,.88,.43,1.)+V(-.21,.79,.0)
        th=6.283*a+2.87*b+.27*t
        radius=.457+1.23*b+.096*xx
        py=.086+.067*np.cos(th*5.+t)*b+.061*k
        P=np.stack([np.cos(th)*radius,py,np.sin(th)*radius],1)
        g=mix(start,P,u0[:,None])
        g[:,1]=np.maximum(g[:,1],.036)
        s.petals(g,0,.054,91,spin=.47,metal=.46)
        s.hero((.07*sin(t*1.37),1.375-.585*u,.997*(1.-u)+.082),1,.174,(.43*sin(t),.24+.47*u,t*.95),key=91,bright=1.32)
        for x,z,a in [(-.69,.2,.42),(.54,.34,.53),(.0,-.67,.65)]:
            s.ring(x,z,6.9*(u-a))
    else:
        import bow
        return bow.opening(s,t)
    return s
def reply(s,t):
    home(s,t)
    if t<225.819:
        u=(t-219.965)/5.854
        s.deep()
        s.look((.52*sin(4.*u),-1.85-1.73*u,3.31),(.0,-.36-1.61*u,.0),37,.009,.004,6.*u)
        for c,d in ((0,1),(1,-1)):
            n=1420 if not c else 790
            (a,b,e,f,g,h,j,k,l,m),(xx,yy,zz,w)=seeds(n,56+c)
            r=(.31+.91*b)*(1.-.44*c)
            th=a*tau+u*3.+1.9*b
            y=-.21-2.94*u+u*(.69*yy+.41*r)+.069*w
            P=np.stack((r*np.cos(th),y,r*np.sin(th)),1)
            s.petals(P,c,.058*(1.-.46*u),56+c,bright=1.-.53*u,spin=.65)
        s.hero((-.17,.24-u*.83,.07),0,.136,(.31,.61,.39*t),bright=1.27,key=77,metal=-1.)
    elif t<231.673:
        u=(t-225.819)/5.854
        s.look((-.44+.69*u,.19+.28*u,2.31-.65*u),(.0,.143,.0),34,.019,.005)
        s.sunset(.22*S(.24,1.,u))
        s.rain=.21*(1.-u)
        s.moon=.025+.08*u;s.dust=.14
        s.drop=((.0,.87-.77*S(.0,.54,u),.043),.082*(1.-S(.49,.61,u)),.91)
        s.hero((.023,.04,.017),1,.123,(.114,1.48,.18*t),key=44,metal=-1.)
        s.ring(.0,.04,t-228.69,1.75)
        s.ring(.0,.04,t-229.01,.78)
        s.ring(.0,.04,t-229.64,.43)
    elif t<237.527:
        u=(t-231.673)/5.854
        s.deep()
        s.look((.17*sin(4.*u),-1.0+.15*u,1.62-.44*u),(.09,-.52+.13*u,0.),38,.015,.004)
        s.cluster((.11,-.58-u,-.48),1,.39,.57,n=840,key=32,speed=.36,ang=.7,fade=1.-S(.22,1.,u))
        s.hero((.21-.31*u,-.61+.31*u,.04),0,.177,(.69,.73*cos(t),.62*t),bright=.73,key=44)
        s.flash=.1*S(.86,1.,u)
    elif t<243.381:
        u=(t-237.527)/5.854
        s.sunset(.26+.16*u);s.moon=.115
        s.look((.35-.39*u,.34+.08*u,1.33-.38*u),(.01,.079,0.),37,.026,.004)
        s.hero((.112,.05,.032),1,.137,(-.1,1.21,.04*t),key=46)
        s.hero((-.29+.17*u,.021+.05*S(.21,.92,u),-.13+.14*u),0,.115*S(.071,.61,u),(.1,1.46,-.38*t),key=77)
        s.ring(-.17,-.01,t-238.74,1.15);s.ring(-.17,.0,t-239.49,.6)
        s.dust=.071
    elif t<249.235:
        u=(t-243.381)/5.854
        s.sunset(.49+.28*u);s.moon=.168
        s.look((.001+.22*u,.83+.67*u,.12+.43*u),(.0,.06,.0),35,.013,.005,18.*u)
        # Allow for both curled rims. They move in on a common wave, then
        # stay almost tangent as the camera turns over them.
        reach=.157+.009*(1.-S(0.,.28,u))-.0022*S(.57,1.,u)
        for c,d in ((0,-1),(1,1)):
            a=.16+u*.85
            x=d*reach*cos(a);z=d*reach*sin(a)
            lift=.056+.010*sin(2.1*t)+.004*sin(3.*t+c)
            s.hero((x,lift,z),c,.145,(.15,1.32+.07*sin(4.*u),-a+d*.36),key=47+c)
        s.ring(.0,.0,t-244.5,1.13);s.ring(.0,.0,t-244.99,.82);s.ring(.0,.0,t-246.78,.41)
    else:
        u=(t-249.235)/9.765
        s.sunset(.79+.21*S(0.,1.,u));s.moon=.32;s.dust=.12
        s.look((.063+.57*u,.28+1.18*u,1.41+u*u*5.5),(.0,.064+.76*u,-.07-u*.43),33+u*6,.015-.011*u,.006)
        reach=.140-.006*S(0.,.52,u)
        for c,d in ((0,-1),(1,1)):
            s.hero((d*reach+.19*u,.06+.014*sin(2*t+c),-.84*u+d*.043),c,.142,(.29,1.32,1.-.42*u+d*.47),key=47+c)
        s.ring(.0,-.24,t-251.33,.79);s.ring(.11,-.65,t-254.84,.65)
        s.ring(.02,-.72,t-255.31,.43)
    return s
def story(s,t):
    if t<189.65:return heli(s,t)
    if t<219.965:return vessel(s,t)
    return reply(s,t)
