"""西河 / c06e only.  XY in c44 survey metres, north is +Y.
The flight, lens targets, moon, hands of the window and lighting are
independent of the change of bank. Do not mirror any paper or joinery.
"""
from math import pi, sin, cos, atan2
def gate(f):
    a=e5(11,49,f)
    k=1-a*(.105+.287*e(66,91,f))*(1-e5(89,103,f))
    x=a*(117-39*e(49,71,f)-23*e(62,90,f))*(1-e5(78,103,f))
    y=-a*(28+5*e(60,83,f)+32*e5(76,91,f))*(1-e5(89,103,f))
    return k,x,y

def ab(x,y,z=0):
    # local datum z zero is the river. c44's left casement is at (3.57,14).
    return (HW.x+cos(PHI)*(x-3.57)-sin(PHI)*(y-14),
            HW.y+sin(PHI)*(x-3.57)+cos(PHI)*(y-14),WZ+z)

def empty(n,x,y,z=0.,a=0.):
    o=link(bpy.data.objects.new(n,None))
    o.location=ab(x,y,z);o.rotation_euler.z=PHI+a
    return o

def west(y):
    return -22.28+16.92*e(12.8,25.8,y)+1.8*e(32,74,y)*sin(.086*y+2.)+6.86*e(64.,94.,y)*(1-e(94.,121.,y))
def east(y):
    if y<=8.10:return 8.494+.62*cos(.45*y)-.231*e(0.,8.,y)
    if y<13.23:return 21.3
    return 1.94+1.78*e(19.4,25.2,y)+1.8*e(32,74,y)*sin(.086*y+2.)+6.86*e(64.,94.,y)*(1-e(94.,121.,y))

def town_west():
    # Change the hand of the map, not that of a door. Reflect the parcel
    # origins, then rotate each intact piece to face its new bank.
    old=[]
    for o in _town_objects:
        if o.type!='MESH' or o.hide_render:continue
        x,y,z=o.location
        if not o.name.startswith('i'):
            old.append(o);continue
        v=y-32.
        u=cx(y)-x
        sg=1 if u>0 else -1
        edge=east(v) if sg==1 else west(v)
        h=edge+u-4.6*sg
        # The mouth has two houses and a short mooring of its own.
        if (abs(u)<4.65 or v<-44 or h<-46-.23*max(v,0.) or
            h>max(73,1.58*(v+55)) or (v<6. and h<0.) or
            (sg==1 and -4<v<23.5 and h<14.35) or
            (sg<0 and v<28.2 and abs(u)<13.2) or
            (abs(h+4)<7 and abs(v-93)<7)):
            old.append(o);continue
        yaw=o.rotation_euler.z
        o.location=ab(h,v,z-.12)
        o.rotation_euler.z=PHI-yaw-atan2(cx(y+1)-cx(y-1),2.)
    bpy.data.batch_remove(ids=old)
    print('RIVER removed/relaid parcels',len(old),flush=True)
    b=Parts(663)
    # Solid quays forming two separate bodies on the east. The entire
    # cut is open between 8.10 and 13.23, not a skin over a terrace.
    for side,lo,hi in ((-1,-66.,202.),(1,-66.,8.10),(1,8.10,13.23),(1,13.23,202.)):
        outer=side*220.
        line=west if side==-1 else east
        t=np.linspace(lo,hi,int((hi-lo)*2.5)+2)
        anchors=[(line(max(lo+.0001,min(hi-.0001,y))),y) for y in t]
        b['ground'].grid(np.array([[(x,y,-.68),(x,y,.754),(outer,y,.754)] for x,y in anchors]))
        if side>0:
            for x,y in (anchors[0],anchors[-1]):
                b.box('rock',(x+outer)*.5,y,.14,outer-x,.06,1.228)
        for (x0,y0),(x1,y1) in zip(anchors[::2],anchors[2::2]):
            if y0 < -14 or y0>77:continue
            off=side*.17
            b.beam('rock',(x0+off,y0,.761),(x1+off,y1,.761),.404,.116)
            if y0<37:
                for j in range(3):
                    b.beam('rock',(x0+side*.089,y0,.593-.241*j),
                           (x1+side*.089,y1,.593-.241*j),.21,.234)
    b.make(PLAN,'riverbank')
    # Exact c44 arch, including its skew. The more distant bridges
    # are at the other two bends, never beside the principal houses.
    for xx,yy,a,k,h in ((-1.02,26.,-.15,7.10,1.69),((east(80)+west(80))*.5,80.,.08,7.3,2.12),
                          ((east(138)+west(138))*.5,138.,-.09,7.4,2.1)):
        mark=set(S.objects)
        bridge_(xx,yy,a,span=k,rise=h,wd=2.27,z0=.64)
        for o in S.objects:
            if o not in mark:o.parent=PLAN
    # A perspective miniature in the distant mist, on the locked survey point.
    pagoda(ab(-4.,93.,.72),.387,turn=PHI-.21)
    # Three separate light hulls on the main river.
    for j,(x,y,yaw,ln) in enumerate(((-13.96,10.98,.926,4.91),(-4.84,16.81,.67,4.23),(-.71,22.86,1.12,3.44))):
        for me in boat(ln,121+j,j!=1):
            put(me,ab(x,y,-.089),PHI+yaw,.98 if j<2 else .83)
    for i,(x,y,sc) in enumerate(((-21.7,17.6,.85),(-11.55,22.1,.63),(-6.6,25.35,.74),
                                  (2.81,21.63,.72),(11.,13.98,.75),(11.50,7.44,.67),
                                  (-19.,19.74,.69),(-23.8,14.21,.9))):
        for me in WD[i%2]:put(me,ab(x,y,.745),PHI+i*1.32,sc)

def narrow_landing():
    b=Parts(512);box=b.box
    top=HW.z-2.482-WZ
    # The top course is just a path. Steps run ALONG the wall, not
    # halfway out into the water. Lowest risers are submerged.
    box('mortar',5.52,16.864,top*.46,6.838,5.60,top+1.04)
    for j in range(12):
        a=top-j*.25
        for i in range(10):
            x=2.16+i*.67
            box('rock',x+.33,14.09,a-.13,.66,.369,.252,.012)
        for i in range(8):
            y=14.37+i*.712
            box('rock',2.096,y,a-.13,.267,.704,.252,.01)
    for i in range(5):
        box('rock',5.64+i*.721,13.742,top-.123,.719,.961,.245,.012)
        for j in range(10):box('rock',5.64+i*.721,13.71,top-.383-j*.27,.71,.86,.272,.008)
    for i in range(15):
        a=top-i*.197
        box('rock',5.156-.226*i,13.69,a-.119,.237,.857,.233,.008)
        box('mortar',5.156-.226*i,13.77,(a-.42)*.5,.226,.71,a+.08)
    for x in (5.684,8.647):
        b['rock'].lathe([(.116,-.05),(.11,.138),(.08,.155),(.08,.21),(.11,.225),(.103,.292),(0,.294)],(x,13.476,top),12)
    stone_run(b)
    b.make(PLAN,'riverstep')
    bankside()
    shore_houses()

def set_banks():
    global MAT,PLAN,their_side
    MAT=palette();MAT['ground']=GROUND
    PLAN=empty('c44 · 北向测点',0.,0.)
    town_west()
    narrow_landing()
    planting()
    their_side=studio()
    bpy.context.view_layer.update()
    init_bounce()

def init_bounce():
    global water_fill,porch_fill
    for_paper=bpy.data.collections.new('窗纸 · 水面反天光')
    for_wall=bpy.data.collections.new('矮檐 · 散光')
    for part in their_side:
        if part.type!='MESH' or not part.data.materials:continue
        bucket=for_paper if part.data.materials[0].name.startswith('paper') else for_wall
        bucket.objects.link(part)
    assert len(for_paper.objects)==1
    def spot(n,group,at0,target,tint,width):
        wp=lambda q:tuple(HIS.matrix_world@Vector(q))
        o=light('AREA',wp(at0),wp(target),0.,tint,width,n)
        o.visible_glossy=False
        o.light_linking.receiver_collection=group
        return o
    water_fill=spot('水色',for_paper,(1.1,3.,1.77),(0.,0.,1.40),(.74,.83,.94),2.2)
    porch_fill=spot('清晨',for_wall,(3.67,6.27,4.85),(-.4,1.90,1.88),(.84,.90,.96),5.5)
def daylight(f,nt):
    water_fill.data.energy=151.*(1-nt)**.92
    porch_fill.data.energy=317.*(1-nt)**1.06
    sheen_in.default_value=.33*(1-nt)**1.15+.091
    ember.default_value=1.34*e(60,87,f)
    
def river_sky():
    # The same wave normals drive both reflected sky and warm fragments.
    global sheen_in,ember
    m=node_access(lk)
    normal=next(n for n in m.N if n.type=='BUMP').outputs[0]
    nx,ny,nz=m.n('SeparateXYZ',{0:normal}).outputs
    # Stronger coherent reflections along the length of the canal.
    # Mild, longer waves underneath the fragmenting capillary ripples.
    bump=normal.node
    bump.inputs['Distance'].default_value=.066
    for node in list(m.N):
        if node.type=='FRESNEL':
            ss=node.outputs[0]
            links=list(ss.links)
            w=m.step(ss,.02,.44,.28,.87)
            for l in links:m.L.new(w,l.to_socket)
        if node.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'):
            node.inputs['Roughness'].default_value=.022
    slope=m.sub(m.mul(ny,.98),m.mul(nx,.18))
    streak=m.step(slope,-.023,.025)
    glint=m.step(slope,.030,.066)
    cold=m.mix(streak,(.052,.079,.098),(.246,.317,.346))
    cold=m.mix(glint,cold,(.604,.675,.703))
    x,y,z=m.xyz('World')
    ax,ay=m.sub(x,HW.x),m.sub(y,HW.y)
    u=m.add(m.mul(ax,cos(PHI)),m.mul(ay,sin(PHI)))
    v=m.sub(m.mul(ay,cos(PHI)),m.mul(ax,sin(PHI)))
    edge=m.mul(m.step(v,-7.,-5.6),m.sub(1.,m.step(v,-.94,.35)))
    gold=m.mul(edge,m.sub(1.,m.step(m.mt('ABSOLUTE',m.add(m.add(u,.681),m.mul(nx,15.6))),.106,1.02)))
    warm=m.mul(gold,m.add(.018,m.mul(m.step(slope,.011,.041),.62)))
    g=m.n('Emission',{0:cold,1:.72})
    h=m.n('Emission',{0:m.mix(warm,(0.,0.,0.),(1.,.45,.18)),1:.4})
    out=next(q for q in m.N if q.type=='OUTPUT_MATERIAL')
    sh=out.inputs[0].links[0].from_socket
    refl=m.n('AddShader',{0:g.outputs[0],1:h.outputs[0]}).outputs[0]
    m.L.new(m.n('AddShader',{0:sh,1:refl}).outputs[0],out.inputs[0])
    if hasattr(lk.cycles,'emission_sampling'):lk.cycles.emission_sampling='NONE'
    sheen_in=g.inputs[1];ember=h.inputs[1]
    return []

def stone_run(b):
    # Second side of the L. Steps are parallel to the main canal, so at
    # low water the lower stones appear along their entire return.
    top=HW.z-2.482-WZ
    for j in range(17):
        a=top-.18*j
        y=18.81-.299*j
        b.box('rock',1.507,y,a-.101,1.18,.305,.204,.013)
        b.box('mortar',1.632,y,(a-.58)*.5,.884,.302,a+.294)
        if j%4==0:
            b.rod('post',(.956,y,a-.18),(.956,y,a+.684),.046,10)
        if j>11:
            for i in range(8):
                x=1.03+b.r.uniform(-.093,.089)
                b['moss'].lathe([(0,-.016),(.059,.0),(.035,.021),(0,.023)],(x,y+b.r.uniform(-.131,.124),a),7)
    b.beam('old',(.956,18.995,top+.84),(.956,13.866,top+.84-5.129*.18/.299),.08,.094)
    for i in range(6):
        b.box('rock',1.469,13.771-i*.028,-.094+i*.043,1.291,.331,.25,.012)
    for j in range(6):
        b.box('old',1.477,18.996+.16*j,top-.038,1.34,.159,.075,.004)
    for x in (.976,2.04):
        for y in (13.456,19.721):
            z=top+.75 if y>17 else 1.155
            b.rod('post',(x,y,-.415),(x,y,z),.074,11)
            for i in range(3):
                b['rope'].lathe([(.066,0.),(.093,.008),(.095,.023),(.06,.036)],(x,y,z-.26-.031*i),12)
    for i in range(3):
        y=14.85+1.797*i
        b.box('post',1.969,y,top-.83,.124,.167,1.86,.009)
        b.beam('beam',(2.032,y,top-.721),(1.31,y,top-.064),.101,.119)
        b.box('end',1.726,y,top-.092,.941,.17,.152,.008)
    # Lamp house's retaining wall. A flat stone cap and stringers with
    # alternating open joints break up the uninterrupted plane at low tide.
    for x in (2.174,4.819,5.519,7.712,8.72):
        b.box('post',x,13.89,top*.51,.174,.211,top*.984,.007)
        b.box('rock',x,13.854,.307,.278,.33,.617,.018)
        b.box('beam',x,13.799,top-.24,.19,.536,.181,.007)
    for j in range(9):
        b.box('old',2.353+.744*j,13.957,top-.106,.742,.374,.153,.008)
    # Short downstream catwalk to a lower pier behind the house.
    for j in range(8):
        x=2.177+.158*j;z=top-.078
        b.box('old',x,20.03,z,.156,1.38,.118,.005)
    for x in (2.17,3.18):
        b.box('post',x,20.421,1.828,.182,.184,3.686,.008)
    for z in (top+.251,top+.641):b.box('beam',1.604,19.744,z,1.243,.084,.067,.006)

def bankside():
    # A working edge along the far shore, never an object in the channel.
    b=Parts(97)
    yv=np.arange(16.20,23.56,.235)
    v0=None
    for j,y in enumerate(yv):
        x=west(y)
        if j%5==0:
            b.rod('post',(x+.143,y,-.6),(x+.143,y,1.329),.091,9)
            b['rope'].lathe([(.09,-.086),(.107,-.068),(.107,.014),(.091,.027)],(x+.143,y,1.148),10)
        for i in range(4):
            if v0 is not None:
                b.beam('rock',(v0[0]+.024,v0[1],.114+i*.179),(x+.024,y,.114+i*.179),.194,.171)
        v0=x,y
    for j in range(16):
        yy=15.987+j*.184
        b.box('old',west(yy)-.191,yy,.852,1.15,.18,.094,.005)
    b.make(PLAN,'westpilings')

def shore_houses():
    # Rooms of different ages framing both sides of the water.
    for idx,(x,y,a,w,d,height,k,style) in enumerate((
        (11.092,1.369,-pi/2,3.28,2.18,2.63,1,'warehouse'),
        (15.522,13.98,.02,3.016,2.64,2.57,2,'shop'),
        (-14.72,20.998,.531,3.985,2.07,2.56,2,'silk'),
        (-21.73,17.012,.664,2.427,2.0,2.36,1,'rice'),
        (6.689,23.67,-.28,2.744,1.981,2.506,1,'shop')
    )):
        p=empty('bank room %d'%idx,x,y,3.592 if k==2 else .912,a)
        neighbour(p,w,d,k,style,height,1.51,105+idx)
