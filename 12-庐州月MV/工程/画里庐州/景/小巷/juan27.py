"""湿绢, millimetres. The film and the stationary warp have separate relief."""
def vm(m,op,a,b):
    return m.n('VectorMath',{0:a,1:b},operation=op).outputs[0]
def satnode(m,t):
    return m.mt('MINIMUM',1.,m.mt('MAXIMUM',t,0.))
def axis(m,x,y):
    return m.n('CombineXYZ',{0:x,1:y}).outputs[0]
def octaves(m,co,s,d=3.,stretch=(1.,1.,1.)):
    return m.n('TexNoise',{'Vector':vm(m,'MULTIPLY',co,stretch),'Scale':s,'Detail':d,'Roughness':.59}).outputs[0]
def brocade(m,mm):
    # Two continuous, slightly displaced yarn families, alternating over
    # and under. The spacing is tied to the chart, independent of zoom.
    x,y,_=m.n('SeparateXYZ',{0:mm}).outputs
    gt=octaves(m,mm,23.,2.)
    def side(x0,ax,p):
        jitter=octaves(m,mm,.84,3.,(1,.14,1) if ax else (.12,1,1))
        tooth=octaves(m,mm,15.,2.,(1,.083,1) if ax else (.09,1,1))
        t=m.add(m.mul(x0,math.pi/p),m.add(m.mul(jitter,3.08),m.mul(tooth,.56)))
        sine=m.mt('SINE',t)
        return sine,m.mt('POWER',m.mt('ABSOLUTE',sine),.63),tooth
    sx,hx,tx=side(x,True,.098)
    sy,hy,ty=side(y,False,.128)
    top=m.step(m.mul(sx,sy),-.16,.16)
    face=m.add(m.mul(hx,top),m.mul(hy,m.sub(1.,top)))
    height=m.add(m.mul(face,.5),m.add(m.mul(m.mt('MAXIMUM',hx,hy),.3),m.mul(m.add(tx,ty),.15)))
    return height,gt,tx,ty

def fabric(portal=False):
    m=M('绢 · 风过经纬')
    if portal:
        g=m.n('NewGeometry')
        eye=g.outputs['Incoming']
        X,Y,Z=m.xyz('World')
        vx,vy,vz=m.n('SeparateXYZ',{0:eye}).outputs
        d=m.mt('DIVIDE',Y,vy)
        px=m.sub(X,m.mul(d,vx))
        pz=m.sub(Z,m.mul(d,vz))
        uv=axis(m,m.add((41+GX)/82.,m.mul(px,SCALE/82.)),m.add((5+GY)/60.,m.mul(pz,SCALE/60.)))
    else:
        uv=m.co('UV')
    mm=vm(m,'ADD',vm(m,'MULTIPLY',uv,(82.,60.,1.)),(-41.,-5.,0.))
    x,y,_=m.n('SeparateXYZ',{0:mm}).outputs
    tooth,grain,tx,ty=brocade(m,mm)
    n=octaves(m,mm,.29,6.)
    cloud=octaves(m,mm,.057,5.)
    grit=octaves(m,mm,5.6,3.)
    # Short fingers at the advancing edge follow the same individual yarns.
    rnd=axis(m,m.mul(m.sub(ty,.5),.009),m.mul(m.sub(tx,.5),.017))
    seq=texseq(m,'si',N,vm(m,'ADD',uv,rnd))
    dose,silt,free=m.n('SeparateXYZ',{0:seq}).outputs
    wet=m.step(dose,.103,.87)
    opt=m.step(silt,.015,.93)
    edge=m.mul(m.step(dose,.09,.52),m.step(dose,.97,.54))
    front=m.mul(m.step(free,.01,.27),m.step(free,.97,.47))
    shallow=m.mul(m.step(dose,.17,.95),m.step(free,.64,.13))
    dark=m.mul(m.mul(shallow,opt),m.step(grit,.44,.73))
    key=ROOT/'fen27'/'mo.png'
    if key.is_file():
        q=m.img(str(key),uv,'Non-Color')
        carbon,verd,iron=m.n('SeparateXYZ',{0:q.outputs[0]}).outputs
    else:carbon,verd,iron=0.,0.,0.
    # Mineral preferentially clings to the old sizing and dark carbon.
    catch=m.add(.318,m.mul(.682,m.step(dose,.075,.96)))
    bone=satnode(m,m.mul(m.mul(carbon,catch),m.add(.92,m.mul(.33,grain))))
    dry=m.ramp(m.add(m.mul(n,.49),m.mul(cloud,.51)),(.27,(.154,.147,.111)),
               (.52,(.327,.307,.239)),(.74,(.54,.489,.391)))
    # Vary dilution. Reserve the light of the walls and the path.
    shallow_dye=m.mul(opt,m.add(.13,m.mul(.80,verd)))
    flood=m.mul(wet,m.mul(.44,free))
    dose_g=satnode(m,m.add(m.mul(.29,wet),m.add(shallow_dye,flood)))
    dye=m.ramp(m.add(m.mul(n,.41),m.mul(grit,.59)),
           (.29,(.015,.090,.070)),(.48,(.039,.218,.156)),(.69,(.143,.362,.261)))
    col=m.mix(dose_g,dry,dye)
    col=m.mix(m.mul(wet,verd),col,(.019,.117,.071))
    col=m.mix(m.mul(m.mul(iron,catch),.83),col,(.57,.164,.045))
    col=m.mix(m.mul(m.add(m.mul(.76,edge),m.mul(.22,dark)),.97),col,(.009,.057,.052))
    col=m.mix(m.step(bone,.015,.957),col,(.006,.014,.017))
    # Fine pale rubs on the crowns; the crevices show the ground.
    contrast=m.add(.44,m.mul(.76,tooth))
    col=m.mix(1.,col,axis3(m,contrast),mode='MULTIPLY')
    # Broad changes are the shadow of a lattice just above the table.
    gx=m.add(x,m.mul(y,.49))
    light=m.add(.565,m.mul(.55,m.step(gx,-17.,12.)))
    shade=m.sub(1.,m.mul(.31,m.step(m.mt('ABSOLUTE',m.sub(gx,32)),8,2)))
    shade=m.mul(shade,m.add(.73,m.mul(.34,m.step(y,6.,22.))))
    col=m.mix(1.,col,axis3(m,m.mul(shade,light)),mode='MULTIPLY')
    relief=m.add(m.mul(m.sub(1.,m.mul(free,.73)),tooth),m.mul(.43,grain))
    bump=m.bump(relief,.34,.000022)
    lift=texseq(m,'si',N,uv)
    _,_,deep=m.n('SeparateXYZ',{0:lift}).outputs
    # Within a few mm of the mineral, resolve the fibre crowns and the cool
    # light they return individually. This same near-field BRDF approximation
    # is evaluated on either side of the coordinate change, at identical UV.
    lit=vm(m,'MULTIPLY',col,(.397,.472,.536))
    crest=m.mul(m.step(tx,.35,.72),m.step(tooth,.53,.96))
    raking=m.step(m.add(x,m.mul(.14,y)),4.,14.,.002,.028)
    shine=m.add(m.mul(crest,.048),m.mul(raking,m.add(.12,m.mul(.92,free))))
    base=vm(m,'ADD',lit,vm(m,'MULTIPLY',axis3(m,shine),(.345,.60,.836)))
    em=m.n('Emission',{0:base,1:1.}).outputs[0]
    if portal:
        # Each silk strand gives way at its own depth. The first open
        # interstices follow the boards; the raised weft lasts longest.
        near=m.val('入巷',0.)
        crack=octaves(m,mm,11.,3.,(1.,.055,1.))
        edge=m.add(m.mul(m.mt('ABSOLUTE',px),.73),m.mul(m.mt('ABSOLUTE',m.sub(pz,.41)),.22))
        rank=m.add(edge,m.add(m.mul(tooth,.36),m.add(m.mul(crack,.88),m.mul(n,.55))))
        thru=m.step(m.sub(near,rank),-.061,.055)
        return m.out(m.mixsh(thru,em,m.n('BsdfTransparent').outputs[0]))
    normal=m.n('Bump',{'Normal':bump,'Height':deep,'Strength':.70,'Distance':.000365}).outputs[0]
    sheen=m.add(m.mul(.14,wet),m.mul(free,.56))
    bs=m.bsdf(col,m.sub(.76,sheen),normal,.19,**{'Coat Weight':m.mul(deep,.73),'Coat Roughness':.14,
                'Coat Normal':normal,'Sheen Weight':.038,'Sheen Roughness':.47})
    # A glancing reflection on the raised, mobile edge. The trace left on
    # the fibres has no such glint, even when just as dark.
    dx,dy,dz=m.n('SeparateXYZ',{0:normal}).outputs
    facing=m.add(m.mul(dx,.66),m.mul(dy,.68))
    rim=m.mul(m.step(facing,.055,.41),m.mul(m.step(grit,.38,.64),front))
    glint=m.n('Emission',{0:(.62,.84,.96),1:m.mul(.31,rim)}).outputs[0]
    bs=m.n('AddShader',{0:bs,1:glint}).outputs[0]
    global macro_detail
    macro_detail=m.val('绢丝',0.)
    return m.out(m.mixsh(macro_detail,bs,em))
def axis3(m,x):
    return m.n('CombineXYZ',{0:x,1:x,2:x}).outputs[0]
def lie(x,y):
    z=.399+.027*np.cos(.32*x+.15*y)*np.sin(.22*y+.4)+.016*np.cos(.79*x-.06*y)
    z+=.19*np.exp(-((y+4.4)/.98)**2)*(.52+.47*np.cos(x*.56))
    z+=.19*np.exp(-((x+.36*y-31.)/2.93)**2)
    return .4+(z-.4)*ss(5.,12.,np.hypot(x-GX,y-GY))
def silk():
    x,y=np.meshgrid(np.linspace(-42.1,48.6,330),np.linspace(-4.98,76,245),indexing='ij')
    y+=ss(-3.,-5.,y)*(.19*np.sin(.89*x)+.046*np.sin(6*x)+.086*np.sin(.21*x))
    z=lie(x,y)
    uv=np.stack([(x+41)/82,(y+5)/60],-1)
    a=gridmesh(.001*np.stack([x+DX,y+DY,z],-1),fabric(),uv,True,'旧绢')
    q=a.modifiers.new('折到案上','SOLIDIFY')
    q.thickness=.000274
    b=Bag()
    for j,X in enumerate(np.arange(-36,42,.117)):
        t=np.linspace(0,1,5)
        Y=np.interp(X,x[:,0],y[:,0])
        u=X+t*.048*np.sin(j)+t*t*.053*np.cos(j*3)
        v=Y-(.075+.12*(.5+.5*math.sin(22*j))**3)*t
        b.tube(.001*np.stack([u+DX,v+DY,lie(u,v)-.045-t*.055],-1),.000027*(1-t**3),4)
    b.done(plain('绢边',(.164,.121,.07),(.465,.424,.292),433.,.8,.15,.000037),True,'退丝')
if min(FR)<JOIN:silk()
def silk_at(f):
    macro_detail.default_value=e(70.,79.95,f)

