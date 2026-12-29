"""逆雨，第二次副歌。先从水里看见伞，再抬头看见她。
所有落点使用世界坐标。花幕两面、沿边散去的风和映入水面的雨圈共用一只钟。
"""
from functools import lru_cache
import numpy as np
from wind import V, S, mix, seeds, sin, cos, pi, tau
from track import ride
import waltz

CUTS=(119.4,123.374,126.301,132.155,143.863)

# 拍点、水平落点、环速度和能量。最初两次只在镜中读到。
_IMPACT=((121.30,1.04,-.62,1.21,.74),
         (122.83,-1.33,-.81,1.19,.56),
         (123.82,.56,.25,1.50,.93),
         (125.22,-.72,1.05,1.38,.68),
         (126.63,1.25,-.57,1.55,1.00),
         (127.68,-1.67,.39,1.69,.89),
         (128.50,.95,.39,1.53,.72),
         (129.13,-.30,-.33,1.70,1.09),
         (130.60,1.57,.52,1.43,.69))

@lru_cache(None)
def _lattice():
    # 交错铺叶，两层间隔约 17 cm。远边起浪，近边翘起供镜头从下方穿过。
    rings=[]
    for layer in (0,1):
        for j in range(32):
            r=.069+.116*j+.052*layer
            count=max(4,round(tau*r/.135))
            th=tau*((np.arange(count)+.5*(j%2)+.275*layer)/count)
            rings.append(np.stack((th*0+r,th,th*0+layer),1))
    row=np.concatenate(rings)
    rng=np.random.default_rng(5170)
    # 晕开径向接缝，消除重复环列；每片叶保留自己的扰动。
    a,b,c,d,e,f,h,k=rng.uniform(0.,1.,(8,len(row)))
    return row[:,0]+.016*(a-.5),row[:,1]+.019*(b-.5),row[:,2],c,d,e,f,h,k

def _ring(t,x,z):
    y=np.zeros_like(x)
    light=np.zeros_like(x)
    tilt=np.zeros_like(x)
    for strike,xx,zz,speed,power in _IMPACT:
        age=t-strike
        if not (0<age<2.27):
            continue
        radius=np.hypot(x-xx,z-zz)
        amp=power*S(.0,.104,age)*(1.-S(.36,2.27,age))
        distance=radius-speed*age
        # 雨锋下凹，水压过去后稍迟才翘起一圈薄薄的金色反边。
        crest=np.exp(-((distance+.091)/.138)**2)
        trough=np.exp(-((distance-.09)/.18)**2)
        y+=amp*(.063*crest-.082*trough)
        light+=amp*(crest+.52*np.exp(-((distance+.35)/.085)**2))
        tilt+=amp*(crest-trough)
    return y,light,tilt

def _vault(s,t):
    r,theta,level,c,d,e,f,h,k=_lattice()
    age=t-119.4
    rho=r/3.76
    angle=theta+.084*age+.43*rho+.042*np.sin(age*1.13-3.8*rho)
    # 七卷屋檐如一朵倒悬的花。通过真实高度差给每道卷边留一道斜入的天光。
    curl=7*angle-8.37*rho-.35*age
    bend=.54*np.cos(curl)+.25*np.sin(curl*2.)+.11*np.cos(curl*3.)
    R=r*(1.+.065*rho*bend+.044*np.sin(2*angle+.29*age)*rho)
    x=.172+1.16*R*np.cos(angle)
    z=-.061+.943*R*np.sin(angle)
    ripple,amber,tilt=_ring(t,x,z)
    y=(2.93-1.40*rho**1.82+.174*level+.37*rho**1.04*bend+.105*np.sin(2*angle-2.41*rho+.37*age)*rho+
       .052*np.sin(8.52*rho-1.08*age)+.042*(h-.5)+ripple+.29*rho*np.sin(angle)+.38*S(1.72,3.14,z))
    # 击穿后沿旋涡断开。每道裂隙逐步扩大，每片叶只有一次脱落。
    crack=(.53+.24*np.cos(4*theta-4.95*rho)+.15*np.sin(2*theta+6*rho)+.11*np.sin(9*theta-3*rho))
    delay=127.38+3.80*crack+.52*level+.72*k+1.43*(1-rho)
    drop=S(0,1.98,t-delay)
    lift=S(.11,1.67,t-delay)
    # 后方的长瓣随卷边滑下，划过头顶的前沿则被风送往两侧。
    side=np.tanh(x*1.95)
    x+=drop*(.66*side+.29*np.cos(theta+2.*age)+.41*rho)
    z-=lift*(.38+.33*c)
    y-=drop*(.98+.77*e)*(.075+.925*S(.39,1.82,np.abs(x+.15))*S(2.05,.34,z))
    y+=lift*(.08+.133*f)*np.sin(1.69*age+tau*h)
    dissolve=S(.46,2.12,t-delay)
    # 幕心最后退开，烟火亮起的头一秒还有两翼的漏光。
    late=S(131.75,133.78,t)
    spent=1.-(1.-dissolve)*(1.-late)
    # 提前露出几道按瓣脉蜿蜒的天缝；第二层在前层波谷里认得出边。
    split=S(.56,.97,np.sin(curl+.33*level+1.72*rho))*S(.07,.41,rho)
    seam=.99-.73*split*(1.-.22*level)
    size=(.056+.011*c+.004*rho)*(1.-spent)*seam
    radius=size*(.83+.17*S(.0,.20,r))
    # 极低频的扭转，不能把每片瓣单独高速旋转。
    az=pi*.5-angle+.39*(f-.5)+.15*np.sin(curl)
    el=1.535-.63*rho+.21*bend+.17*(h-.5)+.29*tilt+drop*(1.75*d-.84)
    roll=-.57+.56*np.cos(curl)+.13*age+.69*e+drop*1.45
    chroma=(.804+.119*np.sin(7.1*rho-.63*age)+.12*bend+.09*level)*(.88+.23*h)
    # 小范围琥珀波在材质的金属通道上滑过；不改变整幅画面的曝光。
    metal=.046+.077*level+.085*S(.34,.73,bend)+amber*(2.01+.59*d)
    chroma*=1.+.39*amber+.16*drop
    chroma*=.17+.83*S(119.75,122.88,t)
    # 占位保持到这一批全部耗尽。快门和碰撞余量平滑都依赖恒定的瓣序。
    P=np.stack((x,np.maximum(.081,y),z),1)
    q=s.petals(P,1,radius,682,spin=0.,spread=0.,metal=0.,rpy=(az,el,roll))
    q[:,8]=d
    q[:,9]=chroma
    q[:,10]=.74+.26*f
    q[:,11]=metal

def _shelter(s,t):
    # 接住上一镜桥头灯下的玫瑰。蓝色分两股从背后合拢，花心朝向负形。
    a=S(119.4,122.65,t)
    b=S(124.31,127.57,t)
    up=S(126.95,129.22,t)
    hush=S(129.86,132.76,t)
    p=V(-.48*a-.19*b-.169*hush,.272+.084*a+.111*b+.27*up-.061*hush,.061*sin(.69*(t-119.4)))
    elevation=.99-.59*a-.248*b
    heading=.16+.17*a+.115*b
    normal=V(sin(heading)*cos(elevation),sin(elevation),cos(heading)*cos(elevation))
    radius=(.347+.016*a)*(1.-S(129.98,131.27,t))
    if radius>.001:
        s.rose(p,1,radius,normal,turn=.70+.076*(t-119.4),openness=1.-.59*hush,key=48,bright=1.16,n=147)
        s.guards=[[*p,radius*1.082+.016]]
    n=840
    (u,v,w,q,a1,b1,c1,h,j,k),(xx,yy,zz,r1)=seeds(n,72)
    theta=tau*v+.71*(t-119.4)+3.9*u
    radius2=.062+.134*np.sqrt(w)
    # 半月的两梢张开，留下一个真实的花托。靠近水面一侧展成水平的带子。
    phi=.59+3.79*u+.124*np.sin(1.21*(t-119.4)+v*tau)+.35*S(124.,127.84,t)
    radial=.67+.128*np.sin(theta)+.036*np.tanh(xx)+.055*(1.-b)
    X=-radial*np.sin(phi)-.67*(1.-a)
    Y=.57*radial*np.cos(phi)+.10+.056*np.tanh(yy)+.14*up
    Z=-.52*radial*np.cos(phi)+radius2*np.cos(theta)+.45*(1.-a)
    P=p+np.stack((X,Y,Z),1)
    P[:,1]=.071+np.sqrt((P[:,1]-.071)**2+.0017)
    # 在三维中包住玫瑰，外缘有一段真正的空隙。
    offset=P-p
    P=p+offset*np.maximum(1.,(radius*1.082+.079)/np.maximum(.001,np.linalg.norm(offset,axis=1)))[:,None]
    Q=s.petals(P,0,.0365*(.66+.43*q),72,bright=1.11,spin=.19,spread=.08,metal=.16)
    return Q
def _camera(s,t):
    if t<123.374:
        ride(s,t,
          (119.4,.362,2.32,.217, 0.,.272,0.,32.,.010,.002,-9.,2.09),
          (120.40,.656,2.415,.797,-.305,.29,.0,35.7,.008,.002,-5.7,2.38),
          (121.89,1.04,1.104,2.43,-.46,.095,0.,39.,.006,.002,-1.5,2.94),
          (123.374,.682,.82,3.34,-.384,-.11,.0,41.,.004,.001,0.,3.30))
    elif t<126.301:
        # 焦面从前景的蓝瓣送到水中的金色波锋。
        ride(s,t,
          (123.374,-1.16,1.467,2.87,-.136,-.512,.06,50.,.009,.002,-1.2,3.06),
          (124.61,-.854,1.215,3.201,-.124,-.540,.13,52.,.008,.002,-.3,4.65),
          (126.301,-.35,1.12,3.605,-.053,-.631,.25,52.,.006,.002,0.,5.07))
    else:
        ride(s,t,
          (126.301,1.15,.23,5.195,-.22,1.49,0.,43.5,.0028,.0014,0.,4.81),
          (127.41,1.07,.235,4.492,-.12,1.54,0.,44.8,.0026,.0014,.55,4.25),
          (128.74,.88,.278,3.24,.04,2.036,-.18,52.5,.003,.0013,1.32,3.58),
          (129.76,.581,.28,3.185,.13,2.31,-.26,57.,.003,.0012,1.9,3.49),
          (130.59,.34,.354,3.335,.12,1.994,-.28,53.,.003,.0011,1.16,3.35),
          (132.155,-.337,1.19,4.14,.0,.976,0.,36.8,.002,.0016,0.,4.25))

def _rain(s,t):
    s.ceiling=2.87-.44*S(129.15,132.17,t)
    s.shield=.976*(1.-S(129.48,132.42,t))
    s.rain=(.824-.18*S(123.,126.25,t))*(1.-S(130.78,133.77,t))
    s.dust=.115
    for x,z,start in ((.53,.55,121.09),(-.67,.81,122.75),(.04,.51,124.13),
                      (.81,.74,125.72),(-.61,-.4,127.04),(1.40,.42,130.52)):
        if 0<t-start<2.3:
            s.ring(x,z,t-start,.59)

def _gather(s,t,Q):
    # 同一股风把两边落下的红和怀中的蓝卷回烟花的起点。
    # 重用后一镜的固定粒子编号，不让烟花切点成为一次重新随机分布。
    if t<126.301:
        return
    u=t-132.155
    ids=np.arange(0,2480,1/.46).astype(np.int32)
    for col in (0,1):
        P=waltz._wind(u,col,2480,False)[ids]
        P[:,1]=np.maximum(.047,P[:,1])
        a,b,c,d,e,f,g,h,j,k=seeds(2480,129+col)[0][:,ids]
        if not col:
            f=S(131.01,132.155,t)
            if f>0:
                Q[:,:3]=mix(Q[:,:3],P[:len(Q)],f)
                if getattr(s,"guards",None):
                    pos=np.asarray(s.guards[0])
                    away=Q[:,:3]-pos[:3]
                    Q[:,:3]=pos[:3]+away*np.maximum(1.,(pos[-1]+.061)/np.maximum(.001,np.linalg.norm(away,axis=1)))[:,None]
                Q[:,3]=mix(Q[:,3],.032*(.59+.82*d[:len(Q)]),f)
            P=P[len(Q):]
            s.petals(P,col,.032*f,781,bright=1.,spin=.25,metal=.24)
        else:
            fall=S(129.65+.99*e,132.12,t)
            release=S(.0,.48,fall)
            dx=np.cos(2.1*fall+c*tau)
            P[:,0]+=(1.-fall)*(.74*dx-.05)
            P[:,1]+=(1.-fall)*(1.71+.29*b)
            P[:,2]+=(1.-fall)*(.51*np.sin(2.1*fall+c*tau)-.18)
            s.petals(P,col,.032*release*(.59+.82*d),782,bright=1.,spin=.29,spread=0.,metal=.31)

def reveal(s,t):
    """Global song time; the only cut to the fireworks is at 132.155."""
    if t>=132.155:
        waltz.dance(s,t)
        # 错身后只剩两股风，回望时伸出的前端始终差一指。
        v=t-132.155
        missed=S(5.94,6.89,v)*(1.-S(8.26,9.55,v))
        for i,q in enumerate(s.groups[1][:2]):
            q[:,0]+=(1.-2.*i)*.116*missed
        s.shield=0.
        s.ceiling=2.43
        if t<133.875:
            _rain(s,t)
            s.composed=True
            _vault(s,t)
        return s
    s.nightcity()
    s.moon=.03
    s.citywarm=.074
    s.sky=(.002,.005,.016)
    s.horizon=(.014,.035,.075)
    s.key=(.91,.881,.91)
    s.sun=V(.21,.58,-.79)
    s.power=1.
    s.gilt=.43
    s.ex=.986
    _camera(s,t)
    _rain(s,t)
    s.composed=True
    Q=_shelter(s,t)
    _gather(s,t,Q)
    _vault(s,t)
    return s

