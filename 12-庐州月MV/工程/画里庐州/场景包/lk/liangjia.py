"""两家. This file executes in a private copy of lib.py's namespace.
The arrival lattice of c07 has its centre at (0,0,1.44).  The same
lattice in the locked c44 drawing has its centre at (3.57,0,4.66).
A single rigid translation registers the entire measured elevation.
The far room faces back across the lane, its paper pierced next to
the middle stile. The two independent views use reciprocal frames.
"""
from math import sin, cos, pi
A=np.asarray
rng=np.random.default_rng(44045)
ru=rng.uniform
HER_ZERO=(3.570,0.,3.220)
MIRROR=(-.455,-.052,.9912)
PIERCE=(.045,0.,1.36)
LENGTH=7.5
AXIS=Vector((.156,-.781,-.605)).normalized()
# Rotation about Z by pi in the existing c45 house transform.
HIS_ZERO=Vector(MIRROR)+AXIS*LENGTH-Vector((-.045,0.,1.36))
def ode(name):return link(bpy.data.objects.new('两家 · '+name,None))
def at(ob,parent=None,pos=(0,0,0),yaw=0):
    ob.parent=parent; ob.location=pos; ob.rotation_euler.z=yaw
    return ob

def done(b,mat,name,par=None,edge=0.,sm=False):
    if not b.n:return None
    o=b.done(mat,sm,name='两家 · '+name)
    if edge:bevel(o,edge,2)
    o.parent=par
    return o

def palette():
    global post,beam,sash,railwood,lime,paper,tile,bronze,st,sill,earth,moss
    post=wood('柱楠',(.031,.021,.016),(.139,.087,.051),2,7,.72,.50,(.194,.139,.090))
    beam=wood('栏额',(.024,.016,.011),(.150,.085,.050),0,8,.68,.54,(.18,.118,.073))
    sash=wood('窗梃',(.014,.010,.008),(.060,.042,.029),2,20,.58,.6,(.079,.058,.045))
    railwood=wood('横枨',(.014,.009,.008),(.047,.030,.021),0,16,.57,.62,(.072,.055,.039))
    sill=wood('sill',(.020,.013,.010),(.085,.052,.036),0,9,.6,.8,(.14,.105,.080))
    # Charcoal streaks washed down beneath the eave. The aggregate is
    # visible close up; no large islands of the original ochre stain.
    m=M('oldlime');x,y,z=m.xyz()
    g=m.noise(1.42,(1,1,.43),6,dist=.17)
    wash=m.noise(5.5,(1,1,.11),6)
    tooth=m.noise(31.,d=5)
    c=m.ramp(m.add(m.mul(g,.43),m.add(m.mul(wash,.36),m.mul(tooth,.21))),(.25,(.20,.193,.174)),(.51,(.39,.375,.345)),(.74,(.517,.501,.45)))
    drips=m.step(m.add(z,m.mul(m.sub(wash,.5),1.7)),5.12,5.94)
    damp=m.sub(1.,m.step(m.add(z,m.mul(m.sub(g,.5),.97)),.87,1.64))
    c=m.mix(m.add(m.mul(damp,.46),m.mul(drips,.37)),c,(.107,.102,.089))
    c=m.mix(m.mul(m.step(wash,.588,.786),.28),c,(.13,.12,.10))
    lime=m.out(m.bsdf(c,.92,m.bump(m.add(m.mul(tooth,.65),m.mul(wash,.3)),.52,.004),.12))
    paper=plain('闭扇 · 旧麻纸',(.095,.092,.076),(.286,.266,.213),8,.92,.22,.0006)
    m=M('合瓦');r=m.n('NewGeometry').outputs['Random Per Island']
    t=m.noise(3.4,(1,.142,.29),4)
    grit=m.noise(29,d=4)
    c=m.ramp(m.add(m.mul(r,.26),m.mul(t,.74)),(.29,(.019,.024,.028)),(.73,(.125,.146,.152)))
    c=m.mix(m.mul(m.step(m.add(t,m.mul(grit,.22)),.739,.853),.68),c,(.111,.129,.077))
    tile=m.out(m.bsdf(c,.68,m.bump(m.add(t,grit),.36,.0028),.25))
    bronze=plain('铜叶',(.031,.026,.018),(.092,.077,.048),6,.61,.3)
    st=plain('水埠',(.101,.108,.104),(.294,.298,.276),3,.77,.51,.009)
    earth=plain('石芯',(.047,.045,.041),(.151,.156,.147),5,.83,.64,.008)
    moss=plain('苔',(.069,.075,.041),(.134,.154,.072),16,.9,.6,.006)

# Original construction and pitch of the locked c44 elevation.
def lattice44(parent,lo,hi,z0,z1,mat,mode='ordinary',y=0,n=12):
    # Small, bevelled woodwork. Only the arrival window has the exact paired
    # crossbars, clearances and nine-centimetre centres of c02.
    close=mode=='near'
    w=hi-lo
    h=z1-z0
    vert,horiz=Bag(),Bag()
    xs=np.linspace(lo,hi,n+1)
    if close:
        xs=np.linspace(lo,hi,23)
        zs=[z0+v-.86 for v in (.93,1.03,1.301,1.425,1.70,1.80,1.95)]
    elif mode=='long':zs=[z0+h*v for v in (.1,.19,.50,.81,.9)]
    elif mode=='casement':zs=[z0+h*v for v in (.07,.15,.38,.62,.85,.93)]
    else:zs=[z0+h*v for v in (.13,.38,.62,.87)]
    for i,x in enumerate(xs):
        side=i in (0,len(xs)-1)
        mid=i==(len(xs)-1)//2 and mode in ('near','long')
        thick=(.062 if close else .053) if (side or mid) else .0145 if close else .021
        depth=.054 if thick>.04 else .03
        vert.box((x+(0 if side or mid else ru(-.0007,.0007)),y-.005-depth/2,(z0+z1)/2),
                 (thick,depth,h+(.05 if side else 0)),0.,ru(-.0008,.0008))
    for z in zs:
        horiz.box(((lo+hi)/2,y-.0185,z),(w,.026,.0135 if close else .018),0.,ru(-.0006,.0006))
    for z in (z0-.027,z1+.027):
        horiz.box(((lo+hi)/2,y-.03,z),(w+.064,.064,.064))
    done(vert,sash,'直棂',parent,.0021 if close else .0018)
    done(horiz,railwood,'横枨',parent,.0021 if close else .0018)
    if close:
        zz=A([z0]+zs+[z1])
        X_,Z_=np.meshgrid(np.linspace(lo,hi,287),np.linspace(z0,z1,156),indexing='ij')
        cell=np.abs(np.sin(np.pi*(X_-lo)/.090))**.6
        k=np.clip(np.searchsorted(zz,Z_)-1,0,len(zz)-2)
        cz=np.maximum(0,np.sin(np.pi*np.clip((Z_-zz[k])/(zz[k+1]-zz[k]),0,1)))**.6
        amp=rng.normal(.0007,.00115,(23,9))[np.clip(((X_-lo)/.090).astype(int),0,22),k]
        Y_=y-.0033+cell*cz*(amp+.00057*fb(X_*9+Z_*13,4,4))
        at(gridmesh(np.stack([X_,Y_,Z_],-1),mat,name='贴棂的纸'),parent)
    else:
        at(mesh([(lo,y-.003,z0),(hi,y-.003,z0),(hi,y-.003,z1),(lo,y-.003,z1)],[(0,1,2,3)],mat,name='帘纸'),parent)

# A wall with actual apertures. Frames and sills project by separate amounts.
def facade(parent,x0,x1,z0,z1,holes,material= None,y=.0):
    P,H,V=Bag(),Bag(),Bag()
    def panel(a,b,c,d):
        if b-a>.004 and d-c>.004:P.box(((a+b)*.5,y+.073,(c+d)*.5),(b-a,.144,d-c))
    atx=x0
    for a,b,c,d in sorted(holes):
        panel(atx,a,z0,z1)
        panel(a,b,z0,c)
        panel(a,b,d,z1)
        for x in (a-.048,b+.048):
            V.box((x,y-.011,(c+d)/2),(.095,.168,d-c+.16))
        # The mirror and red knot stand on the actual c07 sill.
        if abs(a-2.58)<.0001 and abs(c-4.08)<.0001:
            atx=b
            continue
        for z in (c-.06,d+.068):
            H.box(((a+b)/2,y-.039,z),(b-a+.24,.215,.103))
        if c-z0>.4:
            H.box(((a+b)/2,y-.10,c-.088),(b-a+.36,.288,.049))
            H.box(((a+b)/2,y-.128,c-.047),(b-a+.29,.215,.027))
        atx=b
    panel(atx,x1,z0,z1)
    done(P,material or lime,'抹灰',parent,.006)
    done(H,beam,'窗槛',parent,.005)
    done(V,post,'抱框',parent,.005)

def boards(par,lo,hi,z0,z1,y,material=None,width=.182):
    if material is None:material=post
    B=Bag()
    xs=np.linspace(lo,hi,max(3,int((hi-lo)/width)+1))
    for a,b in zip(xs,xs[1:]):
        B.box(((a+b)/2,y+ru(-.005,.005),(z0+z1)/2),(b-a-.003,.044,z1-z0),0,ru(-.001,.001))
    done(B,material,'板壁',par,.0025)

def roof(par,x,y,w,d,z,h,over=.76,skirt=False):
    T,H,P,Ri=Bag(),Bag(),Bag(),Bag()
    D=d+over
    W=w+.54
    nx=int(2*W/.209)
    pitch=2*W/nx
    rows=max(3,round(D/.266))
    def rise(u,v):
        return z+h*(.61*v+.39*v*v)+(.245 if not skirt else .075)*(abs(u)/W)**5.8*(1-v)**2
    for sign in ((-1,) if skirt else (-1,1)):
        def loc(u,v,dh=0):
            return (x+u,y+sign*D*(1-v),rise(u,v)+dh)
        def curve(u,dz):
            return A([loc(u,v,dz) for v in np.linspace(0,1,9)])
        us=np.linspace(-W,W,39)
        P.grid(A([curve(u,-.04) for u in us]))
        H.grid(A([[loc(u,0,-.15),loc(u,0,-.02)] for u in us]))
        H.grid(A([[loc(u,0,-.15),loc(u,.115,-.235)] for u in us]))
        for u in np.linspace(-W+.07,W-.07,int(2*W/.273)):
            H.tube(curve(u,-.13),.063 if not skirt else .046,7,True)
        for side in (-1,1):
            H.grid(A([curve(side*W,a) for a in (-.23,-.025)]))
            T.tube(curve(side*W,.04),.066,8,True)
            if not skirt:
                u=side*(w-.038)
                G=A([[loc(u,v,-.065),(x+u,y+sign*D*(1-v),z-.11)] for v in np.linspace(over/D,1.,14)])
                P.grid(G)
        for i in range(nx):
            u0=-W+(i+.5)*pitch+ru(-.005,.005)
            for j in range(rows):
                a=j/rows+ru(-.007,.007)
                end=min((j+1.126)/rows,1.011)
                jitter=ru(-.007,.007)
                for mid,half,zs in ((u0,pitch*.524,(.026,.003,-.008,.004,.026)),
                                    (u0+pitch/2,pitch*.262,(.009,.051,.065,.048,.013))):
                    dz=ru(-.004,.004)
                    tilev=[loc(mid+half*(k/2-1)+jitter*f,a+(end-a)*f,ht+dz-.015*f) for f in (0,1) for k,ht in enumerate(zs)]
                    tilev.extend([(u,v,zz-.024) for u,v,zz in tilev[:5]])
                    T.add(tilev,[(k,k+1,k+6,k+5) for k in range(4)]+[(k,k+10,k+11,k+1) for k in range(4)])
        for u in np.linspace(-w,w,max(3,int(w/.61))):
            for t0,dz,wd in ((.105,-.196,.084),(.201,-.194,.098)):
                Ri.box(loc(u,t0,dz),(.139,wd,.104))
    if not skirt:
        Ri.box((x,y,z+h+.074),(2*W+.14,.191,.174))
        Ri.box((x,y,z+h+.174),(2*W+.18,.274,.057))
        for sg in (-1,1):
            Ri.tube([(x+sg*(W-.53),y,z+h+.183),(x+sg*(W-.159),y,z+h+.214),
                     (x+sg*(W+.06),y,z+h+.292),(x+sg*(W+.155),y,z+h+.44)],(.121,.1,.079,.022),8,True)
    done(P,lime,'山花与望板',par)
    done(T,tile,'仰瓦 • 合瓦',par)
    done(H,beam,'椽与连檐',par)
    done(Ri,tile,'压脊',par)
def piece(b,p,d,tilt=.008):
    start=b.n
    b.box(p,d,ru(-.007,.007),ru(-tilt,tilt))
    # Edge batter and split corners of individual stones
    b.V[-1][:]+=rng.normal(0,(.006,.009,.004),(8,3))

def her_front():
    palette()
    home=at(ode('临水两间'),None,tuple(-x for x in HER_ZERO))
    # The 198 x 116 cm aperture is already glazed by the original c07
    # geometry. Leave the original sill, bead, mirror and cord in that frame.
    facade(home,2.23,8.68,3.24,6.02,[(2.58,4.56,4.08,5.24),(5.075,7.53,4.035,5.46)])
    B=Bag()
    B.box((0,-.105,.795),(2.32,.21,.055))
    bevel(B.done(sill),.006,3)
    # The second leaf is still shut in the early shots.
    lattice44(home,5.075,6.025,4.035,5.46,paper,'casement',n=7)
    hinge=at(ode('右梃 · 榫轴'),home,(7.53,-.021,4.035))
    lattice44(hinge,-1.473,-.008,0.,1.425,paper,'casement',n=10)
    B=Bag()
    for x in np.linspace(-1.473,-.008,11):
        B.box((x,.008,.7125),(.022,.019,1.425))
    for z in (.11,.218,.553,.888,1.219,1.336):
        B.box((-.741,.009,z),(1.46,.021,.021))
    done(B,railwood,'内侧压纸条',hinge,.0017)
    B=Bag()
    for z in (.12,1.29):
        B.tube([(0,-.055,z-.069),(0,-.055,z+.069)],.017,10,True)
        B.box((-.087,-.059,z),(.164,.009,.045))
    done(B,bronze,'叶合',hinge,.0015)
    B=Bag()
    B.box((5.44,5.41,3.38),(6.48,.16,5.40))
    for x in (2.295,4.825,8.61):B.box((x,2.72,4.67),(.12,5.45,2.81))
    B.box((8.61,2.72,2.04),(.14,5.45,2.67))
    B.box((2.30,2.84,2.04),(.14,5.25,2.68))
    done(B,lime,'隔墙',home)
    B=Bag()
    for z in (.77,3.275,5.928):
        for j in range(24):B.box((5.456,.115+.225*j,z+ru(-.001,.001)),(6.47,.224,.082))
    done(B,beam,'承板',home,.002)
    B=Bag()
    for x in (2.23,4.826,7.818,8.68):
        B.tube([(x,-.07,.75),(x,-.053,5.94)],[.106,.096],14)
        for h in (3.02,5.64):
            B.box((x,-.178,h),(.19,.70,.18))
            B.box((x,-.084,h-.154),(.155,.43,.133))
            B.box((x,-.3,h+.118),(.46,.214,.095))
    for y in (1.39,3.72,5.38):B.tube([(2.215,y,.74),(2.205,y,5.97)],.088,12)
    done(B,post,'柱及托木',home,.003)
    B=Bag()
    for z,h in ((.93,.16),(3.207,.221),(3.4,.08),(3.89,.086),(5.765,.204),(5.92,.082)):
        B.box((5.42,-.085,z),(6.72,.162,h))
        B.box((2.18,2.65,z),(.15,5.67,h))
    done(B,beam,'栏额',home,.005)
    for a,b in ((2.33,4.722),(4.922,7.707),(7.92,8.6)):
        boards(home,a,b,3.42,3.918,-.022)
        boards(home,a,b,5.563,5.71,-.024)
    facade(home,2.24,8.64,.74,3.28,[(2.86,4.03,1.81,2.644),(5.28,6.84,.81,2.91)],y=.185)
    lattice44(home,2.86,4.03,1.81,2.644,paper,y=.18,n=9)
    boards(home,5.28,6.84,.80,2.94,.18)
    B=Bag()
    for h in (.93,1.4,2.77):B.box((6.06,.128,h),(1.56,.074,.095))
    done(B,beam,'后门横档',home,.004)
    roof(home,5.455,2.70,3.27,2.70,5.915,1.86,.96)

    side=at(ode('回廊'),home,(2.19,2.87,0),-pi/2)
    roof(side,0,0,2.17,.17,2.92,.34,.68,True)
    # Pair of small recessed side lights on the return.
    side=at(ode('侧牖'),home,(2.205,0,0),-pi/2)
    for yy in (1.91,3.05):
        lattice44(side,-yy-.33,-yy+.33,4.115,5.105,paper,n=6)
        B=Bag()
        B.box((-yy,-.037,4.08),(.81,.195,.082))
        B.box((-yy,-.126,5.193),(.915,.437,.063))
        done(B,beam,'小檐',side,.006)
    B=Bag()
    # The vase at +.50 in the lattice frame rests on its own table.
    B.box((4.07,.233,4.219),(.32,.306,.042))
    for x in (3.964,4.176):B.box((x,.212,3.748),(.039,.052,.91))
    done(B,beam,'花架',home,.003)
    if globals().get('LJ_ALLEY',False):foothill(home)
    return lime,sill,tile,home

def his_front(parent=None,exterior=False):
    """c45, from his side. The pierced pair of casements is already
    furnished by the c02 paper/lattice section, never a second sheet."""
    before=set(S.collection.objects)
    B=Bag()
    for p,sz in (((-2.6,.06,1.3),(3.12,.20,3.4)),
                 (( 2.6,.06,1.3),(3.12,.20,3.4)),
                 ((0,.06,.0),(2.08,.20,1.6)),((0,.06,2.55),(2.08,.20,.95))):
        B.box(p,sz)
    done(B,lime,'对门 · 石灰',parent)
    B=Bag()
    B.box((0,-.105,.795),(2.32,.21,.055))
    done(B,sill,'对门 · 窗槛',parent,.006)
    tilem=plain('hiseave',(.020,.026,.032),(.075,.088,.096),5,.62,.7,.006)
    B=Bag();rt=np.random.default_rng(4)
    for x_ in np.arange(-4.2,4.2,.17):
        for j in range(16):
            y0=-.95+j*.20
            B.tube([(x_+rt.normal(0,.006),y0,2.66+j*.10+rt.normal(0,.004)),
                    (x_+rt.normal(0,.006),y0+.23,2.66+(j*.20+.23)*.50+.012)],
                   np.array([.066,.056]),9)
    done(B,tilem,'对门 · 檐瓦',parent,sm=True)
    B=Bag();B.box((0,-.40,2.70),(8.6,1.05,.04))
    done(B,sill,'对门 · 望板',parent)
    if exterior:his_return(parent)
    side=[o for o in S.collection.objects if o not in before]
    if not exterior:
        for o in side:
            # The old paper still receives the full bough silhouette.
            o.visible_shadow=False
            o.visible_diffuse=False
            o.visible_glossy=False
    return side

def arrival():
    # A translation, not a retarget of the line of sight or the lens.
    return Vector(MIRROR),Vector(PIERCE),HIS_ZERO.copy()

def across(hx,hz,beam_vector,mirror):
    # Reversing the transformation keeps the original direction of c19.
    return Vector((hx,0,hz))-beam_vector*LENGTH-Vector((-mirror.x,-mirror.y,mirror.z))

def foothill(par):
    # Close oblique rain views see a neighbouring roof beyond the left post.
    # It is set well behind the corner, with a different floor and roof line.
    rear=at(ode('后巷'),par,(-.92,2.68,0.),-.20)
    facade(rear,-3.05,2.65,.15,6.86,[(-.15,1.19,4.73,5.83)])
    lattice44(rear,-.15,1.19,4.73,5.83,paper,n=10)
    b=Bag()
    for x in (-2.89,-.46,1.48,2.46):
        b.box((x,-.10,3.47),(.15,.20,6.68))
    for z in (.58,3.35,4.13,6.17,6.49):
        b.box((-.20,-.062,z),(5.82,.14,.166))
    done(b,post,'后巷 · 楹',rear)
    b=Bag();t=Bag()
    b.box((-.15,.08,6.57),(6.31,1.81,.095),0,0)
    for x in np.arange(-3.24,3.01,.192):
        t.tube([(x,-.84,6.55),(x,1.99,7.78)],(.077,.071),7,True)
        b.box((x,-.39,6.45),(.062,1.046,.106))
    for j in range(17):
        t.box((-.115,-.78+.165*j,6.562+.0716*j),(6.32,.197,.055))
    done(t,tile,'后巷 · 瓦',rear)
    done(b,beam,'后巷 · 雨檐',rear)

def his_return(parent):
    """The open work bay on the reverse. Its high beam lets the flight
    see the interior of the same lattice before passing above his eave.
    The c45 side (from -0.95 to +2.28) retains the original tile runs.
    """
    B=Bag();P=Bag();R=Bag();T=Bag();H=Bag()
    u=np.linspace(-4.29,4.29,53)
    # C45 models the cover tiles. Fill the pans under them and turn the
    # short back slope down over the narrow veranda.
    h=lambda y:4.258-.308*(y-2.246)
    for a,b in zip(u[:-1],u[1:]):
        T.grid(A([[(x,y,2.636+.5*(y+.95)-.031*(i==1)) for y in (-.95,2.255)] for i,x in enumerate((a,(a+b)*.5,b))]))
        T.grid(A([[(x,y,h(y)-.041-.029*(i==1)) for y in (2.25,3.45)] for i,x in enumerate((a,(a+b)*.5,b))]))
        for j in range(5):
            y=2.27+j*.232
            T.tube([(a+ru(-.003,.003),y,h(y)),(a,y+.256,h(y+.256)+.012)],(.054,.063),9)
        T.lathe([(.0,0),(.038,.001),(.057,.01),(.059,.022),(.04,.028),(.001,.032)],(a,3.442,h(3.442)-.035),10)
    for z,w,depth in ((4.305,.181,.158),(4.429,.261,.082)):
        T.box((0,2.264,z),(8.70,w,depth))
    for sign in (-1,1):
        T.tube([(3.63*sign,2.254,4.45),(4.24*sign,2.254,4.48),(4.43*sign,2.254,4.625)],(.12,.096,.035),9,True)
    B.box((0,3.37,h(3.37)-.15),(8.52,.15,.195))
    B.box((0,.88,3.46),(8.32,.15,.135))
    B.box((0,2.24,4.094),(8.45,.20,.214))
    for x in np.linspace(-4.18,4.18,25):
        B.tube([(x,-.83,2.566),(x,2.25,4.11),(x,3.441,3.767)],.043,7,True)
    for x in (-4.082,-1.391,1.391,4.082):
        P.tube([(x,.188,-.065),(x,.188,3.067)],.086,12,True)
        B.box((x,.197,2.452),(.313,.172,.137))
    # The far two panels are boarded. The clear, high return on the
    # towpath side is open to the sky, with a simple rail and knee braces.
    for x in (-4.080,-1.52,4.080):
        P.tube([(x,3.,-.067),(x,3.,3.824)],.087,12,True)
        B.box((x,3.,3.579),(.444,.28,.118))
        B.box((x,3.072,3.668),(.163,.608,.117))
        for sg in (-1,1):
            if abs(x+.518*sg)>4.15:continue
            B.tube([(x,3.,3.125),(x+.49*sg,3.,3.613)],.058,6,True)
    for x in np.linspace(-4.09,-1.55,15):
        P.box((x,3.005,1.785),(.174,.091,3.636))
    for y in np.linspace(.25,3.,18):
        P.box((-4.06,y,1.782),(.095,.155,3.596))
    for i in range(17):B.box((0,.156+i*.19,-.028),(8.32,.188,.070))
    for z in (.110,.676):
        B.box((1.24,3.055,z),(5.81,.087,.091))
        B.box((4.10,1.635,z),(.107,2.94,.076))
    for x in np.linspace(-1.326,3.85,17):P.box((x,3.045,.394),(.036,.045,.564))
    # Camera is approaching the rear of the house. The unpainted plank
    # lining stops at the jambs. The unbroken lime face and projecting
    # eave on the other side keep all their measured c45 dimensions.
    for x1,x2 in ((-4.10,-1.126),(1.126,4.10)):
        edges=np.linspace(x1,x2,17)
        for l,r in zip(edges[:-1],edges[1:]):
            P.box(((l+r)*.5,.179+ru(-.003,.003),1.415),(r-l-.0035,.036,2.86))
        for z in (.146,.768,2.17,2.47):
            B.box(((x1+x2)*.5,.217,z),(x2-x1,.078,.081))
    for x in (-3.966,-2.76,-1.244,1.244,2.76,3.966):
        P.box((x,.233,1.429),(.115,.13,2.9))
    for i in range(12):
        x=-.99+(i+.5)*.165
        P.box((x,.184,.386),(.161,.041,.766))
    B.box((0,.216,.108),(2.29,.098,.121))
    # Narrow fixed end screens and the higher transverse tie. No rail
    # obstructs the sightline from the moving camera to the real paper.
    for sg in (-1,1):
        for j in range(4):
            B.box((sg*4.109,.539+.374*j,.20+j*.069),(.109,.368,.48+.138*j))
        B.box((sg*4.084,1.044,3.15),(.116,1.952,.175))
        B.tube([(sg*4.087,.14,2.94),(sg*4.087,2.22,4.09),(sg*4.087,3.28,3.77)],.096,8)
    for z in (3.184,3.504):
        B.box((-4.078,1.97,z),(.107,1.98,.126))
    # A beam and two small projecting brackets carry the eaves.
    for xx in (-4.08,-1.52,4.08):
        B.box((xx,3.135,3.484),(.512,.334,.103))
        B.box((xx,3.217,3.57),(.217,.477,.107))
        B.box((xx,3.23,3.631),(.646,.207,.073))
    for y in np.linspace(.4,2.92,9):
        P.box((4.1,y,.395),(.039,.037,.572))

    B.box((0,.158,2.147),(2.48,.278,.14))
    B.box((0,.166,.786),(2.42,.31,.098))
    # Inner paper battens line up with c02. No lamp is added on his side.
    for x in np.linspace(-.99,.99,23):
        thick=.075 if abs(x)<.001 or abs(x)>.98 else .018
        R.box((x,.011,1.44),(thick,.014,1.181))
    for z in (.822,.93,1.03,1.301,1.425,1.70,1.80,1.95,2.052):
        R.box((0,.012,z),(2.046,.015,.016 if .9<z<2 else .063))
    for x in (-1.082,1.082):R.box((x,.097,1.395),(.101,.21,1.506))
    # Attach the corner of the long wall to the quay. Break the high,
    # flat sill into a plinth and a slightly projecting, wet lower course.
    for xx in (-4.01,-1.54,1.41,4.04):
        P.tube([(xx,3.177,-1.27),(xx,3.177,.105)],.083,9,True)
    # Unbroken footing around the open work bay.
    H.box((0,1.56,-.729),(8.395,3.438,1.347))
    for j in range(4):
        for i in range(13):
            piece(H,(-3.951+.658*i,3.212,-.18-.236*j),(.65,.504,.242))
    for k in range(3):
        x=-4.426
        while x<4.25:
            l=min(4.46-x,ru(.5,1.08))
            piece(H,(x+l/2,-.35-.25*k+ru(-.008,.008),-.25-.26*k),(l*.983,.9,.25))
            x+=l
    done(H,st,'对门 · 驳岸',parent,.012)
    done(P,post,'对门 · 立柱',parent,.002)
    done(R,sash,'对门 · 压纸',parent,.0015)
    done(B,beam,'对门 · 敞间',parent,.003)
    done(T,tile,'对门 · 后坡',parent)

def at_his(parent,source):
    """Place the one pierced sheet with the same fibre field as c19/c45."""
    env=dict(globals(),HX=PIERCE[0],HZ=PIERCE[2])
    old=set(S.collection.objects)
    segment=source[source.index('# ---- paper'):source.index('# ---- the room')]
    exec(segment.replace('BsdfGlossy','BsdfAnisotropic'),env)
    front=[o for o in S.collection.objects if o not in old]
    for o in front:o.parent=parent
    sheet=env['PAPER']
    for k in ('WET','WET2','WET3','WET4'):V_(sheet,k).default_value=.030
    for k in ('HOLE','HOLE2'):V_(sheet,k).default_value=.0165
    return front+his_front(parent,True)

def landing(par):
    """First seven treads are c44, in the original survey coordinates.
    In c45, the narrow lane's low water is below that arrival. Turn the
    remainder of the stair downstream, running along the river wall.
    """
    cap,wall,lichen=Bag(),Bag(),Bag()
    level=float(HIS_ZERO.z)-.95+HER_ZERO[2]
    # The two back courses carry the house, including the return gallery.
    wall.box((5.482,2.663,(level+.23)/2),(6.962,5.671,1.25-level))
    wall.box((5.48,-.44,(level+.21)/2),(6.855,.98,.924-level))
    for i in range(9):
        x0=1.969+i*.784
        piece(cap,(x0+.392,-.40,.635),(.779,1.297,.204))
        if i<3: continue
        for j in range(13):
            piece(wall,(x0+.39,-.893,.420-.252*j),(.782,.412,.251))
    for i in range(8):
        piece(cap,(2.156,.454+.726*i,.632),(.407,.722,.211))
        for j in range(13):
            piece(wall,(2.056,.454+.726*i,.421-.254*j),(.228,.738,.253))
    for i in range(7):
        z=.726-.155*i
        piece(cap,(3.452,-1.174-.331*i,z-.128),(2.62,.357,.24))
        piece(wall,(3.452,-1.174-.331*i,(z-.226+level-.36)*.5),(2.53,.346,z-.226-level+.36))
        for j in range(4):
            lichen.lathe([(0,-.021),(.05,-.014),(.065,.004),(.02,.017),(0,.02)],
                         (ru(2.233,2.372),-1.11-.331*i,z),7,(ru(.66,1.57),.77))
    # Return against the east wing; no run of steps crosses the waterway.
    for i in range(16):
        x=4.903+.261*i;z=-.357-.154*i
        piece(cap,(x,-2.804,z-.094),(.273,1.055,.186))
        piece(wall,(x,-2.114,(z-.148+level-.595)*.5),(.265,2.307,z-.148-level+.595))
    for i in range(6):
        for j in range(6):
            piece(wall,(5.088+.652*i,-1.551,-.132-.447*j),(.636,1.109,.45))
    for x,y in ((2.147,-.812),(8.488,-.772)):
        cap.lathe([(.111,.719),(.114,.82),(.081,.855),(.078,.968),(.113,.985),(.10,1.058),(0,1.06)],(x,y,0),9)
    # Mooring spike embedded in the cheek of the return.
    cap.lathe([(.086,level-.36),(.086,level+.45),(.064,level+.53),(.101,level+.538),(.102,level+.601),(.0,level+.614)],(8.522,-3.18,0),11)
    done(wall,st,'驳岸 · 错缝',par,.011)
    done(cap,st,'踏步和压顶',par,.015)
    done(lichen,moss,'潮线以上',par,sm=True)


# ── 两家平面定位 · 与《两家/平面图.jpg》同一坐标系 ──
# 以下只记录位置。公用建模代码到上行结束。单位为米。
# 坐标取自片尾 c44，面向她家正立面，北为 +Y，东为 +X，竖直为 +Z。
# 西侧主河向北，她家、他家同在东岸。支汊从西往东通入两窗之间。
# 石拱桥中心 (-1.020, 26.000)，桥轴转角 -0.15 rad。塔心 (-4.000, 93.000)。
# c44 的临水两间沿 Y = 14.000，外墙 X = 2.230 ... 8.680。
# 她家左窗中心 (3.570, 14.000, 4.660)，左右框 X = 2.580 ... 4.560。
# 右窗 X = 5.075 ... 7.530。飞行认左窗，片尾右窗可开。两扇均未反写。
# c07 局部点换到本图时加 (3.570, 14.000, 3.220)。
# 镜心 M = (3.115000, 13.948000, 4.211200)。
# c45 光轴 D = normalize((.156, -.781, -.605))，纸洞 H = M + 7.5 D。
# H = (4.284812, 8.091443, -0.325570)，平距 5.972，竖差 4.537，斜距 7.500。
# 他家转半周，局部原点 (4.329812, 8.091443, -1.685570)，局部 +X 向西。
# 纸窗正对北岸，洞在中梃向西 0.045。他家两间 X = 3.020 ... 8.020。
# 本次飞行的窄埠向南只出墙约 0.8。两岸边界 Y = 8.10、13.23，
# 中间净水宽 5.13。踏步沿岸折下，支汊直通西河。飞行水位 Z = -2.216。
# c06e 的世界坐标为 (cx(24)-7.5,24,4.05) 加上本图点减 (3.57,14,3.22)
# 再绕 Z 旋转 +35 度所得的向量。镜头走原轨道，东岸的门、镜、窗均不翻转。
# 镜头平面起止约 (-31.016,-25.719) → (2.651,12.192)，最后与 c07 重合。
# c44 由 (-1.512,0.005) 沿西河向北转东至 (3.241,13.258)。
# c18 从他家室内朝北仰望她窗。c19 从旧纸洞逆光束向北到镜心。
# c45 从她家向南俯看他窗。其镜光沿 M 到 H，和 c19 反向。
# 两个锁定镜头的原水位各自保留。此处的平面登记不重写它们的镜头或光照。

