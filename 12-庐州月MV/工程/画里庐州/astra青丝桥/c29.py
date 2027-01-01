"""青丝 / 29. A little lock put away with a handscroll. 24 fps.
Run with Blender's -P and lib.py's usual -- OUTDIR WIDTH SAMPLES FRAMES [CPU].
All the workshop dimensions below are in millimetres, converted on creation.
"""
import os
flat=globals().get('flat',False)
if not flat: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
OUT = os.path.abspath(OUT)
N = 77
ORIGINAL = 88
if not flat: S.render.fps = FPS
if not flat: S.frame_start, S.frame_end = 0, N - 1
pi, tau = math.pi, math.tau
sin, cos = np.sin, np.cos
rng = np.random.default_rng(29018)
mm = .001
rad, axis_z = 25.5, 27.0
edge = -109.
cord_x = -34.
tie_s = -16.5

def xyz(*a):
    return np.stack(np.broadcast_arrays(*a), -1)

def unit(a):
    return a / np.maximum(np.linalg.norm(a,axis=-1,keepdims=True), 1e-12)

def polar(x,s,h=0.):
    """Unwrapped length along the roll, arc across it, height above the fabric."""
    a = s/rad
    if flat:
        # Retain the exact relief of the reef knot in the local tangent frame.
        a=(s-tie_s)/rad
        return xyz(x,(rad+h)*sin(a),h+(rad+h)*(cos(a)-1)*(1-ss(3.3,6.0,abs(s-tie_s))))
    return xyz(x, (rad+h)*sin(a), axis_z+(rad+h)*cos(a))

def path(ctrl, steps=8):
    p = np.asarray(ctrl,float)
    a,b,c,d = [np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])[k:k+len(p)-1,None] for k in range(4)]
    u = np.linspace(0.,1.,steps,endpoint=False)[None,:,None]
    q = b + .5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a)))
    return np.concatenate([q.reshape(-1,p.shape[1]),p[-1:]])

def tube(b,p,r,n=12,cap=False):
    b.tube(mm*np.asarray(p),mm*np.asarray(r),n,cap)

def box(name,ct,sz,mat,be=.4,parent=None,rot=(0,0,0)):
    b=Bag()
    b.box((0,0,0),np.array(sz)*mm)
    o=b.done(mat,name=name)
    if be: bevel(o,be*mm,4)
    o.parent=parent
    o.rotation_euler=rot
    o.location=np.array(ct)*mm
    return o

def turn(name,pr,mat,org=(0,0,axis_z),smooth=4,n=112):
    b=Bag()
    b.lathe((prof(pr,smooth) if smooth else np.array(pr))*mm,(0,0,0),n)
    o=b.done(mat,True,name)
    o.rotation_euler[1]=pi/2
    o.location=np.array(org)*mm
    return o

def metal(name,lo,hi):
    m=M(name)
    n=m.noise(310.,d=4,dist=.45)
    c=m.ramp(n,(.28,lo),(.70,hi))
    return m.out(m.bsdf(c,m.add(.28,m.mul(.27,n)),m.bump(n,.14,.000075),.42,Metallic=.72))

if not flat:
    brass=metal('旧金 · worn inlay',(.112,.062,.024),(.49,.304,.13))
    dark=plain('乌漆',(.006,.004,.003),(.024,.015,.010),270,.34,.1,.00008)
    tea=wood('茶褐 · table',(.021,.012,.009),(.093,.051,.029),0,34,.39,.16)
    box('大案',(-15,0,-17),(1200,850,34),tea,2)
    # A hand-turned end. The mouldings, two fine brass lines and the flat end
    # are separate from the many turns of mounting paper visible around the pin.
    m=M('黄花梨 · end grain')
    x,y,z=m.xyz()
    r=m.mt('SQRT',m.add(m.mul(x,x),m.mul(y,y)))
    n=m.noise(78,(1.,1.,.19),5,dist=.55)
    p=m.noise(620,(1.,1.,.10),3,dist=.21)
    rings=m.mt('SINE',m.add(m.mul(r,2850),m.mul(n,27)))
    c=m.ramp(m.add(m.add(m.mul(.80,n),m.mul(.2,p)),m.mul(.042,rings)),
             (.285,(.027,.010,.006)),(.50,(.106,.040,.016)),(.72,(.252,.115,.048)))
    rose=m.out(m.bsdf(c,m.add(.209,m.mul(.25,p)),m.bump(m.add(p,m.mul(.38,rings)),.2,.000062),
                      .4,**{'Coat Weight':.22,'Coat Roughness':.26}))
    turn('轴头 · pearwood',[(0,-139.7),(5,-139.8),(9,-140.1),(11.8,-140.9),(13,-140.6),
         (14,-139.7),(14.55,-138.4),(14.6,-136.6),(14.1,-135.8),(14.1,-134.1),
         (13.45,-133.7),(13.45,-133.15),(13.7,-132.9),(13.3,-132.35),(11.8,-130.7),
         (10.5,-127.0),(10.35,-121.7),(11.2,-118.4),(12.5,-117.4),(13.15,-116.7),
         (13.28,-115.5),(12.7,-115.1),(12.7,-114.35),(13.7,-113.9),(14,-113.0),
         (13.85,-111.3),(13.1,-110.9),(9.8,-110.3),(9.55,-109.6),(9.55,-104.)],rose)
    for x0,r0,w0 in [(-135.18,14.18,.45),(-114.75,12.95,.66),(-111.94,13.98,.3)]:
        turn('嵌线',[(r0-.24,x0-w0),(r0,x0-w0*.55),(r0+.04,x0+w0*.6),(r0-.21,x0+w0)],brass)
    turn('轴心',[(0,-110.),(9.5,-110),(9.45,255),(0,255)],rose,smooth=0)
    # Simulate the edge of one spiral, not an array of identical white disks.
    m=M('托纸 · honeyed edges')
    n=m.noise(177,(.6,1.,1.),5,dist=.4)
    mount=m.out(m.bsdf(m.ramp(n,(.28,(.26,.189,.122)),(.70,(.63,.543,.414))),.66,m.bump(n,.27,.00014)))
    turn('画心',[(9.4,edge+.16),(25.18,edge+.16),(25.18,247),(9.4,247)],mount,smooth=0)
    t=np.linspace(0,tau*33,33*140)
    sr=9.6+(25.23-9.6)*(t/t[-1])
    off=edge+.04+.107*fb(t*.118,45,3)+.035*sin(t*1.3)
    q=np.array([-.235,-.19,-.115,.02,.17,.215,.235])[:,None]
    xf=off+np.array([.12,.025,-.018,-.036,-.026,.03,.12])[:,None]
    P=xyz(xf,(sr+q)*sin(t),axis_z+(sr+q)*cos(t))
    gridmesh(P*mm,mount,name='三十三层 · spiral')
    b=Bag()
    k0=sr+.225
    tube(b,xyz(off+.038,k0*sin(t),axis_z+k0*cos(t)),.068+.020*cos(t*1.63),5)
    b.done(plain('层缝',(.060,.036,.014),(.18,.096,.042),422,.84,.1,.0002),True,'纸缝')

    # A drawn silk damask. Long scrolling stems, pointed leaves with split veins,
    # double plum flowers and seed stitches, in physical coordinates on the cloth.
    def damask():
        R0=np.random.default_rng(412)
        w,h=2048,1152
        im=np.zeros((h,w,4),'f')
        im[:,:,3]=1
        def stroke(a,r,channel=0,power=1):
            a=np.asarray(a,float)
            f=np.broadcast_to(r,len(a))
            x=(a[:,0]+116)*w/281
            y=(a[:,1]+81)*h/162
            rr=f*w/281
            # Vectorised soft round-pen strokes
            D=int(np.ceil(np.max(rr)+.7))
            ox,oy=np.meshgrid(np.arange(-D,D+1),np.arange(-D,D+1))
            for i in range(0,len(a),150):
                sl=slice(i,i+150)
                ix=np.rint(x[sl,None]).astype(int)+ox.ravel()
                iy=np.rint(y[sl,None]).astype(int)+oy.ravel()
                strength=np.clip(rr[sl,None]+.62-np.hypot(ix-x[sl,None],iy-y[sl,None]),0,1)
                mask=(iy>=0)&(iy<h)&(ix>=0)&(ix<w)
                np.maximum.at(im[:,:,channel],(iy[mask],ix[mask]),strength[mask]*power)
        def leaf(a,th,L,W,k):
            ax=np.array([cos(th),sin(th)])
            ay=np.array([-ax[1],ax[0]])
            g=np.linspace(0,1,120)
            b=a+g[:,None]*ax*L+(k*g*(1-g))[:,None]*ay
            stroke(b,W*sin(pi*g)**.85,0,.85)
            stroke(b[5:95],.084,2)
            for i in (32,52,72):
                for sg in (-1,1):
                    stroke(np.linspace(b[i],b[i+16]+sg*.75*W*ay,15),.059,2,.72)
        def plum(a,th,L):
            for j in range(5):
                u=th+j*tau/5
                g=np.linspace(0,1,78)
                b=a+xyz(cos(u),sin(u))[None]*L*g[:,None]
                stroke(b,L*.322*(4*g*(1-g))**.5*(.5+g),1)
                stroke(b[6:48],.10,2,.9)
                stroke(b[36:37]+.24*np.array([-sin(u),cos(u)]),.18,2)
            stroke([a],L*.23,2)
            stroke([a],L*.14,0)
        # Uneven sprays follow the weft, with no tiled motif across the picture.
        for row in range(5):
            p=np.linspace(-119,171,2450)
            ph=R0.uniform(-3,3)
            v=(row-2)*34+8*sin(p*.066+ph)+2.6*sin(p*.12-ph)
            stroke(xyz(p,v),.166+.041*cos(p*.131))
            for j in range(35,2400,100):
                sg=1 if (j//100)%2 else -1
                b=np.array([p[j],v[j]])
                a=R0.uniform(.69,1.85)*sg+math.atan2(v[j+5]-v[j-5],p[j+5]-p[j-5])*.45
                d=np.array([cos(a),sin(a)])
                f=np.array([-d[1],d[0]])
                L=R0.uniform(7,13)
                g=np.linspace(0,1,115)
                b1=b+g[:,None]*L*d+(g*(1-g)*sg*8)[:,None]*f
                stroke(b1,.141-.068*g)
                leaf(b1[36],a+sg*.86,R0.uniform(4.5,8),R0.uniform(.63,1.24),sg*3.9)
                if R0.random()<.45:
                    plum(b1[-1],a,R0.uniform(2.7,4.6))
                    leaf(b1[70],a-sg*1.21,5.7,.9,-sg*3.)
                else:
                    leaf(b1[78],a-sg*.73,R0.uniform(6.,8.),1.33,sg*6.)
                    t=np.linspace(0.,tau*1.03,170)
                    b2=b1[-1]+2.1*sg*f+((2.1-.24*t)[:,None]*(sin(t)[:,None]*d-cos(t)[:,None]*sg*f))
                    stroke(b2,.155)
                    stroke(b2[-1:],.38)
        data=bpy.data.images.new('织花样 · plum and vine',width=w,height=h,alpha=True,float_buffer=False)
        data.colorspace_settings.name='Non-Color'
        data.pixels.foreach_set(im.ravel())
        data.update()
        return data

    draw=damask()
    def silk_mat(name,blue=False):
        m=M(name)
        x,y,z=m.xyz('UV')
        f=m.n('TexImage',{'Vector':m.co('UV')},extension='REPEAT')
        f.image=draw
        a,b,d=m.n('SeparateXYZ',{0:f.outputs[0]}).outputs
        jac=m.mul(m.mt('MAXIMUM',a,b),m.sub(1.,d))
        texture=m.noise(63,(1.,.62,1.),d=4,kind='UV',dist=.26)
        stain=m.noise(7,(1.3,1.,1.),d=5,kind='UV',dist=.68)
        weft=m.noise(720,(1,.028,1),d=2,kind='UV')
        warp=m.noise(510,(.03,1,1),d=2,kind='UV')
        yarn=m.add(weft,warp)
        tone=m.add(m.add(m.mul(stain,.51),m.mul(texture,.27)),m.mul(yarn,.11))
        if blue:
            c=m.ramp(tone,(.30,(.013,.034,.053)),(.65,(.070,.126,.158)))
            c=m.mix(m.mul(jac,.54),c,(.205,.273,.265))
        else:
            c=m.ramp(tone,(.30,(.368,.279,.175)),(.69,(.693,.580,.409)))
            c=m.mix(m.mul(jac,.51),c,m.mix(b,(.314,.231,.121),(.797,.696,.478)))
        h=m.add(m.add(m.mul(texture,.32),yarn),m.mul(jac,.8))
        return m.out(m.bsdf(c,m.sub(.53,m.mul(jac,.17)),m.bump(h,.36,.00009),.29,
                     **{'Sheen Weight':.18,'Sheen Roughness':.43,'Anisotropic':.28}))

    silk=silk_mat('月白缠枝 · figured silk')
    blue=silk_mat('靛青织锦 · old brocade',True)
    def wrapping(x0,x1,height,mat,name,fold=False):
        X=np.linspace(x0,x1,max(10,int((x1-x0)*.6)))[:,None]
        s0=-56.7+1.1*sin(.022*X)+.20*sin(.092*X)
        vv=np.linspace(0,1,361)
        D=s0+vv*(tau*rad+.2)
        H=height+.027*cos(.2*D+.065*X)+.026*sin(.36*X+.2*sin(.17*D))
        if fold:
            H=H+.26*(1-vv)+.27*np.exp(-(vv/.009)**2)-.10*np.exp(-((vv-.015)/.009)**2)
        X=X+.03*sin(D*.41)
        return gridmesh(polar(X,D,H)*mm,mat,xyz((X+116)/281,(D+81)/162),name=name)
    wrapping(edge,247,-.125,silk,'包首 · silk',True)
    wrapping(edge-.09,edge+7.45,.30,blue,'镶边 · indigo')
    for dx,dr,mat in [(-.12,.20,mount),(.34,.085,brass),(1.,.12,brass),(6.21,.097,brass),(6.88,.17,brass),(7.52,.16,dark),(8.35,.11,brass)]:
        b=Bag()
        tube(b,polar(edge+dx,np.linspace(-pi*rad,pi*rad,340),.34 if dx<7.7 else .095),dr,8)
        b.done(mat,True,'织边')


# ---------- The lock. Native Cycles curves with a per-point radius.
def curves(name,P,r,mat):
    P=np.array(P)
    data=bpy.data.hair_curves.new(name)
    data.add_curves([P.shape[1]]*P.shape[0])
    data.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(P*mm,'f').ravel())
    a=data.attributes.get('radius') or data.attributes.new('radius','FLOAT','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(np.broadcast_to(r,P.shape[:-1])*mm,'f').ravel())
    data.materials.append(mat)
    data.update_tag()
    return link(bpy.data.objects.new(name,data))

def strand_mat():
    m=M('青丝 · cuticle and cortex')
    inf=m.n('HairInfo')
    rnd=inf.outputs['Random']
    # Two lobes of different widths, shifted along the tangent.
    # Keep the dark red-brown transmitted component of natural black hair.
    base=m.ramp(rnd,(.0,(.003,.0022,.002)),(.63,(.0075,.005,.0046)),(1.,(.020,.011,.0076)))
    gloss=m.ramp(rnd,(0,(.018,.020,.022)),(.75,(.073,.078,.083)),(.955,(.16,.17,.185)),(1,(.247,.27,.283)))
    spec=m.n('BsdfHair',{'Color':gloss,'Offset':-.038,'RoughnessU':m.add(.088,m.mul(.13,rnd)),
                         'RoughnessV':.31},component='Reflection').outputs[0]
    low=m.n('BsdfHair',{'Color':base,'Offset':.043,'RoughnessU':.39,
                         'RoughnessV':.48},component='Transmission').outputs[0]
    dif=m.n('BsdfDiffuse',{'Color':base,'Roughness':.38}).outputs[0]
    return m.out(m.n('AddShader',{0:spec,1:m.mixsh(.35,dif,low)}).outputs[0])

black=strand_mat()
def center(x):
    # A slightly asymmetric S. At the thread the tangent is almost axial.
    return (tie_s-18.65*np.exp(-((x+92.)/31.)**2)+6.4*np.exp(-((x+46.)/23.)**2)
            +9.3*np.exp(-((x-44.)/27.)**2)-16.8*np.exp(-((x-105.)/26.)**2)
            -.769*np.exp(-(x/21.)**2))

def section(x):
    # Elliptical packing changes under pressure. Spread is mainly in the
    # tangent plane of the cloth. The lower envelope stays on its surface.
    ax=np.abs(x)
    gather=1.-np.exp(-(np.maximum(0.,ax-2.3)/16.8)**1.53)
    fan=ss(39.,98.,ax)
    pinch=np.exp(-((x-cord_x)/6.6)**2)
    w=1.95+gather*(2.3+.55*sin(.092*x+.35)+2.6*fan-.8*pinch)          # a lock, not a tail
    depth=2.82-gather*(.31+.24*sin(.118*x)+1.41*fan+.53*pinch)
    return w,depth,gather,fan,pinch

def lock():
    g=np.random.default_rng(19968)
    nh,ng=1700,84
    # Neighbouring fibres travel together for centimetres and separate near
    # the ends. Guide phases are held across both sides of the binding.
    idx=g.choice(ng,nh,p=g.dirichlet(1.48*np.ones(ng)))
    ph=g.uniform(0,tau,(ng,1))
    rr=g.random((ng,1))**.54
    a0=(rr*cos(ph))[idx]+g.normal(0,.092,(nh,1))
    b0=(rr*sin(ph))[idx]+g.normal(0,.085,(nh,1))
    scale=np.maximum(1,np.hypot(a0,b0)/.985)
    a0/=scale
    b0/=scale
    guide=lambda lo,hi:g.uniform(lo,hi,(ng,1))[idx]
    rand=lambda lo,hi:g.uniform(lo,hi,(nh,1))
    phi,psi,eta=guide(0,tau),guide(0,tau),rand(0,tau)
    side=g.normal(0,.08,(ng,1))[idx]
    L=guide(64,94)+g.normal(0,5.75,(nh,1))-8.5*a0-3.5*b0+3.*sin(3.1*a0+phi)
    L=np.minimum(L,92.)+9.*(1.-np.exp(-np.maximum(0.,L-92.)/9.))
    H=np.clip(guide(84,106)+g.normal(0,4.9,(nh,1))+3.*a0,59,119.)
    t=np.linspace(-1.,1.,125)[None]
    x=t*np.where(t<0,L,H)
    w,dep,free,fan,press=section(x)
    loose=free*(1-press*.88)
    ang=.39*sin(x*.051)+.165*sin(x*.095+.3)*free+loose*.214*sin(x*.067+phi)
    a=a0*cos(ang)-b0*sin(ang)
    b=b0*cos(ang)+a0*sin(ang)
    wave=sin(guide(.083,.175)*x+phi)
    wav2=sin(guide(.13,.235)*x+psi)
    q1=sin(rand(.127,.276)*x+eta)
    q2=sin(rand(.255,.48)*x+rand(0,tau))
    a=a+loose*(.139*wave+.078*wav2+.031*q1+.012*q2+fan*(side+.098*q1+.154*wav2))
    b=b+loose*(.187*wav2+.098*wave+.045*q2+.054*q1)
    f=np.maximum(1.,np.hypot(a,b)/(1.+loose*(.22+fan*.34)))
    s=center(x)+w*a/f
    h=.124+.927*np.exp(-(x/7.0)**2)+dep*(1+b/f)+loose*(.35+.37*sin(x*.093+phi))*(.8+.55*fan)
    h=np.maximum(h,.135+.060*(1+q2))
    P=polar(x,s,h)
    r=np.clip(g.normal(.044,.0075,(nh,1)),.03,.069)
    radius=r*(1-.86*ss(rand(.82,.956),1.,np.abs(t)))*(1+.035*q2)
    curves('一缕 · 4320 individual strands',P,radius,black)
if not flat:
    lock()

    def wisps():
        """Only the hairs that have escaped the cords take the little draught."""
        g=np.random.default_rng(398)
        n=84
        u=np.linspace(0,1,66)[None]
        random=lambda a,b:g.uniform(a,b,(n,1))
        side=np.where(np.arange(n)[:,None]<61,-1,1)
        split=np.where(side<0,cord_x-1.35,3.0)
        x=split+(side*random(77,102)-split)*u
        w,dep,free,fan,press=section(x)
        phi=random(.16,pi-.16)
        sway=random(0,tau)
        bigger=np.arange(n)[:,None]%13==0
        move=(sin(pi*u*.90)**1.35)*ss(0,.31,u)
        sign=np.where(np.cos(phi)<0,-1,1)
        sep=sign*random(.5,7.5)
        s=center(x)+w*cos(phi)+ss(.03,.84,u)*sep+move*random(1.,4.)*sin(u*6.1+sway)
        h=.13+.927*np.exp(-(x/7.0)**2)+dep*(1+sin(phi))+move*(random(.1,3.3)+bigger*random(3.,7.)+1.33*sin(sway+u*4.3))
        h=np.maximum(h,.17)
        h=h*(1-.60*ss(.71,1.,u))
        rad0=random(.039,.063)*(1-.90*ss(.79,1.,u))
        o=curves('风过 · lifted wisps',polar(x,s,h),rad0,black)
        def at(t):
            phase=sway+t*(1.31+.43*sin(sway))-u*2.65
            v=(.25+.87*bigger)*move
            A=s+v*(1.13*sin(phase)+.79*sin(t*2.-u*3))
            D=h+v*(1.17*cos(phase)+1.2*sin(t*1.63-u*2.+.35))
            X=x+.23*v*sin(phase*.88)
            p=polar(X,A,np.maximum(D,.135))
            o.data.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(p*mm,'f').ravel())
            o.data.update_tag()
        return at
    draught=wisps()

    # A few slack, full-length strands bow out beyond the silhouette between
    # the two ties. Both ends pass back inside the compressed section.
    def slack():
        g=np.random.default_rng(5187)
        q=np.linspace(0.,1.,51)[None,:]
        near=np.array([-1]*5+[1]*4)[:,None]
        x=(cord_x-.9)*(1-q)+1.1*q
        w,h,_,_,_=section(x)
        phase=g.uniform(0,tau,near.shape)
        bow=sin(pi*q**g.uniform(.82,1.28,near.shape))**1.24
        alt=.35+.5*g.random(near.shape)
        a0=near*w*(.80+.15*sin(phase))
        spread=near*(1.7+4.75*g.random(near.shape))*bow
        s=center(x)+a0+spread+1.01*bow*sin(phase+q*7.1)
        z=.14+.92*np.exp(-(x/7.)**2)+h*(1+alt*.5)+bow*(1.+1.1*sin(phase+q*5.0))
        r=g.uniform(.038,.053,near.shape)
        ob=curves('松丝 · held at both ties',polar(x,s,z),r,black)
        def drift(t):
            sway=bow*(.27*sin(phase+1.53*t-2*q)+.22*cos(t*2.1+.6))
            X=polar(x,s+sway,z+.9*sway)
            ob.data.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(X*mm,'f').ravel())
            ob.data.update_tag()
        return drift
    breathe=slack()


# ---------- Two different weights of Chinese red silk.
def rouge(name,lo,hi):
    m=M(name)
    dye=m.noise(456,d=4,dist=.22)
    grain=m.noise(5290,d=2)
    c=m.ramp(m.add(m.mul(.7,dye),m.mul(.30,grain)),(.29,lo),(.72,hi))
    return m.out(m.bsdf(c,.43,m.bump(grain,.26,.000061),.3,
                 **{'Sheen Weight':.18,'Sheen Tint':(.82,.245,.146),'Sheen Roughness':.38}))
ruby=rouge('苏木染 · vermilion',(.204,.006,.0065),(.544,.027,.016))
reed=rouge('茜草染 · red',(.238,.007,.005),(.67,.041,.018))
fibre=rouge('丝光',(.28,.011,.006),(.67,.058,.028))

def plied(name,P,r,pitch,mat,ends=False):
    """A rotation-minimising frame. The surface fibres turn about each ply,
    and all three plies turn together, also through the two bights."""
    p=np.asarray(P)
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    l=np.linspace(0,arc[-1],int(arc[-1]/(r*.182))+1)
    p=xyz(*(np.interp(l,arc,p[:,i]) for i in range(3)))
    tang=unit(np.gradient(p,axis=0))
    u=np.empty_like(p)
    u[0]=unit(np.cross(tang[0],[.36,.14,1.]))
    for j in range(1,len(p)):
        v=u[j-1]-np.dot(u[j-1],tang[j])*tang[j]
        u[j]=v/(np.linalg.norm(v)+1e-10)
    v=np.cross(tang,u)
    rad0=r*(1+.018*sin(l*3.4)+.009*sin(l*9.3+.8))
    if ends: rad0*=.66+.34*ss(0,6.25,np.minimum(l,l[-1]-l))
    def rot(a):
        return u*cos(a)[:,None]+v*sin(a)[:,None]
    b=Bag()
    tube(b,p,.74*rad0,12,ends)
    little=[]
    for j in range(3):
        phi=l*tau/pitch+j*tau/3+.067*sin(l*1.48)
        pc=p+(.426*rad0)[:,None]*rot(phi)
        tube(b,pc,rad0*.586,12,ends)
        for k in range(9):
            a=phi+tau*k/9-l*tau/(pitch*.59)+.16*sin(.8*l+j+k)
            hair=pc+rot(a)*(.59*rad0)[:,None]
            little.append(hair)
    b.done(mat,True,name)
    curves(name+' · individual filaments',little,.027*r,fibre)
    # Occasional short fibres, fixed into the yarn at both ends.
    f=[]
    for j in range(int(l[-1]*2.5)):
        a=rng.uniform(0,tau)
        i=rng.integers(0,len(l)-19)
        k=rng.integers(6,19)
        t=np.linspace(0,1,16)
        b0=l[i]+t*(l[i+k]-l[i])
        g=np.array([np.interp(b0,l,p[:,q]) for q in range(3)]).T
        d=u[i]*cos(a)+v[i]*sin(a)
        f.append(g+r*d*(.77+sin(t[:,None]*pi)*rng.uniform(.17,.57)))
    curves(name+' · nap',f,.011,fibre)

def winding():
    d=np.linspace(-83, -83+tau*rad,1201)
    q=d-center(cord_x)
    # Tangency to the compressed bundle and the two arcs of free span.
    rr=1.04
    H=rr+.14+np.interp(abs(q),[0,3.1,5.6,7.6,10,12.5,15,17.5],
                         [3.89,3.73,3.22,2.53,1.65,.74,.165,0])
    H=np.convolve(np.pad(H,12,'edge'),np.hanning(25)/12,'valid')
    x=cord_x+2.15*sin(q/rad)+.55*sin(2*q/rad)
    return polar(x,d,H)
if not flat: plied('束画绦',winding(),1.08,5.05,ruby)

def knot():
    # One continuous reef knot. Bend both interlocking bights around the
    # bundle in its own cylindrical frame. The middle coordinate is arc
    # length at the middle of the first layer, the third is lift off it.
    def around(v):
        x,t,d=v.T
        return xyz(x,(3.64+d)*sin(t/4.47),3.86+(3.35+d)*cos(t/4.47))
    A=around(path([(1.84,-4.35,.14),(1.83,-3.28,.88),(1.72,-2.27,1.90),
        (1.72,-1.72,1.97),(1.66,-.33,1.00),(1.65,.78,1.24),
        (1.46,1.53,1.79),(.72,1.91,1.96),(-.72,1.91,1.96),
        (-1.46,1.53,1.79),(-1.65,.78,1.24),(-1.66,-.33,1.00),
        (-1.72,-1.72,1.97),(-1.72,-2.27,1.9),(-1.83,-3.28,.88),
        (-1.86,-4.34,.12),(-1.86,-5.22,0)],9))
    th=np.linspace(-5.22,-tau*4.47*3+4.72,420)
    wraps=around(xyz(np.linspace(-1.86,.90,len(th)),th,0.))
    B=around(path([(.9,4.72,0),(.94,3.73,.14),(.83,2.95,.70),(.65,1.9,.99),
        (.63,1.05,1.16),(.93,.33,1.8),(1.68,-.08,2.09),(2.32,-.46,1.86),
        (2.71,-1.,1.30),(2.45,-1.56,.95),(1.68,-1.83,.88),(.64,-2.00,.99),
        (-.64,-2.00,.99),(-1.68,-1.83,.88),(-2.45,-1.56,.95),
        (-2.71,-1.,1.30),(-2.32,-.46,1.86),(-1.68,-.08,2.09),
        (-.93,.33,1.8),(-.63,1.05,1.16),(-.65,1.9,.99),(-.85,2.98,1.06),
        (-1.69,3.97,.84),(-2.83,4.61,.50)],9))
    front=path([(14.3,-14.8,.43),(13.1,-14.66,.47),(10.7,-13.1,.57),
        (9.0,-10.55,.66),(8.5,-8.,1.02),(7.6,-6.1,2.32),(6.15,-4.76,3.83),
        (4.42,-4.18,4.91),(2.89,-3.75,5.43),(2.04,-3.47,5.51),A[0],A[4]],9)[:-10]
    rear=path([B[-5],B[-1],(-4.2,4.17,4.63),(-6.5,5.16,3.19),(-8.0,6.1,1.44),
        (-9.58,7.5,.81),(-11.77,8.97,.74),(-14.37,9.51,.53),(-16.46,9.13,.45)],9)[10:]
    x,y,h=np.vstack([front,A[:-1],wraps,B[1:],rear]).T
    return polar(x,tie_s+y*rad/(rad+h),h)
tie=knot()
plied('同心 · interlocked red thread',tie,.496,2.18,reed,True)
# Cut ends are blunt and fray for the last millimetre.
f=[]
for tip in (tie[:10],tie[-1:-11:-1]):
    v=unit(tip[0]-tip[4])
    for j in range(42):
        d=unit(np.cross(v,rng.normal(size=3)))
        t=np.linspace(0,1,10)[:,None]
        f.append(tip[0]+t*v*rng.uniform(.12,1.07)+d*(rng.uniform(.02,.29)+.26*t*t))
curves('线头',f,np.linspace(.031,.008,10),reed)



def knot_angle():
    old=Quaternion((1,0,0),-16.5/25.5) @ Quaternion((0,0,1),-.303) @ Quaternion((1,0,0),.91) @ Quaternion((0,0,1),-.093)
    return old.slerp(Quaternion((0,0,1),-.17) @ Quaternion((1,0,0),.433) @ Quaternion((0,0,1),-.16),.56)

def cross(f):
    return (.16*f,-2.38+.015*f,9.04),1.26+.12*f*f+.036*f**4

def push():
    S.frame_set(63)
    angle0=cam.rotation_quaternion.copy()
    base=Vector(polar(0,tie_s))
    axis=Quaternion((1,0,0),-tie_s/rad)
    end=axis@knot_angle()
    print('turn to knot',math.degrees(end.rotation_difference(angle0).angle))
    # The old keys through 63 include both shutter samples at 62.
    c=cam.data
    start=cam.location*1000-angle0@Vector((0,0,c.dof.focus_distance*1000))
    origin=axis.inverted()@(start-base)
    w0=c.dof.focus_distance*36000/c.lens
    print('start',origin,w0)
    a0,l0=c.dof.aperture_fstop,c.lens
    for f in range(64,N+3):
        j=f-77
        if j<=-3:
            p=rail(f,[(62,origin.x-.83,origin.y,origin.z,w0+.54),
                      (63,*origin,w0),(66,-13.,-2.9,4.4,104.),
                      (69,-6.9,-2.6,6.9,59.),(72,-1.5,-2.44,8.5,16.),
                      (74,-.48,-2.425,9.04,5.256),(75,-.32,-2.41,9.04,2.316)])
            v,w=p[:3],p[3]
        else: v,w=cross(j)
        phase=rail(f,[(63,0.),(65,.064),(71,.45),(72,.515),(73,.58),(75,.876),(77,1.),(78,1.)])[0]
        a=angle0.slerp(end,phase)
        stop=a0+(174-a0)*e(108,5,w)**2
        lens=l0+(78-l0)*e(63,75,f)
        d=w*lens/36
        cam.location=(base+axis@Vector(v)+a@Vector((0,0,d)))*mm
        cam.rotation_quaternion=a
        c.lens=lens
        c.dof.focus_distance=d*mm
        c.dof.aperture_fstop=stop
        for ob,key in ((cam,'location'),(cam,'rotation_quaternion'),(c,'lens'),(c.dof,'focus_distance'),(c.dof,'aperture_fstop')):
            ob.keyframe_insert(key,frame=f)
    c.clip_start=.00023

if not flat:
    # ---------- Fitted brocade case, open behind the roll.
    def empty(name,loc,parent=None,rot=(0,0,0)):
        o=link(bpy.data.objects.new(name,None))
        o.parent=parent
        o.location=np.array(loc)*mm
        o.rotation_euler=rot
        return o
    case=empty('画匣',(-8,74.,0.),rot=(0,0,-.118))
    lid=empty('开盖',(0,32,26),case,(-1.82,0,0))
    linen=plain('旧内衬',(.126,.123,.098),(.329,.299,.232),113,.8,.28,.0003,
                **{'Sheen Weight':.16})
    welt=plain('靛色包边',(.012,.028,.040),(.037,.066,.075),210,.62,.29,.00024)
    def panel(ct,sz,mat=blue,be=.75,parent=case):
        o=box('锦匣',ct,sz,mat,be,parent)
        if mat==blue:
            me=o.data
            uv=me.uv_layers.new()
            for p in me.polygons:
                a=int(np.argmax(np.abs(p.normal)))
                i,j=[v for v in range(3) if v!=a]
                for k in p.loop_indices:
                    q=me.vertices[me.loops[k].vertex_index].co
                    uv.data[k].uv=((q[i]*1000+ct[i]+112)/204.,(q[j]*1000+ct[j]+65.)/119.)
        return o
    panel((0,0,3),(233,67,6))
    panel((0,0,6.4),(226,61,4.8),linen,1.8)
    for sg in (-1,1):
        panel((0,sg*31.25,15),(234,4.8,23))
        panel((sg*114.45,0,15),(5.1,59,23))
        panel((0,sg*28.56,16.4),(224,.82,17),linen,.38)
        for high in (3.16,24.64):
            panel((0,sg*33.68,high),(233.9,.72,.92),welt,.32)
        panel((0,sg*33.66,22.95),(233.9,.47,.29),brass,.14)
    panel((0,-32.,3.3),(234,67,6.6),blue,.93,lid)
    panel((0,-32.,-.78),(221,54,2.2),linen,.90,lid)
    for sg in (-1,1):
        panel((sg*111.4,-32.,-.66),(1.2,56,1.4),brass,.48,lid)
        panel((0,-32.+sg*28.25,-.65),(222,1.,1.42),welt,.42,lid)
        panel((sg*77.,-1.,.1),(24,2.8,3),brass,.66,lid)
    # Old round brass clasp with its little hinged pull hanging free.
    for rx,rz,ry,mat in [(9.6,8.8,-34.,brass),(7.3,6.6,-34.36,dark),(6.92,6.25,-34.71,brass)]:
        b=Bag()
        b.lathe(np.array([(0,0),(rx-.7,0),(rx,-.24),(rx-.6,-.5),(0,-.5)])*mm,
                (0,0,0),48,(1,rz/rx))
        o=b.done(mat,True,'铜扣')
        o.parent=case
        o.location=np.array([-27,ry,16.0])*mm
        o.rotation_euler[0]=-pi/2
    b=Bag()
    a=np.linspace(0,tau,48)
    tube(b,xyz(-27+3.85*sin(a),-36.07-.58*cos(a),13.75+4.7*cos(a)),.63,10)
    b=b.done(brass,True,'环')
    b.parent=case
    panel((-27,-35.65,18.5),(5,2.1,2.7),brass,.78)
    # Foreground brush: black lacquer, a rattan ferrule and an ink-dark point.
    bamboo=wood('竹笔管',(.068,.023,.007),(.268,.139,.045),2,158,.34,.16)
    ink=plain('墨痕',(.004,.003,.003),(.038,.025,.015),470,.54,.12,.00023)
    def brush():
        holder=empty('笔',(-74,-57,5.66),rot=(0,0,-.158))
        def part(pr,mat):
            o=turn('笔',pr,mat,(0,0,0),3,48)
            o.parent=holder
        part([(0,-215),(4.88,-214),(5.48,-162),(5.42,15),(5.45,30),(4.3,33),(0,33)],bamboo)
        part([(5.5,4),(5.75,4.6),(5.69,6.5),(5.59,20),(5.05,30),(4.95,34),(4.,35)],dark)
        for x in [6.6,8.,26.,27.4]:
            k=5.77 if x<10 else 5.33
            part([(k-.16,x-.28),(k,x),(k-.16,x+.27)],brass)
        part([(4.83,34),(5.,36),(4.8,41),(3.82,47),(2.,56),(.82,61),(.02,66)],ink)
    brush()

    # ---------- The window. A wide fill, warm glancing return off the wood,
    # and a narrow travelling rectangle, with actual penumbrae and strand shadows.
    world((.066,.109,.17),(.098,.149,.211),.55)
    def area(name,p,q,power,c,w,h,spread=165,tilt=0):
        lamp=light('AREA',np.array(p)*mm,np.array(q)*mm,power,c,w*mm,name,shape='RECTANGLE',
                   size_y=h*mm,spread=math.radians(spread))
        lamp.rotation_euler.rotate_axis('Z',tilt)
        return lamp
    sky=area('天光',(-90,-112,261),(-28,0,20),.237,(.501,.735,1.),340,208)
    warm=area('灯回',(-211,-40,116),(-69,-18,38),.067,(1.,.595,.366),81,113)
    back=area('窗纱',(18,143,177),(-18,0,31),.245,(.38,.665,1.),240,77)
    moon=area('隙月',(-32,58,242),(-60,-18,48),.037,(.56,.826,1.),14,125,14,.034)
    glint=area('发丝冷光',(21,-96,144),(-14,-19,50),.00253,(.63,.86,1.),8,62,12,-.134)
    glint.visible_diffuse=False
    moon_dx=.028
    def stripe(t):
        u=t/((ORIGINAL-1)/FPS)
        return -78.5+84*(.36*u+.64*e(0,1.073,u))+1.8*sin(2.26*t+.3)

    # Tiny lit flakes in the slit. No grey fog volume between lens and black silk.
    dust=M('月尘')
    x,y,z=dust.xyz('World')
    dx=dust.sub(dust.sub(x,dust.val('slit')),dust.mul(.1443,dust.sub(z,.048)))
    dy=dust.sub(dust.add(y,.018),dust.mul(.392,dust.sub(z,.048)))
    dist=dust.mt('ABSOLUTE',dust.sub(dx,dust.mul(.30,dy)))
    rate=dust.mul(dust.step(dist,.003,.041,1.,0.),dust.n('ObjectInfo').outputs['Random'])
    # Both faces contribute. Outside the light there is no opaque black fleck.
    power=dust.mul(1.86,rate)
    speck=dust.n('Emission',{0:(.862,.94,1.),1:power}).outputs[0]
    clear=dust.n('BsdfTransparent').outputs[0]
    dustmat=dust.out(dust.n('AddShader',{0:clear,1:speck}).outputs[0])
    dustmat.cycles.emission_sampling='NONE'
    b=Bag()
    b.lathe([(0,-.78),(.72,-.5),(1.,0),(.65,.48),(0,.83)],(0,0,0),7)
    base=b.done(dustmat,True,'dust seed')
    base.hide_render=True
    particles=[]
    for i in range(302):
        o=link(bpy.data.objects.new('浮尘',base.data))
        o.visible_shadow=o.visible_glossy=o.visible_diffuse=False
        r0=rng.uniform(.055,.141)*(.62+rng.random()**2)
        o.scale=mm*r0,mm*r0,mm*r0
        o.rotation_euler=rng.uniform(0,5,3)
        particles.append(o)
    g0=rng.uniform((-149,-83,37),(71,66,116),(len(particles),3))
    g0[-60:]=rng.uniform((-137,-29,47),(60,18,78),(60,3))
    g1=rng.uniform((1.,-.88,-3.8),(5.5,.92,-1.),g0.shape)
    g2=rng.uniform(0,tau,g0.shape)
    g3=rng.uniform(.5,1.46,g0.shape)

    # ---------- Slide from the scattered tips to the two crossings. Focus follows
    # the actual offset along the optical axis, not distance to the scroll axis.
    def mark(t,x,y,z,reach,az,el,lens,focus_x,fstop):
        A,B=np.radians([az,el])
        T=np.array([x,y,z])
        direction=np.array([-sin(A)*cos(B),-cos(A)*cos(B),sin(B)])
        E=T+direction*reach
        _,dp,*_=section(focus_x)
        F=polar(focus_x,center(focus_x),dp*1.83+.55+2.95*e(-15.,0.,focus_x))
        return (t,*(E*mm),*(T*mm),lens,np.dot(E-F,direction)*mm,fstop)
    K=[
        mark(-.3,-78,-11.,39.,344,26,31.,68,-85,6.8),
        mark(.74,-58,-12.6,41.,320,23.8,33.2,70,-65,6.8),
        mark(1.88,-32,-14.1,41.,287,20.0,36.2,73,-38,7.1),
        mark(2.84,-13,-14.,43.5,257,16.6,38.7,76,-11,7.5),
        mark(3.96,1.5,-14.,45.,230,13.,41.,80,.0,8.5)]
    cam=camera(K,ORIGINAL,sm=.26,shutter=.37,roll=lambda t:math.radians(-3.9-.54*t))
    cam.data.dof.aperture_blades=9
    push()
    S.cycles.diffuse_bounces=1
    S.cycles.glossy_bounces=2
    S.cycles.transmission_bounces=2
    def setup(f):
        time0=time.perf_counter()
        t=f/FPS
        draught(t)
        breathe(t)
        sl=stripe(t)*mm
        moon.location=(sl+moon_dx,.058,.242)
        glint.location=(sl+.031+.007*sin(t*1.35+.3),-.096,.144)
        # As the travelling shaft leaves the silk the broad window return
        # softens the last cold reflection on the front bight.
        q=e(72.,77.,f)
        glint.location.x+=.032*q
        moon.data.spread=math.radians(14+17*q)
        warm.data.energy=.067+.152*q
        sky.data.energy=.237+.18*q
        V_(dustmat,'slit').default_value=sl
        pos=g0+g1*t+np.sin(g3*t+g2)*np.array([1.75,1.12,1.5])
        for o,v in zip(particles,pos*mm):
            o.location=v
        print('setup',f,'%.4fs'%(time.perf_counter()-time0),flush=True)

    if __name__=='__main__':
        print('geometry',sum(len(m.vertices) for m in bpy.data.meshes),'mesh vertices,',
              sum(len(d.points) for d in bpy.data.hair_curves),'curve keys',flush=True)
        run(setup,expo=.88,glare=.155,bounces=3,clamp=2.2)

