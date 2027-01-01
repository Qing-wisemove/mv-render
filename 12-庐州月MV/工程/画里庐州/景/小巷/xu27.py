"""柳絮。A slightly flattened seed with an uneven, curled coma of hairs.
The fibres are bent individually in space. No billboards or transparency.
"""
def floss_mat():
    m=M('晚春 · 絮')
    v=m.n('NewGeometry').outputs['Random Per Island']
    c=m.mix(v,(.35,.303,.219),(.81,.798,.632))
    t=m.n('BsdfTranslucent',{'Color':c}).outputs[0]
    b=m.bsdf(c,.72,spec=.182,**{'Sheen Weight':.18,'Emission Color':(.46,.59,.59),'Emission Strength':.182})
    return m.out(m.mixsh(.21,b,t))
FLOSS=floss_mat()
HUSK=plain('柳子',(.119,.045,.009),(.395,.219,.064),1840,.7,.12,.000018)
def comb(seed,num):
    rr=np.random.default_rng(seed)
    # Broken clumps around the root. The inner hairs are still adherent in
    # fascicles. Long outliers curve away with a small residual twist.
    b=Bag()
    t=np.linspace(0,1,14)
    for j in range(num):
        theta=rr.uniform(-3.14,3.14)
        wind=rr.uniform(.13,.86)
        spin=rr.uniform(-1.2,1.2)
        bend=rr.normal(.1,.33)
        offset=rr.normal(-.18,.34)
        l=rr.uniform(1.36,4.81)*(1.19 if j%9==0 else 1.)
        for k in range(rr.integers(6,15)):
            a=theta+rr.normal(0,.164)+spin*t+rr.uniform(-.29,.29)*np.sin(5*t)
            reach=l*rr.uniform(.68,1.22)
            radius=reach*(t**1.14*wind+rr.normal(.05,.086)*np.sin(t*4.))
            arch=rr.uniform(.013,.16)*np.sin(t*rr.uniform(4,9))
            x=offset+t*reach*(.82+rr.normal(0,.12))-.69*reach*t**3*bend+arch
            y=radius*np.cos(a)+rr.normal(0,.078)+.19*t*np.sin(t*12+theta)
            z=.77*radius*np.sin(a)+rr.uniform(-.091,.1)+.22*t+.61*np.sin(t*2.64)*wind
            P=np.stack([x,y,z],axis=1)+rr.normal(0,.024,(len(t),3))
            P*=.001
            rad=rr.uniform(.000009,.000018)*(.96+.12*np.sin(t*4.))*(1.-t**4.8*.94)
            b.tube(P,rad,4)
    fiber=b.done(FLOSS,True,'柳絮 · 丝')
    # Hold the seed and loose hairs together, allowing the lowest hairs
    # to flatten as they stick to the damp silk.
    u=np.linspace(0.,1.,17)
    a=np.linspace(0,math.tau,20,endpoint=False)[:,None]
    radius=.249*np.sin(u*math.pi)**.58*(1.-.52*u)
    b=Bag()
    b.grid(.001*np.stack([.136-1.16*u+0*a,radius*np.cos(a),.78*radius*np.sin(a)+.055*u**2],-1),True)
    seedob=b.done(HUSK,True,'细籽')
    return fiber,seedob
# t, x, y, gap at seed, heading, bank. All positions relative to the cloth.
def airborne(seed,k,path,n,land=None):
    fiber,husk=comb(seed,n)
    root=link(bpy.data.objects.new('絮随风',None))
    fiber.parent=husk.parent=root
    shape=np.empty(len(fiber.data.vertices)*3,'f')
    fiber.data.vertices.foreach_get('co',shape)
    shape=shape.reshape(-1,3)
    for f in range(0,85):
        x,y,h,a,b=rail(f,path)
        root.location=(.001*(DX+x),.001*(DY+y),.001*(lie(x,y)+h))
        root.rotation_euler=(b,0,math.radians(a))
        root.scale=(k,k,k)
        for attr in ['rotation_euler','location','scale']:root.keyframe_insert(attr,frame=f)
    if land:
        # Short shape-key contact solve, so that the camera shutter can see
        # both the last turn and the deflection at contact.
        base=fiber.shape_key_add(name='离绢')
        touch=fiber.shape_key_add(name='贴水')
        p=shape.copy()*1000
        x,y,h,a,b=path[-1][1:]
        ca,sa=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
        X=x+k*(p[:,0]*ca-p[:,1]*sa)
        Y=y+k*(p[:,0]*sa+p[:,1]*ca)
        plane=(lie(X,Y)-lie(x,y)-h+.033)/k
        p[:,2]=np.maximum(plane,p[:,2]*.78)
        touch.data.foreach_set('co',np.asarray(.001*p,'f').ravel())
        for f,v in [(land-6,.0),(land-3,.22),(land-.5,.955),(land,1.)]:
            touch.value=v
            touch.keyframe_insert('value',frame=f)
    return root,fiber,husk

# One main bundle sweeps across the water and catches above the bridge.
# The smaller passing wisp never reaches the ground within this shot.
tufts=[
    airborne(41672,1.18,[(31,-52,20,11.8,154,-.32),(38,-34.8,22.7,7.21,153,-.36),
        (45,-23.7,26.41,4.96,167,-.67),(51,-15.42,25.32,3.63,194,-.35),
        (56,-10.91,24.04,2.66,212,-.21),(60,-7.66,24.77,1.54,218,-.14),
        (64,-5.95,25.22,.362,224,-.015),(66,-5.83,25.21,.201,225,0.),
        (70,-5.83,25.21,.201,225,0.)],48,66),
    airborne(1971,.68,[(29,-56,31.8,15,214,1.1),(41,-33.7,35,10,175,.44),
        (51,-20.6,36.8,9.6,142,.33),(59,-16,38.4,7.3,107,-.16),
        (68,-5.7,41.,4.52,78,-.29),(80,4.9,42.72,1.9,70,-.22)],23),
    airborne(12766,.73,[(23,-47,8.3,20,78,-.87),(38,-31.,12.,13.8,123,-.16),
        (48,-14.38,7.69,11.6,164,.86),(59,2.7,9.3,14.7,194,1.14),
        (72,17.4,12.1,11.7,241,1.42),(80,29.,10.7,8.28,288,1.51)],27)]
def silk_at(f):
    macro_detail.default_value=e(70.,79.95,f)
    for i,wisp in enumerate(tufts):
        for o in wisp[1:]:o.hide_render=f<29 or f>79

