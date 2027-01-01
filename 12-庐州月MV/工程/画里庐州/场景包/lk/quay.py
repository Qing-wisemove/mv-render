"""The neighbours and the mooring on the bend, c06e, in metres.
In each range +X follows the eaves, -Y looks out towards the water,
Z zero is the upper floor. All weathering is fixed to local geometry.
Executed in a private namespace with the tools of lib, town and fang.
"""
from math import pi, sin, cos, sqrt, atan2
import math
def palette():
    A={}
    def finish(k,m,c,rough=.83,bump=None,spec=.17):
        A[k]=m.out(hazed(m,m.bsdf(c,rough,bump,spec)))
    def island(m):
        return m.n('NewGeometry').outputs['Random Per Island']
    for k,axis,lo,hi in (
        ('post',2,(.038,.023,.017),(.16,.093,.052)),
        ('beam',0,(.046,.025,.017),(.195,.115,.064)),
        ('end',1,(.060,.032,.019),(.243,.150,.082)),
        ('board',2,(.063,.045,.032),(.210,.151,.095)),
        ('old',0,(.069,.046,.033),(.265,.195,.128)),
        ('blind',0,(.162,.108,.060),(.46,.343,.186))):
        m=M('quay_'+k)
        u=[1.,1.,1.];u[axis]=.065
        g=m.noise(6.2,u,4,dist=.36)
        grain=m.noise(48,u,3)
        c=m.ramp(m.add(m.mul(g,.56),m.add(m.mul(island(m),.25),m.mul(grain,.19))),(.29,lo),(.70,hi))
        salt=m.noise(2.7,(1,1,.30),4)
        c=m.mix(m.mul(m.step(salt,.44,.75),.26),c,(.25,.207,.166))
        finish(k,m,c,.79,m.bump(m.add(g,grain),.42,.0025))
    for k,base,light in [('lime',(.295,.277,.236),(.674,.644,.574)),
                         ('wash',(.25,.235,.211),(.54,.514,.46)),
                         ('clay',(.14,.103,.079),(.31,.236,.16))]:
        m=M('quay_'+k)
        z=m.xyz()[2]
        big=m.noise(1.1,(1,1,.6),5,dist=.14)
        streak=m.noise(4.6,(1,1,.12),5)
        fine=m.noise(34.,d=4)
        val=m.add(m.mul(big,.48),m.add(m.mul(streak,.32),m.mul(fine,.2)))
        c=m.ramp(val,(.24,base),(.72,light))
        top=m.step(m.add(z,m.mul(m.sub(streak,.5),2.5)),1.82,3.02)
        bottom=m.sub(1.,m.step(m.add(z,m.mul(m.sub(big,.5),1.8)),.02,.62))
        wet=m.add(m.mul(top,.46),m.mul(bottom,.38))
        c=m.mix(wet,c,(.118,.115,.10))
        c=m.mix(m.mul(m.step(streak,.58,.75),.31),c,(.15,.147,.130))
        finish(k,m,c,.96,m.bump(m.add(m.mul(streak,.4),fine),.52,.004),.08)
    for k,lo,hi in [('tile',(.028,.034,.038),(.131,.143,.145)),
                    ('cap',(.044,.051,.055),(.196,.204,.189)),
                    ('lip',(.054,.061,.064),(.178,.18,.16)),
                    ('ridge',(.05,.059,.06),(.205,.204,.19))]:
        m=M('quay_'+k)
        g=m.noise(1.25,(1,.45,1),4)
        streak=m.noise(4.8,(1,.10,.13),4)
        chip=m.noise(19,d=3)
        weather=m.add(m.mul(g,.5),m.mul(streak,.5))
        c=m.ramp(m.add(m.mul(island(m),.27),m.mul(weather,.73)),(.28,lo),(.72,hi))
        moss=m.step(m.add(weather,m.mul(m.sub(chip,.5),.24)),.559,.69)
        c=m.mix(m.mul(moss,.83),c,(.112,.132,.074))
        c=m.mix(m.mul(m.step(streak,.56,.72),.47),c,(.025,.031,.033))
        finish(k,m,c,.80,m.bump(chip,.38,.003),.23)
    m=M('quay_foundation')
    z=m.sub(m.xyz('World')[2],TIDE)
    g=m.noise(2.4,(1,1,1.6),5)
    fine=m.noise(18,d=4)
    wt=m.sub(1.,m.step(m.add(z,m.mul(m.sub(g,.5),.29)),.192,.39))
    c=m.ramp(m.add(m.mul(island(m),.35),m.mul(g,.65)),(.22,(.115,.120,.119)),(.78,(.362,.354,.310)))
    c=m.mix(m.mul(m.step(g,.52,.71),.65),c,(.111,.119,.064))
    c=m.mix(wt,c,(.038,.048,.042))
    finish('rock',m,c,m.sub(.89,m.mul(wt,.566)),m.bump(m.add(g,fine),.6,.012))
    for k,a,b in [('paper',(.124,.130,.127),(.34,.325,.263)),('pot',(.034,.032,.022),(.146,.092,.049)),
                  ('jade',(.045,.070,.060),(.164,.216,.173)),('shadow',(.018,.014,.011),(.045,.037,.031)),
                  ('mortar',(.097,.10,.086),(.22,.217,.185)),('brick',(.072,.062,.053),(.22,.17,.122)),
                  ('crack',(.059,.047,.032),(.114,.104,.083)),('rope',(.129,.097,.060),(.31,.241,.151)),
                  ('moss',(.039,.052,.016),(.128,.174,.063))]:
        m=M('quay_'+k);t=m.noise(5,d=4)
        c=m.ramp(m.add(m.mul(t,.61),m.mul(island(m),.39)),(.26,a),(.7,b))
        finish(k,m,c,.41 if k in ('pot','jade') else .91,m.bump(t,.25,.003))
    return A

# Long octagonal arrises catch light along tenons and battered steps.
class Parts(Kit):
    def __init__(self,seed=1):
        super().__init__()
        self.r=np.random.default_rng(seed)
    def box(self,k,x,y,z,w,d,h,bev=0.):
        if min(w,d,h)<.0001:return
        if not bev:
            self[k].box((x,y,z),(w,d,h))
            return
        size=[w/2,d/2,h/2]
        i=size.index(max(size));j=(i+1)%3;l=(i+2)%3
        a,b=size[j],size[l];u=min(bev,a*.64,b*.64)
        ring=[(-a+u,-b),(a-u,-b),(a,-b+u),(a,b-u),(a-u,b),(-a+u,b),(-a,b-u),(-a,-b+u)]
        V=np.empty((16,3))
        V[:,i]=[-size[i]]*8+[size[i]]*8
        V[:,j]=[t[0] for t in ring]*2
        V[:,l]=[t[1] for t in ring]*2
        self[k].add(V+(x,y,z),[(n,(n+1)%8,(n+1)%8+8,n+8) for n in range(8)]+[tuple(range(7,-1,-1)),tuple(range(8,16))])
    def beam(self,k,a,b,w,h=None):
        x,y,z=np.subtract(b,a);q=math.hypot(x,y)
        self[k].box((np.array(a)+b)*.5,(math.hypot(q,z),w,h or w),math.atan2(y,x),math.atan2(z,q))
    def rod(self,k,a,b,r,n=8):
        self[k].tube([a,b],r,n,True)
    def make(self,root,title):
        out=[]
        for k,b in self.b.items():
            if not b.n:continue
            o=b.done(MAT[k],k in ('pot','jade','rope'),name=title+'_'+k)
            o.parent=root
            out.append(o)
        return out

def tiled(B,w,d,h,rise,ov=.94,side=.53,hero=False,near=False):
    """Every front pan is concave. The smaller inverted covers span
    the two lips, each with its own overlap, pitch and skew. A narrow
    wooden bargeboard, boarding and rafter tails close the underside.
    """
    r=B.r
    D=d+ov; W=w+side
    n=round(2*W/(.211 if hero else .222))
    pitch=2*W/n
    U=np.linspace(-W,W,n+1)
    def ht(x,s):
        j=abs(x/W)
        return h+rise*(.52*s+.48*s*s)+.068*j*j+.145*j**8*(1-s)**3+.027*j**10*s+.009*np.sin(x*2.4+.3)
    def surf(x,s,sg):
        return (x,d+sg*D*(1-s),ht(x,s))
    for sg in (-1,1):
        full=sg==-1 or near
        rows=round(D/.29) if full else 6
        # The planking runs with the eave. Edges of the boards show underneath.
        xx=np.linspace(-W,W,25);ss_=np.linspace(.028,1.,15)
        deck=np.array([[surf(x,s,sg) for s in ss_] for x in xx])
        B['beam'].grid(deck-[0,0,.048]);B['beam'].grid(deck-[0,0,.095])
        B['beam'].grid(np.stack([deck[:,0]-[0,0,.048],deck[:,0]-[0,0,.095]],1))
        for j in range(1,5):
            for ia,ib in zip(range(24),range(1,25)):
                B.beam('old',deck[ia,j]-[0,0,.094],deck[ib,j]-[0,0,.094],.017,.019)
        for x in np.linspace(-W+.10,W-.10,round(2*W/.215)):
            a=np.array(surf(x,.037,sg))-[0,0,.148]
            b=np.array(surf(x,ov/D+.065,sg))-[0,0,.153]
            B.beam('end',a,b,.085,.102)
            B.box('old',a[0],a[1],a[2],.085,.035,.096,.01)
        for x in (-W,W):
            for sa,sb in zip(ss_[:-1],ss_[1:]):
                a=np.array(surf(x,sa,sg));b=np.array(surf(x,sb,sg))
                B.beam('beam',a-[0,0,.13],b-[0,0,.13],.105,.265)
                B.beam('old',a-[0,0,.223],b-[0,0,.223],.119,.03)
                B.beam('ridge',a+[0,0,.06],b+[0,0,.06],.145,.088)
        # Stagger the joints of the covers vs the pans below them.
        for cap in (False,True):
            cols=U if cap else (U[1:]+U[:-1])*.5
            if cap:
                dx=np.array([-.065,-.058,-.034,0,.034,.058,.065])
                dz=np.array([.007,.052,.081,.091,.081,.052,.007])
            else:
                dx=np.array([-.525,-.32,0,.32,.525])*pitch
                dz=np.array([.03,.002,-.012,.002,.03])
            if not full:dx=dx[::2];dz=dz[::2]
            k='cap' if cap else 'tile'
            # Build a batch of disconnected, lapped shells in numpy.
            m=len(cols);l=len(dx)
            u=np.broadcast_to(np.arange(rows+1)/rows,(m,rows+1)).copy()
            u+=r.uniform(-.012,.012,u.shape)/D
            u[:,1:-1]+=(.23 if cap else 0)/rows
            u[:,0]-=(.026 if cap else .008)/D
            u[:,-1]=1.
            s=np.stack([u[:,:-1],u[:,1:]+.027/D],axis=2)[...,None]
            xc=cols[:,None,None,None]+r.normal(0,.0036,(m,rows,1,1))+r.normal(0,.002,(m,rows,2,1))
            x=xc+dx*r.uniform(.982,1.025,(m,rows,1,1))
            z=ht(x,s)+dz+np.array([.013,-.005])[None,None,:,None]+r.normal(0,.003,(m,rows,1,1))
            y=np.broadcast_to(d+sg*D*(1-s),x.shape)
            G=np.stack([x,y,z],-1)
            step=2*l
            B[k].add(G,[(i+j,i+j+1,i+j+1+l,i+j+l) for i in range(0,m*rows*step,step) for j in range(l-1)])
            # lip thickness along the low end of each tile
            L=G[:,:,0,:,:].reshape(-1,l,3)
            B[k].add(np.stack([L,L-[0,0,.021]],1),[(i+j,i+j+1,i+j+1+l,i+j+l) for i in range(0,m*rows*step,step) for j in range(l-1)])
            if cap:
                for j,x_ in enumerate(cols):
                    y_=G[j,0,0,0,1]+sg*.007
                    z_=ht(x_,0)+.033
                    # unglazed round cover stops, thin raised outer ring
                    a=np.arange(14)*math.tau/14
                    pr=[(.064,-.023),(.068,.008),(.06,.014),(.051,.012),(.049,.005),(.015,.005),(.009,.011),(0,.011)] if hero else [(.064,-.024),(.066,.008),(.05,.012),(.045,.004),(0,.004)]
                    P=np.stack([np.stack([x_+rad*np.cos(a),0*a+y_+sg*depth,z_+rad*np.sin(a)],1) for rad,depth in pr],1)
                    B['lip'].grid(P,True)
        # Thin rain board under the last course
        for a,b in zip(deck[:-1,0],deck[1:,0]):
            B.beam('end',a-[0,0,.074],b-[0,0,.074],.064,.113)
    # Low stacked ridge, with a very small upturn at each end.
    for j in range(4):
        width=[.39,.29,.26,.32][j]
        div=round(W*5)
        X=np.linspace(-W-.065-j*.012,W+.065+j*.012,div+1)
        for a,b in zip(X[:-1],X[1:]):
            def z(x):
                return ht(x,1)+.073+j*.060+(.085+j*.019)*(abs(x)/W)**16
            B.beam('ridge',(a,d,z(a)),(b-.004,d,z(b)),width+r.normal(0,.006),.064)
    for s in (-1,1):
        p=np.array([(s*(W-.53),d,ht(W-.53,1)+.296),(s*(W-.21),d,ht(W-.21,1)+.366),
                    (s*(W+.04),d,ht(W,1)+.51),(s*(W+.16),d,ht(W,1)+.61)])
        B['ridge'].tube(p,[.067,.087,.068,.022],9,True)
    return lambda y: ht(w,1-abs(y)/D)-.065

def scar(B,x,z,L,sense=1,depth=-.0018):
    """A tapered hairline. It leaves the corner of a timber or a chip."""
    r=B.r
    p=np.array([x,depth,z])
    d=np.array([r.uniform(-.58,.58),0,sense])
    for i in range(14):
        q=p+L*(d+[r.uniform(-.83,.83),0,r.uniform(-.36,.36)])/14
        w=.0045*(1-i/14)
        B['crack'].add([p-[w,0,0],p+[w,0,0],q+[w*.75,0,0],q-[w*.75,0,0]],[(0,1,2,3)])
        if i in (3,8):
            a=p.copy()
            for j in range(5):
                b=a+np.array([r.uniform(.02,.06)*(-1 if i==3 else 1),0,sense*r.uniform(.0,.055)])*L
                B['crack'].add([a-[0,0,.002],a+[0,0,.002],b+[0,0,.001],b-[0,0,.001]],[(0,1,2,3)])
                a=b
        p=q

def skin(B,k,a,b,base,head,lost=False):
    if b-a<.01 or head-base<.01:return
    x=(a+b)/2;z=(base+head)/2
    if k=='board':
        X=np.linspace(a,b,max(2,round((b-a)/.20)+1))
        B.box('shadow',x,.086,z,b-a,.067,head-base)
        for i,(l,u) in enumerate(zip(X[:-1],X[1:])):
            B.box('board',(l+u)/2,.026+B.r.uniform(-.008,.008),z,u-l-.005,.058,head-base,.005)
            if i%3==2:B.box('post',l,-.016,z,.031,.045,head-base,.006)
        return
    if not lost or head-base<.46 or b-a<.74:
        B.box(k,x,.075,z,b-a,.15,head-base)
        return
    # Radial tessellation from chipped rim to rectangular outer edge.
    # There is no painted patch. The bricks sit back behind the broken return.
    r=B.r
    x=a+(b-a)*r.uniform(.25,.72);z=base+min(.31,(head-base)*.45)
    rx=min(.244,(b-a)*.16);rz=min(.126,(head-base)*.155)
    ang=sorted(list(np.linspace(-pi,pi,54,endpoint=False))+[atan2(v-z,u-x) for u in (a,b) for v in (base,head)])
    ring=[]
    for t in ang:
        dx,dz=cos(t),sin(t)
        rad=min(((b if dx>0 else a)-x)/(dx or 1.e-8) if abs(dx)>1.e-8 else 1.e6,
                ((head if dz>0 else base)-z)/(dz or 1.e-8) if abs(dz)>1.e-8 else 1.e6)
        u=r.uniform(.73,1.09)*(1+.14*sin(t*5)+.08*cos(t*9))/sqrt((dx/rx)**2+(dz/rz)**2)
        ring.append([(x+dx*rad,0,z+dz*rad),(x+dx*u,0,z+dz*u),(x+dx*u*.95,.009,z+dz*u*.95),
                     (x+dx*u,.038,z+dz*u)])
    B[k].grid(np.array(ring)[:,:3],True)
    B['clay'].grid(np.array(ring)[:,2:],True)
    B.box('mortar',(a+b)/2,.10,(head+base)/2,b-a,.116,head-base)
    for row in range(-2,3):
        for col in range(-2,3):
            px=x+.205*(col+(row%2)*.5)
            if abs(px-x)>.40:continue
            pz=z+.077*row
            if pz-.04<base or pz+.04>head:continue
            l=max(a,px-.099);u=min(b,px+.099)
            B.box('brick',(l+u)/2,.048+r.uniform(-.002,.002),pz,u-l,.038,.071,.005)
    scar(B,x+rx*.56,z+.076,min(head-z-.08,.46))

def blind(B,x,y,z,w,h):
    # Split reed mat tied to the lintel, bottom rolled up on its spindle.
    B.rod('beam',(x-w*.53,y,z),(x+w*.53,y,z),.032)
    n=max(5,round(h/.028))
    for i in range(n):
        f=(i+.5)/n
        B.box('blind',x,y-.02*f,z-f*h,w+B.r.normal(0,.007),.022,h/n*.95,.004)
    B.rod('blind',(x-w*.51,y-.026,z-h),(x+w*.51,y-.026,z-h),.058,14)
    for t in (-.41,-.26,0,.26,.41):
        u=x+w*t
        B.rod('rope',(u,y-.021,z+.021),(u,y-.046,z-h+.04),.007,5)
        if abs(t)==.26:
            P=[(u,y-.026+.061*cos(a),z-h+.061*sin(a)) for a in np.linspace(0,math.tau,14)]
            B['rope'].tube(P,.009,5)
    for s0 in (-1,1):
        B.beam('beam',(x+s0*w*.48,y,z),(x+s0*w*.48,.045,z+.09),.042)

def window(B,x,bot,w,h,kind=0):
    b=B.box
    z=bot+h/2
    # paper behind bars, recessed into jambs; centre pair is a hinged stile
    b('shadow',x,.154,z,w+.03,.058,h+.04)
    b('paper',x,.100,z,w-.036,.013,h-.042)
    for s0 in (-1,1):
        b('post',x+s0*w/2,.015,z,.087,.232,h+.164,.007)
        b('board',x+s0*(w/2-.062),.051,z,.038,.103,h-.05,.003)
        b('beam',x,-.025,z+s0*h/2,w+.152,.222,.095,.008)
    b('old',x,-.05,bot-.069,w+.29,.352,.066,.007)
    b('beam',x,-.062,bot+h+.071,w+.224,.27,.046,.005)
    nx=max(4,round(w/.127)//2*2)
    for j in range(1,nx):
        b('post',x+w*(j/nx-.5),.053,z,.055 if j==nx//2 else .021,.060,h)
    for v in ([.16,.27,.73,.84] if kind%2==0 else [.13,.49,.56,.87]):
        b('beam',x,.05,bot+h*v,w-.07,.05,.021)
    if kind==1:
        # Top-hinged storm shutter held by two bamboo poles.
        a=bot+h+.066;d=.695;drop=.46
        for j in range(8):
            u=x-w*.50+w*(j+.5)/8
            B.beam('board',(u,-.13,a),(u,-.13-d,a-drop),w/8-.004,.044)
        for t in (.06,.85):
            b('beam',x,-.13-d*t,a-drop*t-.027,w+.018,.059,.057,.004)
        for q in (-.35,.35):
            B.rod('old',(x+q*w,-.17,bot-.015),(x+q*w,-.13-d*.85,a-drop*.85-.03),.022)
    if kind==2:blind(B,x,-.166,bot+h+.03,w+.09,.45*h)
    if kind==3:
        for s0 in (-1,1):
            u=x+s0*w*.31
            b('beam',u,-.04,z,.052,.084,h)
            for v in (-1,1):
                B.beam('beam',(u,-.046,z+v*h*.23),(u-s0*w*.115,-.046,z+v*h*.34),.032,.036)

def bay(B,k,l,u,base,head,kind=None,width=1.18,sill=.82,height=1.16,lost=False):
    if kind is None:
        skin(B,k,l,u,base,head,lost);return
    c=(l+u)*.5;w=min(width,u-l-.28);z=base+sill
    skin(B,k,l,c-w/2,base,head)
    skin(B,k,c+w/2,u,base,head)
    skin(B,k,c-w/2,c+w/2,base,z,lost)
    skin(B,k,c-w/2,c+w/2,z+height,head)
    window(B,c,z,w,height,kind)

def bracket(B,x,y,z,f=.64):
    """The transverse tie carries a short corbel, a pair of arms and the purlin."""
    b=B.box
    b('post',x,y-.062,z-.29,.245,.263,.165,.017)
    b('beam',x,y-.101,z-.21,.513,.173,.102,.014)
    for s0 in (-1,1):
        b('end',x+s0*.196,y-.16,z-.131,.118,.406,.118,.011)
        b('old',x+s0*.196,y-.326,z-.058,.124,.130,.078,.007)
    B.beam('end',(x,y-.08,z-.32),(x,y-f+.045,z-.061),.111,.138)
    b('end',x,y-f*.41,z-.022,.17,f*1.26,.12,.010)
    b('beam',x,y-f+.06,z+.036,.41,.152,.099,.01)

def railings(B,l,u,y,z,stop=True):
    b=B.box
    for zz,w,h in ((.13,.068,.082),(.54,.048,.051),(.746,.096,.092)):
        b('old' if zz>.7 else 'beam',(l+u)*.5,y,z+zz,u-l+.115,w,h,.009)
    count=max(1,round((u-l)/1.22))
    X=np.linspace(l,u,count+1)
    for q in X:
        b('post',q,y,z+.424,.109,.111,.86,.009)
        b('end',q,y,z+.86,.135,.135,.044,.006)
        b('old',q,y,z+.898,.085,.085,.055,.007)
    for a,c in zip(X[:-1],X[1:]):
        for j in range(1,6):
            q=a+(c-a)*j/6
            b('post',q,y,z+.351,.037,.048,.409)
            if j in (1,5):b('post',q,y,z+.63,.041,.048,.184)
    if stop:
        for a in (l,u):
            for zz in (.13,.54,.746):b('end',a,y/2,z+zz,.069,-y,.071,.007)

def gallery(B,l,u,depth=.84,z=-.24,bal=True):
    b=B.box
    for i in range(6):
        b('old' if i%3==1 else 'beam',(l+u)*.5,-(i+.5)*depth/6,z-.038,u-l+.22,depth/6-.004,.077,.005)
    b('beam',(l+u)*.5,-depth,z-.119,u-l+.27,.14,.19,.012)
    for q in np.linspace(l,u,max(2,round((u-l)/.66)+1)):
        b('end',q,-depth*.38,z-.196,.115,depth*1.46,.167,.01)
        B.beam('board',(q,-.01,z-.766),(q,-depth+.13,z-.235),.096,.117)
    if bal:railings(B,l,u,-depth+.034,z)

def jar(B,x,y,z,s=.6,k='pot'):
    p=np.array([(0,.007),(.171,.0),(.18,.04),(.255,.22),(.257,.34),(.222,.40),(.142,.458),(.147,.48),(.167,.492),(.159,.515),(.127,.516),(.121,.471),(.170,.414),(.185,.34),(.0,.33)])
    B[k].lathe(p*s,(x,y,z),24)
    for h,r0 in ((.377,.241),(.36,.251),(.112,.213)):
        B[k].lathe(np.array([(r0-.011,h-.01),(r0+.005,h),(r0-.007,h+.009)])*s,(x,y,z),24)

def door(B,l,u,base,head):
    x=(l+u)/2;w=min(1.65,u-l-.34)
    b=B.box
    for a,c in ((l,x-w*.5),(x+w*.5,u)):skin(B,'board',a,c,base,head)
    skin(B,'board',x-w*.5,x+w*.5,base+2.14,head)
    b('shadow',x,.18,base+1.03,w,.06,2.18)
    for side in (-1,1):
        q=x+side*w/4
        b('post',x+side*w*.5,.02,base+1.07,.135,.229,2.14,.01)
        for v in (-.22,.22):b('board',q+v*w,.075,base+1.06,.084,.064,2.09,.008)
        for zz in (.14,.85,1.88,2.09):
            b('old',q,.069,base+zz,w*.47,.081,.092,.005)
        for j in range(6):
            b('post',q+w*(j-2.5)*.067,.117,base+.48,.062*w,.06,.735)
            if base<-.5:
                b('board',q+w*(j-2.5)*.067,.109,base+1.34,.064*w,.05,.96)
        if base>=-.5:
            b('paper',q,.118,base+1.364,.427*w,.027,1.012)
            for j in range(1,7):
                b('post',q+w*(j-3.5)*.064,.068,base+1.364,.024,.064,1.007)
            for tz in (.971,1.064,1.373,1.685,1.766):
                b('beam',q,.064,base+tz,.417*w,.064,.024)
        else:
            for tz in (.285,.733,1.527):
                b('beam',q,.059,base+tz,w*.433,.066,.048,.006)
        for j in range(8):b('post',q+w*(j-3.5)*.048,.056,base+1.99,.029,.035,.191)
        q=x+side*.106
        b('shadow',q,.026,base+.94,.068,.081,.071)
        B['pot'].tube([(q+.059*cos(t),-.023,base+.899+.063*sin(t)) for t in np.linspace(0,math.tau,15)],.01,6)
    b('beam',x,-.005,base+2.168,w+.39,.248,.133,.01)
    b('rock',x,-.063,base+.046,w+.18,.40,.11,.015)

def ashlar(B,w,d,z,hero):
    b=B.box;r=B.r
    low=-4.42 if hero else z-.45
    b('mortar',0,d,(z+low)/2,2*w+.13,2*d+.125,z-low)
    for i in range(4 if hero else 2):
        step=.292 if hero else .23
        a=-w-.153
        while a<w+.15:
            u=min(w+.165,a+r.uniform(.55,1.13))
            if w+.165-u<.35:u=w+.165
            b('rock',(a+u)/2,-.08+r.normal(0,.006),z-(.5+i)*step,u-a-.009,.31,step-.01,.022)
            a=u
        for s0 in (-1,1):
            X=np.linspace(.06,d*2,round(d*2/.72)+1)
            for a,c in zip(X[:-1],X[1:]):
                b('rock',s0*(w+.045),(a+c)/2,z-(i+.5)*step,.231,c-a-.01,step-.009,.019)
    b('rock',0,.0,z-.055,w*2+.44,.524,.104,.012)

def ends(B,w,d,top,curve,base,style):
    """Gable, purlin ends, short struts, and the lower rooms."""
    hero=style=='home'
    timber=style in ('wood','warehouse')
    for side in (-1,1):
        G=Parts(83+side)
        b=G.box
        k='board' if timber else ('wash' if style in ('shop','kiln') else 'lime')
        q=min(1.12,d*.5)
        for j,(l,u) in enumerate(((-d,-q),(-q,q),(q,d))):
            # A repaired lime panel between the two side studs catches
            # light under the overhanging gable of the dark timber house.
            infill='wash' if style=='wood' and j==1 else k
            bay(G,infill,l,u,-.15,top,((3 if timber else 0) if j==1 else None),1.36 if timber else .99,.92,1.13,hero and j==2)
            if style=='wood' and j==1:
                b('beam',0,-.084,.641,u-l+.096,.13,.103,.008)
                b('beam',0,-.073,2.02,u-l+.1,.11,.091,.005)
                for t in (-.479,.479):
                    G.beam('end',(t*(u-l),-.09,1.5),(t*1.60,-.133,2.019),.078,.086)
            if base<-.5:
                bay(G,'board' if timber or hero else 'wash',l,u,base,-.15,2 if j==1 else None,1.0,.95,.91,False)
        for x in (-d,-q,0,q,d):
            height=curve(x)
            if x:
                b('post',x,0,(height+base)/2,.167,.199,height-base,.012)
                b('rock',x,-.008,base+.12,.26,.255,.241,.023)
            else:
                b('post',0,-.025,(height+top)/2,.146,.176,height-top,.01)
            G.rod('end',(x,.21,height-.141),(x,-.48,height-.141),.104,10)
            b('beam',x,-.14,height-.276,.24,.34,.12,.008)
        for zz in (base+.142,-.125,top-.12):
            b('beam',0,-.042,zz,2*d+.25,.197,.16,.011)
        if not timber:
            b('beam',0,-.014,.618,2*d,.105,.081,.006)
        else:
            # A low, tiled weather hood over the exposed end grain.
            for xx in np.linspace(-d-.06,d+.06,round(d*10)+1):
                G.beam('tile',(xx,-.09,2.27),(xx,-.57,2.073),.225,.055)
                G.rod('cap',(xx,-.09,2.301),(xx,-.58,2.105),.051,7)
            b('beam',0,-.434,2.045,2*d+.13,.128,.115,.011)
            for xx in (-d+.22,-q,q,d-.22):
                G.beam('end',(xx,-.08,1.66),(xx,-.45,2.045),.092)
                b('end',xx,-.29,2.016,.11,.551,.124,.008)
        X=np.linspace(-d,d,25)
        Z=curve(X)
        G['board' if timber else 'wash'].grid(np.array([[(x,.01,top-.071),(x,.01,u)] for x,u in zip(X,Z)]))
        for a,c in zip(X[:-1],X[1:]):
            G.beam('beam',(a,-.075,curve(a)-.073),(c,-.075,curve(c)-.073),.154,.158)
        for f0 in (.32,.64):
            span=np.interp(top+(Z[12]-top)*f0,Z[:13],X[:13])
            b('beam',0,-.057,top+(Z[12]-top)*f0,-span*2+.18,.119,.113,.009)
        for s0 in (-1,1):
            G.beam('end',(s0*(d-.17),-.075,top-.034),(s0*(q-.11),-.081,curve(q)-.10),.105,.101)
        if not timber and hero:
            scar(G,-q-.09,2.47,.49,-1)
        B.put(G,(side*w,d,0),side*pi/2)

def floorframe(B,w,d,head,base,posts):
    b=B.box
    b('beam',0,d,-.17,2*w,2*d,.183)
    b('board',0,2*d-.075,(head+base)/2,2*w,.15,head-base)
    for a in posts:
        b('post',a,-.03,(head+base)*.5,.20,.222,head-base+.04,.014)
        b('rock',a,-.051,base+.106,.302,.297,.225,.02)
        b('post',a,-.044,base+.267,.249,.243,.098,.007)
        b('beam',a,-.053,head-.41,.259,.252,.187,.012)
        bracket(B,a,-.061,head-(.416 if base<-3 else .298))
        b('post',a,d*2-.038,(head+base)/2,.2,.21,head-base,.01)
    for y in (-.052,d*2+.021):
        for zz,h0 in ((base+.117,.157),(-.174,.244),(head-.329,.207),(head-.095,.102)):
            b('beam',0,y,zz,2*w+.232,.242,h0,.012)
    b('old',0,-.174,head-.439,2*w+.18,.061,.056,.007)
    b('beam',0,-.618,head-(.322 if w>4.1 and base<-3.0 else .206),2*w+.574,.167,.162,.012)
    # Stop daylight between the header and the underside of the deck.
    b('beam',0,.094,head+.072,2*w+.021,.141,.206)
    for u in np.linspace(-w+.15,w-.15,int(w*3)):
        b('end',u,-.089,-.174,.125,.45,.164,.006)
    for a,c in zip(posts[:-1],posts[1:]):
        if c-a>2.45:bracket(B,(a+c)/2,-.041,head-(.416 if base<-3 else .298),.61)

def neighbour(root,w,d,stories,style,head,rise,seed):
    B=Parts(seed);b=B.box
    base=-2.84 if stories==2 else -.16
    timber=style=='wood'
    curve=tiled(B,w,d,head,rise,.88 if timber else .81,.43 if timber else .35,near=timber)
    ashlar(B,w,d,base,False)
    ends(B,w,d,head,curve,base,style)
    posts=np.linspace(-w,w,4 if w>2.55 else 3)
    floorframe(B,w,d,head,base,posts)
    for j,(l,u) in enumerate(zip(posts[:-1],posts[1:])):
        k='board' if timber else 'clay' if style=='kiln' else 'lime'
        kind=(j+seed)%4
        if stories==2:
            if j==1:door(B,l,u,base,-.115)
            else:bay(B,'board' if timber or style=='shop' else 'wash',l,u,base,-.11,(j+seed+1)%3,1.34,.88,1.14)
        if stories==1 and j==1:door(B,l,u,base,head)
        else:
            bay(B,k,l,u,-.126,head,kind,u-l-.36,.82,min(1.33,head-1.42),kind==2 and k!='board')
    if stories==2 and style in ('wood','shop','silk','rice'):
        gallery(B,-w+.04,w-.04,.85 if timber else .75,-.17)
        if timber or style=='silk':
            for a in (-w+.213,w-.213):
                b('post',a,-.715,1.15,.112,.109,2.68,.011)
            # Split bamboo clothes pole, with two actual hooks
            for a in (-w+.426,w-.426):
                B.rod('end',(a,.0,2.15),(a,-.84,2.28),.042)
            B.rod('blind',(-w+.12,-.775,2.303),(w-.12,-.775,2.303),.029)
            for a in (-1.68,-.79,.17,1.5):
                if abs(a)<w-.25:B.rod('rope',(a,-.775,2.306),(a+.05,-.775,2.306),.034)
    if stories==2:
        jar(B,w-.34,-.49,base,.87)
        jar(B,w-.871,-.594,base,.66,'jade')
        for end in (-1,1):b('rock',end*(w-.60),-.47,base-.157,1.21,.965,.302,.023)
    for j in range(2):
        b('rock',(posts[1]+posts[2])*.5,-.188-j*.316,base-.086-.144*j,2.09,.45,.185,.014)
    B.make(root,'bank%02d'%seed)

def skiff():
    """Small moored sampan, rubbed gunwales and a low arched reed shelter."""
    p=link(bpy.data.objects.new('mooring',None))
    # Low-water mooring at the end of the returning stair.
    p.location=loc(6.23,-4.10,WZ-HW.z-.095)
    p.rotation_euler.z=PHI+pi
    B=Parts(40);b=B.box
    v=np.linspace(-1,1,29)
    u=np.linspace(-1,1,13)
    x=2.113*v
    rim=.371+.246*np.abs(v)**3.5
    W=.569*(1-.758*np.abs(v)**3.12)
    skin0=np.stack([np.stack([0*u+xx,u*ww,zz-(.555+.10*abs(xx)/2.113)*(1-np.abs(u)**2.85)],1) for xx,ww,zz in zip(x,W,rim)])
    B['board'].grid(skin0)
    B['post'].grid(skin0*[.983,.92,.94]+[0,0,.065])
    for side in (0,-1):
        B['old'].tube(skin0[:,side],.034,8,True)
        B['post'].tube(skin0[:,side]*[1,.966,.88],.028,7)
        B['board'].grid(np.stack([skin0[side],np.array([[x[side],u0*W[side],rim[side]] for u0 in u])],1))
    for j in range(-5,6):
        b('old',j*.225,0,.186,.217,.75,.036)
    for q in (-1.396,-.755,.817,1.311):
        b('beam',q,0,.356,.216,2*np.interp(q,x,W)-.01,.047,.007)
    a=np.linspace(.022,pi-.022,19)
    for x0 in np.linspace(-.56,.902,19):
        G=np.array([np.stack([0*a+xx,.552*cos0,.39+.725*sin0],1) for xx,cos0,sin0 in [(x0-.041,np.cos(a),np.sin(a)),(x0+.041,np.cos(a),np.sin(a))]])
        B['blind'].grid(G)
    for x0 in (-.61,-.175,.286,.722,.948):
        B['beam'].tube(np.stack([0*a+x0,.566*np.cos(a),.393+.739*np.sin(a)],1),.027,7,True)
    for side in (-1,1):
        B.rod('old',(-.646,.554*side,.388),(.997,.554*side,.39),.032)
    b('post',1.857,0,.537,.101,.111,.344,.01)
    B.rod('old',(-1.881,-.113,.582),(-.138,-.559,.418),.027)
    # The same two endpoints as the mooring pin on the landing and the bow cleat.
    ca,sa=cos(PHI+pi),sin(PHI+pi)
    px,py,pz=p.location
    tx,ty,tz=loc(4.952,-3.18,WZ-HW.z+.504)
    end=np.array([(tx-px)*ca+(ty-py)*sa,-(tx-px)*sa+(ty-py)*ca,tz-pz])
    B['rope'].tube(np.array([np.array([1.86,0,.632])*(1-f)+end*f-[0,0,.079*sin(f*pi)] for f in np.linspace(0,1,19)]),.017,7)
    for j in range(3):
        a=np.linspace(0,2*pi,21)
        B['rope'].tube(np.stack([1.857+.069*np.cos(a),.071*np.sin(a),.606+.019*j+.006*a/pi],1),.012,6)
    B.make(p,'boat')


def planting():
    # Supply a real footing for the two cut twigs imported from c07.
    # The pot rests on a shelf tenoned into the wall below the spare sash.
    B=Parts(154);b=B.box
    b('beam',3.481,-.274,-.178,1.056,.601,.09,.012)
    for x in (3.09,3.847):
        B.beam('post',(x,.016,-.562),(x,-.517,-.193),.069,.082)
    jar(B,3.698,-.367,-.133,1.015)
    b('post',3.7,-.37,.362,.067,.075,.166,.01)
    fork=[(3.70,-.366,.371),(3.665,-.398,.566),(3.686,-.493,.789),
          (3.577,-.59,1.046),(3.428,-.669,1.198),(3.252,-.72,1.469),
          (2.953,-.792,1.563),(2.77,-.956,1.731),(2.416,-1.189,1.786),
          (2.255,-1.21,1.932),(1.968,-1.258,1.968),(1.764,-1.369,1.945),
          (1.52,-1.418,2.044),(1.25,-1.45,2.02)]
    B['pear'].tube(fork,np.linspace(.057,.011,len(fork)),10)
    B['pear'].tube([fork[8],(2.275,-1.35,1.718),(2.056,-1.425,1.76),(1.895,-1.48,1.66),
                    (1.688,-1.576,1.739),(1.511,-1.54,1.696),(1.30,-1.60,1.70)],
                   np.linspace(.024,.008,7),8)
    for ix,delta in [(4,(.31,-.16,.26)),(5,(-.22,.01,.35)),(7,(-.22,-.23,-.07)),
                     (7,(-.27,-.04,.41)),(9,(.046,.035,.29)),(11,(-.22,-.041,.211))]:
        pt=np.array(fork[ix])
        q1=pt+.49*np.array(delta)+(.057,-.036,.034)
        q2=pt+np.array(delta)
        B['pear'].tube([pt,q1,q2],[.019,.013,.005],7)
        B['pear'].tube([q1,q1+(-.073,-.026,.126),q1+(-.131,-.021,.145)],[.009,.005,.002],6)
    jar(B,3.159,-.37,-.133,.446,'jade')
    MAT['pear']=MAT['post']
    fitted=B.make(E_,'waterside')
    for o in fitted:
        if o.name.startswith('waterside_pear'):o.visible_shadow=False
    HERS.extend(fitted)
    # Domestic objects remain on the high landing in front of the door.
    b=Parts(71)
    jar(b,2.97,-.425,-2.478,.94)
    jar(b,3.391,-.517,-2.478,.7,'jade')
    jar(b,4.872,-.494,-2.478,.63)
    HERS.extend(b.make(E_,'landing'))

def landing_shed(par):
    # The former foreground parcel is now just an open low storage shed.
    # An uninterrupted sightline leads through the verandah to his paper.
    b=Parts(46)
    z=2.325
    tiled(b,2.50,2.07,z,1.10,.59,.283)
    ashlar(b,2.46,2.02,0.,False)
    for x in (-2.426,0.,2.426):
        for y in (.02,4.06):
            b.rod('post',(x,y,-.08),(x,y,2.507),.084,9)
            bracket(b,x,y,z-.267,.52)
    for y in (.075,4.016):
        b.box('beam',0,y,2.128,5.165,.147,.185,.006)
    for i in range(19):
        b.box('old',0,.115+i*.215,.012,5.1,.211,.068,.008)
    for x in (-2.37,2.37):b.box('beam',x,2.045,2.25,.155,4.24,.166,.009)
    for x in np.arange(-2.36,2.45,.205):b.box('board',x,4.01,1.092,.20,.067,2.13)
    for x in (-1.921,-1.19,-.68,.46,1.01,1.861):jar(b,x,.62,.05,ru_shed(x))
    b.make(par,'shed')
def ru_shed(x):return 1.01+.23*sin(x*6.12)

def bank_sites():
    # Match the old parcels, not the few-centimetre jitter that the old
    # generator applied separately to walls, tiles and window paper.
    lots=[('h3',-4.23,11.69,1.376,2.85,2.36,2,'wood',2.686,1.616),
          ('h2',-8.80,-2.87,1.201,4.09,2.04,1,'warehouse',2.45,1.417),
          ('h1',17.17,11.07,-1.761,2.469,2.306,2,'silk',2.581,1.516),
          ('h4',17.13,16.67,-1.691,2.062,2.10,2,'kiln',2.284,1.388),
          ('h2',17.62,25.42,-1.584,4.30,2.16,1,'shop',2.614,1.502),
          ('h0',16.79,40.50,-1.486,3.175,2.14,2,'rice',2.645,1.683),
          ('h0',-3.68,36.50,1.659,3.341,2.303,2,'shop',2.42,1.472),
          ('h3',13.26,-1.77,-1.91,2.705,2.23,2,'warehouse',2.541,1.424)]
    kinds={me.name:k for k,(meshes,*_) in DS.items() for me in meshes}
    old=[];removed=[0]*len(lots)
    # Work only with the instanced town. Never touch the birds, willow
    # in front of the camera, or the pieces of the room.
    for o in list(S.collection.objects):
        if o.type!='MESH' or o.parent or o.hide_render or not o.name.startswith('i'):continue
        xx,yy,zz=o.location
        if zz>12: continue
        k=kinds.get(o.data.name)
        for i,l in enumerate(lots):
            if l[0]==k and abs(xx-l[1])+abs(yy-l[2])<.19:
                old.append(o);removed[i]+=1;break
        else:
            # Cull only whole out-of-frustum garden instances behind the
            # lens or far outside its entire swept cone, keeping a shadow margin.
            if yy<-36 or xx<-.705*(yy+31)-24 or xx>1.085*(yy+31)+15:
                old.append(o)
    print('Replaced parcel pieces',removed,'total old meshes unlinked',len(old),flush=True)
    bpy.data.batch_remove(ids=old)
    for i,(_,x,y,phi,w,d,n,style,h,rise) in enumerate(lots):
        root=link(bpy.data.objects.new('range_%02d'%i,None))
        root.location=(x+d*sin(phi),y-d*cos(phi),TIDE+1.163+(0. if i==0 else 2.84 if n==2 else .16))
        root.rotation_euler.z=phi
        if i==0:
            root.location.x-=2.48
            root.location.y-=1.64
            landing_shed(root)
        else:neighbour(root,w,d,n,style,h,rise,67+i*3)


def canal_mouth():
    """A flight of stone steps on the visible return of the high quay,
    a small punt at its foot, and piles marking the entrance to the cut.
    Everything here is in the arrival lattice's frame, at the low tide
    set by c45. The seven treads facing the other window stay untouched.
    """
    r=np.random.default_rng(8426)
    b=Parts(731);box=b.box
    tide=WZ-HW.z
    edge=-1.52
    floor=-2.482
    # The shaded strip under the side eave leads to the stair head.
    for j in range(12):
        box('old',-2.093,4.71+.121*j,floor-.033,1.254,.118,.068,.006)
    for y in (4.713,5.979):
        box('end',-2.097,y,floor-.116,1.34,.146,.172,.01)
        for x in (-2.604,-1.628):
            b.rod('post',(x,y,tide-.45),(x,y,floor+.889),.082,10)
        b.beam('beam',(-2.602,y,tide+1.832),(-1.561,y,floor-.163),.101,.107)
    for z in (floor+.174,floor+.798):
        box('beam',-2.609,5.342,z,.063,1.39,.068,.005)
    # A stone return, with exposed end joints and a simple low handrail.
    n=19
    for j in range(n):
        y=4.51-.296*j
        top=floor-j*.17
        x=-2.093+r.uniform(-.008,.008)
        box('rock',x,y,top-.108,1.167+r.uniform(-.02,.018),.308,.21,.016)
        box('mortar',x+.061,y,(top-.16+tide-.36)/2,1.027,.306,top-.16-tide+.36)
        if j%6==0:
            b.rod('post',(-2.603,y,top-.179),(-2.603,y,top+.722),.043,9)
    b.beam('beam',(-2.603,4.711,floor+.831),(-2.603,-.94,floor+.831-.17*5.651/.296),.078,.078)
    # Two uneven rows of slabs, mooring irons and an algal tide stripe.
    for i in range(8):
        x=-3.63+.322*i
        box('rock',x,-1.239,tide+.134,.317,.62,.246,.018)
        box('rock',x,-1.183,tide-.13,.321,.619,.297,.014)
    for x in (-3.51,-1.571):
        b.rod('post',(x,-1.495,tide-.48),(x,-1.495,tide+.80),.079,9)
        for t in range(3):
            a=np.linspace(.0,math.tau,17)
            b['rope'].tube(np.stack([x+.091*np.cos(a),-1.495+.091*np.sin(a),tide+.448+.023*t+a*.002],1),.014,6)
    for j in range(5):
        x=-4.137+(.12 if j%2 else 0.)
        y=-.269+.358*j
        # Piles along the upstream bank are set back clear of the skiff.
        if j in (0,3):
            b.rod('post',(x,y,tide-.417),(x,y,tide+.694-.057*j),.069,10)
    # A short reach of boardwalk supports the rear of the low house.
    # Posts emerge from the water; keep the line of the rail below the
    # window and leave the boat channel clear in the middle.
    hp=HIS
    dock=Parts(727)
    for i in range(6):
        dock.box('old',-.076,3.29+i*.175,-.076,8.38,.172,.082,.007)
    for x in (-4.143,-2.081,-.046,2.016,4.065):
        dock.rod('post',(x,4.11,-1.38),(x,4.11,.302),.086,10)
        dock.box('end',x,3.678,-.198,.124,1.241,.157,.012)
        dock.beam('end',(x,4.095,-.85),(x,3.297,-.162),.11)
    for x in (-3.967,-2.331):
        jar(dock,x,3.69,-.034,.602,'pot')
    dock.box('beam',0.,4.083,-.272,8.49,.161,.185,.009)
    dock.make(hp,'towpath')
    # One low, unoccupied punt, moored just out of the channel. It is
    # only three metres long. The woven canopy stays on the other boat.
    s=np.linspace(-1.,1.,29);u=np.linspace(-1.,1.,13)
    x0=-3.541;y0=-2.227
    X=x0+1.567*s
    W=.414*(1-.804*abs(s)**2.44)
    top=tide+.201+.173*np.abs(s)**2.57
    V=np.array([np.stack([0*u+x,y0+u*w,z-(.372+.067*abs((x-x0)/1.567))*(1-np.abs(u)**2.4)],1) for x,w,z in zip(X,W,top)])
    b['board'].grid(V)
    b['shadow'].grid(V+[0.,0.,.027])
    for j in (-1,0):
        b['post'].tube(V[:,j],.035,7,True)
        b['beam'].tube(V[:,j]+[0.,0.,.036],.014,7,True)
        b['old'].grid(np.stack([V[j],np.stack([V[j,:,0],V[j,:,1],0*u+top[j]],1)]))
    for x in (-4.571,-3.88,-3.01,-2.521):
        box('old',x,y0,tide+.181,.161,2.*np.interp(x,X,W)-.04,.037,.006)
    b.rod('beam',(-4.823,y0+.094,tide+.321),(-2.86,y0-.33,tide+.322),.023,8)
    a=np.array((-2.065,y0,tide+.365));p=np.array((-1.571,-1.495,tide+.512))
    b['rope'].tube(np.array([a+(p-a)*s-(0,0,.067*sin(pi*s)) for s in np.linspace(0,1,11)]),.014,6)
    b.make(E_,'side_water')

def node_access(q):
    m=M.__new__(M)
    m.m=q
    m.N=q.node_tree.nodes
    m.L=q.node_tree.links
    m._p={}
    return m

def shelter_mist():
    # Fold a small amount of the distant town's atmosphere into the
    # new survey. It vanishes at the same near threshold, well before
    # the c07 overlap. Only affect the surface, never add a light.
    gains=[]
    mats={LJ[k] for k in ('lime','beam','tile','post','st','paper','sash','railwood')}
    for o in their_side:
        for q in o.data.materials:
            if q and q.name.startswith('hiseave'):mats.add(q)
    for q in sorted(mats,key=lambda x:x.name):
        m=node_access(q)
        out=next(n for n in m.N if n.type=='OUTPUT_MATERIAL')
        shader=out.inputs[0].links[0].from_socket
        contrast=air(m,shader,(.90,.80,.70),.00178,.87,4.6,15.8)
        factor=contrast.node.inputs[2].links[0].from_node.inputs[1]
        gains.append((factor,1.0))
        m.L.new(contrast,out.inputs[0])
        if hasattr(q.cycles,'emission_sampling'):q.cycles.emission_sampling='NONE'
    return gains

def canal_light():
    # Broken strips of open sky under the eave. They ride the animated
    # ripple normals on the single existing water surface. They disappear
    # in deep shade, and fade with the sun. No added plane or lamp.
    m=node_access(lk)
    sky=next(n for n in m.N if n.type=='BUMP').outputs[0]
    spl=m.n('SeparateXYZ',{0:sky})
    fx,fy,fz=spl.outputs
    x,y,z=m.xyz('World')
    dx,dy=m.sub(x,HW.x),m.sub(y,HW.y)
    u=m.add(m.mul(dx,cos(PHI)),m.mul(dy,sin(PHI)))
    v=m.sub(m.mul(dy,cos(PHI)),m.mul(dx,sin(PHI)))
    strip=m.mul(m.step(v,-11.5,-6.5),m.sub(1.,m.step(v,1.7,4.4)))
    reach=m.mul(m.step(u,-10.,-6.5),m.sub(1.,m.step(u,1.,10.)))
    hollow=m.mul(strip,reach)
    slope=m.sub(m.mul(fy,.84),m.mul(fx,.55))
    sheen=m.step(slope,-.018,.062)
    gleam=m.step(slope,.053,.116)
    out=next(q for q in m.N if q.type=='OUTPUT_MATERIAL')
    sh=out.inputs[0].links[0].from_socket
    refl=m.mix(sheen,(.017,.037,.046),(.116,.175,.207))
    refl=m.mix(gleam,refl,(.335,.404,.431))
    gl=m.n('Emission',{0:refl,1:1.})
    obj=m.n('AddShader',{0:sh,1:m.mixsh(hollow,m.n('Emission',{1:0.}).outputs[0],gl.outputs[0])})
    m.L.new(obj.outputs[0],out.inputs[0])
    if hasattr(lk.cycles,'emission_sampling'):lk.cycles.emission_sampling='NONE'
    return [(gl.inputs[1],.93)]

def build_quay():
    global MAT,water_fill
    MAT=palette()
    bank_sites()
    planting()
    skiff()
    canal_mouth()
    # Cool, broad reflected skylight on the open side of his room.
    # Only his side receives it. It dies with the sun and never warms
    # the paper or produces an extra night lamp.
    a=HIS.matrix_world@Vector((1.26,4.04,2.21))
    b=HIS.matrix_world@Vector((0.,.03,1.40))
    water_fill=light('AREA',tuple(a),tuple(b),0.,(.69,.84,.96),3.56,'canal_rebound')
    water_fill.visible_glossy=False
    bank=bpy.data.collections.new('towpath_day')
    for part in their_side:
        if part.type=='MESH' and part.data.materials and part.data.materials[0].name.startswith('paper'):
            bank.objects.link(part)
    assert len(bank.objects)==1
    water_fill.light_linking.receiver_collection=bank
