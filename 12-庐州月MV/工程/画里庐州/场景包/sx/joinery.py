"""Timber at the landing. Dimensions in metres, centred on the original pavilion axes.
The texture follows the actual length and perimeter of every piece. In the two packed
maps red is pigment density, green is paint loss, blue is relief. Values are linear.
"""
import math
import numpy as np

def build(g):
    bpy, S, M, Bag, bev, air, root = (g[k] for k in ('bpy','S','M','Bag','bev','air','SET'))
    import os
    rng=np.random.default_rng(673)
    def finish(m,bsdf):
        air(m.N,m.L,bsdf,.005,.18)
        return m.m
    def coating(name,column):
        m=M(name)
        tex=m.img(os.path.join(root,'cypress.png' if column else 'rails.png'),cs='Non-Color',ext='REPEAT')
        tex.interpolation='Linear'
        tone,loss,relief=m.n('SeparateColor',{0:tex.outputs[0]}).outputs[:3]
        att=m.n('VertexColor',layer_name='Patina').outputs[0]
        value,rub,foot=m.n('SeparateColor',{0:att}).outputs[:3]
        # Old red oxide over dark ground. A check goes through both colours.
        red=m.ramp(tone,(.0,(.006,.003,.003)),(.20,(.024,.0088,.0070)),
                   (.40,(.048,.014,.013)),(.51,(.073,.021,.020)),
                   (.64,(.110,.032,.029)),(.95,(.205,.086,.064)))
        wood=m.ramp(tone,(.02,(.008,.007,.006)),(.31,(.046,.038,.031)),
                    (.50,(.122,.112,.103)),(.72,(.211,.194,.175)),(.97,(.35,.31,.27)))
        worn=m.step(m.add(m.add(loss,m.mul(rub,.73)),m.mul(m.sub(tone,.50),1.48)),.19,.79)
        colour=m.mix(worn,red,wood)
        tint=m.n('HueSaturation',{'Value':m.mul(value,m.sub(1.,m.mul(.19,foot))),
                                 'Color':colour,'Saturation':.915}).outputs[0]
        rough=m.add(m.sub(.62,m.mul(rub,.16)),m.add(m.mul(loss,.15),m.mul(foot,.19)))
        normal=m.bump(m.sub(relief,m.mul(.13,worn)),.62,.00165 if column else .0011)
        return finish(m,m.bsdf(tint,rough,normal,.26))
    colmat=coating('朱漆 · 柱身',True)
    longmat=coating('朱漆 · 槛与楣',False)
    m=M('榫肩 · 横断年轮')
    uv=m.n('SeparateXYZ',{0:m.co('UV')}).outputs
    radius=m.mt('SQRT',m.add(m.mt('POWER',m.mt('ABSOLUTE',uv[0]),2.),m.mt('POWER',m.mt('ABSOLUTE',uv[1]),2.)))
    pore=m.noise(230.,d=2)
    ring=m.mt('SINE',m.add(m.mul(radius,1350.),m.mul(pore,2.7)))
    shade=m.add(m.mul(pore,.61),m.mul(m.add(ring,1.),.145))
    end=finish(m,m.bsdf(m.ramp(shade,(.18,(.027,.013,.008)),(.74,(.113,.065,.038))),.77,m.bump(shade,.32,.0008),.14))
    m=M('青灰石 · 素覆盆')
    stonef=m.noise(16.,(1.,1.,2.8),5)
    grains=m.noise(232.,d=3)
    z=m.xyz()[2]
    damp=m.step(z,1.11,1.29,.45,1.)
    colour=m.ramp(m.mul(m.add(m.mul(stonef,.66),m.mul(grains,.34)),damp),
                  (.15,(.024,.029,.026)),(.45,(.099,.106,.098)),(.73,(.195,.196,.173)))
    drum=finish(m,m.bsdf(colour,.81,m.bump(m.add(stonef,m.mul(grains,.32)),.46,.0026),.15))
    m=M('榫眼内壁')
    shadow=finish(m,m.bsdf((.008,.0045,.003),.84,spec=.09))
    # All faces are wound outward. At each tenon a section is actually removed
    # from the shaft and returned inwards, leaving a narrow dark clearance.
    vertices=[]; faces=[]; coords=[]; materials=[]; attrs=[]; smooth=[]
    Z=np.array([0.,0.,1.])
    def vert(pt,uv,tint=1.,wear=0.,wet=0.):
        i=len(vertices);vertices.append(pt);coords.append(uv);attrs.append((tint,wear,wet,1.));return i
    def face(ix,mat=0,sm=True):
        faces.append(ix);materials.append(mat);smooth.append(sm)
    def commit(name,mat):
        me=bpy.data.meshes.new(name)
        me.from_pydata(np.asarray(vertices).tolist(),[],faces)
        for q in (mat,end,shadow):me.materials.append(q)
        me.polygons.foreach_set('material_index',np.asarray(materials,'i'))
        me.polygons.foreach_set('use_smooth',np.asarray(smooth,bool))
        ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix)
        me.uv_layers.new(name='grain').data.foreach_set('uv',np.asarray(coords,'f')[ix].ravel())
        me.color_attributes.new('Patina','FLOAT_COLOR','POINT').data.foreach_set('color',np.asarray(attrs,'f').ravel())
        ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob);me.update()
        for a in [vertices,coords,faces,materials,attrs,smooth]:a.clear()
        return ob
    # outward viewing normals, endpoints of each bay
    bays=[]
    for a,b in zip((-2.35,-.80,.80),(-.80,.80,2.35)):
        bays.append(((a,2.1),(b,2.1),(0,1)))
    bays.extend([((-2.35,-2.1),(-.8,-2.1),(0,-1)),
                 ((2.35,-2.1),(2.35,0),(1,0)),((2.35,0),(2.35,2.1),(1,0))])
    # height, transverse offset, rail width, depth, tenon width, tenon height
    levels=[(2.052,0.,.085,.072,.039,.036),(1.795,-.029,.040,.036,.018,.021),
            (1.609,-.052,.065,.048,.026,.029)]
    holes={}
    for a,b,n in bays:
        for p,q in [(a,b),(b,a)]:
            d=np.subtract(q,p);ang=math.atan2(d[1],d[0])
            side=np.sign(d[0]*n[1]-d[1]*n[0])
            for z,off,wd,ht,tw,th in levels:
                ar=ang+math.asin(off*side/.110)
                da=math.asin((tw*.5+.0015)/(.11*math.cos(ar-ang)))
                holes.setdefault(p,[]).append((ar,da,z,th*.5+.0015))
    B=Bag();plinth=Bag()
    xs=(-2.35,-.8,.8,2.35);ys=(-2.1,0.,2.1)
    for x in xs:
        for y in ys:
            if y==0 and abs(x)<1:continue
            J=holes.get((x,y),[])
            phase=rng.uniform(0,math.tau);u0=rng.uniform(0,1)
            tint=rng.uniform(.84,1.08);r0=rng.uniform(.1065,.110)
            if x==.8 and y==2.1:u0=.096;tint=1.04
            plinth.box((x,y,1.133),(.448,.448,.074),rng.uniform(-.008,.008))
            B.lathe([(0,1.163),(.194,1.163),(.198,1.169),(.199,1.178),
                     (.196,1.184),(.181,1.189),(.177,1.195),(.179,1.2),
                     (.179,1.209),(.176,1.218),(.170,1.228),(.158,1.24),
                     (.146,1.248),(.134,1.253),(.13,1.258),(.13,1.263),
                     (.138,1.266),(.14,1.273),(.14,1.283),(.135,1.29),(.118,1.292),(0,1.292)],(x,y,0),64)
            low=-.79;high=low+math.tau
            A=list(np.linspace(low,high,81));H=[1.291,1.294,1.302,1.317,*np.linspace(1.341,3.397,35),3.416,3.43]
            def angle(t):return (t-low)%math.tau+low
            for a,da,z,dz in J:
                A.extend([angle(a-da),angle(a+da)])
                H.extend([z-dz,z+dz,z-dz-.008,z+dz+.008,z-.049,z+.049])
            A=sorted(set(round(t,7) for t in A));H=sorted(set(round(t,7) for t in H))
            ii=np.empty((len(A),len(H)),int)
            def Ad(x,a):return (x-a+math.pi)%math.tau-math.pi
            for i,ang in enumerate(A):
                ca,sa=math.cos(ang),math.sin(ang)
                for j,z in enumerate(H):
                    h=(z-1.291)/2.139
                    r=r0+.0048*math.sin(math.pi*h)-.0103*h*h
                    r+=.00113*math.cos(3.*ang+phase+.9*h)+.00057*math.sin(7*ang+phase-1.3*h)+.00034*math.cos(19*ang-2.*h+phase)
                    r-=max(0.,1.298-z)*.34
                    pt=(x+ca*r+.0013*math.sin(5*h+phase),y+sa*r+.0016*math.sin(h*math.pi),z)
                    az=max([math.exp(-((Ad(ang,a)/(.35+da))**2+((z-zh)/(.045+dz))**2)) for a,da,zh,dz in J] or [0.])
                    damp=max(0.,1.-h*6.6)
                    pressure=.12*math.exp(-((z-2.17)/.16)**2)*max(0.,-sa)
                    ii[i,j]=vert(pt,(u0+(ang-low)/math.tau,(z-1.26)/2.2),
                                tint*(1.-.60*az)*(.50 if j==0 else .80 if j==1 else 1.),pressure,damp)
            mask=np.zeros((len(A)-1,len(H)-1),bool)
            for i in range(len(A)-1):
                for j in range(len(H)-1):
                    a=(A[i]+A[i+1])*.5;h=(H[j]+H[j+1])*.5
                    mask[i,j]=any(abs(Ad(a,b))<w and abs(h-z)<dz for b,w,z,dz in J)
            for i in range(len(A)-1):
                for j in range(len(H)-1):
                    q=(ii[i,j],ii[i+1,j],ii[i+1,j+1],ii[i,j+1])
                    if not mask[i,j]:face(q);continue
                    back=[vert((np.array(vertices[k])-[x,y,0])*[.41,.41,1]+[x,y,0],(0,0)) for k in q]
                    face(back,2,False)
                    for k,(a,b) in enumerate([(i,j-1),(i+1,j),(i,j+1),(i-1,j)]):
                        if not mask[a%len(mask),b]:face((q[k],q[(k+1)%4],back[(k+1)%4],back[k]),2,False)
    post_object=commit('圆柱 · 柱眼与收分',colmat)
    B.done(drum,True);bev(plinth.done(drum),.009,3)

    # Sweep a radiused section about a centre line. Extra rings at the cut ends
    # catch light on the bevel. Separate cap UVs carry the end grain across the face.
    def sweep(path,side,w,h,r,wear=.0,shade=1.,edge=.0012,socket=None):
        points=np.array(path,dtype=float)
        d=np.linalg.norm(np.diff(points,axis=0),axis=1)
        ar=np.r_[0.,np.cumsum(d)];length=ar[-1];edge=min(length*.085,edge,w*.105,h*.105)
        steps=np.unique(np.r_[ar,edge*.30,edge,min(length*.20,.032),length*.5,
                            length-min(length*.20,.032),length-edge,length-edge*.30])
        P=np.stack([np.interp(steps,ar,j) for j in points.T],1)
        D=np.gradient(P,axis=0)
        D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1.e-12)
        X=np.cross(D,side);X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1.e-12)
        Y=np.cross(X,D)
        profile=[]
        for idx,(sg,sk) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for theta in np.linspace(idx*math.pi/2,(idx+1)*math.pi/2,4 if r>=.005 else 3):
                xi=(w*.5-r)*sg+r*math.cos(theta);yi=(h*.5-r)*sk+r*math.sin(theta)
                pressure=max(.08,math.sin(theta))**.55
                if abs(math.sin(theta))<.01 and sk==1:pressure=.39
                profile.append((xi,yi,pressure))
        profile.append(profile[0])
        uv0,uv1=rng.random(2)
        dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array(profile)[:,:2],axis=0),axis=1))]
        j=len(steps);n=len(profile);tint=shade*rng.uniform(.91,1.08)
        I=np.empty((j,n),int)
        a=rng.uniform(.7,1.34)
        for i,s in enumerate(steps):
            g0=min(s,length-s)
            fade=.57+.43*min(1,g0/.032)
            inset=max(0.,1-g0/edge)**1.75*edge
            for k,(u,v,p) in enumerate(profile):
                pt=P[i]+u*(1.-2.*inset/w)*Y[i]+v*(1.-2.*inset/h)*X[i]
                if socket is not None:
                    off,radius=socket
                    seam=math.sqrt(max(.001,radius**2-(off+u)**2))
                    pt=pt+D[i]*(seam-.108)*max(0.,1.-s/length)
                I[i,k]=vert(pt,(uv0+dist[k]/.742,uv1+s/2.20),tint*fade,wear*p*(.50+.50*math.sin(s*6*a+uv1*6.)**2))
        for i in range(j-1):
            for k in range(n-1):face([I[i,k],I[i,k+1],I[i+1,k+1],I[i+1,k]])
        for i in (0,j-1):
            cap=[vert(vertices[I[i,k]],(profile[k][0]*.82+.012,profile[k][1]+.008)) for k in range(n-1)]
            face(cap if i else cap[::-1],1,False)
    for k,(a,b,n) in enumerate(bays):
        A=np.array([*a,0.]);B=np.array([*b,0.]);N=np.array([*n,0.])
        length=np.linalg.norm(B-A);D=(B-A)/length
        def pt(s,y,z):return A+D*s+N*y+Z*z
        def beam(left,right,y,z,w,h,r=.004,wear=.14,shade=1.):
            side=np.cross(Z,D)
            sweep([pt(left,y,z),pt(right,y,z)],side,w,h,r,wear,shade)
        for j,(z,off,wd,ht,tw,th) in enumerate(levels):
            beam(.112,length-.112,off,z,wd,ht,(.024,.008,.007)[j],(.87,.32,.25)[j],1.-j*.09)
            for x,d in ((0.,1.),(length,-1.)):
                # projecting tenon behind a haunched shoulder
                beam(x+d*.054,x+d*.136,off,z,tw,th,.001,.02,.62)
                sweep([pt(x+d*.108,off,z),pt(x+d*.133,off,z)],N,wd+.003,ht+.004,
                      .007,.25,.93,socket=(off,.1085))
        # A shallow swept gooseneck, tenoned to sill and hand rail.
        def curve(q):return -.052+.052*q+.003*math.sin(q*math.pi)+.028*math.sin(q*math.pi)*math.sin((q-.41)*math.pi)
        ends=np.linspace(.182,length-.182,round((length-.364)/.173)+1)
        for j,x in enumerate(ends):
            thick=j in (0,len(ends)-1)
            x+=rng.uniform(-.002,.002);ch=rng.uniform(-.002,.002)
            w=.043 if thick else rng.uniform(.026,.030)
            path=[pt(x+ch*u,curve(u),1.629+.394*u) for u in np.linspace(0,1,12)]
            sweep(path,D,w,.044 if thick else .031,.005,.32,.97)
        # Small wooden angle braces. The scallop is cut into the lower edge.
        for start,sign in ((.105,1.),(length-.105,-1.)):
            profile=[(0,0),(.176,0),(.168,-.016),(.125,-.019),(.100,-.031),
                     (.081,-.049),(.055,-.064),(.037,-.096),(.031,-.126),(.012,-.138),(0.,-.138)]
            U=[]
            for side in (-1,1):
                U.append([vert(pt(start+sign*x,side*.021,2.018+y),(.12-y,.30+x),.76,.13) for x,y in profile])
            for j in range(len(profile)):
                a0=j-1;face((U[0][a0],U[0][j],U[1][j],U[1][a0]),0,False)
            face(U[0],0,False);face(U[1][::-1],0,False)
        # Separate seat planks. The open joints are above trestles and a far apron.
        right=length-(.427 if k==5 else .059)
        for i in range(3):
            y=-.349+.119*i
            a0=.063 if i!=2 else .112
            b0=right if i!=2 else min(right,length-.112)
            beam(a0,b0,y,1.562+rng.uniform(-.0012,.0012),.114,.051,.007,.64 if i==0 else .52,.84)
        beam(.11,right,-.357,1.486,.042,.096,.005,.24,.79)
        beam(.11,right,-.111,1.486,.042,.096,.005,.13,.73)
        beam(.12,right,-.322,1.465,.039,.020,.004,.21,.68)
        for a0 in np.linspace(.207,right-.154,3):
            for y in (-.352,-.13):
                sweep([pt(a0,y,1.107),pt(a0,y,1.535)],D,.066,.067,.005,.08,.78)
            sweep([pt(a0,-.410,1.510),pt(a0,-.055,1.510)],D,.064,.054,.004,.22,.78)
            sweep([pt(a0,-.382,1.202),pt(a0,-.096,1.202)],D,.045,.058,.004,.12,.71)
        beam(.207,right-.154,-.352,1.226,.045,.056,.004,.085,.7)
    for y in (-2.1,2.1):
        for z,x,w,h in [(3.27,2.62,.124,.25),(3.02,2.45,.056,.075),(3.62,2.6,.12,.15)]:
            sweep([(-x,y,z),(x,y,z)],(0,1,0),w,h,.006,.10,.70)
        sweep([(-2.95,y*1.18,3.62),(2.95,y*1.18,3.62)],(0,1,0),.10,.12,.006,.095,.67)
    for x in (-2.35,2.35):
        for z,y,w,h in [(3.27,2.35,.124,.25),(3.02,2.2,.056,.075),(3.62,2.35,.12,.15)]:
            sweep([(x,-y,z),(x,y,z)],(-1,0,0),w,h,.006,.1,.7)
        sweep([(x*1.16,-2.7,3.62),(x*1.16,2.7,3.62)],(-1,0,0),.10,.12,.006,.10,.68)
    rail_object=commit('坐槛 · 梁楣与榫肩',longmat)
    # This is the glancing bounce from the water, not a second key for the silk.
    # Limit the bounce card to timber when the mounted picture is on its hooks.
    if not g.get('IS_EXIT'):
        receivers=bpy.data.collections.new('隔水反光 · 受光木作')
        for obj in (post_object,rail_object):receivers.objects.link(obj)
    # Cool reflection of the water grazing the outside, with localised lantern fill.
    for pos,aim,power,colour,width,height in [
            ((2.97,2.98,2.45),(.85,2.1,2.30),20.,(.48,.69,1.),.65,2.05),
            ((1.58,2.95,2.63),(2.35,2.1,2.22),7.0,(.46,.68,1.),.52,1.62),
            ((-.29,1.31,2.40),(.86,2.10,2.25),5.2,(1.,.63,.48),.60,1.34)]:
        l=bpy.data.lights.new('檐下反光','AREA');l.energy=power;l.color=colour
        l.shape='RECTANGLE';l.size=width;l.size_y=height
        ob=bpy.data.objects.new('檐下反光',l);S.collection.objects.link(ob)
        if not g.get('IS_EXIT'):
            ob.light_linking.receiver_collection=receivers
        ob.location=pos;ob.rotation_euler=(g['Vector'](aim)-g['Vector'](pos)).to_track_quat('-Z','Y').to_euler()
