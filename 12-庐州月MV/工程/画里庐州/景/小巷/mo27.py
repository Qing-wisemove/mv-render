"""皴、染、界画。Generate the ink *key*, in silk coordinates (mm).
The three separations are carbon, green washes and iron/ochre. No scene
images or stock landscape assets. Long strokes are broken by the weave.
"""
from pathlib import Path
import math
import numpy as np
import cv2
from scipy.interpolate import CubicSpline
cv2.setNumThreads(1)
ROOT=Path(__file__).resolve().parent
r=np.random.default_rng(270022)
rand=r.uniform
P=44
H,W=60*P,82*P
a=np.zeros((H,W,3),np.uint8)
def coord(v):
    w=np.asarray(v,'f')
    return np.rint((w+[41,5])*P).astype('i').reshape(-1,2)
def col(c):
    if np.isscalar(c):c=(c,0,0)
    return tuple(round(float(k)*255) for k in c)
def fill(pts,c):
    cv2.fillPoly(a,[coord(pts)],col(c),cv2.LINE_AA)
def dot(x,y,b,d,c,ang=0):
    cv2.ellipse(a,tuple(coord([(x,y)])[0]),(max(1,round(b*P)),max(1,round(d*P))),ang,0,360,col(c),-1,cv2.LINE_AA)
def line(p,c,w=.052):
    cv2.polylines(a,[coord(p)],False,col(c),max(1,round(w*P)),cv2.LINE_AA)
def stroke(pts,c,w=.09,end=.023,jitter=.014):
    p=np.array(pts)
    n=max(6,round(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()*5))
    t=np.linspace(0,1,n)
    v=CubicSpline(np.linspace(0,1,len(p)),p)(t) if len(p)>2 else p[0]+t[:,None]*(p[-1]-p[0])
    v+=r.normal(0,jitter,(n,2))
    s=np.gradient(v,axis=0)
    rad=(w*(1-t)**.75+end*t)*r.uniform(.74,1.2,n)
    dw=s[:,::-1]*[-1,1]*(rad/(np.linalg.norm(s,axis=1)+1e-6))[:,None]*.5
    fill(np.concatenate([v+dw,(v-dw)[::-1]]),c)
def daub(x,y,rx,ry,n,k=.5,g=.36):
    # Groups of wet, ragged outline dots. A few lowered ink dots sit below them.
    for _ in range(n):
        u,v=r.normal(size=2)*.40
        if u*u+v*v>1.1:continue
        w=rand(.031,.185)
        den=rand(.25,.97)*max(.12,k-v*.27)
        dot(x+u*rx,y+v*ry,w,w*rand(.48,1.72),(den,rand(.12,g),0),rand(-40,40))

def hill(x,y,rx,ry,ink):
    t=np.linspace(-1,1,220)
    edge=(1-t*t)**1.7
    h=np.zeros_like(t)
    for i in (3,7,16,40,100):
        h+=np.interp(t,np.linspace(-1.,1.,i),r.normal(0,.19*(i/3)**-.70,i))
    v=np.c_[x+t*rx,y+ry*edge*(1.+h)]
    fill(v,(ink,ink*1.1,0))
    line(v,(ink*1.64,ink*1.2,0),.04)
    for j in range(8,212,2):
        X,Y=v[j]
        d=(Y-y)*rand(.16,.96)
        if d>.02:
            stroke([(X,Y),(X+rand(-.68,.6),Y-d*.35),(X-d*.56,Y-d)],(rand(.5,1.47)*ink,ink*1.64,0),rand(.03,.26),.025,.045)

for q in [(-20,38,27,9,.14),(5,38.8,19,5.6,.082),(29,37,26,11,.125),
          (19,34,18,7.4,.18),(-15,33,22,9,.192),(-33,29,21,8,.21)]:
    hill(*q)
# Fade the roots into wet mist
u=np.arange(H)/P-5
a[:]=np.uint8(a*np.clip(.16+(u[:,None,None]-34)*.107,.055,.94))
def grove(x,y,l,w,k):
    for j in range(5):
        X=x+rand(-w*.57,w*.57)
        Y=y+l*rand(.5,1.)
        m=rand(-.76,.76)
        stroke([(X,y),(X+.25*m,y+l*.5),(X+m,Y)],(k,.1,0),.16,.037)
        for _ in range(6):
            v=rand(.45,.94)
            h=X+m*v
            b=y+(Y-y)*v
            d=rand(-1.8,1.8)
            e=rand(.25,1.65)
            stroke([(h,b),(h+d*.61,b+e*.34),(h+d,b+e)],(k,.15,0),.078,.018)
            daub(h+d,b+e,rand(.6,2.15),rand(.45,1.5),35,k,.56)
for g in [(-14,28,10,11,.39),(5,30,8,12,.27),(18,28,10,13,.55),(-24,28,6,7,.32),(28,26,8,12,.36)]:grove(*g)

def window(x,y,w,h,k,warm=False):
    c=(.67*k,.025,.28) if warm else (.67*k,.05,.035)
    fill([(x,y),(x+w,y+.015),(x+w,y+h),(x,y+h)],c)
    if warm:
        fill([(x+.05,y+.06),(x+w-.045,y+.06),(x+w-.055,y+h-.081),(x+.04,y+h-.072)],(.108,.00,.90))
    for t in np.linspace(.11,.89,max(3,round(w/.194))):
        X=x+t*w
        line([(X,y+.03),(X+.009,y+h-.02)],(.93*k,.045,.084),.055)
    for t in [.03,.52,.93]:
        line([(x-.05,y+h*t),(x+w+.06,y+h*t)],(.92*k,.04,.13),.07)

def roof(x,y,w,h,slope,rise,k,hip=.13):
    # The front pitch bows a little, the gable projects past the plaster.
    t=np.linspace(0.,1.,100)
    lx=x-.057*w
    span=1.115*w
    def edge(t):
        return y+slope*(t-.5)+rise*(np.abs(2*t-1)**4-.38)+.033*np.sin(t*10.+x)
    apron=np.c_[lx+t*span,edge(t)]
    z=y+h
    top=np.c_[lx+span*(hip+t*(1-hip*1.74)),z+slope*(t-.5)*.82+rise*.49*np.abs(2*t-1)**5]
    fill(np.vstack([apron,top[::-1]]),(.624*k,.13,0))
    for f in np.arange(.1,1.,.16):
        q=apron*(1-f)+top*f
        line(q,(k*rand(.51,.69),.12,0),rand(.04,.11))
    for v in np.arange(.008,.999,.202/span):
        i=int(v*99)
        A,B=apron[i],top[i]
        bend=(A+B)*.5+[rand(-.032,.027),-.083*h]
        stroke([A,bend,B],(k*rand(.64,.97),.114,0),rand(.064,.118),.046,.009)
        # Brushed gaps and broken ends leave the roof matte.
        if rand()<.72:
            line([A+[.067,.035],bend+[.055,0],B+[.044,0]],(rand(.24,.48)*k,.095,0),.027)
        if i%3:dot(*A,.076,.068,(.9*k,.04,.045))
    for pts,rad,c in [(apron,.176,.94),(top,.147,.89),(top+[0,.105],.056,.34),(top+[0,.158],.054,.73)]:
        line(pts,(c*k,.09,.03),rad)
    for i in (0,-1):
        sg=-1 if i==0 else 1
        A,B=apron[i],top[i]
        stroke([A,(A+B)*.5+[0,-.086*h],B],(.925*k,.04,.04),.182,.076)
        stroke([B+[-sg*.65,0],B+[0,.014],B+[sg*.22,.22]],(.828*k,.042,.037),.17,.069)
    # Exposed rafters sit just under the drip.
    for j in np.arange(.02,.99,.318/span):
        X=lx+span*j
        Y=float(edge(j))
        line([(X,Y-.04),(X+.06,Y-.23)],(.82*k,.13,.05),.096)
    line(apron+[0,-.19],(.84*k,.09,.05),.065)

def house(x,y,w,h,roofh,side,k=.88,drop=.19,warm=-1,main=False):
    # Short front and a receding white gable. Distant houses have less ink.
    X=x+w if side>0 else x
    Y=y+h
    D=abs(side)
    F=1 if side>0 else -1
    wall=(rand(.038,.124)*k,.034,.048)
    fill([(x,y),(x+w,y+.04),(x+w,Y+.19),(x,Y+.29)],wall)
    if D>.0:
        v=[(X,y+.01),(X+side,y+D*.47),(X+side,Y+D*.47),
           (X+side*.53,Y+roofh*1.05),(X,Y+.19)]
        fill(v,(.256*k,.071,.023))
        line(v,(k*.70,.04,.04),.094)
        for t in (.18,.53,.83):
            u=X+t*side
            line([(u,y+t*D*.47),(u,Y+t*D*.47)],(.51*k,.14,.12),.083)
        line([v[2],v[3],v[4]],(.78*k,.102,0),.153)
    for j in [0,1]:
        X=x+w*j
        line([(X,y+.01),(X+rand(-.05,.05),Y)],(.83*k,.04,.15),.114)
    for v,c in [(.057,.62),(.28,.36),(.455,.22)]:
        stroke([(x-.08,y+v),(x+w*.45,y+v-.02),(x+w+.1,y+v)],(c*k,.1,.05),.137,.097)
    if not main:
        n=max(2,round(w/2.3))
        for i in range(n):
            X=x+w*(i+.5)/n
            if i==int(n*.6) and i!=warm:
                d=w/n*.48
                fill([(X-d*.5,y+.13),(X+d*.5,y+.11),(X+d*.5,y+h*.79),(X-d*.5,y+h*.79)],(.76*k,.037,.069))
                line([(X,y+.1),(X,Y-.42)],(.92*k,.045,.13),.06)
            elif rand()>.19 or i==warm:
                ww=rand(.38,.69)*w/n
                window(X-ww*.5,y+h*.37,ww,h*.407,k,i==warm)
            if i>0 and rand()>.28:
                line([(x+w*i/n,y+.09),(x+w*i/n+.02,Y-.17)],(.47*k,.07,.17),.072)
    else:
        for x0 in (x+.7,x+w-2.43):
            window(x0,y+1.87,1.68,2.38,.84,False)
    fill([(x-.18,Y-.21),(x+w+.14,Y-.31),(x+w,Y-.58),(x,Y-.67)],(.42*k,.11,.08))
    line([(x-.09,Y-.42),(x+w+.23,Y-.47)],(.775*k,.065,.14),.13)
    for j in range(round(w*2.3)):
        q=rand(x,x+w)
        l=rand(.12,.8)
        stroke([(q,y+.22),(q+rand(-.09,.09),y+l)],(rand(.12,.35)*k,.16,.0),rand(.04,.18),.017)
    roof(x,Y,w,roofh,drop,min(.48,roofh*.189),k,rand(.044,.158))


# Roofs climb away on either side, with overlapping gables and court walls.
for h in [(-21,31.4,7,2.85,1.7,-1.15,.54,.36),(-11.2,32.4,6.3,3.25,1.8,1.36,.56,-.23),
          (-5.4,33,7.3,3.2,1.72,1.4,.54,-.16),(10,32.8,8.4,3.2,2.29,-1.82,.56,-.18),
          (16.9,30.7,5.6,2.49,1.93,1.3,.62,.14),(-27.2,27.5,8.01,2.6,1.51,1.5,.51,.20),
          (-17.8,28,7.12,3.76,2.7,2.6,.74,.43,0),(-10.72,27.3,8.7,4.59,2.44,1.67,.78,.41),
          (15.5,26.4,9.13,3.7,2.25,1.6,.72,-.37),(24.7,25.4,6.9,3.12,1.99,-1.78,.61,-.32)]:
    house(*h)
# Dark copses weaving between the roofs.
for g in [(-14.8,25.8,6.08,3.2,.55),(11.13,28.9,6.12,3.7,.48),(21.5,23.6,5.81,4.6,.65),(-1.84,27,5.,3.8,.51)]:
    grove(*g)
# An old lane, crooked course of flags narrowing to the threshold. A tiny
# sliver of the street continues round the bend at right.
bank=[(-40,16),(-32,15.37),(-28,15.5),(-25,16.11),(-22,17.2),(-19.2,17.6),(-14.8,19.4),(-10,19.97),(-4,19.78),(-.4,18.06),(2.38,17.69),(10.2,17.3),(17,16.24),(19,16.48),(23,16.06),(28,18.1),(40,20.4)]
fill(bank+[(39,26),(17,28),(6.7,31.5),(-8,27.3),(-39,27)],(.235,.19,.0))
for z in range(4):
    v=np.array(bank)+[0,-z*.23]
    line(v,(rand(.276,.62),.21,.036),rand(.11,.22))
for j in range(960):
    x=rand(-30,30)
    y=np.interp(x,*np.array(bank).T)+rand(-.71,1.57)
    stroke([(x,y),(x+rand(.13,.64),y+rand(-.16,.14))],(rand(.21,.72),rand(.24,.85),0),rand(.03,.166),.018,.02)
road=[(-3,18.52),(4.85,18.3),(8.9,21.4),(6.73,25.71),(6.16,27.36),(8.4,29.5),(2.02,29.7),(2.32,27),(1.4,25.12),(2.9,22.5),(.41,20.61)]
fill(road,(.074,.044,.04))
for k in range(18):
    t=k/18
    y=18.64+10.89*(t*(1.43-.43*t))
    b=np.interp(y,[18.64,21.38,23.51,26.43,29.5],[1.64,4.15,4.72,3.88,4.19])
    w=3.42-(y-18.)*.148
    p=rand(.027,.116)
    stroke([(b-w,y+p),(b+.1,y-.05),(b+w*.95,y+.092)],(rand(.195,.44),.11,.0),rand(.04,.095),.027,.021)
    for i in range(3):
        X=b+w*rand(-1,1)
        stroke([(X,y+.04),(X+rand(-.26,.14),y+rand(.3,.58))],(rand(.18,.34),.077,.036),.064,.02)
    for side in [-1,1]:
        daub(b+w*side,y,.8,.39,6,.39,.42)
for z in [0,.36,.76]:
    stroke([(1.77-z*.33,28.93-z),(4.,28.95-z),(6.12+z*.36,29.-z)],(.5,.088,0),.137,.032)
# The central gate. Dimensions taken from the actual door. Close enough
# to see the paired hoops, four ranks of nails, and a pale step.
house(-.96,29.,10.14,6.17,2.42,1.18,.99,-.036,-1,True)
for k in [-1,1]:
    X=4+k*1.4
    fill([(X-.145,28.97),(X+.148,28.97),(X+.142,34.41),(X-.148,34.42)],(.78,.043,.213))
    line([(X-.08,29.11),(X-.065,34.23)],(.50,.11,.28),.037)
    for j,l in enumerate([0,.167,.339,.526]):
        if j==3:break
        x=4+k*2.36*l
        x1=4+k*2.36*[.167,.339,.526][j]
        fill([(x,29.04),(x1,29.06),(x1,34.09),(x,34.09)],(.74+rand(-.035,.035),.12,0))
        for _ in range(18):
            u=rand(0.,1.)
            v=x*(1-u)+x1*u
            q=rand(29.07,33.54)
            line([(v,q),(v+rand(-.025,.025),min(34.04,q+rand(.25,2.3)))],(rand(.57,.86),.116,.045),.025)
        line([(x,29.07),(x,34.11)],(.959,.027,.0),.057 if not j else .033)
        for z in [.227,.66,1.301,1.754]:
            xx=4+k*2.36*[.081,.245,.432][j]
            yy=29+2.36*z
            dot(xx,yy,.062,.06,(.94,.024,.05))
            dot(xx-.011,yy+.013,.036,.033,(.39,.013,.55))
    X=4+k*.366
    dot(X,31.41,.24,.236,(.932,.03,.073))
    dot(X-.023,31.44,.169,.16,(.427,.027,.47))
    t=np.linspace(0,math.tau,24)
    line(np.c_[X+.174*np.cos(t),31.22+.175*np.sin(t)],(.26,.061,.58),.046)
    for _ in range(21):
        xx=4+k*rand(.02,1.22)
        zz=rand(.056,.36)
        stroke([(xx,29.02),(xx+rand(-.09,.09),29.05+zz),(xx+rand(-.20,.2),29.06+zz)],(.56,.68,.02),.052,.013)
line([(2.38,34.27),(5.61,34.3)],(.88,.013,.145),.255)
line([(2.19,34.44),(5.81,34.46)],(.65,.032,.263),.082)
# The entrance walls turn towards the water. Uneven runs of tiles on walls.
def wall(A,B,h):
    u,v=np.array(A),np.array(B)
    p,q=u+[0,h],v+[0,h]
    fill([u,v,q,p],(.146,.071,.037))
    for i in range(80):
        t=rand()
        d=u+t*(v-u)
        stroke([d,d+[rand(-.25,.24),rand(.1,h*.72)]],(rand(.092,.28),.133,.04),rand(.04,.163),.018)
    for z,c,w in [(.0,.72,.16),(.21,.46,.11),(h-.23,.66,.113),(h,.79,.22),(h+.22,.4,.058)]:
        line([u+[0,z],v+[0,z]],(c,.082,.046),w)
    for t in np.arange(0.,1.,.036):
        d=p+(q-p)*t
        line([d+[.10,-.08],d+[-.07,.32]],(rand(.4,.85),.14,.021),.11)
wall((-1.7,24.1),(2.23,28.99),2.1)
wall((5.75,29.03),(10.59,24.19),2.21)
for h in [(-22.8,22,8.75,4.27,2.36,1.7,.79,.47),(-15.88,21.2,8.83,4.28,2.46,-2.,.86,.43),
          (-7.86,22.16,8.65,4.74,3.01,1.31,.904,.59,1),(8.80,22.23,10.2,4.55,3.27,-2.04,.91,-.84),
          (17.63,20.42,7.73,4.61,2.9,-1.72,.81,-.61),(25.47,20,9.65,3.87,2.38,2.,.76,-.04),
          (-28.14,18.82,8.51,3.27,2.11,-1.8,.81,.26),(-13.8,19.75,8.17,3.58,2.21,1.28,.86,.61),
          (9.5,17.91,8.42,3.67,2.45,-1.12,.92,-.72,2)]:
    house(*h)
for z in np.linspace(0,1,8):
    y=16.52-z*2.19
    stroke([(5.63+z*.58,y),(8.47-z*.47,y-.07),(10.51-z*.23,y-.26)],(rand(.246,.49),.13,.0),.103,.043)
for x,y in [(-3,19.16),(7.99,20.23),(9.97,16.77),(-17.81,19.1),(16.6,16.4),(-2.16,23.16)]:
    for j in range(13):
        daub(x+r.normal(0,1.05),y+r.normal(0,.52),rand(.53,1.71),rand(.39,1.01),33,rand(.45,.89),.73)


# Willows are built branch by branch. Paired, narrow leaf marks never form
# a continuous curtain. The heavier ones gather along the old boughs.
def willow(x,y,scale,sign):
    def at(p):
        return np.array([x,y])+np.array(p)*[scale*sign,scale]
    roots=[(0.,0.),(.67,3.52),(.78,5.7),(.35,7.15),(1.74,9.01),(3.1,10.1)]
    trunk=at(roots)
    stroke(trunk,(.86,.11,.03),.91*scale,.106,.036)
    for _ in range(8):
        p=trunk[:r.integers(3,7)]+r.normal(0,.08,trunk.shape)[:1]
        stroke(p+[rand(-.29,.29)*scale,0],(rand(.37,.89),.131,.092),rand(.022,.114)*scale,.018,.054)
    for j in range(7):
        stroke([at((.31,.71)),at((rand(-.73,.6),.09)),at((rand(-1.32,1.37),-.24))],(.748,.153,.03),.29*scale,.028)
    for j,path in enumerate([
        [( .89,9.1),(-1.4,11.7),(-5.1,12.7),(-8.63,12.5)],
        [(-.45,7.9),(-2.36,9.6),(-6.8,9.83),(-8.12,8.87)],
        [(1.22,8.02),(3.17,10.64),(7.12,11.28),(9.6,10.55)],
        [( .87,9.97),(1.86,13.57),(5.33,14.28),(6.9,14.14)],
        [(1.14,9.17),(3.14,8.41),(5.81,9.01),(7.78,8.12)],
        [(-.9,11.14),(-2.1,13.42),(-4.6,14.69),(-6.54,13.8)]]):
        start=trunk[[3,2,3,4,3,4][j]]
        q=np.vstack([start,at(path)])+r.normal(0,.245*scale,(5,2))
        q[0]=start
        stroke(q,(rand(.68,.89),.15,.042),.425*scale,.033,.031)
        for n in range(10):
            t=rand(1.4,3.96)
            b=int(t)
            A=q[b]+(q[b+1]-q[b])*(t-b)
            U=A+[rand(-1.7,1.7)*scale,rand(.04,1.15)*scale]
            stroke([A,(A+U)*.5+[0,rand(.057,.49)*scale],U],(.67,.23,.042),.094,.024)
            daub(*U,1.52*scale,.89*scale,19,.652,.85)
            for _ in range(r.integers(1,4)):
                t=np.linspace(0,1,29)
                L=rand(1.36,6.56)*scale
                bend=rand(-1.0,1.0)
                Z=U[1]-L*t+.39*np.sin(t*2.9)*scale
                X=U[0]+scale*(t*rand(-1.34,.05)+bend*(1-np.exp(-t*5))+.126*np.sin(t*6+L))
                branch=np.c_[X,Z]
                k=rand(.30,.69)
                line(branch,(k,.52,.01),rand(.016,.062)*scale)
                for l in range(2,27,r.integers(2,5)):
                    if rand()<.18:continue
                    A=branch[l]
                    u=rand(.086,.22)*r.choice([-1,1])
                    H=rand(.23,.52)
                    B=A+np.array([u,-H])*scale
                    fill([A,.58*A+.42*B+[.045*scale,0],B,.61*A+.39*B-[.043*scale,0]],(k*rand(.69,1.22),rand(.46,1.),0))
willow(-20.67,17.65,1.27,1)
willow(20.10,16.15,1.09,-1)
willow(11.40,24.31,.57,1)
willow(-4.14,19.77,.64,-1)
# A short cambered span, piers and weathered rail. Two shrunk spacings at
# the landings. The bridge goes from the near shoal to the mouth of the lane.
def bridge():
    def q(t,d=0.):
        t=np.asarray(t)
        return np.stack([-18.8+18.9*t,13.45+4.68*t+1.66*np.sin(t*math.pi)+d],-1)
    t=np.linspace(0,1,134)
    for k in (.224,.55,.817):
        x,y=q(k)
        for skew in [-.51,.49]:
            u=x+skew
            h=1.51*(1.-k)+1.51
            stroke([(u,y-.24),(u+.06,y-h)],(.884,.096,.039),.358,.263)
            stroke([(u-.051,y-.35),(u+.024,y-h)],(.417,.102,.03),.091,.066)
        stroke([(x-.57,y-.64),(x+.44,y-h+.08)],(.765,.143,.071),.169,.089)
    fill(np.vstack([q(t,.14),q(t,-.51)[::-1]]),(.787,.103,.049))
    fill(np.vstack([q(t,.36),q(t,.82)[::-1]]),(.192,.109,.081))
    for u in np.arange(.0,.99,.021):
        line([q(u,.34),q(u-.012,.87)],(.404,.13,.081),.043)
    for d in (.86,.02):
        for l,c,w in [(0,.92,.141),(.48,.66,.091),(1.03,.805,.112)]:
            line(q(t,l+d),(c,.029,.221),w)
        for j,u in enumerate(np.linspace(0,1,13)):
            z=rand(1.17,1.32)
            x,y=q(u,d+z)
            line([q(u,d-.08),(x,y)],(.88,.03,.149),.14)
            dot(x,y,.112,.09,(.64,.057,.19))
    line(q(t,-.42),(.91,.034,.16),.16)
    line(q(t,-.18),(.46,.018,.46),.10)
bridge()
# Broken reflections in the stream. The wash in the water is quieter than
# the shore and breaks into fine horizontal striations.
p=a.copy()
for x in range(4,W-4):
    x0=x/P-41
    level=np.interp(x0,*np.array(bank).T)
    if x0<.7:level=min(level,12.97+(x0+18.8)*.14)
    for n in range(0,19):
        y=level-r.random()**1.46*8.16
        i=round((y+5)*P)
        if a[i,x,0] or i<1: continue
        j=round((2*level-y+5)*P)
        c=p[j,min(W-1,max(0,x+int(r.normal(0,10)))),:].astype('f')/255
        if c[0]>.04:
            a[i,x:x+r.integers(3,29)]=np.uint8(np.clip(c*rand(.21,.66)*255.,0.,255))
for _ in range(650):
    x=rand(-28,24)
    y=rand(5,17.3)
    if x<-2 and y>13.2 or x>3 and y>15.2:continue
    stroke([(x,y),(x+rand(.25,2.71),y+rand(-.072,.16))],(rand(.052,.306),.16,.0),rand(.036,.127),.018,.013)
for x in [-24.,-18.4,16.7,22.9]:
    y=rand(10.71,13.74)
    for j in range(60):
        q=x+rand(-2.4,2.51)
        stroke([(q,y),(q+rand(-.74,.04),y+rand(1.2,3.87))],(rand(.33,.801),.29,0),.088,.019)
        daub(q,y,.62,.39,6,.52,.52)

# The near abutment rises out of a low tongue of bank. Some piles can be
# seen twice through the wash but no part of the deck ends in open water.
lip=[(-32,12.2),(-27,13.02),(-25.2,12.81),(-22.66,12.31),(-21.3,13.06),
     (-19.57,13.60),(-18.69,13.41),(-18.15,12.84),(-16.9,12.51),
     (-16.2,12.16),(-15.6,11.73),(-16.25,11.27),(-18.36,10.79),(-22.3,10.12),(-28.3,9.21)]
fill(lip,(.253,.285,.02))
for j in range(3):
    stroke(lip[6:]+np.array([-.15*j,-.236*j]),(.67-.11*j,.203,.04),.167-j*.037,.023,.074)
for j in range(270):
    X=rand(-26.,-16.5)
    y=rand(10.6,12.24)+.075*(X+22)
    l=rand(.12,.42)
    stroke([(X,y),(X+l,y+rand(-.17,.17))],(rand(.16,.79),rand(.1,.64),0),rand(.041,.152),.031,.03)
for j in range(4):
    x=-19.1-.47*j
    line([(x-.15,13.11-j*.19),(x+.28,13.55-j*.17)],(.57,.16,.06),.083)
for X,Y in [(-20.8,11.54),(-22.68,12.05),(-18.55,11.51),(-24.17,11.1)]:
    for i in range(5):daub(X+rand(-.86,.68),Y+rand(-.47,.15),1.17,.81,26,.69,.68)

# Soft edge of the ink in cracked size. Distort individual strokes by
# fractions of a thread, much less than the smallest gate fitting.
def field(w,h):
    return cv2.resize(r.standard_normal((h,w),dtype='f'),(W,H),interpolation=cv2.INTER_CUBIC)
def flex():
    return 1.38*field(61,50)+.61*field(450,230)+.50*field(1503,841)+.27*field(2341,2234)
y,x=np.indices((H,W),'f')
ink=cv2.remap(a,x+flex(),y+flex(),cv2.INTER_LINEAR).astype('f')/255
tex=.047*field(136,98)+.065*field(681,474)+.072*field(1732,1140)+.062*field(247,2144)
ink=.79*ink+.13*cv2.GaussianBlur(ink,(0,0),1.9)+.08*cv2.GaussianBlur(ink,(0,0),5.5)
ink*=np.clip(1+tex,.48,1.32)[:,:,None]
# Through the distant mist strokes die away before the edge of the key.
edge=np.clip(np.minimum(np.minimum(x,W-x)/(7*P),np.minimum(y,H-y)/(5*P)),0,1)
ink*=edge[:,:,None]
out=ROOT/'fen27'
out.mkdir(exist_ok=True)
cv2.imencode('.png',np.rint(np.clip(ink[::-1,:,::-1],0,1)*255).astype('u1'),[cv2.IMWRITE_PNG_COMPRESSION,3])[1].tofile(str(out/'mo.png'))
print('ink',W,H,flush=True)

