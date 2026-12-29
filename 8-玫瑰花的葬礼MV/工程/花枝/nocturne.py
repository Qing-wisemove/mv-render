"""The moving keys, a hand woven from blue petals, and a lacquer concert grand."""
from bench import *
from track import ride
# Measured percussion onsets in the supplied take, quantized to the picture grid.
PULSE=np.array([123.380,124.116,124.837,125.570,126.308,127.039,127.768,128.501,129.237,129.960,130.696,131.429,132.153,132.886,133.617,134.353,135.086,135.822,136.545,137.278,138.014,138.745,139.476,140.209,140.945,141.668,142.419,143.135,143.857])
PULSE=np.rint(PULSE*48)/48
def beat(t):return float(np.interp(t,PULSE,np.arange(len(PULSE))))-12.
W=.026
def xkey(j):return (j-25.5)*W
gold='f2ba5e';night='150815';ruby='4c111f'
@lru_cache(None)
def curve():
    # The straight bass rim, bent tail, cove and treble cheek.
    pts=[]
    def cubic(*ctrl):
        a,b,c,d=np.asarray(ctrl);t=np.arange(16)[:,None]/16.
        pts.extend(a*(1.-t)**3+3.*b*t*(1-t)**2+3.*c*t*t*(1-t)+d*t**3)
    cubic((-.736,-.017),(-.741,-.82),(-.732,-1.326),(-.721,-1.664))
    cubic((-.721,-1.664),(-.712,-2.142),(.058,-2.267),(.165,-1.679))
    cubic((.165,-1.679),(.259,-.981),(.744,-1.431),(.744,-.748))
    cubic((.744,-.748),(.744,-.616),(.744,-.222),(.744,-.017))
    return np.array(pts+[(.744,-.017)])
def lid_at(x,z):return V(-.744+(x+.744)*.81,1.044+(x+.744)*.5864,z)
def black(j):return j<51 and (j-2)%7 in [0,1,3,4,5]
TOP=.765
DIP=.0105
# Strike cues are gestures against the drum transients. They do not encode the music.
SUB=np.rint(np.array([125.206,128.142,129.603,131.073,131.796,136.914,139.848,140.768,141.309,142.778])*48)/48
IMPACT=np.sort(np.r_[PULSE[3:-1],SUB[1:-1]])
# Block movements are animated to the mixed recording's rhythm. They are
# spatial choreography, not a score. A hand can only move sideways after release.
@lru_cache(None)
def moves(left):
    if left:
        c=PULSE[2:26]
        x=[9,17,7,15,21,13,6,16,21,12,8,16,5,15,20,12,6,17,21,15,8,14,21,9]
    else:
        c=np.sort(np.r_[PULSE[3:25],SUB[[1,2,3,4,5,6]]])
        x=[40,33,28,32,37,44,40,35,28,34,40,46,39,33,28,35,41,33,28,37,43,36,29,33,41,46,38,32]
    assert len(x)==len(c)
    return np.asarray(c),np.array(x)
def gestures(t,left=False):
    c,x=moves(left)
    j=int(np.clip(np.searchsorted(c,t+.05)-1,0,len(c)-1))
    duration=.177 if left else .083
    u=t-c[j]
    fire=S(-.044,0.,u)*S(duration+.054,duration,u)
    tap=S(-.083,-.044,u)*S(duration+.086,duration+.054,u)
    lift=S(c[j]+duration+.062,c[j+1]-.062,t) if j<len(x)-1 else .0
    travel=sin(pi*lift)
    ix=min(j+1,len(c)-1)
    pos=x[j]+(x[ix]-x[j])*lift
    # Airborne fingers open on an accent, with no sliding across held keys.
    arc=(.058 if left else .043)+.0049*abs(x[ix]-x[j])
    if j<len(x)-1 and c[j+1]-c[j]<.43:arc*=.72
    rest=(1.-S(c[0]-.61,c[0]-.036,t))*.165+S(c[-1]+duration+.09,c[-1]+.669,t)*.132
    bounce=arc*travel+rest
    roll=travel*np.sign(x[ix]-x[j])*.014
    which=(j*3+int(left))%5
    fingers=np.arange(5)
    down=np.array((fingers==which)|((fingers==(which+2)%5)&(left or j%3==1)),float)
    return pos,down*fire,down*tap,bounce,roll
@lru_cache(None)
def smooth(n,k):
    u=np.linspace(.0,n-1,(n-1)*k+1)
    i=np.minimum(n-2,u.astype(int));r=(u-i)[:,None]
    points=np.eye(n)
    p,a,b,q=points[np.maximum(0,i-1)],points[i],points[i+1],points[np.minimum(i+2,n-1)]
    return a+(b-p)*.5*r+(2*p-5*a+4*b-q)*.5*r*r+(-p+3*a-3*b+q)*.5*r*r*r

def distance_hand(t,left=False):
    b=beat(t)
    base,strike,touch,hover,roll=gestures(t,left)
    Y=TOP+hover
    x0=xkey(base)
    H=.058+.004*cos(b*pi)+.006*sin(.51*pi*b)+.08*hover
    z0=.218+.005*sin(.5*pi*b)+.211*hover
    wrist=V(x0+.017+.008*cos(.85*b)+roll,Y+H+.0049*sin(pi*b)+.18*hover,z0+.057)
    p=V(x0+.011+roll*.5,Y+H,z0)
    branches=[]
    for i in range(5):
        key=base+i-2
        r=(.00935,.00824,.00814,.00789,.00706)[i]
        h=(.152,.128,.117,.123,.143)[i]
        x=xkey(key)
        high=(.016+.0071*(1.+sin(2.73*b+i*1.57))+.011*sin(2.18*b-i)**2)*(1.-touch[i])
        y=Y+high-DIP*strike[i]*(h+.063)/.2255
        tip=V(x,y+r,h)
        if i==0:
            A=p+V(-.019,-.006,.029)
            B=V(x+.016,Y+.036+.79*high-.006*strike[i]+.21*hover,.196)
            C=tip+V(.006,.0132,.023)
            width=[.012,.0142,.011,.0103,.0095,r,r*.83,.00002]
        else:
            q=i-2.5
            A=p+V(.019*q,.0,-.017+.0045*q*q+.011*(i==4))
            B=V(lerp(A[0],x,.56),Y+.051+.82*high-.006*strike[i]+.004*cos(q),lerp(A[2],h,.615))
            C=tip+V(.001*(-q),.0222-.002*(i==4),.0061+.217*high)
            width=[r*1.245,r*1.19,r*1.09,r*1.037,r*.949,r,r*.763,.00002]
        end=tip-unit(C-tip)*r
        pts=[A,lerp(A,B,.61),B,lerp(B,C,.49),C,tip,lerp(tip,end,.65),end]
        branches.append(smooth(len(pts),6)@np.array(pts))
    paths=np.array(branches)
    if left:
        paths[:,:,0]=2.*x0-paths[:,:,0]
        wrist[0]=2.*x0-wrist[0]
    sign=-1. if left else 1.
    return paths,wrist,strike,touch,base+sign*np.arange(-2,3),sign

def hand(t,left=False):
    if t>=131.969:return distance_hand(t,left)
    from phrasing import solo
    a=solo(t,left)
    if t<131.746:return a
    b=distance_hand(t,left)
    u=S(131.746,131.969,t)
    return (*[lerp(p,q,u) for p,q in zip(a[:4],b[:4])],b[4],a[5])

@lru_cache(None)
def garden():
    pts=[];rpy=[];sizes=[]
    rand=np.random.default_rng(1897)
    # Red petal ranks along the bent rim and lid, fanned like the scales of a bud.
    v=curve()
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    for i,u in enumerate(np.arange(.0,d[-1],.029)):
        x,z=(np.interp(u,d,c) for c in v.T)
        dx,dz=np.gradient(v,axis=0)[np.searchsorted(d,u)]
        yaw=atan2(-dz,dx)
        for j in range(11):
            pts.append(V(x,.666+j*.032,z)+V(sin(yaw),0,cos(yaw))*(.021+.007*sin(i*2.4+j)))
            rpy.append((yaw+.38*cos(3*i+j),.52+.14*sin(j*1.32+i),3.19+.19*sin(.69+i*1.37)))
            sizes.append(.028)
        pts.append(lid_at(x,z)+V(-.006,.013,.0));rpy.append((yaw,.986,1.46));sizes.append(.03)
    # Arc of roses on the lid.
    for j in range(1119):
        h=.439*sqrt(j/1119.)
        a=2.4*j+1.37*h
        x=-.217+h*cos(a);z=-.731+1.231*h*sin(a)
        pts.append(lid_at(x,z)+V(-.586,.81,.0)*(.028+.106*(1.-h/.425)**2))
        rpy.append((-pi*.5,1.06+.316*sin(a)-.33*(1.-h/.425),a+1.4));sizes.append(.0267)
    return np.stack(pts),np.array(rpy),np.array(sizes)
def garment(s,t,grow):
    v,angles0,r=garden()
    a,b,c=seedsA(len(r),971)
    k=np.clip(grow*1.74-.74*a,0.,1.)
    k=k*k*(3.-2.*k)
    w=1.-k;h=a*6.28+1.63*t
    pos=v+w[:,None]*np.stack([1.13*np.cos(h)+.44*c,.77*b+.37*np.sin(h),1.17*np.sin(h)-.367],1)
    s.petals(pos,1,r*(.261+.76*k)*grow,468,bright=.846+.46*a,spread=.103,metal=.243,close=True,rpy=(angles0+w[:,None]*np.array([2.7,1.17,3.61])).T)

def seedsA(n,key):
    from wind import seeds
    return seeds(n,key)[0][:3]

def strings(s,t,b,k):
    if k<.001:return
    import harp
    size=.723
    T=M((-1.95,.065+.041*sin(1.631*t),-.816),ry=.34+.057*sin(1.342*t),k=size)
    a=harp._instrument().copy()
    x,y,z=a[:,:3].T
    u,f,h=seedsA(len(a),893)
    d=(1.-k)*(1.1+u)
    a[:,:3]+=d[:,None]*np.stack([np.cos(t+f*tau)-.53,.78*h+.31*np.sin(u*12),.64*np.sin(t+f*tau)],1)
    az=atan2(T[0,2],T[2,2])
    a[:,4]+=az+d
    g=s.petals(a[:,:3]@T[:3,:3].T+T[:3,3],0,a[:,3]*size*k,983,bright=a[:,7],rpy=a[:,4:7].T,spread=.076,metal=.22,close=True)
    g[:,11]=a[:,8]
    if k<.62:return
    A,B,H=harp._pins(harp._X)
    z=np.linspace(.0,1.,21)
    for j in range(22):
        q=(b-j/11.)%2.
        p=A[j]+(B[j]-A[j])*z[:,None]
        p[:,2]+=.046*np.sin(pi*z)*sin(34.*q)*np.exp(-3.77*q)
        s.trails.append((p@T[:3,:3].T+T[:3,3],2,.009,float(S(.62,.991,k)*(.89+1.03*np.exp(-6.2*q)))))
    u=np.linspace(.0,1.,139)
    theta=(b-u*.79)*pi
    P=np.stack([.77*np.sin(theta),1.44+.372*np.sin(theta),.27+.127*np.cos(theta)],1)
    s.petals(P@T[:3,:3].T+T[:3,3],1,.028*size*(1.-u**2)*k,31782,spin=1.,bright=1.1,close=True)

def stage(s,t):
    import drumset,axe,residue,relic
    b=beat(t)
    night=S(129.41,132.03,t)
    outro=S(139.61,143.73,t)
    g=S(123.342,125.333,t)*S(143.643,140.88,t)
    h=S(124.337,125.43,t)*S(141.26,140.06,t)
    residue.night(s)
    if t<132.155:relic.glass(s,2)
    else:
        s.vista=1.;s.squall=.91;s.latitude=.36;s.moon=.0
        s.galaxy=.63+.24*outro;s.metro=.0;s.dust=.21
        s.fw=2;s.ft=t-132.155
    s.gilt=.791;s.velvet=.806;s.dust=.194
    s.power=.97;s.ex=.934
    s.sun=V(-.31,.391,-.737)
    s.key=(1.,.816,.856)
    keys=np.zeros(52)
    tips=[]
    for left in (True,False):
        paths,wrist,strike,touch,center,sign=hand(t,left)
        hits=np.rint(center).astype(int)
        np.maximum.at(keys,hits,strike)
        tips.append(filigree(s,t,h,paths,wrist,strike,touch,center,sign))
    garland(s,t,g,keys)
    if 124.81<t<131.962:aftertouch(s,t,keys,g)
    tips=np.array(tips)
    if g>.001:
        s.rose(lid_at(-.198,-.769)+V(-.586,.81,.0)*.109,1,.342*g,V(-.586,.81,.0),.183,.98)
    garment(s,t,g)
    if 123.374<=t<125.61:
        from wind import seeds
        (u,v,z,a,c,d,*_),rnd=seeds(1160,803)
        age=t-123.374
        gate=np.clip((age-.21*u-.272*c)/1.73,.0,1.)
        r=1.1*(1.-.53*gate)+.21*np.sin(4.36*gate+v*6.2)
        an=z*6.283+age*1.8
        Q=np.stack([r*np.cos(an),.78+.21*rnd[1]+.66*np.sin(2*an)*(.86-gate),r*np.sin(an)-.217],1)
        Q[:,1]=np.maximum(.041,Q[:,1])
        Q=Q*(1.-gate[:,None])+garden()[0][::2][:len(Q)]*gate[:,None]
        size=(.013+.047*d)*np.clip(1.18-gate*1.274,0.,1.)
        for idx in (0,1):
            s.petals(Q[idx::2],idx,size[idx::2],71+idx,bright=.97,metal=.41,spin=1.26,close=True)
    if t>=132.155:
        a=S(143.009,140.62,t)
        lift=.386*S(134.6,137.68,t)
        drumset.play(s,t,b,M((.812+.415*S(135.,137.79,t),lift,-2.83),ry=-.113,k=.838),a)
        axe.play(s,t,b,M((1.844,.014,.146),ry=-.346,k=.743),S(132.06,133.612,t)*a)
        strings(s,t,b,S(132.681,134.386,t)*a)
        # The departing columns carry the two colours back into orbit.
        if outro>.0:
            P=V(0.,1.04+.44*outro,-.351)
            residue.coil(s,P,2.87-1.732*outro,t-139.6,.91*outro,.83,.7,.537)
            residue.river(s,t,P,2.27-.834*outro,outro,1.896,.49,875)
        for i,u in enumerate([0.,2.,4.,6.,8.,10.]):s.ring((1.2 if i%2 else -1.4),-.63,(b-u)*.73,.817)
    else:
        s.ring(0.,.07,t-123.38,.88);s.ring(.39,-.26,t-124.116,.976)
        s.ring(-.37,-.19,t-124.837,.831)
    if t<126.301:
        ride(s,t,(123.374,-1.736,.079,2.951,-.353,.31,-.121,42.,.005,.008,-5.),
           (124.84,-1.87,1.11,1.892,.023,.818,-.36,39.,.006,.007,-2.),
           (125.565,-.579,1.695,1.146,.0,.833,.086,44.,.004,.004,3.),
           (126.301,-.57,1.35,.75,-.092,.815,.171,42.,.002,.0017,4.))
    elif t<129.44:
        ride(s,t,(126.301,-.312,1.242,.98,-.181,.821,.187,43.,.0021,.0024,2.6),
           (127.22,-.147,1.375,.599,-.096,.812,.176,38.,.0021,.0017,.67),
           (127.973,-.012,1.321,.544,.028,.828,.181,41.,.002,.0018,-2.),
           (128.62,.052,1.786,.524,.064,.826,.185,41.,.002,.002,-4.),
           (129.536,.072,1.742,.495,-.094,.823,.202,43.,.002,.0017,-2.9),
           (130.691,.223,1.256,.759,.033,.831,.182,38.,.0018,.002,-3.1))
        s.focus=float((V(.0,.814,.193)-s.eye)@unit(s.at-s.eye))
    elif t<130.691:
        ride(s,t,(129.44,-.279,1.277,.941,.005,.824,.146,46.,.0013,.0014,-6.),
           (129.958,-.113,1.194,.824,-.048,.822,.152,42.,.0012,.0012,-2.),
           (130.691,.067,1.309,.65,.056,.819,.162,44.,.0014,.0014,6.))
        s.focus=float((V(.0,.814,.166)-s.eye)@unit(s.at-s.eye))
    elif t<132.155:
        ride(s,t,(130.691,.117,1.663,.379,.019,.826,.177,41.,.002,.001,-13.),
           (131.431,.369,1.891,.683,.056,.841,.178,45.,.002,.0016,-3.),
           (132.155,1.748,1.945,1.868,.1,.873,-.324,43.,.004,.005,6.2))
    elif t<133.618:
        ride(s,t,(132.155,2.218,.671,-1.48,.73,.804,-2.693,46.,.006,.002,-7.48),
            (132.89,1.664,1.26,-1.197,.879,.836,-2.68,45.,.008,.004,-2.16),
            (133.618,.802,1.29,-1.268,.654,.76,-2.64,48.,.004,.003,3.81))
    elif t<135.081:
        ride(s,t,(133.618,1.793,1.482,1.339,1.987,.806,.211,37.,.003,.005,8.1),
            (134.353,2.313,1.376,1.978,1.891,1.06,.139,41.,.003,.004,-1.9),
            (135.081,2.118,1.235,2.996,1.445,1.053,-.114,41.,.005,.006,-5.))
    else:
        ride(s,t,(135.081,-3.241,.886,2.283,-1.66,1.064,-.383,42.,.005,.007,-6.5),
            (136.54,-2.18,1.361,4.316,.018,.991,-.644,44.,.004,.006,-2.),
            (138.01,.161,2.72,4.48,.028,1.093,-.631,43.,.005,.003,1.1),
            (139.47,1.918,2.896,3.82,.084,1.05,-.716,45.,.004,.004,6.8),
            (140.947,3.13,2.48,3.672,.16,1.12,-.617,47.,.005,.005,7.4),
            (142.417,1.514,1.42,4.998,.12,1.286,-.63,42.,.005,.004,1.8),
            (143.863,-.094,1.026,3.946,.0,1.409,-.413,39.,.003,.003,-5.76))
    return s

@lru_cache(None)
def piano_blossoms():
    # Only rose petals enter the vertex buffer. No underlying shell.
    petals=[];keys=[]
    def petal(x,y,z,r,az,el,tw,col=1,gilt=.23,b=.86):
        petals.append([x,y,z,r,az,el,tw,col,gilt,b])
    def garland(a,b,n,r,col=1,gilt=.19,bright=.846,front=True):
        p=np.linspace(a,b,n)
        for j,(x,y,z) in enumerate(p):
            petal(x,y,z,r,.356*sin(j*2.4),(.15 if front else 1.46)+.36*sin(j*1.6),.41*j,col,gilt,bright)
    for side in [-1.,1.]:
        for j in range(6):
            for y in [.686,.722,.755,.783]:
                petal(side*.716,y,j*.032,.033,side*.57,.5,j+.71)
                petal(side*.735,y,j*.032,.024,1.37*side,.68,j*1.86)
    for j in range(7):
        garland((-.74,.783+j*.028,.0),(.74,.783+j*.028,.0),54,.026,1,.12,.41)
    for y in [.641,.666,.692]:
        garland((-.74,y,.164),(.74,y,.164),54,.025,1,.13,.55)
    for y,z in [(.901,.022),(.689,.18),(.65,.179)]:
        garland((-.74,y,z),(.74,y,z),79,.011,1,.94,1.33)
    # Air between the arcs on the lid lets the sky show through.
    for i,x in enumerate(np.linspace(-.705,.704,34)):
        d=-.503-1.37*(1.-(x+.705)/1.409)
        for j,v in enumerate(np.linspace(.025,1.,27)):
            X=.847*x-.066
            petal(x*(1.-v)+v*X,.921+.014*cos(v*3.1),v*d,.018,.065,1.373,.113*j,1,.898 if i%4==0 else .221,.83)
            if i%3==0 or j%8==1:
                q=lid_at(x*(1.-v)+v*X,v*d)
                petal(*q,.021,-1.58,.927,.09*j,1,.25,.62)
    for i,v in enumerate(np.linspace(.0,1.,61)):
        q=lid_at(-.736+1.477*v,-.024)
        petal(*q,.028,-1.58,1.,v*16.,1,.91,1.226)
    for i,(x,z) in enumerate([(-.663,.044),(.663,.044),(-.306,-1.72)]):
        for j,y in enumerate(np.linspace(.034,.657,24)):
            for l in range(8):
                a=l*tau/8+.439*j
                r=.028+.018*y+.013*(.5+.5*cos(y*21.))
                petal(x+r*sin(a),y,z+r*cos(a),.028,a,.39,3.42+.29*sin(a*2.),1,.831 if j in [1,2,17,20] else .129,.66)
    for i in [-1,1]:garland((i*.075,.14,-.166),(i*.075,.636,-.166),21,.02,1,.818)
    garland((-.089,.137,-.164),(.089,.137,-.164),11,.02,1,.67)
    for i in [-1,0,1]:
        garland((i*.05,.099,.031),(i*.05,.14,-.159),11,.017,1,.86,1.,False)
    garland((.54,.94,-.217),lid_at(.42,-.415),36,.019,1,.811)
    for j in range(52):
        x=xkey(j)
        for i,z in enumerate(np.linspace(.003,.159,17)):
            r=.01268 if z>.096 else .0081
            shift=.003 if j>0 and black(j-1) else 0.
            shift-=.003 if black(j) else 0.
            keys.append([x+(shift if z<.096 else 0.),TOP-.00247,z,r,.0,1.356,.082*sin(j+i*2.4),2,j])
        for k in range(2):
            keys.append([x,TOP-.011-.009*k,.162-.002*k,.0125,.0,.6-.224*k,.26*k,2,j])
        if black(j):
            for i,z in enumerate(np.linspace(.0,.091,13)):
                keys.append([x+.013,TOP+.015,z,.00797,.0,1.214,.165*sin(i+j),3,-1])
                keys.append([x+.013,TOP+.007,z,.00797,.0,1.266,.185*cos(i+j),3,-1])
            keys.append([x+.013,TOP+.009,.094,.008,.02,.16,.0,3,-1])
    return np.array(petals),np.array(keys)
def garland(s,t,g,strike):
    tpl,k0=piano_blossoms()
    a,b,c=seedsA(len(tpl),5523)
    f=(1.-g)*np.clip(1.199-.614*c,.32,1.)
    ang=t*.944+6.283*b
    offset=f[:,None]*np.stack([.942*np.cos(ang)+.36*a,.414*(c-.33),.84*np.sin(ang)],1)
    pts=tpl[:,:3]+offset
    pts[:,1]=np.maximum(.028,pts[:,1])
    p=s.petals(pts,tpl[:,7],tpl[:,3]*g,1346,bright=tpl[:,9],rpy=(tpl[:,4:7]+f[:,None]*np.array([2.,1.62,3.44])).T,spread=.087,metal=.0,close=True)
    p[:,11]=tpl[:,8]
    k=k0.copy()
    idx=k[:,8].astype(int)
    play=np.where(idx>=0,strike[idx],0.)
    a,b,c=seedsA(len(k),5683)
    k[:,1]-=play*DIP*(k[:,2]+.063)/.2255
    v=np.clip(1.04-g*1.52+.47*a,0.,1.)
    k[:,:3]+=v[:,None]*np.stack([.28*np.sin(t+tau*c),.83*b,.323*np.cos(t+tau*a)],1)
    q=s.petals(k[:,:3],k[:,7],k[:,3]*g,53,bright=1.,rpy=(k[:,4:7]+v[:,None]*np.array([2.21,1.45,2.3])).T,spread=.0,metal=.135,close=True)
    q[:,9]=.85+(1.85+2.38*S(131.969,131.746,t))*play
    q[:,10]=.924
def filigree(s,t,g,branches,wrist,strike,touch,center,sign):
    # Each finger is a curling, tapered current. The trailing leaves extend
    # backward into the wrist; the landings stay tied to the moving key petals.
    n=40
    P=[];N=[];D=[];sizes=[];vol=[]
    for i,path in enumerate(branches):
        start=path[0]
        H=np.linspace(0.,1.,15,endpoint=False)[:,None]
        U=lerp(wrist,start,H)+np.sin(pi*H)*V(.001*(i-2),.004+.007*(1.-.17*abs(i-2)),.0)
        v=np.vstack([U,path[:33]])
        tangent=unit(np.gradient(v,axis=0))
        side=unit(np.cross(tangent,[.0,1.,-.24]))
        above=unit(np.cross(side,tangent))
        u=np.linspace(.0,1.,len(v))
        for j in range(4):
            theta=j*tau/4+7.79*u+i*1.479+.39*sin(1.99*t+i)+.113*np.sin(14.5*u+i)
            a=np.cos(theta)[:,None];b=np.sin(theta)[:,None]
            w=(.00627-.0017*u+.00118*cos(i*2.1)*np.sin(pi*u))*(1.-.67*u**8)
            w*=1.+.22*np.sin(10.*u+1.361*t+j*.78+i)
            nor=side*a+above*b
            petals=v+nor*w[:,None]+tangent*(.0017*np.sin(41.*u+1.376*j+i))[:,None]
            petals[:,1]=np.maximum(petals[:,1],TOP+.011-strike[i]*.0105)
            P.append(petals)
            N.append(unit(nor+.32*above-.36*tangent))
            D.append(tangent)
            sizes.append((.0085+.00086*np.cos(4.11*u+i)-.00243*u)*(.66+.36*np.cos(u*27.6+2.4*j)**2))
            vol.append(.941+.193*np.sin(3.1*i+9.12*u)+(.54*touch[i]+.51*strike[i]*S(131.969,131.746,t))*u**2)
        # Openwork spines. The tip is one broad cupped petal.
        if g>.23:s.trails.append((v,0,.0024,.52*g))
    p=np.vstack(P);normal=np.vstack(N);forward=np.vstack(D)
    a,b,c=seedsA(len(p),5412)
    az=np.arctan2(normal[:,0],normal[:,2])
    el=np.arcsin(np.clip(normal[:,1],-1.,1.))
    x=np.stack([np.cos(az),0.*el,-np.sin(az)],1)
    y=unit(np.cross(normal,x))
    r=np.arctan2(-np.sum(forward*x,1),np.sum(forward*y,1))
    f=(1.-g)*np.clip(.51+.65*a,.0,1.)
    p+=f[:,None]*np.stack([.104*np.sin(3.1*t+tau*c),.077*b,.047*np.cos(t+tau*a)],1)
    q=s.petals(p,0,g*np.concatenate(sizes),5236,bright=np.concatenate(vol),rpy=(az+.77*(b-.5),el+.64*(c-.5),r+.79*(a-.5)),spread=.17,metal=.19,close=True)
    # Under the five streams a small vortex of ordinary blue petals echoes
    # the first rose. It opens at each accent and unwinds into the wrist.
    a,b,c=seedsA(303,6947)
    phi=1.46*t+tau*b+4.67*a
    D=(.013+.034*np.sqrt(a))*(.89+.182*np.max(strike))
    X=wrist+V(-.011*sign,.003,-.029)
    if t<131.969:X=lerp(X,lerp(wrist,branches[:,0].mean(0),.46),S(131.969,131.746,t))
    Q=X+np.stack([.837*D*np.cos(phi),(.013*c+.008)*np.cos(3.37*phi)+.004*np.sin(2.11*t),1.131*D*np.sin(phi)],1)
    s.petals(Q,0,(.0036+.0054*c)*g,6831,bright=1.09+.21*c,metal=.37,spin=.622,close=True)
    # Rounded palm heel. No sleeve, stream, forearm, or visual attachment.
    a,b,c=seedsA(115,7247)
    r=np.sqrt(c)*.028
    p0=wrist+V(-.004*sign,.001,-.005)
    P=p0+np.stack([r*np.cos(tau*b),.014*(a-.5),.66*r*np.sin(tau*b)],1)
    s.petals(P,0,(.004+.00461*a)*g,3431,bright=.982+.193*a,metal=.207,spin=.36,close=True)
    # Five petals laid directly onto the corresponding key petals.
    tips=branches[:,30].copy()
    d=(tips[:,2]+.063)/.2255
    z=tips[:,2].copy()
    tips[:,0]=branches[:,30,0]
    target=TOP-.00077-DIP*strike*(z+.063)/.2255
    tips[:,1]=np.maximum(target+.0037,tips[:,1]-.0047)
    tips[:,1]=lerp(tips[:,1],target+.0037,touch)
    tips[:,1]+=.018*(1.-g)
    q=s.petals(tips,0,.00786*g,5142,bright=1.35+.776*strike,rpy=(.34*np.sin(np.arange(5)),1.155+.077*strike,.22*np.cos(np.arange(5))),spread=.053,metal=.31,close=True)
    return tips

def aftertouch(s,t,keys,g):
    # As each note is pressed, a reflection travels up its own row of
    # petals. The fine tracery is confined to the inner rim above the keys.
    from phrasing import cues
    pts=[];ang=[];sizes=[];radiance=[]
    for left in (True,False):
        for onset,i,k,d,w in cues(left):
            life=(t-onset+.014)/.474
            if life<=0. or life>=1.:continue
            amp=w*S(0.,.065,life)*S(1.,.19,life)*g
            x=xkey(k)
            a=life*2.17+k*1.7
            u=np.linspace(0.,1.,13)
            h=(.028+.145*(1.-(1.-life)**3))*(.85+.16*cos(1.24*k))
            curve=np.stack([x+.013*np.sin(4.*u+a)*u**2,TOP+.008+h*u,.019+.047*(1.-u)**4+.021*u],1)
            s.trails.append((curve,2,.0058,1.83*amp))
            for j in range(5):
                v=life*(1.1+.17*cos(j*2.67+k))
                yaw=a+j*2.39996
                pts.append(V(x+.021*v*sin(yaw)+.056*v*v*sin(.538*k),TOP+.014+.17*v*(1.95-v)*(.72+.31*cos(yaw)),.048+.021*v*cos(yaw)))
                ang.append((yaw,.63*cos(yaw*2.),2.3*v+yaw))
                sizes.append((.0034+.0031*sin(k+j*2.3)**2)*amp**.52)
                radiance.append(1.1+2.44*amp)
    if sizes:
        s.petals(np.stack(pts),1,np.array(sizes),571,bright=np.array(radiance),rpy=np.array(ang).T,spread=.06,metal=1.,close=True)
