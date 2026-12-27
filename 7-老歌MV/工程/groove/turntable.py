"""Late-seventies manual deck for Blender 4.5 / Cycles.
Import this module and call build(). Keep the three supplied PNGs next to it.
All public distances are metres. Fabrication dimensions below are millimetres.
"""
from math import sin, cos, atan2, hypot, acos, pi, tau, radians
from pathlib import Path
import bpy
from mathutils import Vector

ASSETS = Path(__file__).resolve().parent
S = .001
Z = 93
CX, CY = -41, 6
PX, PY = 171, 79
L = 238
OFFSET = radians(-21)
D = hypot(PX-CX, PY-CY)
BEARING = atan2(CX-PX, PY-CY)


def arm_angle(radius_m):
    """Absolute Z rotation in radians, on the front (playing) branch."""
    return BEARING + acos((D*D + L*L - (radius_m/S)**2)/(2*D*L))


def driver(socket, path, expression, variables=(), index=-1):
    drv = socket.driver_add(path, index).driver
    for name, obj, prop in variables:
        v = drv.variables.new()
        v.name = name
        v.targets[0].id = obj
        v.targets[0].data_path = prop
    drv.expression = expression


def build(collection=None, quality="hero"):
    col = collection if collection is not None else bpy.context.collection
    mats = {}
    n = 512 if quality == 'hero' else 256

    def material(name, rgb, metal=0, rough=.35, coat=0):
        nonlocal nt, bs
        m = bpy.data.materials.new(name)
        mats[name] = m
        m.use_nodes = True
        m.diffuse_color = (*rgb,1)
        nt = m.node_tree
        bs = nt.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat)]:
            bs.inputs[k].default_value = v
        return m

    def node(kind):
        a = nt.nodes.new('ShaderNode'+kind)
        i = len(nt.nodes)-3
        a.location = (-240-215*(i%6), 320-330*(i//6))
        return a

    def put(a,k,v):
        if isinstance(v,bpy.types.NodeSocket):
            nt.links.new(v,a.inputs[k])
        else:
            a.inputs[k].default_value = v

    def op(mode,*values):
        a=node('Math')
        a.operation=mode
        for i,v in enumerate(values):
            put(a,i,v)
        return a.outputs[0]

    def mul(a,b):return op('MULTIPLY',a,b)
    def add(a,b):return op('ADD',a,b)
    def sat(x):return op('MINIMUM',1,op('MAXIMUM',0,x))

    def texture(filename,coord):
        a=node('TexImage')
        a.image=bpy.data.images.load(str(ASSETS/filename),check_existing=True)
        put(a,0,coord)
        return a.outputs[0]

    def noise(v,scale,detail=2,time=False):
        a=node('TexNoise')
        put(a,'Vector',v)
        put(a,'Scale',scale)
        put(a,'Detail',detail)
        if time:
            a.noise_dimensions='4D'
            driver(a.inputs['W'],'default_value','frame * 0.137')
        return a.outputs[0]

    def bump(h,d,strength):
        a=node('Bump')
        put(a,'Height',h)
        put(a,'Distance',d)
        put(a,'Strength',strength)
        put(bs,'Normal',a.outputs[0])

    def radial():
        t=node('Tangent')
        t.direction_type='RADIAL'
        t.axis='Z'
        put(bs,'Tangent',t.outputs[0])
        put(bs,'Anisotropic',.9)

    def radius(xy):
        a=node('VectorMath')
        a.operation='MULTIPLY'
        put(a,0,xy)
        put(a,1,(1,1,0))
        b=node('VectorMath')
        b.operation='LENGTH'
        put(b,0,a.outputs[0])
        return b.outputs['Value']

    nt=bs=None
    black=material('Bakelite',(.012,.014,.015),.12,.29,.15)
    rubber=material('Rubber',(.008,.009,.01),0,.59)
    trim=material('Gunmetal',(.065,.068,.071),.79,.28)
    chrome=material('Chromium',(.66,.69,.72),.96,.145)
    silver=material('Satin aluminium',(.56,.54,.49),.85,.29)
    brass=material('Pale brass',(.52,.295,.112),.81,.27)
    white=material('Silkscreen',(.87,.775,.58),.02,.44)
    red=material('Oxblood',(.26,.018,.006),.2,.26,.3)
    jewel=material('Diamond',(.74,.89,1),.16,.08)
    put(bs,'IOR',2.4)
    put(bs,'Transmission Weight',.42)
    amber=material('Amber lens',(.89,.14,.007),.12,.22,.32)
    put(bs,'Emission Color',(1,.135,.006,1))
    put(bs,'Emission Strength',5)
    alu=material('Turned aluminium',(.6,.59,.54),.91,.26)
    radial()
    r=radius(node('TexCoord').outputs['Object'])
    put(bs,'Roughness',add(.185,mul(.155,noise(r,5200,1))))
    panel=material('Smoked champagne',(.195,.17,.132),.78,.33)
    v=node('VectorMath')
    v.operation='MULTIPLY'
    put(v,0,node('TexCoord').outputs['Object'])
    put(v,1,(45,9300,1))
    put(bs,'Roughness',add(.26,mul(noise(v.outputs[0],1),.19)))
    wood=material('Walnut lacquer',(.22,.07,.026),0,.36,.265)
    put(bs,'Coat Roughness',.26)
    tex=texture('veneer.png',node('TexCoord').outputs['UV'])
    put(bs,'Base Color',tex)
    bump(tex,.00012,.33)
    paper=material('Song • letterpress',(.74,.59,.35),0,.63)
    coord=node('TexCoord')
    put(bs,'Base Color',texture('song.png',coord.outputs['Generated']))
    bump(noise(coord.outputs['Object'],7000,1),.000037,.38)

    vinyl=material('Vinyl',(.005,.0055,.007),0,.21,.085)
    put(bs,'Coat Roughness',.19)
    put(bs,'Anisotropic Rotation',.25)
    radial()
    c=node('TexCoord')
    xyz=c.outputs['Object']
    r=radius(xyz)
    mask=node('ValToRGB')
    ramp=mask.color_ramp
    ramp.interpolation='CONSTANT'
    ramp.elements[0].color=(0,0,0,1)
    ramp.elements.remove(ramp.elements[1])
    for start,end in [(59.6,76.2),(77.5,92.6),(94,110.5),(111.8,128.3),(129.6,146.4)]:
        for edge,value in [(start,1),(end,0)]:
            el=ramp.elements.new(edge/160)
            el.color=(value,value,value,1)
    put(mask,0,mul(r,6.25))
    song=mask.outputs[0]
    # A single sparse spiral leads to a locked runout. The dense music
    # bands use a sinusoidal cross-section, with variable modulation.
    sep=node('SeparateXYZ')
    put(sep,0,xyz)
    theta=op('ARCTAN2',sep.outputs[1],sep.outputs[0])
    spiral=op('GREATER_THAN',op('COSINE',add(mul(r,tau/.0017),theta)),.966)
    run=mul(spiral,mul(op('GREATER_THAN',r,.053),op('LESS_THAN',r,.0596)))
    land=add(song,run)
    wave=add(.5,mul(.5,op('SINE',mul(r,tau/.000112))))
    cut=add(mul(song,wave),run)
    dirt=texture('handling.png',c.outputs['Generated'])
    put(bs,'Roughness',add(add(.119,mul(land,add(.034,mul(.085,noise(r,1780,1))))),mul(dirt,.82)))
    dust=op('GREATER_THAN',dirt,.12)
    mix=node('MixRGB')
    put(mix,0,mul(dust,dirt))
    put(mix,1,(.004,.0044,.0056,1))
    put(mix,2,(.28,.26,.22,1))
    put(bs,'Base Color',mix.outputs[0])
    bump(add(mul(-1,cut),mul(3,dirt)),.000014,.47)

    def attribute(key):
        a=node('Attribute')
        a.attribute_type='OBJECT'
        a.attribute_name=key
        return a.outputs['Fac']

    dist=op('SUBTRACT',r,attribute('ember_radius'))
    hot=sat(op('SUBTRACT',1,mul(420,op('ABSOLUTE',dist))))
    tail=mul(sat(add(1,mul(840,dist))),sat(op('SUBTRACT',1,mul(21,dist))))
    flicker=noise(xyz,360,1,True)
    glow=node('MixRGB')
    put(glow,0,hot)
    put(glow,1,(.35,.006,.0006,1))
    put(glow,2,(1,.19,.009,1))
    put(bs,'Emission Color',glow.outputs[0])
    heat=mul(add(mul(hot,29),mul(tail,3.4)),op('POWER',mul(1.76,flicker),3))
    put(bs,'Emission Strength',mul(attribute('ember'),mul(heat,op('POWER',cut,2))))

    def mm(p):
        return tuple(x*S for x in p)

    def link(name,data,parent,p=(0,0,0),mat=None):
        o=bpy.data.objects.new(name,data)
        col.objects.link(o)
        o.parent=parent
        o.location=mm(p)
        if mat:data.materials.append(mat)
        if data is None:o.empty_display_size=.007
        return o

    root=link('Ballad • deck',None,None)

    def mesh(name,par,p,verts,faces,mat,b=0):
        me=bpy.data.meshes.new(name)
        me.from_pydata([mm(v) for v in verts],[],faces)
        me.update()
        o=link(name,me,par,p,mat)
        if b:
            bevel=o.modifiers.new('Edge break','BEVEL')
            bevel.width=S*b
            bevel.segments=3
            bevel.harden_normals=True
            o.modifiers.new('Face normals','WEIGHTED_NORMAL')
        return o

    def slab(name,par,p,outline,h,mat,b=0):
        k=len(outline)
        verts=[(x,y,z) for z in (-h/2,h/2) for x,y in outline]
        faces=[tuple(reversed(range(k))),tuple(range(k,2*k))]
        faces.extend((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))
        return mesh(name,par,p,verts,faces,mat,b)

    def box(name,par,p,dims,mat,b=.25):
        a,h,z=[d/2 for d in dims]
        o=slab(name,par,p,[(-a,-h),(a,-h),(a,h),(-a,h)],z*2,mat,b)
        if mat==wood:
            me=o.data
            uv=me.uv_layers.new()
            for f in me.polygons:
                for i in f.loop_indices:
                    x,y,w=me.vertices[me.loops[i].vertex_index].co
                    if abs(f.normal.z)>.5:u,v=.5+x*2,.5+y*2.5
                    elif abs(f.normal.x)>.5:u,v=.5+y*2,.7+w*7
                    else:u,v=.5+x*2,.36+w*7
                    uv.data[i].uv=(u,v)
        return o

    def lathe(name,par,p,profile,mat,count=96,loop=False):
        # Profile runs up the outer wall, then down the bore.
        verts=[]
        faces=[]
        rings=[]
        for r,z in profile:
            ring=[]
            for i in range(count if r else 1):
                a=tau*i/count
                ring.append(len(verts))
                verts.append((r*cos(a),r*sin(a),z))
            rings.append(ring)
        for ra,rb in zip(rings,rings[1:]+rings[:int(loop)]):
            for i in range(count):
                j=(i+1)%count
                if len(ra)==1:faces.append((ra[0],rb[j],rb[i]))
                elif len(rb)==1:faces.append((ra[i],ra[j],rb[0]))
                else:faces.append((ra[i],ra[j],rb[j],rb[i]))
        o=mesh(name,par,p,verts,faces,mat)
        for f in o.data.polygons:f.use_smooth=abs(f.normal.z)<.99999
        return o

    def cyl(name,par,p,r,h,mat,b=.25,count=80):
        t=h/2
        b=min(b,t*.75,r*.5)
        pr=[(0,-t),(r-b,-t),(r,-t+b),(r,t-b),(r-b,t),(0,t)]
        if not b:pr=[(0,-t),(r,-t),(r,t),(0,t)]
        return lathe(name,par,p,pr,mat,count)

    def ring(name,par,p,r,w,h,mat,count=96):
        a=h/2
        return lathe(name,par,p,[(r,-a),(r,a),(r-w,a),(r-w,-a)],mat,count,True)

    def rod(name,par,start,end,r,mat,count=32,b=.08):
        a,u=Vector(start),Vector(end)
        o=cyl(name,par,(a+u)/2,r,(u-a).length,mat,b,count)
        o.rotation_euler=(u-a).to_track_quat('Z','Y').to_euler()
        return o

    def tube(name,par,pts,r,mat,smooth=False):
        data=bpy.data.curves.new(name,'CURVE')
        data.dimensions='3D'
        data.bevel_depth=S*r
        data.bevel_resolution=5
        data.resolution_u=14
        sp=data.splines.new('BEZIER' if smooth else 'POLY')
        if smooth:
            sp.bezier_points.add(len(pts)-1)
            for bp,pt in zip(sp.bezier_points,pts):
                bp.co=mm(pt)
                bp.handle_left_type=bp.handle_right_type='AUTO'
        else:
            sp.points.add(len(pts)-1)
            for bp,pt in zip(sp.points,pts):bp.co=(*mm(pt),1)
        data.use_fill_caps=True
        return link(name,data,par,mat=mat)

    def screw(par,p,r=2,mat=chrome):
        o=cyl('Slot screw',par,p,r,.72,mat,.16,40)
        box('Cut',o,(0,0,.36),(r*1.65,.39,.05),black,.02)
        o.rotation_euler.z=.13*sum(p)
        return o

    def print_on(par,p,string,size,mat=white):
        data=bpy.data.curves.new('Engraving','FONT')
        data.body=string
        data.size=S*size
        data.align_x='CENTER'
        data.align_y='CENTER'
        data.space_character=1.18
        data.resolution_u=4
        return link(string,data,par,p,mat)

    # Cabinet and suspended motor board
    for x in (-181,181):
        for y in (-139,139):
            cyl('Isolator',root,(x,y,6),24,12,rubber,1.6)
            cyl('Foot collar',root,(x,y,10),25,5,trim,.6)
    box('Shadow line',root,(0,0,14),(442,352,6),black,2)
    box('Bookmatched walnut',root,(0,0,38),(450,360,46),wood,3.3)
    box('Upper reveal',root,(0,0,61),(433,343,3),black,1.4)
    box('Floating deck',root,(0,0,63),(428,338,4),panel,1.85)
    for x in (-177,177):
        box('Hinge shoe',root,(x,170,64),(42,16,6),trim,1)
        rod('Hinge pin',root,(x-17,173,70),(x+17,173,70),4,black)
        for s in (-1,1):
            rod('Knuckle',root,(x+8*s,173,70),(x+15*s,173,70),4.7,silver)
    for x,y in [(-205,158),(-205,-158),(204,158),(204,-158)]:
        screw(root,(x,y,65.28),2.35,trim)
    cyl('Bearing well',root,(CX,CY,65.4),162,1.6,black,.45,n)
    ring('Well trim',root,(CX,CY,66.2),161,.85,.28,brass,n)
    platter=cyl('Platter • spin Z',root,(CX,CY,75),157,16,alu,1,n)
    cyl('Subplatter',platter,(0,0,-8),150,4,trim,.4,256)
    ring('Strobe bed',platter,(0,0,-.2),157.14,2,10.9,trim,n)
    for z in [-6.5,6.2]:
        ring('Bright edge',platter,(0,0,z),157.23,.6,.48,chrome,n)
    # Three different pitches, joined into a single mesh.
    verts,faces=[],[]
    for row,k in enumerate((180,144,216)):
        for i in range(k):
            a=tau*(i+row*.45)/k
            j=len(verts)
            for d,w in [(157,.99),(157.63,.85)]:
                for t in range(12):
                    h=tau*t/12
                    y=cos(h)*w*(1.74 if row==1 else 1.24)
                    verts.append((d*cos(a)-y*sin(a),d*sin(a)+y*cos(a),3.45*(row-1)+w*1.26*sin(h)))
            for t in range(12):
                u=(t+1)%12
                faces.append((j+t,j+u,j+12+u,j+12+t))
            faces.append(tuple(range(j+12,j+24)))
    mesh('Stroboscope • facets',platter,(0,0,0),verts,faces,silver)
    cyl('Rubber mat',platter,(0,0,12),153,8,rubber,.55,n)
    for r in (39,52,70,90,110,130,150,152):
        ring('Mat ribs',platter,(0,0,16),r,1,.22,black,256)

    # Nominal upper surface is 93 mm. Feather the warp out at the label.
    record=lathe('LP • 12 inch',platter,(0,0,18),
        [(3.62,-1.73),(150.6,-1.73),(151,-1.51),(151,-.1),(150.82,.115),
         (149.4,.115),(148.9,0)]+[(148-i*2,0) for i in range(49)]+
        [(51.5,0),(50.8,.045),(50.3,.045),(49.8,0),(3.62,0)],vinyl,n,True)
    for v in record.data.vertices:
        x,y,z=v.co
        v.co.z+=.0002*max(0,(hypot(x,y)-.052)/.099)*sin(2*atan2(y,x))
    record.data.update()
    for key,value,lo,hi in [('ember',0.,0.,1.),('ember_radius',.11,.052,.15)]:
        record[key]=value
        record.id_properties_ui(key).update(min=lo,max=hi,soft_min=lo,soft_max=hi)
    lathe('老歌 • Side A',platter,(0,0,18),[(3.6,.008),(50,.008),(50,.09),(49.92,.14),
        (12,.14),(11.65,.075),(11.35,.075),(11,.14),(3.6,.14)],paper,n,True)
    lathe('Spindle',platter,(0,0,15),[(3.54,0),(3.54,11),(3.43,11.5),(3,11.86),
        (2.5,12),(0,12)],chrome)

    # Recessed speed controls, with radial knurling and index strokes
    def dial(x,y,r,legend,labels,angle):
        seat=link(legend,None,root,(x,y,65))
        cyl('Escutcheon',seat,(0,0,.56),r+2,1.12,black)
        ring('Bezel',seat,(0,0,1.12),r+1.5,.55,.26,brass)
        for i,s in enumerate(labels):
            a=radians(55-110*i/(len(labels)-1))
            print_on(seat,((r+9)*sin(a),(r+9)*cos(a),.1),s,3.9)
        print_on(seat,(0,-r-8,.1),legend,3.4)
        knob=cyl('Knob',seat,(0,0,9),r,15,alu,.85,128)
        knob.rotation_euler.z=radians(angle)
        for i in range(72):
            a=tau*i/72
            box('Knurl',knob,(r*cos(a),r*sin(a),-.1),(.45,.42,11.5),trim,0).rotation_euler.z=a
        ring('Hairline',knob,(0,0,7.51),r-2,.28,.04,trim)
        box('Pointer',knob,(0,r-4,7.56),(1.05,7,.16),red,.06)

    dial(137,-133,15,'SPEED',['45','33','OFF'],0)
    dial(187,-133,14,'PITCH',['+','0','−'],9)
    cyl('Pilot well',root,(100,-135,66),6,2.5,trim,.45)
    ring('Pilot bezel',root,(100,-135,67.4),5,.9,1.2,chrome)
    cyl('Pilot glass',root,(100,-135,67.7),3.96,2.25,amber,.82)
    print_on(root,(100,-147,65.06),'POWER',2.9)
    light=bpy.data.lights.new('Pilot','POINT')
    light.energy=.027
    light.color=(1,.212,.031)
    light.shadow_soft_size=.0045
    lamp=link('Pilot • tungsten',light,root,(100,-135,71))

    # Collar stack, cue lever, arm rest and bearing assembly
    base=link('Arm board',None,root,(PX,PY,65))
    for r,z,h,m in [(37,1.3,2.6,black),(34,4,3,silver),(32,6,2,trim),
                    (27,10.5,7,black),(27.3,14.5,1,chrome),(23,17,4,trim),
                    (18,21,5,silver),(16,25,5,black),(13,29,5,chrome)]:
        cyl('Pivot collar',base,(0,0,z),r,h,m,.45,112)
    for i in range(42):
        a=i*tau/42
        box('VTA',base,(27*cos(a),27*sin(a),10.5),(.24,.47,5 if i%3==0 else 2),white,0).rotation_euler.z=a
    cyl('Cue socket',base,(22,-27,7),6,14,trim)
    rod('Cue lever',base,(22,-27,13),(24,-49,31),1.6,chrome)
    rod('Cue grip',base,(24,-49,31),(25,-57,37.55),2.6,black)
    post=link('Cradle',None,root,(146,-13,65))
    cyl('Socket',post,(0,0,2),10,4,trim)
    cyl('Pillar',post,(0,0,19),4.6,30,silver)
    box('Saddle',post,(0,0,35),(17,7,5),black,1)
    for s in [-1,1]:
        box('Keeper',post,(s*7,0,41),(3,7,11),black,1)
    # The yaw stage is a parent of all moving parts. Vertical compliance
    # samples exactly the same warp as the mesh in platter coordinates.
    yaw=link('Arm • yaw',None,base,(0,0,45))
    yaw.rotation_euler.z=arm_angle(.121)

    box('Yoke bridge',yaw,(0,0,-13),(40,13,6),trim,2)
    for s in (-1,1):
        box('Gimbal fork',yaw,(s*18,0,-1),(6.5,14,26),silver,2.7)
        for start,end,r,m in [(11.4,16,5,chrome),(20,22,6.6,black),(22,23,5,brass),(23,24,3.6,chrome)]:
            rod('Trunnion',yaw,(s*start,0,0),(s*end,0,0),r,m,64,.23)
        box('Pin slot',yaw,(s*24,0,0),(.1,5.5,.59),trim,.04)
    # Read rotation from the parent, keeping travel independent of yaw.
    pivot=yaw
    yaw=link('Bearing • vertical travel',None,pivot)
    x=f'({(PX-CX)*S:g}+{L*S:g}*sin(a))'
    y=f'({(PY-CY)*S:g}-{L*S:g}*cos(a))'
    driver(yaw,'location',
           f'0.0002*max(0,(sqrt({x}**2+{y}**2)-0.052)/0.099)*sin(2*(atan2({y},{x})-spin))',
           [('a',pivot,'rotation_euler[2]'),('spin',platter,'rotation_euler[2]')],2)
    cyl('Gimbal housing',yaw,(0,0,0),13.2,21,trim,1)
    cyl('Azimuth cap',yaw,(0,0,11),11,2.3,alu,.65)
    ring('Bearing race',yaw,(0,0,12.16),8,.65,.12,black)
    screw(yaw,(0,0,12.49),4)
    rod('Tail shaft',yaw,(0,9,0),(0,72,0),6,chrome)
    for y,h,r,m in [(29,7,16,black),(34,3,17,chrome),(47,23,18.4,alu),
                    (59,2,17,trim),(62,4,17.4,alu),(65,2,12,black)]:
        o=cyl('Counterweight',yaw,(0,y,0),r,h,m,.55,112)
        o.rotation_euler.x=-pi/2
    for i in range(60):
        a=tau*i/60
        box('Force scale',yaw,(16*sin(a),29,16*cos(a)),(.31,4.6 if i%5==0 else 2,.21),white,0).rotation_euler.y=a

    # A circular section S-bend with tangent continuity into the bayonet
    def head_xy(y):
        return (-sin(OFFSET)*y,-L+cos(OFFSET)*y,0)
    tube('S arm',yaw,[(0,-7,0),(0,-44,0),(-5,-94,0),(3,-132,0),
         (17.5,-172,0),head_xy(48),head_xy(30)],4.7,chrome,True)
    rod('Ferrule',yaw,(0,-10,0),(0,-26,0),6.25,silver)
    rod('Insulator',yaw,(0,-24,0),(0,-26,0),6.38,black)
    head=link('Offset headshell',None,yaw,(0,-L,0))
    head.rotation_euler.z=OFFSET
    for y1,y2,r,m in [(23,39,6.6,trim),(37,39,6.8,chrome),(26,34,7.1,silver),(22,25,6.85,brass)]:
        rod('Bayonet',head,(0,y1,0),(0,y2,0),r,m,80,.3)
    for i in range(5):
        rod('Grip',head,(0,26.4+1.65*i,0),(0,26.8+1.65*i,0),7.17,trim,64)
    slab('Shell',head,(0,0,.65),[(-9,-6),(-7,-9),(7,-9),(9,-6),(9,13),
         (5,23),(5,26),(-5,26),(-5,23),(-9,13)],3.4,black,.65)
    box('Spine',head,(0,18,2),(7,13,2.3),black,.86)
    for s in (-1,1):
        box('Guide slot',head,(s*6.3,3,2.36),(2.5,15,.095),rubber,.04)
        ring('Washer',head,(s*6.3,4,2.5),2.18,.76,.22,silver,48)
        screw(head,(s*6.3,4,2.96),1.85)
        box('Edge trim',head,(s*8.99,3,.6),(.1,17,.49),silver,.04)
    tube('Finger lift',head,[(7,-1,1),(14,-1,2),(20,-2,9),(28,-3,11)],1.2,silver,True)
    rod('Lift pad',head,(23,-2.5,10.15),(31,-3.5,11.6),1.65,black)
    # Cartridge and suspension. Tip lies precisely 17 mm below tube centre.
    box('Mount',head,(0,4,-2.1),(15.4,20,2.3),trim,.45)
    box('Moving magnet',head,(0,4,-6.05),(13.6,18,6.1),brass,.72)
    box('Shield',head,(0,5,-6.5),(14,13,6.3),black,.55)
    box('Stylus grip',head,(0,.65,-10.05),(12.8,11.4,4.4),red,.69)
    box('Inlay',head,(0,-5.07,-9.9),(7,.08,.45),brass,.025)
    box('Cantilever seat',head,(0,4.6,-12.55),(6,4,1.7),black,.42)
    for x,z,m in [(-3,-5,white),(3,-5,red),(-3,-8,brass),(3,-8,trim)]:
        rod('Contact',head,(x,12,z),(x,16,z),.61,brass,20)
        tube('Lead',head,[(x,16,z),(x*1.3,19,z),(x*.6,23,-3)],.48,m,True)
    rod('Suspension',head,(0,4.2,-13),(0,3.2,-13.64),.86,rubber)
    rod('Cantilever',head,(0,3.55,-13.42),(0,-.25,-15.89),.37,chrome)
    cyl('Collet',head,(0,0,-15.92),.46,.67,brass,.08,32)
    lathe('Diamond',head,(0,0,-17),[(0,0),(.245,.46),(.245,.81),(0,.81)],jewel,12)
    tip=link('Stylus • contact',None,head,(0,0,-17))
    tip.empty_display_size=.0007
    return dict(root=root,platter=platter,record=record,label_radius=.050,
                record_z=Z*S,arm_yaw=pivot,arm_angle=arm_angle,stylus_tip=tip,
                lamp=lamp,mats=mats)



