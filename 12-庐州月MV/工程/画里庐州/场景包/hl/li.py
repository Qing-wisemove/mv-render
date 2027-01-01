def tree_mats():
    m=M('苍皮 · 湿痕')
    n=m.noise(6.,(1.,1.,.16),5,dist=.55)
    bark=m.ramp(n,(.25,(.006,.005,.004)),(.54,(.036,.020,.014)),(.74,(.105,.089,.065)))
    dark=m.out(air(m,m.bsdf(bark,.40,m.bump(n,.51,.007)),FOG,.0055,.69,2.3))
    mats=[dark]
    for leaf in (True,False):
        m=M('翻叶' if leaf else '迎月 · 梨白')
        geom=m.n('NewGeometry')
        info=m.n('ObjectInfo')
        island=geom.outputs['Random Per Island']
        tone,flash,tilt=m.n('SeparateColor',{0:info.outputs['Color']}).outputs[:3]
        t=m.add(m.mul(tone,.43),m.add(m.mul(island,.44),m.mul(info.outputs['Random'],.13)))
        c=(m.mix(t,(.025,.057,.041),(.20,.33,.136)) if leaf else
           m.ramp(t,(.09,(.154,.241,.213)),(.49,(.515,.614,.585)),(.89,(.96,.943,.84))))
        nz=m.n('SeparateXYZ',{0:geom.outputs['Normal']}).outputs[2]
        up=m.step(m.xyz('Generated')[2],.35,.97,.22,1.)
        # The wet top faces glint in patches. Short fruiting wood reacts faster
        # than the bole. In the foreground the individual blades roll as well.
        catch=m.step(m.add(nz,m.mul(tilt,.53)),.06,1.24,.17,1.)
        roll=m.mul(flash,m.mul(up,m.add(.46,m.mul(island,.81))))
        direct=m.mul(roll,m.add(.29,m.mul(catch,1.16)))
        c=m.mix(m.mul(direct,.48),c,(.43,.68,.58) if leaf else (.94,.99,.93))
        wet=m.bsdf(c,m.sub(.54,m.mul(flash,.29)),spec=.25)
        s=m.mixsh(.34,wet,m.n('BsdfTranslucent',{'Color':c}).outputs[0])
        sc=m.add(m.mul(up,.035 if leaf else .116),m.mul(direct,.45 if leaf else 1.04))
        silver=m.mix(.5,c,(.25,.50,.41) if leaf else (.71,.88,.94))
        s=m.n('AddShader',{0:s,1:m.n('Emission',{0:silver,1:sc}).outputs[0]}).outputs[0]
        mats.append(silent(m.out(air(m,s,FOG,.0065,.82,3.))))
    return mats

class Parts:
    """Packed batches of repeated botanical parts with a per-vertex bending mode."""
    def __init__(self):
        self.xyz=[]; self.modes=[]; self.faces=[]; self.which=[]; self.n=0
    def push(self,q,faces,mat,flex=None):
        n,v,_=q.shape
        self.xyz.append(q.reshape(-1,3))
        self.modes.append(np.zeros((n*v,3),'f') if flex is None else flex.reshape(-1,3))
        for face in faces:
            f=self.n+np.arange(n,dtype=np.int32)[:,None]*v+A(face,'i')
            self.faces.append(f)
            self.which.append(np.full(n,mat,'i'))
        self.n+=n*v
    def finish(self,b,mats,tag):
        P=np.concatenate([np.concatenate(b.V),*self.xyz]).astype('f')
        faces=b.F+[tuple(i) for f in self.faces for i in f+b.n]
        me=bpy.data.meshes.new(tag)
        me.from_pydata(P.tolist(),[],faces)
        for mat in mats:me.materials.append(mat)
        me.polygons.foreach_set('material_index',np.concatenate([np.zeros(len(b.F),'i'),*self.which]))
        me.polygons.foreach_set('use_smooth',np.arange(len(faces))<len(b.F))
        me.update()
        return me,P,np.concatenate([np.zeros((b.n,3),'f'),*self.modes]).astype('f')

def pear(seed,lod,mats):
    """An open vase, a high leader, an old slanting trunk, or a low spreading
    tree. Crooks, secondary forks and fruiting spurs share their end points."""
    r=np.random.default_rng(3149+seed)
    B=Bag(); parts=Parts()
    habit=seed%6
    wide=[1.19,.83,.97,1.29,.91,1.12][habit]
    high=[.83,1.28,1.08,.74,1.13,.96][habit]
    lift=[.14,.45,.18,-.18,.36,-.10][habit]
    lean=[.24,.16,-.41,.61,-.12,.43][habit]
    phase=r.uniform(0,tau)
    def hor(a):return X*cos(a)+Y*sin(a)
    def curve(a,b,d,arch,n,rough):
        t=np.linspace(0.,1.,n)[:,None]
        w=t*(1.-t)*4
        return a+t*(b-a)+w*(d+Z*arch+r.normal(0,rough,(n,3)))
    t=np.linspace(0,1,10)[:,None]
    h=r.uniform(2.25,2.89)*high**.45
    trunk=Z*(h*t-.24*(1-t))+X*(lean*t+.144*np.sin(t*6.7)*t)+Y*(.12*np.sin(t*6+phase))
    trunk+=r.normal(0,.053,(len(t),3))*[1,1,.35]
    diam=r.uniform(.116,.183)
    B.tube(trunk,diam*np.interp(t[:,0],[0,.12,.36,.7,1],[1.56,1.27,.97,.8,.38]),(5,8,13)[lod])
    if lod:
        for k in range(6):
            v=hor(k*2.4)
            B.tube([trunk[2],trunk[1]+v*.21,trunk[0]+v*r.uniform(.43,.86)],(.132,.095,.019),5)
    fruit=[]
    count=int(r.integers(6,9))+(lod==2)
    for j in range(count):
        ang=phase+2.39996*j+r.normal(0,.32)
        out=hor(ang);tang=hor(ang+pi/2)
        start=trunk[int(5+4*j/(count-1))]
        length=r.uniform(1.48,2.56)*wide*(1.-.38*j/count)
        rise=(r.uniform(.49,1.50)+1.31*j/count)*high
        end=start+out*length+Z*rise+X*.44*lean
        limb=curve(start,end,-out*r.uniform(.19,.60)+tang*r.uniform(-.30,.33),r.uniform(.03,.50),8,.086)
        B.tube(limb,np.linspace(diam*r.uniform(.38,.70),.024,8),(4,6,9)[lod])
        for k in range((3,5,6)[lod]):
            node=(3,5,7)[k] if not lod else min(7,2+k)
            a=limb[node]
            az=ang+(-1)**k*r.uniform(.24,1.54)
            l=r.uniform(.51,1.16)*wide
            reach=hor(az)*l
            q=a+reach+Z*(r.uniform(-.24,.81)+lift+.3*j/count)
            side=curve(a,q,hor(az-.91)*r.uniform(-.21,.1),r.uniform(.09,.35),5,.065)
            B.tube(side,np.linspace(.039,.008,5),3 if not lod else 5)
            if r.random()<.065:continue   # last winter's bare wood
            # Fruit is carried in short, irregular fans, not on a crown envelope.
            for g in range((2,3,5)[lod]):
                u=side[4-g%3]
                w=hor(az+r.uniform(-1.37,1.37))*r.uniform(.21,.60)
                v=u+w+Z*r.uniform(-.19,.49)
                mid=u+.51*(v-u)-Z*r.uniform(.015,.13)+hor(az-.81)*.055
                B.tube([u,mid,v],(.014,.008,.003),3 if lod<2 else 4)
                for f in np.linspace(.14,1.,(2,4,6)[lod]):
                    if r.random()<.13:continue
                    joint=(u+(mid-u)*f*2 if f<.5 else mid+(v-mid)*(2*f-1))
                    fruit.append(joint)
                if lod==2 and r.random()<.51:
                    B.tube([mid,mid+w*.48+Z*.13,mid+w*.82+Z*.25],(.008,.005,.0018),4)
                    fruit.extend([mid+w*.48+Z*.13,mid+w*.82+Z*.25])
    pts=A(fruit)
    # LOD 0 and 1 aggregate closely spaced blossoms into faceted corymbs.
    # Near the lens five independently cupped petals surround each open eye.
    for mat in (1,2):
        num=(2,3,4)[lod] if mat==2 else (1,2,2)[lod]
        a=np.repeat(pts,num,axis=0)
        n=len(a)
        d=unit(r.normal(0,1,(n,3))+[0,0,.34 if mat==2 else -.12])
        u=unit(np.cross(d,[.29,.83,.44]));v=np.cross(d,u)
        w=r.uniform(.62,1.37,(n,1))
        if mat==1:
            L=w*(.237,.131,.106)[lod]
            f=a+d*L
            b=a+L*(.58*d-.09*v)
            Q=np.stack((a,b+u*L*.245,f,b-u*L*.245,b+.088*L*v),1)
            parts.push(Q,[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],1,(Q-a[:,None,:])@A([[0,.17,-.38],[0,0,-.48],[.21,.22,0]]))
            continue
        offset=(.114,.073,.048)[lod]
        c=a+(d+.4*Z)*r.uniform(.24,1.12,(n,1))*offset
        if lod==2:
            parts.push(np.stack([a,a+u*.002,c],1),[[0,1,2]],0)
            length=w*.0265
            phase0=r.uniform(0,tau,(n,1))
            for j in range(5):
                angle=phase0+j*tau/5
                e1=length*(u*np.cos(angle)+v*np.sin(angle))
                e2=length*(v*np.cos(angle)-u*np.sin(angle))
                b=c+e1*.61+d*.19*length
                Q=np.stack([c,b+e2*.39,c+e1+length*d*.28,b-e2*.39,b-d*.098*length],1)
                parts.push(Q,[[0,1,4],[1,2,4,3],[3,0,4]],2,(Q-c[:,None,:])@A([[0,.22,-.33],[0,0,-.81],[0,.81,0]]))
            b=c+d*length*.17
            parts.push(np.stack([b+u*.005,b+v*.005,b-u*.005,b-v*.005],1),[[0,1,2,3]],0)
        else:
            L=w*(.109,.061)[lod]
            b=c+d*L*.3
            Q=np.stack([a,b+L*u,b+(.35*u+.86*v)*L,b-u*.84*L,b-v*.96*L],1)
            parts.push(Q,[[0,1,2],[0,2,3],[0,3,4],[0,4,1]],2,(Q-a[:,None,:])@A([[0,0,-.31],[0,0,-.81],[0,.6,0]]))
    return (*parts.finish(B,mats,'梨树 %d · %02d'%(lod,seed)),pts)

class Orchard:
    def __init__(self):
        r=np.random.default_rng(46018)
        mats=tree_mats()
        models=[pear(j,0,mats)[0] for j in range(18)]
        self.items=[];self.near=[];self.nodes=[]
        marks=[]
        def tree(s,y,dist,k,rot,model,lod=0):
            x=float(riverbank(y,s)+s*dist)
            zz=float(ground(x,y,s))
            base=A([x,y,zz-.142])
            scale=A([k*r.uniform(.86,1.13),k*r.uniform(.86,1.13),k*r.uniform(.90,1.13)])
            if lod:me,p,bend,pts=pear(model,lod,mats)
            else:me=models[model]
            o=link(bpy.data.objects.new(('山梨','岸梨','老梨')[lod],me))
            o.location=base;o.scale=scale;o.rotation_mode='ZXY'
            o.rotation_euler.z=rot
            tone=np.clip(.20+.63*model%1*.45+r.uniform(-.14,.21)+.12*lod+.13*sin(x*.093+y*.16),.07,1.)
            stiff=r.uniform(.74,1.28)*(.91+.036*(model%6))
            if lod:
                o.shape_key_add(name='无风')
                key=o.shape_key_add(name='枝梢下压')
                key.slider_min=-2.;key.slider_max=2.
                h=np.maximum(p[:,2:3]-.70,0)
                arm=np.sqrt(np.sum(p[:,:2]**2,axis=1,keepdims=True))
                tip=np.clip((arm-.8)*.43+.14*(h-2.),0,1)
                w=(h/5.1)**1.83
                ca,sa=cos(rot),sin(rot)
                d=A([ca*.65+sa*.75,-sa*.65+ca*.75,0])
                pushed=p+(.24*w+.17*tip)*d-Z*(.24*w+.38*tip)+bend*.87
                key.data.foreach_set('co',pushed.astype('f').ravel())
                tipkey=o.shape_key_add(name='叶底翻银')
                tipkey.slider_min=-2.;tipkey.slider_max=2.
                tipkey.data.foreach_set('co',(p+.67*bend+.085*tip*d-.070*tip*Z).astype('f').ravel())
                self.near.append((len(self.items),key,tipkey))
                basis=A([[ca,sa,0],[-sa,ca,0],[0,0,1.]])
                self.nodes.append((len(self.items),base,(pts*scale)@basis,s))
            self.items.append((o,rot,tone,k,stiff,x,y,lod))
            marks.append((x,y,k))
        # Hand placed at the waterline. The low trees overhang the channel
        # for a moment, the far trees hide the ends of the timber bridge.
        for args in [(-1,11.2,2.08,1.03,-.50,3),(1,14.9,2.13,1.03,2.91,7),(-1,18.4,2.07,1.01,.17,14),
                     (1,20.9,1.91,.84,2.67,12)]:
            tree(*args,2)
        for j,(s,y,d,k) in enumerate([(-1,6.7,2.2,1.11),(1,8.7,2.4,1.03),(-1,14.9,3.4,1.17),(1,11.8,5.3,1.2),
             (-1,19.4,5.8,1.13),(1,17.5,4.6,1.06),(-1,22.5,2.05,1.15),(1,23.9,2.2,1.04),(-1,26.8,2.4,1.08),
             (1,27.6,3.3,1.02),(-1,31.5,3.21,1.17),(1,33.3,2.45,1.02),(-1,37.2,1.7,1.14),(1,39.1,2.2,1.14)]):
            tree(s,y,d,k,r.uniform(-pi,pi),36+j,1)
        for s in (-1,1):
            for i in range(118):
                y=r.uniform(6,52);d=r.uniform(2.3,23.)
                x=riverbank(y,s)+s*d
                if min(abs(y-45),abs(y-42.1-s*2.5))<2 and d<5:continue
                if any((x-a)**2+(y-b)**2<12.4 for a,b,_ in marks):continue
                tree(s,y,d,r.uniform(.77,1.38),r.uniform(-pi,pi),int(r.integers(18)))
        self.solve()
        print('C46 TREES',len(self.items),'3 close / 30 middle / 18 linked habits',flush=True)
    def solve(self):
        # Semi-implicit integration at 192 Hz. Two driven, damped modes; mass,
        # flexural stiffness and the local pressure history are per tree.
        sz,k,x,y,lod=A([q[3:] for q in self.items]).T
        phase=.43*x+.113*y
        start=front(x,y)
        self.arrival=start
        omega=tau*(1.31*np.sqrt(k)/sz**.73)
        q=np.zeros_like(x);v=q.copy();a=q.copy();b=q.copy()
        self.seq=[];dt=1/(FPS*8)
        for i in range(8*N):
            t=i*dt
            u=t-start
            pressure=(np.exp(-((u-.083)/.188)**2)+.36*np.exp(-((u-.575)/.113)**2)+
                      .125*np.exp(-((u-.919)/.22)**2))
            pressure*=.84+.11*np.cos(phase+u*5.1)+.06*np.sin(y*.50-3.2*u)
            pressure+=.014*np.sin(2.1*t+phase)
            force=pressure*np.clip(sz**.68/k,.61,1.20)
            v+=dt*(omega**2*(force-q)-.77*omega*v)
            q+=dt*v
            om=omega*2.72
            b+=dt*(om**2*(force-a)-.67*om*b)
            a+=dt*b
            if i%8==0:
                glow=np.clip(a*.68+q*.45+.011*b,0,1)
                self.seq.append(np.stack([q,a,glow],1).copy())
        self.seq=np.stack(self.seq)
    def at(self,f):
        row=self.seq[f].tolist()
        for (o,rot,tone,sz,k,x,y,lod),(q,a,g) in zip(self.items,row):
            bend=.024 if lod else .097
            o.rotation_euler=(-bend*q*.76,bend*q*.65,rot)
            o.color=(tone,g,.5+.42*a,1.)
        for i,key,tip in self.near:
            q,a,g=row[i]
            key.value=q;tip.value=a-.55*q


class Lamps:
    def __init__(self):
        # Reuse the c12 three rings, petals and lamp flame, with a cork float.
        ctx=globals().copy()
        code=source('c12')
        exec(code[code.index('rl=np.random.default_rng(17)'):code.index('while len(LAMPS)<250')],ctx)
        for mat in (ctx['LOT'],ctx['lc']):silent(mat)
        B=Bag()
        B.lathe([(0,-.028),(.069,-.024),(.082,.012),(.079,.023),(0,.024)],(0,0,0),12)
        o=B.done(plain('灯托',(.042,.016,.011),(.23,.088,.034),12,.43,.3))
        o.hide_render=True; cork=o.data
        self.rows=[]
        r=np.random.default_rng(454)
        # Lotus clusters pass under different bays and never touch a post.
        for j,(x,y,w) in enumerate([(-3.95,26.6,1.10),(-3.18,27.9,1.02),(-1.86,30.3,1.01),
                    (-3.46,32.05,1.17),(4.7,29.6,.98),(4.01,32.9,1.19),(4.58,33.9,.95),
                    (5.84,37.7,1.00),(.92,36.70,1.19),(-.83,35.20,1.16),(-1.73,37.55,.92),(-6.95,39.2,.89),
                    (-6.63,40.3,1.05),(-.46,51.1,1.12),(2.55,49.4,1.03),(8.21,51.7,1.04)]):
            flower=put(ctx['LM'][j%4],(x,y,0),k=w)
            core=put(ctx['cm'].data,(0,0,.027),k=1.35)
            foot=put(cork,(0,0,0))
            core.parent=foot.parent=flower
            lamp=None
            if j in (0,3,5,8,9):
                lamp=light('POINT',(0,0,.102),None,.71,(1.,.25,.075),.055,'莲心')
                lamp.parent=flower
            self.rows.append((x,y,flower,core,lamp,r.uniform(0,tau),r.uniform(.68,1.37),float(front(x,y))))
    def at(self,t):
        for x,y,o,cr,l,ph,k,travel in self.rows:
            q=t-travel
            wind=exp(-((q-.44)/.44)**2)
            a=t*2.11*k+ph
            v=.065+.14*wind
            o.location=(x+.066*t+.12*sin(a*.63),y-.126*k*t,.002+.009*sin(a))
            o.rotation_euler=(v*sin(a),v*.93*cos(a*1.1)+wind*.08,ph+.124*k*t+.21*wind)
            flame=(1+.090*sin(a*3.2)+.062*cos(a*4.7)+.07*wind*sin(q*23))*(1.61+.43*cos(ph))
            o.color=(flame,0,0,1);cr.color=(.87*flame,0,0,1)
            if l:l.data.energy=1.02*flame

class Fallen:
    def __init__(self,wood):
        r=np.random.default_rng(23046)
        points=[]
        # Each loose petal starts on an actual fruiting node. A crosswind from
        # either bank rolls into the axial flow, then slows close to the water.
        for i,base,shoots,s in wood.nodes:
            order=np.argsort(s*shoots[:,0])
            for _ in range(105 if i<4 else 38):
                p=shoots[order[r.integers(0,max(1,len(order)*2//5))]]
                pos=base+p
                t0=wood.arrival[i]+r.uniform(.01,.45)+(.43 if r.random()<.24 else 0.)
                points.append((*pos,t0,s,i))
        self.p=A(points)
        n=len(points)
        self.ph=r.uniform(0,tau,n)
        self.w=r.uniform(3.4,6.2,n)
        self.k=r.uniform(.64,1.37,n)
        self.l=(.016+.018*r.random(n)**2)*np.where(self.p[:,1]>38.,1.23,1.)
        self.speed=r.uniform(2.8,7.55,n)
        m=M('离枝 · 月下')
        rnd=m.n('NewGeometry').outputs['Random Per Island']
        c=m.mix(rnd,(.41,.53,.54),(.92,.96,.87))
        sh=m.mixsh(.42,m.bsdf(c,.4),m.n('BsdfTranslucent',{'Color':c}).outputs[0])
        sh=m.n('AddShader',{0:sh,1:m.n('Emission',{0:c,1:m.add(.30,m.mul(rnd,.54))}).outputs[0]}).outputs[0]
        mat=silent(m.out(air(m,sh,FOG,.0055)))
        f=[(6*j+a,6*j+b,6*j+c) for j in range(n) for a,b,c in ((0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5))]
        self.obj=mesh(self.pos(0),f,mat,False,name='一河落英')
        self.obj.visible_shadow=False
    def pos(self,t):
        x,y,z,b,s,_=self.p.T
        u=np.maximum(0.,t-b)
        ph=self.ph;w=self.w;k=self.k
        age=u-.19*(1-np.exp(-u/.19))
        speed=self.speed
        # Cross-river gust, drag, tumbling and the updraft off the water.
        lobe=1.-np.exp(-age*.9)
        side=-s*speed*age/(1.+age*.26)
        a=w*u+ph
        Xp=x+side+age*.65+lobe*(.49*np.sin(a*.78)+.61*np.sin(a*.32))
        Yp=y+age*k*2.49+lobe*(1.3*np.cos(a*.41)+.37*np.sin(a))
        Zp=z-(.98+.66*k)*age-1.42*lobe+lobe*(.52*np.sin(a*.67)+.98*np.cos(1.93*age+ph))
        Zp=np.maximum(.012,Zp)
        c=np.stack([Xp,Yp,Zp],1)[:,None,:]
        co=np.cos(a);si=np.sin(a);b=(a*.47+ph)
        d=np.stack((co,si,.24*np.cos(b)),1)[:,None,:]
        g=np.stack((-si*np.sin(b),co*np.sin(b),np.cos(b)),1)[:,None,:]
        l=(self.l*ss(.0,.091,u))[:,None,None]
        return c+l*(d*dots(A([-.66,-.22,.47,.51,-.26,.04]))+g*dots(A([0,.36,.27,-.18,-.39,.0]))
                        +Z*dots(A([.10,.08,.18,.17,.09,-.03])))
    def at(self,t):setco(self.obj,self.pos(t))


