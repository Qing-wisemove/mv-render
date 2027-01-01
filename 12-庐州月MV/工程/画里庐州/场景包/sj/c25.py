"""一笔四季 | 372 frames at 24 fps. Render one pass per directory.
    blender -b -t 2 -P c25.py -- OUTDIR 480 8 220,221 CPU BI
    AGE: 16-bit Raw, R=(Y+20)/186 plus two noise channels for the ink edge.
    BI: c08 wolf hair, contact shadow and occluded hairline on alpha.
    NB: no shutter blur. The colour pass otherwise retains camera blur.
"""
import os,time
_started=time.perf_counter()
d_=os.path.dirname(os.path.abspath(__file__))
exec(open(d_+'/lib.py',encoding='utf-8').read())
exec(open(d_+'/ye.py',encoding='utf-8').read())
exec(open(d_+'/town.py',encoding='utf-8').read())
N=372
AGE='AGE' in AR
BI='BI' in AR
FOG=(.625,.676,.702)
FK,FLOW,FH,FST=.0059,.82,2.,5.5
LEN=126.;cx=lambda y:5.2*np.sin(np.asarray(y)*.055)+2.6*np.sin(np.asarray(y)*.121+1.1);hw=lambda y:2.0+.5*np.sin(np.asarray(y)*.09+.7);S_AT=(0.,32.,64.,95.)      # where each season begins
tip=lambda t:-6.+LEN*(.10*min(t,15.)/15.+.90*(min(t,15.3)/15.3)**1.02)

# Blender interprets a bare output directory relative to the drive root.
OUT=os.path.abspath(OUT)
sun=light('SUN',(0,0,9),None,3.4,(1.,.90,.74),.05)
sun.rotation_euler=Vector((.55,.55,-.52)).to_track_quat('-Z','Y').to_euler()
sun.visible_glossy=False
world((.40,.52,.58),(.80,.80,.76),1.,-.02,.55)
def cam(t):
    """rides well behind the brush and above the reeds, swinging from bank to bank, dipping towards the water in summer, rising with the geese in autumn"""
    y=tip(t);bk=21.-3.*math.sin(t*.40)-4.*e(4.6,6.2,t)*(1-e(7.0,8.6,t));c0=y-bk;z=5.4+1.5*math.sin(t*.55+.6)-2.3*e(4.4,6.0,t)*(1-e(6.8,8.4,t))+2.6*e(8.6,10.4,t)*(1-e(11.4,13.,t))+1.6*e(13.4,15.4,t);x=float(cx(c0+4))*.75+3.1*math.sin(t*.47+.3);ty=y-2.5;return (x,c0,z,float(cx(ty))*.85+x*.10,ty,.35+.06*z,30.,bk*.72,5.6)
marks=[(i/8,*cam(i/8)) for i in range(int(N/3)+2)]
camera(marks,N,sm=.55,shutter=0. if (AGE or 'NB' in AR) else .4)

# All bounds are built once in world space. Include the whole shutter and the
# ground projection of each shadow before testing the four sides of the gate.
PATH=soft(np.array([rail(f/24,marks) for f in range(-2,N+3)]),.55)[2:2+N]
def gates():
    eye=PATH[:,:3]
    direction=PATH[:,3:6]-eye
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    right=np.cross(direction,[0,0,1])
    right/=np.linalg.norm(right,axis=1)[:,None]
    up=np.cross(right,direction)
    d=direction*18/PATH[:,6,None]
    planes=np.stack([direction,d+right,d-right,d*9/16+up,d*9/16-up],1)
    return planes,(planes*eye[:,None]).sum(2)

# Compact meshes made directly from indexed arrays. Faces may have different
# sizes and smoothing. Shared tree meshes stay instanced, one object per tree.
def packed(name,parts):
    materials=[];verts=[];loops=[];starts=[];indices=[];smooth=[];tex=[]
    nv=nl=0
    for mat,v,l,st,sm,uv in parts:
        if mat not in materials:materials.append(mat)
        verts.append(v);loops.append(l+nv);starts.append(st+nl)
        indices.append(np.full(len(st),materials.index(mat),'i'))
        smooth.append(np.broadcast_to(sm,len(st)))
        tex.append(uv)
        nv+=len(v);nl+=len(l)
    me=bpy.data.meshes.new(name)
    for mat in materials:me.materials.append(mat)
    me.vertices.add(nv);me.vertices.foreach_set('co',np.concatenate(verts).astype('f',copy=False).ravel())
    me.loops.add(nl);me.loops.foreach_set('vertex_index',np.concatenate(loops).astype('i',copy=False))
    me.polygons.add(sum(map(len,starts)))
    me.polygons.foreach_set('loop_start',np.concatenate(starts).astype('i',copy=False))
    me.polygons.foreach_set('material_index',np.concatenate(indices))
    me.polygons.foreach_set('use_smooth',np.concatenate(smooth).astype(bool))
    if any(a is not None for a in tex):
        data=np.concatenate([a if a is not None else np.zeros(len(l)*2,'f') for a,l in zip(tex,loops)])
        me.uv_layers.new().data.foreach_set('uv',data)
    me.update(calc_edges=True)
    return me

def panels(mat,V,F,sm=False):
    faces=np.asarray(F,'i')
    return mat,np.asarray(V,'f').reshape(-1,3),faces.ravel(),np.arange(0,faces.size,faces.shape[1],dtype='i'),sm,None

def bagpart(b,mat,sm=False):
    lens=np.fromiter(map(len,b.F),'i')
    return (mat,np.concatenate(b.V).astype('f'),np.fromiter((a for f in b.F for a in f),'i'),
            (np.cumsum(lens,dtype='i')-lens),sm,None)

def rawpart(me):
    def get(block,key,n,dtype):
        a=np.empty(len(block)*n,dtype)
        block.foreach_get(key,a)
        return a
    return (me.materials[0],get(me.vertices,'co',3,'f').reshape(-1,3),
            get(me.loops,'vertex_index',1,'i'),get(me.polygons,'loop_start',1,'i'),
            get(me.polygons,'use_smooth',1,bool),
            get(me.uv_layers[0].data,'uv',2,'f') if me.uv_layers else None)

def spawn(data,xyz=(0,0,0),yaw=0.,scale=1.):
    o=link(bpy.data.objects.new(data.name,data))
    o.location=xyz;o.rotation_euler.z=yaw;o.scale=(scale,)*3
    return o

BATCH={}
def patch(parts,x,y):
    key=(int(y//12),int(x>cx(y)))
    BATCH.setdefault(key,[]).extend(parts)
def reaches(parts,x,y,z,angle,scale,kind,tilt=None):
    """Place arrays of plant prototypes without ever linking the individual tufts."""
    keys=np.floor(y/12.).astype(int)*2+(x>cx(y))
    for key in np.unique(keys):
        group=[]
        for j,(m,v,l,st,sm,uv) in enumerate(parts):
            ids=np.where((keys==key)&(kind==j))[0]
            n=len(ids)
            if not n:continue
            if tilt is None:
                a=angle[ids];cs=np.cos(a);sn=np.sin(a)
                rot=np.zeros((n,3,3),'f');rot[:,0,0]=rot[:,1,1]=cs
                rot[:,0,1]=sn;rot[:,1,0]=-sn;rot[:,2,2]=1
            else:
                rot=np.array([Euler((*tilt[i],angle[i])).to_matrix().transposed() for i in ids],'f')
            p=(v[None]@rot)*scale[ids,None,None].astype('f')
            p+=np.stack([x[ids],y[ids],z[ids]],1).astype('f')[:,None]
            ix=np.arange(n,dtype='i')[:,None]
            group.append((m,p.reshape(-1,3),(l+ix*len(v)).ravel(),(st+ix*len(l)).ravel(),
                          np.tile(sm,n) if np.ndim(sm) else sm,None if uv is None else np.tile(uv,n)))
        if group:BATCH.setdefault((int(key//2),int(key%2)),[]).extend(group)

# Site the thresholds first. A horizontal plinth is cut into each slope;
# the shoulder below it returns gradually to the ungraded bank.
def season(m,cs):
    y=m.add(m.xyz('World')[1],m.mul(m.sub(m.noise(.35,d=3,kind='World'),.5),9.))
    c=cs[0]
    for i in (1,2,3):c=m.mix(m.step(y,S_AT[i]-4.,S_AT[i]+4.),c,cs[i])
    return c

HOMES=[]
def bank(y,sg,d):return cx(y)+sg*(hw(y)+d)
def lane(y):return 2.38+.35*np.sin(y*.47+1)+.16*np.sin(y*.85)
def bearing(y):return math.atan2(float(cx(y+1)-cx(y-1)),2.)
BRY=87.
BA=-bearing(BRY)
def local(x,y,X,Y,a):
    c,s=math.cos(a),math.sin(a)
    return (x-X)*c+(y-Y)*s,(y-Y)*c-(x-X)*s

def land(x,y):
    """Height, worn earth, and space to leave clear for roofs, doors and walks."""
    r=x-cx(y);d=np.abs(r)-hw(y)
    d=d+(.073*np.sin(2.2*y+x*1.1)+.042*np.sin(4.72*y-.58*x)+.11*np.cos(1.33*y+x*.71))*ss(1.,.02,np.abs(d))
    z=.53*(1-np.exp(-np.maximum(d,0)/1.01))-.65*ss(.04,-.65,d)
    z+=.061*np.sin(1.1*x)*np.sin(.8*y)+.032*np.sin(2.2*x+y*.62)+.017*np.sin(3*y-x)
    z+=np.clip(d-4,0,55)**.85*(.136+.063*np.sin(y*.10+x*.11)+.048*np.sin(y*.23-x*.21))
    worn=np.zeros_like(z);clear=np.zeros_like(z,dtype=bool)
    for X,Y,a,w,b,door,sg,pad in HOMES:
        u,v=local(x,y,X,Y,a)
        outside=np.maximum(np.abs(u)-w,np.abs(v)-b)
        z+=(pad-z)*ss(2.7,.36,outside)
        clear|=outside<.70
        # The spur starts at this particular door, not the centre of the facade.
        turn=np.clip(-v-b-.6,0,6)
        spur=np.abs(u-door-.34*np.sin(turn*.96)*ss(0,1,turn))
        spur=ss(.74,.28,spur)*ss(-b+.2,-b-.13,v)*ss(lane(y)-.24,lane(y)+.12,d)
        path=ss(.83,.22,np.abs(d-lane(y)+.079*np.sin(y*2.7)))*ss(22.,9.,np.abs(y-Y))
        worn=np.maximum(worn,np.where(r*sg>0,np.maximum(path,spur),0))
    u,v=local(x,y,float(cx(BRY)),BRY,BA)
    clear|=(np.abs(u)<5.7)&(np.abs(v)<1.22)
    worn=np.maximum(worn,ss(1.20,.55,np.abs(v))*ss(2.,2.85,d)*ss(7.1,5.35,np.abs(u)))
    worn=np.maximum(worn,ss(.92,.32,np.abs(d-lane(y)))*ss(15.,6.,np.abs(y-BRY)))
    z+=(.45-z)*ss(1.7,.96,np.abs(v))*ss(3.5,5.15,np.abs(u))*ss(7.2,5.7,np.abs(u))
    return z,worn,clear|(worn>.16)

def house(y,sg,w,b,roof,wall,floors,seed,setback,yaw):
    X=float(bank(y,sg,setback));a=sg*(-math.pi/2+yaw)-bearing(y)
    pad=.57+.04*math.sin(y);bs=.27
    K,_=wing(w,b,floors,roof,wall,bal=floors==2,seed=seed,bs=bs)
    doors=[p for p in K['dark'].V if len(p)==8 and abs(np.ptp(p[:,2])-2.1)<.01 and p[:,2].min()<.32]
    door=float(doors[0][:,0].mean())
    HOMES.append((X,y,a,w,b,door,sg,pad))
    for j in range(2):
        K['stone'].box((door,-b-.455-.335*j,.078-.064*j),(1.62+.17*j,.355,.19-.025*j),.009*(-1)**j)
    # Fill the strip over the door lintel. The old sill rests on a stone step.
    K['wood'].box((door,-b+.025,2.57),(np.ptp(doors[0][:,0]),.06,.24))
    q=np.random.default_rng(seed)
    # Two boarded leaves with a rebated edge and a pair of small iron rings.
    width=float(np.ptp(doors[0][:,0]))
    for j in range(8):
        dx=width*((j+.5)/8-.5)
        K['door'].box((door+dx,-b-.003+q.uniform(-.006,.006),bs+1.045),
                      (width/8-.008,.036,2.078),q.uniform(-.008,.008))
    for sign in (-1,1):
        for level in (.175,1.90):
            K['wood'].box((door+sign*width*.25,-b-.033,bs+level),(width*.474,.046,.077))
        angle=np.linspace(0,math.tau,12)
        K['dark'].tube(np.stack([door+sign*.095+.048*np.cos(angle),
                        0*angle-b-.055,bs+1.09+.051*np.sin(angle)],1),.011,5)
        K['dark'].box((door+sign*.095,-b-.034,bs+1.142),(.039,.072,.042))
    for x in np.arange(-w+.25,w,.53):
        K['stone'].box((x,-b-.31,.12),(.51+q.uniform(-.015,.01),.045,.245+q.uniform(-.012,.012)),q.normal(0,.008))
    if y>95:
        # Real top layer on the two exposed pitches. Stop shy of the drip
        # edge. No snow under the eaves, on the gable or on vertical tiles.
        D=b+.55;span=w+.55;h=b*.62;z0=bs+2.75-h*(.55/D)**1.22+.06
        for side in (-1,1):
            x,s=np.meshgrid(np.linspace(-span+.03,span-.03,133),np.linspace(0,1,36),indexing='ij')
            edge=.006+.032*(1+np.sin(3*x+side))+.041*(.5+.5*np.sin(9*x))+.009*np.cos(22*x)
            t=np.maximum(0.,s*(1-edge)+edge)
            high=.103+.018*np.cos((x+span-.08)*math.tau/.22)+.018*np.sin(x*3.+4*t)+.016*np.sin(x*7.-13*t)
            z=z0+h*t**1.22+high*ss(0,.065,s)*ss(span,span-.105,np.abs(x))
            K['snow'].grid(np.stack([x,side*(1-t)*D,z],-1))
        K['snow'].tube([(-span+.13,0,z0+h+.208),(0,0,z0+h+.221),(span-.06,0,z0+h+.206)],[.041,.079,.032],8)
    parts=[bagpart(B,SN if k=='snow' else DOOR if k=='door' else MATS(k),k=='snow') for k,B in K.b.items() if B.n]
    spawn(packed('临水人家 %d'%y,parts),(X,y,pad),a)

def shores():
    m=M('岸 · 泥、草与残雪')
    t=m.noise(1.4,d=6,kind='World');fine=m.noise(10,d=4,kind='World')
    mm=m.add(m.mul(t,.6),m.mul(fine,.4))
    hues=[((.075,.11,.038),(.22,.265,.08)),((.04,.078,.03),(.13,.18,.065)),
          ((.115,.075,.033),(.32,.215,.09)),((.053,.055,.052),(.179,.166,.133))]
    c=season(m,[m.ramp(mm,(.35,a),(.65,b)) for a,b in hues])
    x,y,z=m.xyz('World')
    dist=m.n('Attribute',attribute_name='shore').outputs['Fac']
    tread=m.n('Attribute',attribute_name='path').outputs['Fac']
    scuff=m.noise(3.7,d=4,kind='World')
    path=m.step(m.add(tread,m.add(m.mul(m.sub(scuff,.5),1.44),m.mul(m.sub(fine,.5),1.05))),.17,.96)
    soil=m.ramp(mm,(.3,(.093,.071,.053)),(.69,(.314,.258,.18)))
    c=m.mix(path,c,soil)
    wet=m.step(m.add(z,m.mul(m.sub(t,.5),.28)),.235,-.08)
    c=m.mix(wet,c,(.053,.043,.034))
    wind=m.noise(.47,(1.3,.65,1),4,'World',loc=(2.7,1.2,0))
    level=m.add(m.mul(wind,.64),m.mul(mm,.36))
    # Drifts follow the raised lip, leaving wet mud at the waterline and
    # the traffic down the middle of the lane exposed.
    flat=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[2]
    settled=m.mul(m.step(flat,.68,.91),m.step(z,.045,.28))
    depth=m.add(m.sub(level,.46),m.mul(m.step(dist,4.4,.45),.155))
    depth=m.sub(depth,m.add(m.mul(path,.224),m.mul(m.step(dist,5.4,13.),.105)))
    cover=m.mul(m.step(m.add(y,m.mul(m.sub(wind,.5),12.)),91.,100.),m.step(depth,.002,.068))
    snow=m.ramp(mm,(.32,(.51,.575,.635)),(.66,(.855,.89,.92)))
    c=m.mix(m.mul(cover,settled),c,snow)
    ground=m.out(hazed(m,m.bsdf(c,.91,m.bump(m.add(t,m.mul(fine,.47)),.44,.034),.12)))
    # Independent reaches share the same edge row, also in the far extension.
    banks=np.r_[np.linspace(0,1.,6),np.linspace(1.12,3.,19),np.linspace(3.16,8.,34),
                np.linspace(8.25,14.,24),np.geomspace(15.,74.,26)]
    for y0,y1 in [(-36,-12)]+[(j,j+16) for j in range(-12,148,16)]+[(148,285)]:
        yy=np.linspace(y0,y1,98 if y1<=148 else 78)
        a,b=np.meshgrid(banks,yy,indexing='ij')
        d=np.concatenate([-(a+hw(b))[::-1],np.linspace(-1.,1.,15)[1:-1,None]*hw(yy),a+hw(b)])
        Y=np.broadcast_to(yy,d.shape);X=d+cx(Y)
        Z,wear,_=land(X,Y)
        o=gridmesh(np.stack((X,Y,Z),-1),ground,name='两岸 %d'%y0)
        for k,data in [('path',wear),('shore',np.abs(d)-hw(Y))]:
            o.data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',data.astype('f').ravel())
    lake=lakemat(tint=(.023,.056,.063),sc=1.4,far=46.)
    mesh([(-65,-36,-.12),(65,-36,-.12),(65,285,-.12),(-65,285,-.12)],[(0,1,2,3)],lake,name='水')
    return lake

def distant():
    # Soft overlapping foothills; the lowest vertices run into the valley
    # floor, well beyond the water, so there is no visible rectangular base.
    mat=hillmat('山色',(.045,.083,.080),(.16,.215,.20),k=.009)
    for sg in (-1,1):
        a,b=np.meshgrid(np.linspace(0,1,45),np.linspace(-60,300,198),indexing='ij')
        w=28+5*np.sin(.056*b+sg)+3*np.cos(.109*b)
        x=sg*(w+a*92)
        z=-3+ss(0,.48,a)*(13+4*np.sin(.08*b+sg)+3*np.cos(.13*b+a*8)+3*np.sin(.035*b+sg))
        z+=ss(0,.5,a)*fb(x*.073+b*.048,40+sg,5)*3
        gridmesh(np.stack([x,b,z],-1),mat,name='江淮丘陵')
    for k in range(3):
        x,y=np.meshgrid(np.linspace(-210,210,202),np.linspace(-1,1,33),indexing='ij')
        z=(13+5*k+4.7*np.cos(.064*x+k*3)+2.8*np.sin(.102*x+k)+fb(.046*x+y*.8,26+k,5)*4)
        z=z*np.exp(-4*y*y)-2.8
        gridmesh(np.stack((x,178.+k*39+y*34,z),-1),mat,name='远岫')

def meadow():
    # Open patches and stands of dry culms instead of a uniformly mown verge.
    q=np.random.default_rng(113)
    hues=[((.10,.165,.035),(.30,.39,.10)),((.045,.10,.03),(.15,.25,.065)),
          ((.18,.115,.045),(.48,.335,.115)),((.127,.104,.074),(.36,.31,.206))]
    grass=[leafy('岸草 %d'%i,lo,hi,1.6,.41) for i,(lo,hi) in enumerate(hues)]
    prototypes=[rawpart(tuft(g,25,.21,.51,.18,13*i+j,.0075,.71,4)) for i,g in enumerate(grass) for j in range(3)]
    for reeds,n in [(False,10200),(True,610)]:
        y=q.uniform(-11,136,n)
        sg=q.choice([-1,1],n)
        s=np.searchsorted(S_AT[1:],y+q.normal(0,1.5,n))
        if reeds:
            prototypes=[rawpart(tuft(g,15,.76,1.73,.22,36*i+j,.011,.42,5)) for i,g in enumerate(grass) for j in range(3)]
            sg=np.where(np.sin(y*.31+1)>0,1,-1)
            d=q.uniform(-.43,.22,n)
        else:d=np.abs(q.normal(0,2.78,n))+.025
        x=bank(y,sg,d)
        z,wear,keepout=land(x,y)
        ok=(~keepout)&((s<3)|(q.random(n)<(.10 if reeds else .19)))
        ok&=q.random(n)<(.84+.27*np.sin(.8*y+sg*2+.9*d))
        k=q.uniform(.59,1.25,n)
        if reeds:k*=.91
        reaches(prototypes,x[ok],y[ok],z[ok]-.07,q.uniform(0,6.28,n)[ok],
                k[ok],(s*3+q.integers(3,size=n))[ok])
    # Plumes branch from a continuous culm. Each clump leans with the wind.
    straw=leafy('荻秆',(.17,.108,.042),(.52,.34,.135),3.,.23)
    down=leafy('芦花',(.42,.285,.155),(.85,.732,.485),3.,.55)
    groups=[(64.5,1,2.2,57),(68,-1,2.,76),(72.5,1,3.1,92),(76,-1,1.35,41),
            (79.7,1,2.1,62),(82.8,-1,1.6,53),(90.9,1,1.85,73),(94,-1,1.15,32),
            (99,1,1.2,15),(111,-1,1.9,21),(121,1,1.2,12)]
    for Y,sg,L,n in groups:
        stems,heads=Bag(),Bag()
        for i in range(n):
            y=Y+q.uniform(-L,L);x=float(bank(y,sg,q.uniform(-.33,.36)))
            z,_,clear=land(x,y)
            if clear:continue
            p=np.array([x,y,z-.06]);h=q.uniform(1.1,1.94)
            lean=np.array([q.uniform(.03,.35),q.normal(.027,.096),0])
            u=np.linspace(0,1,6)[:,None];P=p+[0,0,h]*u+lean*u**2
            stems.tube(P,np.linspace(.009,.003,6),3)
            tip=P[-1];g=q.uniform(.75,1.26)
            for j in range(9):
                a=j*2.4;v=j/9
                D=np.array([lean[0]*.45+.044,.02,.28])*g
                end=tip+D*(.73+.3*v)+np.array([math.cos(a),math.sin(a),.12])*.055*(1-v**2)
                width=np.array([math.sin(a),-math.cos(a),0])*.017*g
                middle=tip+D*v*.55+.52*(end-tip-D*v*.55)+[0,0,.023]
                heads.add([tip+D*v*.55,middle-width,end,middle+width],[(0,1,2,3)])
        if stems.n:patch([bagpart(stems,straw,True),bagpart(heads,down)],float(bank(Y,sg,.01)),Y)

def summer():
    lm=M('lotus');u,v,_=lm.n('SeparateXYZ',{0:lm.co('UV')}).outputs;ve=lm.mt('POWER',lm.mt('ABSOLUTE',lm.mt('SINE',lm.mul(v,math.pi*21))),9.);rn=lm.n('NewGeometry').outputs['Random Per Island'];c=lm.ramp(lm.add(lm.mul(rn,.6),lm.mul(lm.noise(3,d=5),.4)),(.2,(.035,.095,.050)),(.8,(.12,.23,.105)));c=lm.mix(lm.mul(lm.sub(1.,ve),.14),c,(.2,.3,.15));LM=lm.out(hazed(lm,lm.mixsh(.3,lm.bsdf(c,.42,spec=.4),lm.n('BsdfTranslucent',{'Color':(.20,.34,.10)}).outputs[0])))
    def lotus(seed):
        q=np.random.default_rng(seed);R_=np.linspace(.002,1,9);A=np.linspace(0,math.tau,44);Rr,Aa=np.meshgrid(R_,A,indexing='ij');cup=q.uniform(.10,.32);wv=.07*np.sin(Aa*q.integers(4,7)+q.uniform(0,6))+.035*np.sin(Aa*11+1);Z_=cup*Rr**2+wv*Rr**3+.012*np.cos(Aa*21)*Rr**2;o=gridmesh(np.stack([Rr*np.cos(Aa)*(1+.03*np.sin(Aa*3)),Rr*np.sin(Aa),Z_],-1),LM,np.stack([Rr,Aa/math.tau],-1));o.hide_render=True;return o.data
    LT=[lotus(i) for i in range(5)];stm=leafy('stm',(.06,.11,.04),(.14,.20,.08),4.,.1);B=Bag();B.tube([(0,0,0),(.03,.02,-.6),(.0,.0,-1.3)],.016,6);o=B.done(stm,True);o.hide_render=True;SMs=o.data;pkl=leafy('lpk',(.66,.30,.36),(.93,.72,.72),12.,.5);B=Bag()
    for ring_,(n_,op,l_) in enumerate(((8,.95,.19),(7,.62,.185),(6,.32,.16))):
        for j in range(n_):
            a=j*math.tau/n_+ring_*.4;ca,sa=math.cos(a),math.sin(a);U,Vv=np.meshgrid(np.linspace(0,1,8),np.linspace(-1,1,5),indexing='ij');w_=.062*np.sin(np.pi*np.clip(U*.82+.10,0,1))**.75;rr_=l_*(np.sin(U*op*1.25)*1.0);zz_=l_*(U*math.cos(op*.75))+.02*U**3+.02*Vv**2;B.grid(np.stack([(rr_+.02)*ca-Vv*w_*sa,(rr_+.02)*sa+Vv*w_*ca,zz_],-1))
    o=B.done(pkl,True);o.hide_render=True;LF=o.data
    q=np.random.default_rng(17)
    n=490
    y=q.uniform(33.,62.5,n);sg=q.choice([-1,1],n)
    x=bank(y,sg,-.17-np.minimum(1.28,np.abs(q.normal(0,.57,n))))
    h=np.maximum(.045,q.normal(.40,.21,n))-.10
    reach=np.arange(n)
    reaches([rawpart(d) for d in LT],x,y,h,q.uniform(0,6.28,n),q.uniform(.21,.43,n),reach%5,q.normal(0,.18,(n,2)))
    f=reach[::11]
    X=x[f]+.105;Y=y[f]+.105;Z=h[f]+.235
    reaches([rawpart(LF)],X,Y,Z,q.uniform(0,6,len(f)),q.uniform(.76,1.12,len(f)),f*0)
    reaches([rawpart(SMs)],np.r_[x,X],np.r_[y,Y],np.r_[h,Z],q.uniform(0,6,n+len(f)),
            np.ones(n+len(f)),np.zeros(n+len(f),int))

def scree():
    """Water-rounded cobbles embedded to different depths. Broken patches of
    bank gravel, and only a few worn flags where feet approach a threshold."""
    q=np.random.default_rng(1701)
    m=M('湿石')
    v=m.n('NewGeometry').outputs['Random Per Island']
    t=m.noise(4.6,d=4,kind='World')
    c=m.ramp(m.add(m.mul(v,.57),m.mul(t,.43)),(.17,(.047,.043,.038)),(.69,(.206,.192,.163)),(.85,(.36,.324,.254)))
    c=m.mix(m.step(m.xyz('World')[2],.08,-.09),c,(.047,.043,.039))
    stone=m.out(hazed(m,m.bsdf(c,.79,m.bump(t,.46,.01),.16)))
    proto=[]
    for j in range(7):
        angle=(np.arange(7)[:,None]+q.uniform(-.22,.22,(7,1)))*math.tau/7
        f=q.uniform(.74,1.15,(7,1))*[.64,1.,.78,.21]
        h=q.uniform(.40,.88)*np.array([-.77,-.08,.49,.69])
        P=np.stack([np.cos(angle)*f,np.sin(angle)*f*q.uniform(.59,.89),h+q.normal(0,.066,(7,4))],-1)
        B=Bag();B.grid(P,True);B.F.append(tuple(range(3,28,4)))
        proto.append(bagpart(B,stone,True))
    n=2100
    groups=q.integers(0,120,n)
    y=q.uniform(-12,160,120)[groups]+q.normal(0,.61,n)
    sg=q.choice([-1,1],120)[groups]
    x=bank(y,sg,q.normal(.086,.263,n))
    z,_,clear=land(x,y)
    rad=np.clip(q.gamma(1.7,.067,n),.018,.29)
    ok=(~clear)&(z+rad*.5>-.155)
    reaches(proto,x[ok],y[ok],z[ok]-.046*rad[ok],q.uniform(0,6.28,n)[ok],rad[ok],q.integers(7,size=n)[ok])
    for X,Y,a,w,b,door,sg,pad in HOMES:
        B=Bag()
        for i,d in enumerate(np.arange(.99,3.45,.40)):
            u=door+.33*math.sin((d-.6)*.96)*float(ss(0,1,d-.6))+q.normal(0,.046)
            v=-b-d
            x=X+u*math.cos(a)-v*math.sin(a);y=Y+v*math.cos(a)+u*math.sin(a)
            z,wear,_=land(x,y)
            if wear<.18:continue
            B.box((x,y,float(z)-.037),(q.uniform(.68,1.0),q.uniform(.32,.383),.118),a+q.uniform(-.046,.046),q.normal(0,.018))
        if B.n:patch([bagpart(B,STONE)],X,Y)
    # Tufts of broken stubble on the thawing bank.
    twig=leafy('霜草',(.114,.068,.033),(.355,.277,.174),3.,.21)
    proto=[rawpart(tuft(twig,14,.11,.32,.14,420+i,.006,.97,4)) for i in range(3)]
    n=1300;g=q.integers(0,138,n)
    y=q.uniform(94,151,138)[g]+q.normal(0,.77,n)
    x=bank(y,q.choice([-1,1],138)[g],q.uniform(.12,5.6,138)[g]+q.normal(0,.29,n))
    z,_,clear=land(x,y);ok=(~clear)&(z>-.065)
    reaches(proto,x[ok],y[ok],z[ok]-.032,q.uniform(0,6,n)[ok],q.uniform(.6,1.36,n)[ok],q.integers(3,size=n)[ok])

def crown(H,seed,leaf,n,sz,maple=False):
    q=np.random.default_rng(seed);wood=Bag();ends=[]
    def fork(p,d,l,r0,lv):
        P=[np.array(p,float)]
        for _ in range(7):
            d=d+q.normal(0,.17,3)+(0,0,.05)
            d/=np.linalg.norm(d);P.append(P[-1]+d*l/7)
        P=np.array(P);wood.tube(P,np.linspace(r0,r0*.39,8),7 if lv<2 else 4)
        if lv<3:
            for i in range(3,8):
                if i!=7 and q.random()>.79:continue
                a=q.uniform(0,math.tau)
                direction=d*.48+np.array([math.cos(a),math.sin(a),q.uniform(-.13,.62)])
                fork(P[i],direction,l*q.uniform(.44,.70),r0*.48,lv+1)
        if lv>=2:ends.extend(P[2:])
    fork((0,0,0),np.array([q.normal(0,.11),q.normal(0,.10),1.]),H*.41,.024*H,0)
    C=np.array(ends)[q.integers(len(ends),size=n)]+q.normal(0,.09*H/5,(n,3))
    a=q.normal(0,1,(n,3));a/=np.linalg.norm(a,axis=1)[:,None]
    u=np.cross(a,[.3,.8,.5]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(a,u)
    k=q.uniform(.63,1.24,(n,1))*sz
    if maple:
        leafshape=[(-.28,-.62),(-1,-.18),(-.52,.06),(-.78,.65),(-.26,.35),
                   (0,1.04),(.27,.36),(.76,.66),(.53,.03),(1,-.17),(.27,-.63),(0,-.50)]
    else:leafshape=[(-1,0),(-.24,.67),(.7,.39),(1,0),(-.16,-.68)]
    V=np.stack([C+k*(u*i+v*j+a*.115*abs(i)) for i,j in leafshape],1)
    F=np.arange(n*len(leafshape)).reshape(n,-1)
    return packed('枫' if maple else '树',[bagpart(wood,BARK,True),panels(leaf,V,F)])

def trees():
    q=np.random.default_rng(11)
    SM=leafy('夏木',(.026,.068,.027),(.133,.218,.06),1.5,.42)
    russet=leafy('枫 · 赭',(.205,.050,.018),(.57,.169,.044),1.2,.36)
    amber=leafy('枫 · 金',(.315,.133,.027),(.76,.425,.085),1.7,.38)
    PT=[crown(4.6,20+i,PK,3300,.046) for i in range(3)]
    ST=[crown(6.2,30+i,SM,4350,.10) for i in range(3)]
    MT=[crown(5.6,40+i,m,2650,.085,True) for i,m in enumerate([MP,russet,amber,MP,russet])]
    WW=[packed('新柳',list(map(rawpart,willowdata(6.4,70+i,337)))) for i in range(2)]
    # Small copses on the outer slopes. Low trees at this distance take
    # only a few hundred leaves, and share the same four meshes.
    back=[crown(4.6,494+i,mat,585,.165) for i,mat in enumerate((SM,SM,russet,amber))]
    outer=np.random.default_rng(544)
    for start,sg in [(-5,1),(14,-1),(29,-1),(34,1),(49,-1),(62,1),(71,-1),(79,1),(93,-1)]:
        for j in range(5):
            y=start+outer.uniform(-4.,5.)
            x=float(bank(y,sg,outer.uniform(11.5,20.)))
            z,_,busy=land(x,y)
            if not busy:spawn(back[(j%2)+2*int(y>65)],(x,y,float(z)-.12),outer.uniform(0,6.28),outer.uniform(.72,1.33))
    roots=[]
    def tree(me,y,sg,d,k,yaw,radius,hero=False):
        x=float(bank(y,sg,d));z,wear,taken=land(x,y)
        if wear>.05 and not taken:
            d+=.55 if d>lane(y) else -.55
            x=float(bank(y,sg,d));z,wear,taken=land(x,y)
        if taken or wear>.05 or d<.7:return
        if any(math.hypot(x-X,y-Y)<1.65 for X,Y in roots):return
        for X,Y,a,w,b,door,_,_ in HOMES:
            u,v=local(x,y,X,Y,a)
            if abs(u)<w+1.65 and abs(v)<b+1.56:return
        # Keep the moving lens clear through its dip into the summer foliage.
        eye=PATH[:,:3]
        if not hero and np.any((np.hypot(eye[:,0]-x,eye[:,1]-y)<radius*k+.83)&(eye[:,2]<z+6.55*k)):return
        roots.append((x,y))
        spawn(me,(x,y,float(z)-.115),yaw,k)
    for i,(y,sg,d,k,rot) in enumerate([(-3,-1,2.4,1,1.5),(5,1,3.9,.93,5.4),(10,-1,3.1,1.03,2.1),
             (20.,1,2.07,1.,3.15),(26.4,-1,2.8,.96,.52),(30.6,1,2.65,.99,2.7),
             (37.6,1,2.6,.94,3.6),(54.,-1,6.8,1.,1.1),(60.7,1,2.3,1.03,2.6)]):
        tree(WW[i%2],y,sg,d,k,rot,3.05,True)
    for i,(y,sg,d,k) in enumerate([(64,1,1.56,.89),(68,-1,1.35,1.07),(73,1,1.21,.92),
              (79.6,-1,1.32,.97),(81.5,1,4.85,1.17),(84,-1,4.16,.85),(89.8,1,1.22,.92),
              (92.1,-1,1.15,1.02),(94.,1,4.,.97)]):
        tree(MT[i%5],y,sg,d,k,q.uniform(0,6),2.1)
    for start,end,n,kinds in [(-5.,31.,36,PT),(32.,63.,27,ST),(63.,95.,29,MT)]:
        for i in range(n):
            y=start+(end-start)*(i+q.random())/n;sg=q.choice([-1,1])
            d=q.uniform(3.45,12.) if start>=63 else q.uniform(1.28,11)
            tree(kinds[q.integers(len(kinds))],y,sg,d,q.uniform(.82,1.31),q.uniform(0,6.28),2.5)

def oldtree(seed,plum=False):
    """A broken leader and unequal limbs. Long rods on the willows, ascending
    flowering spurs on the plum. Each of them starts on a parent branch."""
    q=np.random.default_rng(seed);B=Bag();flowers=[]
    def rod(points,radii,sides):
        B.tube(np.array(points),np.array(radii),sides)
    # Flaring roots, terminating beneath the graded surface.
    for i in range(6):
        a=i*2.4;v=np.array([math.cos(a),math.sin(a),0])
        rod([[0,0,.39],v*.16+[0,0,.18],v*.33+[0,0,.045],v*.48-[0,0,.095]],[.128,.08,.054,.012],6)
    if plum:
        main=np.array([(0,0,0),(-.09,-.02,.39),(.02,.02,.93),(.35,.02,1.42),
            (.38,.05,1.72),(.77,.18,2.05),(.85,.21,2.34),(1.39,.18,2.61),(1.61,.22,3.05)])
    else:
        t=np.linspace(0,1,9);main=np.stack([t**1.3*q.uniform(-1.,1.)+.09*np.sin(t*7),
                            .17*np.sin(t*4),t*q.uniform(2.6,3.5)],1)
    radii=np.linspace(.24,.072,len(main))*(1+.09*np.sin(np.arange(len(main))*3.9))
    rod(main,radii,12)
    if plum:
        for a in np.linspace(0,math.tau,9,endpoint=False):
            ridge=np.stack([np.cos(a+np.arange(9)*.22),np.sin(a+np.arange(9)*.22),np.zeros(9)],1)
            rod(main+ridge*radii[:,None]*.83,radii*[.30,.28,.30,.24,.31,.24,.21,.16,.12],5)
    def branch(p,a,length,rise,r0,lv):
        t=np.linspace(0,1,9 if lv<2 else 6);bend=q.uniform(-.5,.5)
        arch=np.sin(t*(1.42 if plum else 2.22))
        P=p+np.stack([np.cos(a+bend*t)*t*length,np.sin(a+bend*t)*t*length,rise*arch],1)
        jig=q.normal(0,.046 if lv==0 else .024,P.shape);jig[0]=0
        P+=np.cumsum(jig,axis=0)
        rod(P,np.linspace(r0,r0*.18,len(t)),7 if lv==0 else 4)
        if lv<2:
            for i in (3,5,6,8):
                branch(P[i],a+q.normal(0,1.02),length*q.uniform(.35,.69),
                       rise*q.uniform(.27,.62)+(.16 if plum else 0.),r0*.42,lv+1)
        if lv==2:
            if plum:
                for i in (1,2,3,4,5):
                    end=P[i]+q.normal(0,[.155,.133,.114])+[0,0,q.uniform(.09,.54)]
                    rod([P[i],end],[.009,.002],4)
                    if q.random()<.84:
                        for s in q.uniform(.1,.98,q.integers(4,9)):
                            flowers.append(P[i]*(1-s)+end*s)
            else:
                for i in (2,4,5):
                    root=P[i];L=min(root[2]-.47,q.uniform(.58,3.4))
                    f=np.linspace(0,1,7)
                    rod(root+np.stack([q.normal(.13,.10)*f+.044*np.sin(6*f),
                        q.normal(0,.11)*f+.035*np.sin(5*f),-L*f**1.15],1),np.linspace(.008,.0013,7),3)
    for i,j in enumerate([3,4,5,6,6,7,8,8]):
        a=i*2.4+q.uniform(-.35,.35)
        branch(main[j],a,q.uniform(1.12,2.35),q.uniform(.54,1.85) if plum else q.uniform(1.12,2.13),.091 if j<7 else .063,0)
    parts=[bagpart(B,BARK,True)]
    if plum:
        red=leafy('梅 · 胭脂',(.295,.009,.023),(.79,.086,.131),6.,.26)
        pink=leafy('梅 · 飞白',(.52,.031,.054),(.92,.234,.245),6.,.32)
        stamen=plain('梅蕊',(.66,.27,.062),(.975,.69,.22),16,.67)
        C=np.array(flowers);n=len(C)
        A=q.normal(size=(n,3));A/=np.linalg.norm(A,axis=1)[:,None]
        U=np.cross(A,[0,1,0]);U/=np.linalg.norm(U,axis=1)[:,None];V=np.cross(A,U)
        C+=A*.018
        size=q.uniform(.022,.042,(n,1));tone=q.random(n)<.27
        for mask,mat in [(tone,pink),(~tone,red)]:
            petals=[]
            for j in range(5):
                a=math.tau*j/5
                u=(U*math.cos(a)+V*math.sin(a))*size
                v=(V*math.cos(a)-U*math.sin(a))*size
                petals.append(np.stack([C+.11*u,C+.48*u-.39*v,C+.93*u-.27*v+A*size*.24,
                          C+u+A*size*.34,C+.87*u+.34*v+A*size*.26,C+.41*u+.35*v],1)[mask])
            p=np.concatenate(petals)
            parts.append(panels(mat,p,np.arange(len(p)*6).reshape(-1,6)))
        mid=C+A*size*.22
        parts.append(panels(stamen,np.stack([mid+v*size*.23 for v in (U,V,-U,-V)],1),np.arange(n*4).reshape(n,4)))
    return packed('老梅' if plum else '寒柳',parts)

def winter():
    WW=[oldtree(310+i) for i in range(4)]
    for i,(y,sg,d,k,rot) in enumerate([(96.8,-1,4.1,.84,.86),(98.8,1,4.7,.82,3.6),
             (101.2,-1,2.98,.8,2.4),(106,-1,7.6,.87,5.2),(113.,-1,10.1,.74,1.54),
             (117.2,1,1.05,.96,2.57),(121.5,-1,4.63,.74,4.2),(124,1,4.4,.88,1.7),
             (129,-1,4.3,.86,3.6),(134,1,1.5,1.,.57),(141,-1,1.36,1.1,5.31),
             (145,1,8.1,.67,.5),(151,-1,3.9,.77,.7),(157,1,6.,.97,5.)]):
        x=float(bank(y,sg,d));z,_,busy=land(x,y)
        if not busy:spawn(WW[(i+i//3)%4],(x,y,float(z)-.205),rot,k)
    y=109.68;x=float(bank(y,-1,1.06))
    z,_,busy=land(x,y)
    assert not busy
    spawn(oldtree(244,True),(x,y,float(z)-.225),-.42,1.035)

def drift(mat,n,y0,y1,s_,zt,seed):
    q=np.random.default_rng(seed);y=q.uniform(y0,y1,n);x=cx(y)+q.uniform(-7,7,n);h=q.uniform(0,zt,n);k=q.uniform(.5,1.3,n);ph=q.uniform(0,6.28,n);sz=s_*q.uniform(.6,1.3,n);o=mesh(np.zeros((n*4,3)),[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],mat);return o,x,y,h,k,ph,sz,zt
QD=np.array([(-1,0,0),(-.2,.6,.12),(1,0,0),(-.2,-.6,.12)],'f4')
def drifting(D_,v,t):
    o,x,y,h,k,ph,sz,zt=D_;z=(h-v*k*t)%zt;a,b,c=t*1.6*k+ph,.9*np.sin(t*1.3*k+ph),t*.8+0*ph;ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c);R_=np.stack([np.stack([cb*cc,sa*sb*cc-ca*sc,ca*sb*cc+sa*sc],-1),np.stack([cb*sc,sa*sb*sc+ca*cc,ca*sb*sc-sa*cc],-1),np.stack([-sb,sa*cb,ca*cb],-1)],1);P=np.einsum('nij,qj->nqi',R_,QD)*sz[:,None,None];P[...,0]+=(x+.35*np.sin(t*.9*k+ph)+.10*t)[:,None];P[...,1]+=(y+.25*np.cos(t*.7*k+ph))[:,None];P[...,2]+=(z+.05)[:,None];setco(o,P)
def weather():
    global DR,RO_,RT3,RX,RY,RH,RV
    DR=[(drift(PK,330,-4,33,.030,6.,1),.42),(drift(MP,280,63,96,.050,6.5,2),.62),(drift(SN,1100,92,LEN+20,.018,7.,3),.75)]
    rainm=M('rain');RM=rainm.out(rainm.mixsh(rainm.step(rainm.n('CameraData').outputs['View Distance'],1.1,5.8,.008,.23),rainm.n('BsdfTransparent').outputs[0],rainm.n('Emission',{0:(.80,.86,.86),1:.75}).outputs[0]));q_=np.random.default_rng(77);NRN=900;RY=q_.uniform(42,63,NRN);RX=cx(RY)+q_.uniform(-6,6,NRN);RH=q_.uniform(0,6.,NRN);RV=q_.uniform(6.,8.,NRN);RT3=np.array([(-.0022,0,0),(.0011,.0019,0),(.0011,-.0019,0),(.0118,0,.287),(.0151,.0019,.287),(.0151,-.0019,.287)],'f4');RO_=mesh(np.zeros((NRN*6,3)),[tuple(6*i+v for v in f) for i in range(NRN) for f in((0,1,4,3),(1,2,5,4),(2,0,3,5))],RM);RO_.visible_shadow=False

def geese():
    # Each goose has a tapered body, neck, bill, tail and a broad, jointed
    # wing with a swept hand. Bake the topology only. Local +Y is forward.
    B=Bag()
    B.tube([(0,-.48,0),(0,-.25,0),(0,-.04,0),(0,.15,.024),(0,.24,.04),
            (0,.45,.076),(0,.55,.088),(0,.62,.08),(0,.715,.064)],
           [.015,.115,.145,.116,.058,.047,.073,.051,.009],7)
    B.add([(-.09,-.24,0),(-.147,-.54,.036),(.147,-.54,.036),(.09,-.24,0)],[(0,1,2,3)])
    for sg in (-1,1):
        P=np.array([[(sg*x,rear,h),(sg*x,front,h+.037)] for x,rear,front,h in
              [(.067,-.22,.133,0),(.39,-.25,.16,.044),(.63,-.24,.116,.106),
               (.85,-.29,.02,.12),(1.008,-.287,-.126,.081),(1.085,-.22,-.20,.048)]])
        B.grid(P)
        for j in range(5):
            x=.75+.056*j
            B.add([(sg*x,-.08,.11),(sg*(x+.113),-.365+j*.012,.076),
                   (sg*(x+.16),-.346+j*.012,.081),(sg*(x+.086),-.076,.113)],[(0,1,2,3)])
    mat=M('雁 · 墨灰')
    distance=mat.n('CameraData').outputs['View Distance']
    grey=mat.out(hazed(mat,mat.bsdf((.032,.029,.024),.8,spec=.14),
                       mat.step(distance,83.,134.,.0021,.032),0.))
    v=np.concatenate(B.V)
    ids=np.array([0,-1,1,-2,2,-3,3,-4,4])
    n=len(ids)
    # On silk, an antialiased wing otherwise inherits the *hill's* age.
    # Spread the matte by less than a pixel in the image plane in AGE only.
    feather=np.array([[0,0],[-.35,-.78],[.35,-.78],[0,-.39],[0,.39],[-.35,.78],[.35,.78]]) if AGE else np.zeros((1,2))
    count=n*len(feather)
    obj=mesh(np.tile(v,(count,1)),[tuple(ix+k*len(v) for ix in f) for k in range(count) for f in B.F],grey,True,name='雁阵')
    obj.pass_index=25
    phase=np.random.default_rng(132).uniform(0,math.tau,n)
    beats=np.linspace(2.58,3.02,n)
    side=np.array([.968,-.25,0])
    forward=np.array([-.25,-.968,0])
    # Along-track and lateral separation in metres, independent of the lens.
    order=ids[:,None]*side*2.76-np.abs(ids[:,None])*forward*2.29
    order[:,2]=-np.abs(ids)*.895+.069*np.sin(phase)
    arm=np.clip(np.abs(v[:,0])-.07,0,.55)
    hand=np.maximum(np.abs(v[:,0])-.62,0)
    def center(dt):
        p=np.array([12.8,119.,9.36])+dt*forward*13.8
        p[2]+=dt*.49+1.54*max(dt,0.)**1.72
        return p
    def fly(t):
        dt=t-9.05
        c=math.tau*beats*dt+phase
        ease=.72+.27*np.cos(dt*3+phase)
        a=(.18+.69*ease*np.cos(c))[:,None]
        b=(.035+.82*ease*np.cos(c-.89)-.22*ease)[:,None]
        p=np.broadcast_to(v,(n,*v.shape)).copy()
        p[:,:,2]+=arm*np.sin(a)+hand*np.sin(b)
        p[:,:,0]+=np.sign(v[:,0])*(arm*(np.cos(a)-1)+hand*(np.cos(b)-1))
        centers=center(dt)+order
        centers[:,2]+=.12*np.sin(1.2*dt+phase)-.035*np.sin(c)
        p=p@np.stack((side,forward,[0,0,1.]))+centers[:,None]
        if AGE:
            pose=PATH[min(N-1,max(0,round(t*24)))]
            axis=pose[3:6]-pose[:3];axis/=np.linalg.norm(axis)
            u=np.cross(axis,[0,0,1]);u/=np.linalg.norm(u)
            dv=feather@np.stack((u,np.cross(u,axis)))
            pix=((centers-pose[:3])@axis)*36/(pose[6]*W)
            p=p[None]+dv[:,None,None]*pix[None,:,None,None]
        setco(obj,p)
    # Moving bounds follow the flight, including wing tips and the bob of the body.
    centers=np.array([center(f/24-9.05) for f in range(N)])
    return obj,fly,(centers+order.min(0)-1.45,centers+order.max(0)+1.45)

def prepare_view(flight):
    # The moving particles have fixed conservative envelopes. For scenery we
    # use the actual transformed corners, including crests and hanging twigs.
    global STATIC,SHOW,active,WEATHER
    bpy.context.view_layer.update()
    STATIC=[o for o in S.objects if o.type=='MESH' and o not in MOVING]
    corners=np.array([[o.matrix_world@Vector(p) for p in o.bound_box] for o in STATIC])
    lo=corners.min(1);hi=corners.max(1)
    hi[:,:2]+=np.maximum(0,hi[:,2:]+.12)*(.55/.52)
    lo[:,2]=np.minimum(lo[:,2],-.12)
    planes,offset=gates()
    # AABB support points against all planes. Some extra room for defocus,
    # reflections and neighbouring frames. No radial cut through the horizon.
    test=(np.maximum(planes,0)@hi.T+np.minimum(planes,0)@lo.T)-offset[:,:,None]
    visible=np.all(test>-1.15,axis=1)
    visible[1:]|=visible[:-1].copy();visible[:-1]|=visible[1:].copy()
    SHOW=[frozenset(np.flatnonzero(v).tolist()) for v in visible]
    # Individual fields stay in fixed envelopes. Only write vertex buffers
    # for those in or near the frame, including when rendering out of order.
    def bounds(x,y,h):
        return (np.array([x.min()-.8,y.min()-.6,-.3]),np.array([x.max()+2.,y.max()+.6,h+.6]))
    boxes=[bounds(D[1],D[2],D[-1]) for D,v in DR]+[bounds(RX,RY,6.),flight]
    WEATHER=[]
    for low,high in boxes:
        middle=np.broadcast_to((low+high)*.5,(N,3))[:,None]
        rad=np.broadcast_to((high-low)*.5,(N,3))[:,None]
        support=(planes*middle+np.abs(planes)*rad).sum(2)-offset
        WEATHER.append(np.all(support>-1.2,axis=1))
    WEATHER=np.stack(WEATHER,1)
    active=set(range(len(STATIC)))
    verts=np.array([len(o.data.vertices) for o in STATIC])
    print('SCENE',len(STATIC),'static chunks, visible',int(visible.sum(1).min()),int(visible.sum(1).max()),
          'max expanded vertices',int((visible@verts).max())+sum(len(o.data.vertices) for o in MOVING),flush=True)

def valley():
    global SN,MP,PK,lk,GOOSE,fly,MOVING,DOOR
    # A cooler skylight and a low, raking sun over the banks.
    # Do not let the more subdued diffuse skylight turn the horizon darker
    # than the receding hills. The change affects only directly visible sky.
    w=S.world.node_tree
    lightpath=w.nodes.new('ShaderNodeLightPath')
    brightness=w.nodes.new('ShaderNodeMath');brightness.operation='MULTIPLY_ADD'
    brightness.inputs[1].default_value=.45;brightness.inputs[2].default_value=.60
    w.links.new(lightpath.outputs['Is Camera Ray'],brightness.inputs[0])
    w.links.new(brightness.outputs[0],w.nodes['Background'].inputs[1])
    sun.data.energy=3.05
    sun.data.color=(1.,.842,.669)
    townmats(True)
    exec(open(d_+'/fang.py',encoding='utf-8').read(),globals())
    fangmats()
    DOOR=plain('旧门板',(.054,.024,.011),(.155,.084,.043),2.4,.82,.21,.007,fog=(FOG,FK,FLOW,FH))
    # Paper backed by the dark interior, held behind the wooden lattice.
    V_(LIT,'E').default_value=.107
    SN=plain('雪',(.68,.73,.79),(.86,.88,.90),6,.85,.24,.009,fog=(FOG,FK,FLOW,FH))
    PK=leafy('桃',(.62,.30,.30),(.90,.62,.58),3.,.5)
    MP=leafy('枫 · 霜红',(.26,.026,.013),(.66,.113,.031),1.55,.39)
    house(17.,-1,3.28,2.31,'xuan','lime',1,61,6.85,.22)
    house(48.,1,3.48,2.54,'xie','frame',2,42,7.05,.28)
    house(76.8,-1,3.38,2.40,'xie','earth',1,18,7.,.19)
    house(111.,1,3.74,2.48,'xuan','frame',1,26,6.95,.36)
    lk=shores()
    bridge_(float(cx(BRY)),BRY,BA,span=5.6,rise=1.7,wd=1.9,z0=.45)
    distant();meadow();summer();trees();winter();scree()
    for (stretch,side),parts in BATCH.items():
        spawn(packed('河滩 %02d.%d'%(stretch,side),parts))
    BATCH.clear()
    # Remove only the hidden holders made by the shared prototype builders.
    holders=[o for o in S.objects if o.type=='MESH' and o.hide_render]
    if holders:bpy.data.batch_remove(holders)
    unused=[me for me in bpy.data.meshes if not me.users]
    if unused:bpy.data.batch_remove(unused)
    weather();GOOSE,fly,flight=geese()
    MOVING=[D[0] for D,v in DR]+[RO_,GOOSE]
    prepare_view(flight)

if not BI:
    valley()
else:
    # The river is the register of the drawing, not the handle.
    # The wet edge and the contact share exactly one curve, including when
    # rendering a single out-of-order frame. The land's clock above is intact.
    def front(t):
        # Continue the same travel through the last few frames of the dive.
        return -6. + LEN*(.10*t/15. + .90*(t/15.3)**1.02) + 1.15

    def thread(y):
        # Use the open water just right of midstream. Through the lotus beds
        # the current is confined to a narrow central channel.
        # Ease through the centre of the arch, then follow the open side
        # of the winter bend. Offsets are fractions of the local half-width.
        across=.33-.37*np.exp(-((y-92.5)/7.2)**2)+.28*np.exp(-((y-102.6)/5.0)**2)
        return cx(y)+across*hw(y)*(1.-.97*ss(23.,37.,y)*ss(70.,58.,y))

    def pressure(t):
        return .42+.032*math.sin(1.47*t+.10)+.014*math.sin(2.66*t+1.10)

    def silk_height(y):
        # The unpainted silk rides just over the raised summer lotus leaves.
        # As zhang.grow develops the image, the ink settles to the water.
        return .18+.78*ss(18.,39.,y)*ss(75.,60.,y)

    def contact(t):
        y=front(t)
        return np.array([float(thread(y)),y,-.119+silk_height(y)])

    def drag(t):
        # The brush walks into the picture along the river, so its hair drags behind it, towards us; the point
        # answers a bend of the river a little late, and only then does the tuft swing to one side.
        y=front(t)-1.1
        heading=math.atan2(float(thread(y+1.2)-thread(y-1.2)),2.4)
        a=1.35*heading+.05*math.sin(.83*t+.4)
        return np.array([math.sin(a),math.cos(a)])

    def blocker_set():
        """Leave only polygons that can intercept a camera ray to the ink.
        Start with the exact geometry of this shot, including the arch soffit,
        leaves, stems and hanging twigs. These objects only punch out alpha.
        The hair is on the near silk, the line is at river depth.
        """
        valley()
        # Conservative world-space envelope of rays from the whole camera
        # path to the entire wet stroke. Dilate the footprint for sampling, shutter
        # and the edges of the polygons. No screen-space painted mask.
        reach=np.linspace(0.,1.,112)[None,:,None]
        eyes=PATH[:,:3]
        xmin=np.full((420,72),1.e5)
        xmax=-xmin.copy()
        for dy in np.linspace(-10.5,.45,44):
            yy=np.array([front(f/24.)+dy for f in range(N)])
            pts=np.stack([thread(yy),yy,-.12+silk_height(yy)*float(ss(6.25,.45,-dy))],1)
            rays=eyes[:,None,:]*(1.-reach)+pts[:,None,:]*reach
            bins=(((rays[...,1]+50)*2).astype(int),((rays[...,2]+2)*6).astype(int))
            np.minimum.at(xmin,bins,rays[...,0])
            np.maximum.at(xmax,bins,rays[...,0])
        for axis,n in [(0,2),(1,3)]:
            xmin=np.minimum.reduce([np.roll(xmin,j,axis) for j in range(-n,n+1)])
            xmax=np.maximum.reduce([np.roll(xmax,j,axis) for j in range(-n,n+1)])
        xmin-=.64
        xmax+=.64
        bm=M('遮挡 · 石拱、花叶、树枝')
        mask=bm.out(bm.n('Holdout').outputs[0])
        def matte(o):
            o.visible_glossy=o.visible_diffuse=o.visible_shadow=False
            o.visible_volume_scatter=o.visible_transmission=False
            o.data.materials.clear()
            o.data.materials.append(mask)
        pieces={}
        for o in STATIC:
            # The high willow curtains clear the stroke for the entire rail.
            # One passes between the lens and the near silk. Including that
            # curtain in the river matte would punch holes in the wolf hair.
            if o.name=='水' or o.name.startswith(('两岸 ','江淮丘陵','远岫','临水人家 ','新柳')):
                continue
            me=o.data
            co=np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',co.ravel())
            mx=np.array(o.matrix_world,'f')
            co=co@mx[:3,:3].T+mx[:3,3]
            ix=(np.clip((co[:,1]+50)*2,0,419).astype(int),np.clip((co[:,2]+2)*6,0,71).astype(int))
            near=(co[:,0]>=xmin[ix])&(co[:,0]<=xmax[ix])&(co[:,2]>=-.6)
            if not near.any():continue
            loop=np.empty(len(me.loops),'i')
            st=np.empty(len(me.polygons),'i')
            me.loops.foreach_get('vertex_index',loop)
            me.polygons.foreach_get('loop_start',st)
            use=np.logical_or.reduceat(near[loop],st)
            lengths=np.diff(np.r_[st,len(loop)]).astype('i')
            keep=loop[np.repeat(use,lengths)]
            if not len(keep):continue
            # Retain complete crossing polygons, never cut through a leaf.
            used=np.zeros(len(co),bool)
            used[keep]=True
            ids=np.cumsum(used,dtype='i')-1
            block=int(np.mean(co[used,1])//8)
            pieces.setdefault(block,[]).append((mask,co[used],ids[keep],
                         np.cumsum(lengths[use],dtype='i')-lengths[use],False,None))
        bpy.data.batch_remove(STATIC+[RO_,GOOSE])
        for D,v in DR:matte(D[0])
        unused=[me for me in bpy.data.meshes if not me.users]
        if unused:bpy.data.batch_remove(unused)
        barriers=[]
        for block,parts in pieces.items():
            oc=spawn(packed('墨在桥下、荷叶后 %d'%block,parts))
            matte(oc)
            barriers.append((oc,min(float(p[1][:,1].min()) for p in parts),
                             max(float(p[1][:,1].max()) for p in parts)))
        print('RIVER MASK',sum(len(o.data.vertices) for o,_,_ in barriers),'vertices',flush=True)
        return barriers

    barriers=blocker_set()
    S.render.film_transparent=True
    S.render.image_settings.color_mode='RGBA'
    sun.hide_render=True
    # c08, in brush-local metres. The foreground lives on a similar triangle
    # about the real camera, with the same perspective contact as the river.
    # Only the stroke goes under the bridge, never the artist's brush.
    KB=660.
    NEAR=.152
    L0=.024
    na,nz=88,72
    zz=np.linspace(0,1,nz)
    RR=.0030*np.interp(zz,[0,.05,.15,.28,.42,.60,.80,1.],[.014,.064,.185,.385,.640,.890,1.03,.96])          # seen along its way the wet tuft is a long drawn-out point
    # A slightly smaller bundle presents the same point to this end-on lens.
    RR*=.75
    def pressed(dx,dy,pr,RT,Lh,na,nz,back,spread=1.15,seed=0.):
        """c08. Bend the spine, lay the low fibres out on the silk, and roll
        each ring in the normal plane. All parts of a lock travel together."""
        v=np.linspace(0,1,nz)
        bk=back*pr*(1-v)**1.75-.10*back*pr*np.sin(np.pi*v)
        hz=Lh*(1-.17*pr)*v**(1.+.62*pr)
        T1=np.gradient(-bk)
        T2=np.gradient(hz)
        n_=np.hypot(T1,T2)+1e-12
        N1,N2=-T2/n_,T1/n_
        lat=1+spread*pr*np.exp(-((v-.19)/.17)**2)+.10*pr*np.exp(-((v-.55)/.2)**2)
        thk=1-.60*pr*np.exp(-((v-.07)/.17)**2)+.10*pr*np.exp(-((v-.55)/.2)**2)
        a=np.linspace(0,math.tau,na,endpoint=False)[:,None]
        g=1+(.035*np.sin(a*11+seed)+.026*np.sin(a*23+2)+.014*np.sin(a*41))*(v[None]<.96)*(.6+.8*(1-v[None]))
        split=.16*pr*(1-v[None])**5*np.sin(a*5+1.3)
        c=RT[None]*lat[None]*g*(np.cos(a)+split)
        s_=RT[None]*thk[None]*g*np.sin(a)
        al=-bk[None]+N1[None]*s_
        up=np.maximum(hz[None]+N2[None]*s_,RT.max()*.012)
        return np.stack([dx*al-dy*c,dy*al+dx*c,up],-1)

    def tuftP(d,pr=.42):
        return pressed(d[0],d[1],pr,RR,L0,na,nz,.0135,.62)

    # Bind the texture in the rest pose so the noise follows the same fibres
    # as the head turns and compresses. c08's dark wet glaze, satin higher up.
    hairm=M('狼毫 · 青丝')
    hairm._p['Object']=hairm.n('Attribute',attribute_name='strand').outputs['Vector']
    x,y,z=hairm.xyz()
    st=hairm.noise(2600,(1,1,.02),3)
    hc=hairm.ramp(st,(.3,(.045,.026,.013)),(.7,(.25,.15,.070)))
    dk=hairm.sub(1.,hairm.step(z,.009,.021))
    hc=hairm.mix(hairm.mul(dk,.96),hc,(.010,.0085,.009))
    HM=hairm.out(hairm.bsdf(hc,hairm.sub(.55,hairm.mul(dk,.337)),hairm.bump(st,.29,.00017*KB*NEAR),.30))
    bam=wood('斑竹',(.21,.115,.045),(.47,.30,.135),2,30,.28,.12)
    br=link(bpy.data.objects.new('青丝 · 落点',None))
    br.scale=(KB*NEAR,)*3
    rest=tuftP((1.,0.))
    B=Bag()
    B.grid(rest,True)
    TF=B.done(HM,True,'狼毫 · 笔锋')
    TF.parent=br
    strand=rest.copy()
    strand[:,:,0]-=strand[:,:,0].mean(0)
    TF.data.attributes.new('strand','FLOAT_VECTOR','POINT').data.foreach_set('vector',strand.astype('f').ravel())
    B=Bag()
    B.lathe(prof([(.0028,L0-.001),(.0034,L0+.001),(.0036,L0+.0045),
                  (.0037,L0+.19),(.0034,L0+.196),(0,L0+.197)],6),(0,0,0),40)
    HND=[B.done(bam,True,'笔管')]
    B=Bag()
    B.lathe(prof([(.0035,L0-.0015),(.0041,L0),(.0041,L0+.0045),(.0036,L0+.006)],5),(0,0,0),40)
    HND.append(B.done(plain('角',(.012,.010,.009),(.04,.034,.028),40,.25,.1),True,'笔斗'))
    tl=(-.05,.03)
    for o in HND:
        o.parent=br
        o.visible_camera=False
        o.rotation_euler=(*tl,0.)
    # The carrier tracks the exact camera rail with real shutter blur. The
    # contact is valid at each frame even if the next call goes backwards.
    roots=np.array([p[:3]+NEAR*(contact(f/24.)-p[:3]) for f,p in enumerate(PATH)])
    for f,pos in enumerate(np.pad(roots,((2,2),(0,0)),'reflect',reflect_type='odd')):
        br.location=pos
        br.keyframe_insert('location',frame=f-2)
    world((.10,.105,.12),(.12,.115,.11),1.)
    for pos,power,c,size in [((-.42,.34,.30),.77,(1.,.84,.66),.27),
                             ((.5,.6,.55),1.6,(.62,.76,1.),.5)]:
        a=light('AREA',pos,(0,0,0),power*(KB*NEAR)**2,c,size*KB*NEAR,'绢窗')
        a.parent=br
        a.scale=(1./(KB*NEAR),)*3
    # Diffuse bounce from the unbleached silk, without a second shadow.
    bounce=light('AREA',(-.097,-.255,.118),(0,0,0),.080*(KB*NEAR)**2,
                 (1.,.844,.685),.23*KB*NEAR,'绢面返光')
    bounce.parent=br
    bounce.scale=(1./(KB*NEAR),)*3
    # A short penumbra laid onto the same silk. Project rings along the light
    # direction. Their footprint and softness widen with height, their energy
    # falls off with distance. There is no shaft shadow on the landscape.
    m=M('笔影 · 近实远虚')
    u,v,_=m.xyz('UV')
    radial=m.mt('ABSOLUTE',v)
    edge=m.sub(1.,m.step(radial,.01,1.))
    strength=m.mul(.54,m.sub(1.,m.step(u,0.,1.)))
    sh=m.out(m.mixsh(m.mul(edge,strength),m.n('BsdfTransparent').outputs[0],
                     m.n('Emission',{0:(.013,.017,.024),1:.55}).outputs[0]))
    nu=42
    su=np.linspace(0.,1.,nu)
    sv=np.linspace(-1.,1.,5)
    SH=gridmesh(np.zeros((nu,len(sv),3)),sh,np.stack(np.meshgrid(su,sv,indexing='ij'),-1),name='近影')
    SH.parent=br
    SH.visible_shadow=False
    SH.visible_glossy=False
    SH.visible_diffuse=False

    # One continuous ink line. The silk absorbs the film progressively.
    # Stationary UVs, noise and widths belong to the river, never to the tip.
    m=M('青丝 · 随水收墨')
    u,v,_=m.xyz('UV')
    age=m.sub(m.val('HEAD',0.),u)
    av=m.add(m.mt('ABSOLUTE',v),m.mul(m.sub(m.noise(26.,d=4,kind='World'),.5),.42))
    body=m.sub(1.,m.step(av,.52,.66))
    fea=m.mul(m.sub(1.,m.step(av,.55,1.02)),.34)
    al=m.mul(m.mt('MAXIMUM',body,fea),m.step(age,-.05,.012))
    al=m.mul(al,m.sub(1.,m.step(age,2.15,8.6)))
    wet=m.step(age,3.95,.0,0.,1.)
    ic=m.mix(m.step(m.noise(9.,d=3,kind='World'),.35,.7),(.006,.007,.009),(.020,.022,.026))
    ink=m.bsdf(ic,m.sub(.62,m.mul(wet,.54)),m.bump(m.noise(7.,d=3,kind='World'),.10,.003),.5,
               **{'Coat Weight':m.mul(wet,.9),'Coat Roughness':.04})
    # A slender reflection from the cool side of the window on the wet
    # convex edge. It vanishes along with the coat as the silk drinks the ink.
    core=m.mt('ABSOLUTE',m.sub(v,.16))
    glint=m.mul(m.sub(1.,m.step(core,.015,.33)),m.mt('POWER',wet,1.5))
    window=m.n('Emission',{0:(.114,.142,.177),1:m.mul(glint,.75)}).outputs[0]
    ink=m.n('AddShader',{0:ink,1:window}).outputs[0]
    INK=m.out(m.mixsh(al,m.n('BsdfTransparent').outputs[0],ink))
    iy=np.linspace(-16.,126.,4100)
    ix=thread(iy)
    slope=np.gradient(ix,iy)
    J=1./np.hypot(1.,slope)
    wt=.045*(1.+.13*fb(iy*.22,3,4)+.072*np.sin(iy*.61))
    wt=np.clip(wt,.036,.053)
    iv=np.linspace(-1.,1.,7)
    dx=(1.7*wt*J)[:,None]*iv
    G=np.stack([ix[:,None]+dx,iy[:,None]-dx*slope[:,None],
                -.119+.006*(1.-iv[None]**2)+0.*dx],-1)
    trail=gridmesh(G,INK,np.stack(np.meshgrid(iy,iv,indexing='ij'),-1),name='一线入水')
    trail.visible_shadow=False
    trail.visible_glossy=False

    depth0=G[:,:,2].copy()
    level=silk_height(iy)
    def brushset(t):
        pt=contact(t)
        pr=pressure(t)
        d=drag(t)
        g=tuftP(d,pr)
        offset=np.r_[.0135*pr*d,-RR.max()*.012]
        g+=offset
        setco(TF,g)
        z_=L0*(1-.17*pr)
        for o in HND:
            o.location=offset+np.array([-math.sin(tl[1])*L0,math.sin(tl[0])*L0,z_-math.cos(tl[0])*math.cos(tl[1])*L0])
        # A slant from the high left with the same bearing as the river sun.
        C=g[:,:nu].mean(0)
        foot=C[:,:2]+C[:,2,None]*np.array([.86,.66])
        normal=np.gradient(foot,axis=0)[:,::-1]*np.array([-1.,1.])
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        # Keep a feathered edge even in the shallow, low summer view.
        spread=1.+1.25*float(ss(28.,42.,pt[1])*ss(66.,50.,pt[1]))
        pen=(.000105+.0022*su+.00142*su**2)*spread
        uv=foot[:,None,:]+normal[:,None,:]*(pen[:,None]*sv)[...,None]
        setco(SH,np.dstack([uv,np.full(uv.shape[:2],-.000006)]))
        G[:,:,2]=depth0+(level*ss(6.25,.45,pt[1]-iy))[:,None]
        setco(trail,G)
        V_(INK,'HEAD').default_value=float(pt[1])
        # A transparent plate. Trace only its support, return full-size RGBA.
        p=PATH[int(round(t*24))]
        for oc,near,far in barriers:show(oc,far>p[1]-.5 and near<pt[1]+.6)
        fw=p[3:6]-p[:3]
        fw/=np.linalg.norm(fw)
        rt=np.cross(fw,[0.,0.,1.])
        rt/=np.linalg.norm(rt)
        up=np.cross(rt,fw)
        # Motes belong to the landscape. Only the ones below the top of the
        # ink's sight cone may mask the river. Never let a close petal punch
        # a hole in the near bristles. The colour and AGE passes stay intact.
        for D,v in DR:
            drifting(D,v,t)
            ob=D[0]
            leaf=np.empty((len(ob.data.vertices)//4,4,3),'f')
            ob.data.vertices.foreach_get('co',leaf.ravel())
            rel=leaf-p[:3]
            dep=rel@fw
            high=np.all((rel@up)>.09*dep,axis=1)
            close=(dep.min(1)>0.) & (dep.max(1)<(pt-p[:3])@fw*NEAR+.7)
            if np.any(high & close):
                leaf[high & close]=p[:3]-fw
                setco(ob,leaf)
        visible=(iy>pt[1]-9.)&(iy<pt[1]+.2)
        bound=np.vstack([G[visible].reshape(-1,3),pt+KB*g[:,:52].reshape(-1,3),
                         pt+KB*np.c_[uv.reshape(-1,2),np.zeros(uv.size//2)]])
        relative=bound-p[:3]
        xy=(relative@np.stack((rt,up),1))*p[6]/((relative@fw)[:,None]*36)
        Q=S.render
        Q.use_border=True
        Q.use_crop_to_border=False
        Q.border_min_x=max(0.,float(xy[:,0].min()+.46))
        Q.border_max_x=min(1.,float(xy[:,0].max()+.54))
        Q.border_min_y=max(0.,float(xy[:,1].min()*16/9+.45))
        Q.border_max_y=1.
        Q.dither_intensity=0.
        S.cycles.max_bounces=3
        S.cycles.use_denoising=True
        S.cycles.sample_clamp_direct=.105
        if hasattr(Q,'filter_size'):Q.filter_size=1.85

if AGE:
    m=M('age')
    # The flock is far beyond the painted reach. Give it autumn's reveal time
    # without moving the birds or the lens. Geometry elsewhere retains world Y.
    y=m.xyz('World')[1]
    isbird=m.mt('COMPARE',m.n('ObjectInfo').outputs['Object Index'],25.,.1)
    y=m.add(y,m.mul(isbird,m.sub(63.5,y)))
    a=m.mul(m.add(y,20.),1/(LEN+60.))
    amt=m.n('CombineColor',{0:a,1:m.noise(.55,d=5,kind='World'),2:m.noise(3.2,d=5,kind='World')})
    AM=m.out(m.n('Emission',{0:amt.outputs[0],1:1.}).outputs[0])
    S.view_layers[0].material_override=AM
    S.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    S.world.node_tree.nodes['Background'].inputs[1].default_value=1.
    for l in list(S.world.node_tree.links):
        if l.to_node.type=='BACKGROUND':S.world.node_tree.links.remove(l)

# air() uses a distance-dependent emission closure for mist. Its millions of
# triangles are not area lights! Keep the shader, omit explicit light sampling.
# Actual sun, sky, and the brush's soft windows are unaffected.
for mat in bpy.data.materials:mat.cycles.emission_sampling='NONE'
for o in S.objects:
    if o.type=='MESH':
        o.cycles.use_motion_blur=BI and o in (TF,SH)
        o.cycles.use_deform_motion=False
if not BI:
    S.world.cycles.sampling_method='MANUAL'
    S.world.cycles.sample_map_resolution=256
print('BUILD %.3f s'% (time.perf_counter()-_started),'objects',len(S.objects),
      'unique vertices',sum(len(me.vertices) for me in bpy.data.meshes if me.users),flush=True)

def show(obj,visible):
    if obj.hide_render==visible:obj.hide_render=not visible
    return visible

def setup(f):
    global active
    start=time.perf_counter()
    if AGE and S.view_settings.view_transform!='Raw':
        v_=S.view_settings;v_.view_transform='Raw';v_.look='None';v_.exposure=0
        S.cycles.use_denoising=False;S.render.image_settings.color_depth='16'
    t=f/24
    if BI:brushset(t)
    else:
        i=min(max(f,0),N-1);seen=SHOW[i]
        for j in active^seen:STATIC[j].hide_render=j not in seen
        active=seen
        if not AGE:flow(lk,t,(.03,-.22))
        fields=WEATHER[i]
        for (D,v),seen in zip(DR,fields):
            if show(D[0],bool(seen)):drifting(D,v,t)
        # A transparent rain streak must not assign its depth to opaque
        # scenery through the AGE override. Let the bank behind it reveal it.
        if show(RO_,not AGE and bool(fields[3])):
            P=RT3[None]+np.stack([RX,RY,(RH-RV*t)%6.],-1)[:,None]
            setco(RO_,P)
        if show(GOOSE,bool(fields[4])):fly(t)
    print('SETUP %d %.5fs'%(f,time.perf_counter()-start),flush=True)

run(setup,look='AgX - Medium High Contrast' if not AGE else 'None',expo=.55 if BI else (-.15 if not AGE else 0.),glare=.12 if BI else (.25 if not AGE else 0.),bounces=4)
