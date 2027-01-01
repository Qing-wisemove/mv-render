"""雪飞白 · 02:31.2—02:39.2 · 192 frames.
blender -b -t 3 -P c36.py -- out 480 8 0:192 CPU
No cached simulation. Painting coordinates follow the warp through every fold.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read())
from math import sin,cos,pi,radians
OUT=os.path.abspath(OUT)
N=192
S.render.fps=24
S.frame_start,S.frame_end=0,191
S.cycles.caustics_reflective=False
S.cycles.caustics_refractive=False
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=1
S.cycles.use_light_tree=True
t0=time.perf_counter()
def image_field(name,rgb):
    h,w=rgb.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,alpha=True,float_buffer=True)
    a=np.ones((h,w,4),'f')
    a[:,:,:3]=rgb
    im.pixels.foreach_set(a.ravel())
    im.update()
    return im

def banks():
    # A loaded tuft breaks into finer dry hairs along the S of the causeway.
    # Pigment is defined in the silk, not in the camera. x,y measured from
    # the lower left. One off-centre lamp, a scant reflection and distant hills.
    r=np.random.default_rng(341)
    w,h=2200,1560
    x=np.linspace(0,1,w,dtype='f')[None,:]
    y=np.linspace(0,1,h,dtype='f')[:,None]
    rand=lambda:r.random((h,w),dtype='f')
    def fleck(n,m):
        a=r.uniform(-1,1,(m+1,n+1)).astype('f')
        u=x*n; v=y*m
        i=np.minimum(n-1,u.astype('i')); j=np.minimum(m-1,v.astype('i'))
        s=u-i; t=v-j
        return ((1-t)*(a[j,i]*(1-s)+a[j,i+1]*s)+t*(a[j+1,i]*(1-s)+a[j+1,i+1]*s)).astype('f')
    tooth=fleck(246,327)*.45+fleck(612,712)*.28+.48*(rand()-.5)
    wash=fleck(14,14)+.54*fleck(43,34)+.34*fleck(122,65)+tooth*.4
    rgb=np.empty((h,w,3),'f')
    rgb[:]=(.037,.078,.117)
    def ink(a,col):
        f=np.clip(a,0,1).astype('f')
        for k,c in enumerate(col):rgb[:,:,k]+=f*(c-rgb[:,:,k])
    ink(ss(.28,.86,y+.055*wash),(.245,.309,.335))
    for i,(z,a,c) in enumerate([(.753,.083,(.106,.18,.218)),(.706,.064,(.052,.115,.167)),(.66,.042,(.024,.066,.093))]):
        horizon=z+a*fb(x*4+i,89+i,8,.49)+.003*wash
        ink(ss(.004,-.003,y-horizon)*ss(.55,z,y+.056*wash),c)
        ink(ss(.008,0,abs(y-horizon))*(.27+.28*wash),(.45,.53,.56))
    ink(ss(.65,.59,y)*ss(.0,.75,.2+fleck(39,518))*.35,(.113,.194,.243))
    # Far shore curves back in the mist.
    spl=prof([(.02,.135),(.17,.28),(.30,.329),(.54,.417),(.673,.508),(.63,.558),(.39,.605),(.175,.638),(-.08,.669)],80)
    u=np.interp(y,spl[:,1],spl[:,0]).astype('f')
    thickness=(.18-.118*ss(.22,.57,y))*(1-.60*ss(.5,.66,y))*(1+wash*.046)
    v=(x-u)/thickness
    edge=v+.055*wash+.052*tooth
    ink(ss(.60,.42,abs(edge))*ss(.677,.575,y),(.008,.018,.021))
    ink(ss(.52,.42,abs(edge+.095))*ss(.665,.55,y)*.76,(.11,.134,.135))
    # Drier far side, then the broader near stroke with untouched silk lines.
    for a,width,power in [(-.35,.155,.84),(.28,.31,1.)]:
        d=(v-a)/width
        fibre=(d+.024*wash+.015*tooth+.044*np.sin(41*y+v*5))
        grain=np.interp((fibre*103+1300)%2600,np.arange(2601),r.random(2601)).astype('f')
        broken=ss(.17,.68,grain+tooth*.47+.13*wash)
        dry=ss(1.64,.11,abs(fibre))**.86*(.16+broken*.97)
        f=np.maximum(dry,ss(.93,.26,abs(fibre))*(.73+.30*wash+.28*tooth))
        ink(f*power*ss(.651,.522,y+.015*wash)*ss(.08,.245,y),(.81,.86,.87))
    rgb*=np.maximum(.53,1+.10*wash+.14*tooth)[:,:,None]
    # Low, broken shadow between snow ridges. Keep the blue in the trough
    # as the two banks resolve into dry traces of the same loaded brush.
    shadow=np.exp(-((x-.565)/.022)**2-((y-.409-1.1*(x-.565))/.015)**2)
    ink(.72*shadow*(.9+.22*tooth),(.065,.127,.226))
    # A broken lamp trail on the lake.
    ink(np.exp(-((x-.601+.014*fleck(3,144))/.009)**2)*ss(.27,.44,y)*ss(.44,.413,y)*ss(.15,.69,fleck(3,314)),(.82,.34,.09))
    def pen(x1,y1,x2,y2,radius,c):
        dx=x2-x1;dy=y2-y1
        u=np.clip(((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy),0,1)
        ink(ss(1.2,.56,np.hypot(x-x1-dx*u,y-y1-dy*u)/radius+.25*tooth),c)
    black=(.004,.009,.01)
    pen(.632,.471,.633,.619,.0029,black)
    pen(.641,.607,.583,.61,.0022,black)
    pen(.633,.579,.609,.607,.0018,black)
    pen(.599,.611,.599,.548,.0012,black)
    radius=np.hypot(x-.599,(y-.569)*.72)
    ink(np.exp(-radius**2/.00072)*.53,(1.,.29,.053))
    pen(.592,.583,.606,.583,.0019,black)
    pen(.592,.555,.606,.555,.0021,black)
    ink(ss(.011,.009,radius+.0007*wash),(2.5,.91,.17))
    ink(ss(.0072,.002,radius),(3.5,1.58,.43))
    # Dots from the tip, with water breaking through beneath the pines.
    # Keep the far shore quiet until the camera has passed the light.
    def dab(px,py,rx,ry,colour,alpha):
        i,j=int(px*w),int(py*h)
        l,r0=max(0,i-int(rx)-1),min(w,i+int(rx)+2)
        a,b=max(0,j-int(ry)-1),min(h,j+int(ry)+2)
        if l>=r0 or a>=b:return
        patch=rgb[a:b,l:r0]
        ds=((np.arange(l,r0)-px*w)/rx)**2+((np.arange(a,b)[:,None]-py*h)/ry)**2
        f=np.clip(1.4-ds+tooth[a:b,l:r0]*.7,0,1)*alpha
        patch+=(colour-patch)*f[:,:,None]
    for depth,z0,x0,L,ct in ((0,.634,.143,.267,37),(1,.588,.042,.226,22)):
        charcoal=np.array((.013,.033,.044))*(1.48-.55*depth)
        for _ in range(156):
            q=r.random()
            X=x0+q*L
            Y=z0+.052*(1-q)+.003*r.normal()
            dab(X,Y,r.uniform(6,65),r.uniform(.6,5),charcoal,r.uniform(.13,.50))
        for q in sorted(r.random(ct)):
            X=x0+q*L
            Y=z0+.052*(1-q)
            H=(.018+.081*(1-q))*r.uniform(.35,1.35)
            lean=r.normal()*.014
            for t in np.arange(.02,1.02,.052):
                xc=X+t*lean+.001*sin(7*t)
                yc=Y+t*H
                dab(xc,yc,1.43-t,2.1,charcoal,.62)
                if t<.29:continue
                for sg in (-1,1):
                    D=(1.1-t)*H*r.uniform(.08,.32)
                    dab(xc+sg*D*.48,yc-.22*D,D*w*.58+1,2.+H*22,charcoal,r.uniform(.3,.68))
                    if r.random()<.38:dab(xc+sg*D*.51,yc-.16*D+.0017,D*w*.49+1,1.13,(.60,.73,.81),.73)
            dab(X,Y-.002,11,1.4,(.53,.68,.76),.64)
    for _ in range(190):
        X=r.uniform(.06,.39)
        Y=.564+(.34-X)*.15-r.exponential(.043)
        dab(X,Y,r.uniform(1,32),r.uniform(.5,1.6),(.15,.236,.278),r.uniform(.10,.52))
    # Rice-white mineral scattered in the washes.
    ink(ss(.9991,1.,rand())*ss(.12,.53,y),(.86,.9,.94))
    return image_field('千山 · 霁雪干笔',rgb)

BANK=banks()

def painted(k,trans=.08):
    m=M('故纸 · '+k)
    u,v,_=m.xyz('UV')
    vec=lambda x,y:m.n('CombineXYZ',{0:x,1:y}).outputs[0]
    noise=lambda freq,stretch:m.noise(freq,stretch,2,'UV')
    slub=noise(170,(1,.046,1))
    cross=noise(277,(.038,1,1))
    stain=noise(9,(1,1,1))
    def strand(p,hz,n):return m.mt('SINE',m.add(m.mul(p,hz),m.mul(n,4.)))
    a,b=strand(u,10940,stain),strand(v,8150,slub)
    yarn=m.add(m.mul(m.mt('MAXIMUM',a,b),.45),m.mul(m.add(slub,cross),.74))
    if k=='雪堤':
        sampler=m.n('TexImage',{0:m.co('UV')},image=BANK,extension='EXTEND')
        base=sampler.outputs[0]
    elif k=='空':base=(.42,.36,.245)
    else:
        path={'雪':'mo36/winter.png','雨':'hua/hua.png','背':'hua/hua_mo.png','残':'hua/hua_xi.png','茶':'mo36/tea.png','试':'hua/di.png'}[k]
        # No two reserves close in the same way. The brush lifts earlier
        # on the rain study and wanders off to the side on the reverse.
        dy=m.sub(v,.272)
        mask=m.mul(m.step(m.mt('ABSOLUTE',m.sub(u,.5)),.023,.095,1,0),m.step(m.mt('ABSOLUTE',dy),.026,.078,1,0))
        drift=m.add(m.mul(dy,{'雨':.57,'雪':-.68,'背':.52}.get(k,0)),m.mul(m.sub(stain,.5),.108))
        uu=m.add(u,m.mul(mask,drift)) if k in ('雨','雪','背') else u
        if k=='背':uu=m.sub(1,uu)
        base=m.img(path,vec(uu,v),ext='EXTEND').outputs[0]
        if k=='背':
            base=m.mix(.16,base,(.415,.47,.50))
            base=m.mix(1.,base,(.52,.825,1.32),'MULTIPLY')
        if k=='茶':
            # Dried secondary drops at the broken side of the old cup mark.
            base=m.mix(1.,base,(.50,.71,.97),'MULTIPLY')
            for px,py,r in ((.424,.774,.010),(.397,.765,.0043),(.361,.751,.003),(.339,.747,.0067)):
                dx=m.sub(u,px);dy=m.mul(m.sub(v,py),1.66)
                radius=m.add(m.mt('SQRT',m.add(m.mul(dx,dx),m.mul(dy,dy))),m.mul(m.sub(cross,.5),.002))
                rim=m.mul(m.step(radius,.35*r,.94*r,.32,.72),m.step(radius,.93*r,1.18*r,1,0))
                base=m.mix(rim,base,(.038,.014,.006))
        if k in ('雨','残'):
            streak=m.n('TexNoise',{'Vector':vec(m.add(m.mul(u,446),m.mul(v,-95)),m.mul(v,24)),'Scale':1.,'Detail':1.}).outputs[0]
            base=m.mix(m.mul(m.step(streak,.569,.82),.74),base,(.59,.69,.70))
        if k=='残':
            empty=m.step(m.add(m.mul(u,.83),m.mul(stain,.48)),.38,.64)
            base=m.mix(empty,base,(.60,.495,.34))
    warp=m.add(m.add(.388,m.mul(yarn,.405)),m.mul(stain,.395))
    value=m.n('CombineColor',{0:warp,1:warp,2:warp}).outputs[0]
    c=m.mix(1.,base,value,'MULTIPLY')
    bump=m.bump(yarn,.27,.000105)
    sh=m.bsdf(c,.57,bump,.18,**{'Sheen Weight':.14,'Sheen Roughness':.53})
    if k not in ('茶','空'):
        sh=m.mixsh(.53,sh,m.n('BsdfTranslucent',{0:c}).outputs[0])
        if trans:sh=m.mixsh(trans,sh,m.n('BsdfTransparent',{0:(.89,.91,.96)}).outputs[0])
    return m.out(sh)

def line(name,P,r,mat):
    b=Bag();b.tube(P,r,7,True)
    return b.done(mat,True,name)
wooden=wood('晾杆 · 旧竹',(.027,.012,.005),(.166,.093,.043),0,19.)
hem=plain('生丝',(.32,.258,.156),(.60,.51,.34),190.)
def hanging(k,cx,cy,low,w,h,lean,phase,trans=.08,sway=0.,clip=1.):
    # v=0 is the lower selvage. Integrate tangents up from a fixed
    # pin line so that the breeze cannot stretch the fabric.
    u,v=np.meshgrid(np.linspace(0,1,105),np.linspace(0,1,110),indexing='ij')
    x=(u-.5)*w
    x+=.00048*fb(v*19,phase,4)*(2*u-1)**12
    crease=.007*np.sin(9*u+phase)+.0028*np.sin(31*u+2*phase)+.0013*np.cos(53*u+phase)
    t=1-v
    def shape(amount):
        base=.04*np.cos(phase+9*u+2*v)+.018*np.cos(phase+36*u+6*v)
        ang=base+sway*amount*(.2+.8*t**2)*(.80+.20*np.cos(5*u+1.5*t))
        dy=-np.sin(ang)
        dz=np.cos(ang)
        def integral(a):
            vals=np.cumsum((a[:,1:]+a[:,:-1])[:,::-1]*.5*h/(u.shape[1]-1),axis=1)
            return np.column_stack((vals[:,::-1],np.zeros(len(u))))
        z=low+h-integral(dz)+.0011*fb(u*17,phase+7)*t**13
        y=cy+lean*x+crease*t**.72+integral(dy)
        return np.stack([cx+x,y,z],-1)
    a=shape(0)
    uv=np.stack((u,v*clip),-1)
    ob=gridmesh(a,painted(k,trans),uv,name='悬 · '+k)
    if sway:
        ob.shape_key_add(name='垂')
        key=ob.shape_key_add(name='过隙风')
        key.data.foreach_set('co',shape(1).astype('f').ravel())
        for f in range(-2,195,2):
            sec=f/24
            key.value=.09+.08*sin(3.1*sec+phase)+.79*math.exp(-((sec-(3.88 if k=='背' else 3.33))/.71)**2)
            key.keyframe_insert('value',frame=f)
    if k in ('雨','背','雪堤','雪'):
        def fringe(p):
            rng=np.random.default_rng(phase+36)
            bag=Bag()
            for side in (0,-1):
                sel=p[side,:,:].copy()
                for a in range(2):
                    sel[:,0]+=(1 if side else -1)*.00018
                    bag.tube(sel,.000138,5)
            for a in range(3):
                sel=p[:,0,:].copy()
                sel[:,2]-=.00014*a
                bag.tube(sel,.000129,5)
            for ix in rng.choice(np.arange(2,len(p)-2),size=40,replace=False):
                reach=.0007+rng.exponential(.001)
                bias=rng.uniform(-.55,.55)
                u=np.linspace(0.,1.,5)
                tip=p[ix,0]+reach*np.stack((bias*u**2,.15*u,-u),-1)
                bag.tube(tip,.000069,4)
            return bag
        rim=fringe(a).done(hem,True,'经丝 · '+k)
        if sway:
            rim.shape_key_add(name='垂')
            rk=rim.shape_key_add(name='过隙风')
            rk.data.foreach_set('co',np.concatenate(fringe(shape(1)).V).astype('f').ravel())
            for f in range(-2,195,2):
                sec=f/24
                rk.value=.09+.08*sin(3.1*sec+phase)+.79*math.exp(-((sec-(3.88 if k=='背' else 3.33))/.71)**2)
                rk.keyframe_insert('value',frame=f)
    # The clamp is at the very top. Both ends of each rod sit in rope slings.
    for side in [-1,1]:
        xx=side*(w*.5+.021)
        line('吊索',[(cx+xx,cy+lean*xx,low+h),(cx+xx,cy+lean*xx,1.86)],.0017,hem)
    line('竹夹',[(cx+a,cy+lean*a,low+h) for a in np.linspace(-w/2-.031,w/2+.031,8)],.0076,wooden)
    return ob
hanging('雪堤',1.675,.055,.354,.69,.49,.045,14,.018)
hanging('雪',1.201,.235,.221,.492,.82,.16,7,.078,.108)
hanging('雨',.957,.096,.142,.387,.645,-.145,4,.195,.47)
hanging('背',.722,-.066,.124,.326,.544,-.31,9,.235,.81)
hanging('残',.622,.192,.031,.447,.746,.3,17,.09,.12)
hanging('试',1.155,.357,.22,1.37,.77,.025,11,.04)

# Shared between the last pull across the drafts and the edge of the plum study.
# The selvage stands up along an old diagonal crease. Its flat part is weighted.
def last_leaf():
    u,v=np.meshgrid(np.linspace(0,1,148),np.linspace(0,1,95),indexing='ij')
    x=.247+u*.285+.023*(v-.5)+.00055*fb(v*23,891)
    y=-.247+.263*v+.018*u+.00035*fb(u*23,11)
    fold=np.clip(1.-u*1.88-.57*(1.-v),0,1)
    z=.0075+.096*fold**2+.00082*np.sin(48*x+23*y)+.00048*np.sin(81*x+4*y)
    m=M('稿角 · 素绫夹边')
    U,V,_=m.xyz('UV')
    h=m.noise(17,(2,1,1),5,'UV')
    w=m.noise(239,(1,.025,1),2,'UV')
    b=m.noise(297,(.032,1,1),2,'UV')
    def t(p,q):return m.mt('SINE',m.add(m.mul(p,q),m.mul(h,2.6)))
    fibre=m.add(m.mul(m.mt('MAXIMUM',t(U,6148),t(V,5321)),.36),m.mul(.82,m.add(w,b)))
    pearl=m.add(m.mul(h,.63),m.mul(.23,fibre))
    c=m.ramp(pearl,(.29,(.239,.227,.186)),(.56,(.415,.396,.325)),(.84,(.617,.594,.532)))
    # The two hairlines are pigment on the silk, not screen graphics.
    for pos,width in ((.087,.0031),(.099,.0013)):
        c=m.mix(m.step(m.mt('ABSOLUTE',m.sub(U,pos)),width*.45,width*1.4,.74,0),c,(.11,.069,.037))
    pigment=m.img('hua/di.png',m.n('CombineXYZ',{0:m.mul(U,.35),1:m.add(.49,m.mul(V,.42))}).outputs[0],ext='EXTEND').outputs[0]
    fade=m.step(m.add(U,m.mul(m.sub(h,.5),.75)),.15,.56)
    c=m.mix(fade,c,pigment)
    norm=m.bump(fibre,.26,.000091)
    diff=m.bsdf(c,.64,norm,.15,**{'Sheen Weight':.12})
    # Approximate broad skylight in the tightly folded corner, shared by both sets.
    ambient=m.n('Emission',{0:m.mix(1.,c,(.34,.425,.575),'MULTIPLY'),1:1.}).outputs[0]
    mat=m.out(m.mixsh(m.step(U,.12,.51,.92,.18),diff,ambient))
    mat.cycles.emission_sampling='NONE'
    P=np.stack([x,y,z],-1)
    o=gridmesh(P,mat,np.stack([u,v],-1),name='废稿 · 翘角')
    b=Bag()
    for i in range(4):
        q=P[0].copy();q[:,0]-=.000105*i
        b.tube(q,.000105,5)
    r=b.done(mat,True,'散丝')
    for a in (o,r):a.visible_shadow=False
    return o,r

# Thin staggered sheets laid below the hanging studies.
def laid(k,x,y,w,h,z,ang=0):
    u,v=np.meshgrid(np.linspace(0,1,88),np.linspace(0,1,117),indexing='ij')
    U,V=w*(u-.5),h*(v-.5)
    X=x+cos(ang)*U-sin(ang)*V+.0005*fb(v*21,84)
    Y=y+cos(ang)*V+sin(ang)*U+.0006*fb(u*26,43)
    Z=z+.00032*np.sin(33*u+9*v)+.00034*np.sin(28*v-15*u)+.00031*(2*u-1)**18*(.5+.5*np.sin(16*v+5*u))
    return gridmesh(np.stack([X,Y,Z],-1),painted(k,0),np.stack([u,v],-1),name='案 · '+k)
laid('试',.982,-.142,.897,.49,.001,.052)
laid('残',.874,-.136,.512,.76,.00255,-.234)
laid('茶',.643,-.267,.38,.633,.00415,.105)
corner=last_leaf()
B=Bag()
for i in range(6):B.box((1.,-.69+i*.238,-.034), (3.,.2374,.068))
bevel(B.done(wooden,False,'案'),.0014,2)
# Lamp side, blue silk window side. Unmoving lights, moving material.
B=Bag()
for i in range(12):B.box((-.35+.214*i,.656,.8),(.018,.032,1.62))
for i in range(5):B.box((.9,.656,i*.341),(2.75,.032,.016))
B.done(wooden,False,'隔扇')
world((.046,.083,.132),(.13,.21,.33),.24)
light('AREA',(1.69,-.48,1.18),(1.49,.04,.53),18,(.54,.741,1.),.72,'雪窗')
light('AREA',(.84,.54,.56),(.88,-.12,.32),16,(.49,.715,1.),.68,'背月')
light('AREA',(1.28,.46,.56),(1.20,-.14,.3),8,(1.,.405,.119),.108,'纸灯')
light('AREA',(.287,-.14,.64),(.61,-.2,.03),1.98,(.52,.66,.91),.34,'窗下')
light('AREA',(1.04,-.18,.37),(.87,-.03,.17),1.5,(1.,.416,.103),.093,'茶盏旁')
light('AREA',(.505,.31,.45),(.79,-.23,.23),5,(.33,.52,1.),.29,'冷隙')

# Cold light breaks through the slats and reaches the tea stain.
moon=light('SPOT',(.06,.34,.71),(.631,-.073,.004),25,(.345,.574,1.),.026,'斜月')
moon.data.spot_size=.44
moon.data.spot_blend=.78
lattice=Bag()
for i in range(5):
    lattice.box((.16,.19+i*.096,.587),(.027,.007,.37),.22)
for i in range(3):
    lattice.box((.16,.30,.46+i*.125),(.014,.54,.009))
lattice.done(wooden,False,'窗棂影')

# marks in frames: centre xyz, rail distance, downward pitch, lens, focus, stop
# The last five marks are also baked on the reverse hand-off in c35.
CROSS=[
 (180,.409,-.099,.019,.198,75.8,51,.205,12.),
 (186,.333,-.084,.039,.112,78.7,51,.117,18.),
 (190,.296,-.077,.056,.075,80.4,51,.077,26.),
 (192,.283,-.074,.061,.070,81.1,51,.070,29.),
 (194,.271,-.071,.065,.077,81.7,50,.074,25.),
 (197,.248,-.061,.049,.146,82.3,48,.17,15.),
 (201,.181,-.043,.012,.257,82.2,46,.265,8.2),
 (207,.056,-.017,0.,.442,81.,44.5,.435,8.4),
 (214,.0083,-.009,0.,.496,78.5,44.16,.488,8.41)]
def optical(mark):
    x,y,z,d,pitch,lens,focus,stop=mark
    a=radians(pitch)
    return (x,y-d*cos(a),z+d*sin(a),x,y,z,lens,focus,stop)

marks=[
 (-4,1.738,.056,.554,.023,6.6,47,.026,7.),
 (0,1.725,.056,.558,.024,7,47,.032,9.),
 (3,1.720,.056,.559,.034,7.4,47,.037,19.),
 (9,1.71,.056,.566,.099,8.55,47,.099,21.),
 (18,1.696,.057,.586,.264,10.4,47,.263,12.),
 (30,1.65,.053,.603,.463,13.,45,.46,10.),
 (43,1.440,.097,.548,.582,16.7,39,.571,10.),
 (58,1.197,.197,.458,.655,22.,38,.655,11.),
 (74,.985,.091,.352,.589,29.,39,.556,11.),
 (84,.896,.005,.295,.498,33.4,40,.447,11.),
 (99,.764,-.148,.268,.473,40.5,40,.481,12.),
 (111,.714,-.148,.187,.447,46.3,42,.443,12.),
 (124,.685,-.100,.042,.396,52.7,46,.419,10.),
 (136,.654,-.081,.004,.309,58.,47,.307,11.),
 (150,.606,-.077,.004,.267,64.,49,.264,11.),
 (164,.546,-.083,.004,.252,69.,50,.248,11.),*CROSS]
K=[(f/24,*optical(rail(f,marks))) for f in range(-5,200)]
eye=camera(K,N,sm=.051,shutter=.46)
eye.data.dof.aperture_blades=9
eye.data.clip_start=.001
# Follow the drops towards a twig on the discarded painting, just before
# the raised hem. Both tangents vanish at the two rail splice points.
for f in range(165,186):
    S.frame_set(f)
    eye.location.y-=.042*sin(pi*(f-164)/22)**3
    eye.keyframe_insert('location',frame=f)

print('BUILD',round(time.perf_counter()-t0,2),'vertices',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
def setup(f):
    pass
run(setup,expo=.12,glare=.11,bounces=3,clamp=4.,trans=10)
