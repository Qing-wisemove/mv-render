"""Finer things for the lake: paper lanterns, the boat and its lute, old willows, broken shores, reeds, far islands. Runs inside the scene."""
FINE=True;DK=.66 if MODE=='night' else .97
def obj_xyz(N,L):
    g=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],s.inputs[0]);return s.outputs['X'],s.outputs['Y'],s.outputs['Z']
def smooth(N,L,v,a,b,lo=0.,hi=1.):
    r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP'
    for k,q in(('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)):r.inputs[k].default_value=q
    L.new(v,r.inputs['Value']);return r.outputs[0]
# ---- paper lantern: light inside, bamboo ribs across it, dark at the edges, still paper when it is out
def paperglow(n,c,e_,k=.003,s=.11,ribs=12):
    m,N,L=nodes(n);x,y,z=obj_xyz(N,L);z=mth(N,L,'MULTIPLY',z,1./s);an=mth(N,L,'ARCTAN2',y,x);rib=mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'COSINE',mth(N,L,'MULTIPLY',an,ribs/2))),34.);hoop=mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'COSINE',mth(N,L,'MULTIPLY',z,7.2))),46.)
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;ed=mth(N,L,'POWER',lw.outputs['Facing'],1.7);q=mth(N,L,'DIVIDE',mth(N,L,'ADD',z,.20),.66);core=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',q,q),-1.));t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.6/s*.35;t.inputs['Detail'].default_value=5;tc_=N.new('ShaderNodeTexCoord');L.new(tc_.outputs['Object'],t.inputs[0])
    p=mth(N,L,'ADD',.26,mth(N,L,'MULTIPLY',core,.86));p=mth(N,L,'MULTIPLY',p,mth(N,L,'SUBTRACT',1.,mth(N,L,'MULTIPLY',ed,.62)));p=mth(N,L,'MULTIPLY',p,mth(N,L,'SUBTRACT',1.,mth(N,L,'MULTIPLY',rib,.46)));p=mth(N,L,'MULTIPLY',p,mth(N,L,'SUBTRACT',1.,mth(N,L,'MULTIPLY',hoop,.20)));p=mth(N,L,'MULTIPLY',p,mth(N,L,'ADD',.80,mth(N,L,'MULTIPLY',t.outputs[0],.40)));w_=mth(N,L,'MULTIPLY',p,e_);w_.node.name='PW'
    b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.8;L.new(ramp(N,L,t.outputs[0],(.3,(.26,.19,.115)),(.7,(.40,.31,.20))),b.inputs['Base Color']);L.new(ramp(N,L,p,(.12,(c[0]*.80,c[1]*.52,c[2]*.36)),(.55,c),(1.,(1.,min(1,c[1]*1.32),min(1,c[2]*1.75)))),b.inputs['Emission Color']);L.new(w_,b.inputs['Emission Strength']);air(N,L,b.outputs[0],k,.1);m['s']=s;return m
def PW(m):return m.node_tree.nodes['PW']
LMESH={}
def lampmesh(m,cord=.9,tassel=True,tall=1.12):
    key=(m.name,cord,tassel)
    if key in LMESH:return LMESH[key]
    s=m['s'];z=np.linspace(-.86,.86,19);r_=(1-.44*np.abs(z/.86)**2.8);B=Bag();B.lathe(np.stack([r_*s,z*tall*s],1),(0,0,0),36);nb=len(B.F)
    for q in(-1,1):B.lathe([(0,-.05),(.60,-.055),(.66,-.02),(.66,.04),(.60,.075),(0,.07)] if q>0 else [(0,-.07),(.60,-.075),(.66,-.04),(.66,.02),(.60,.055),(0,.05)],(0,0,0),24);B.V[-1]=B.V[-1]*np.array([s,s,s])+np.array([0,0,q*.90*tall*s])
    if cord:B.tube(np.array([(0,0,.96*tall),(0,0,.96*tall+cord)])*s,.035*s,5);B.tube([(math.cos(a)*.40*s,math.sin(a)*.0*s,(.98*tall+.26*math.sin(a))*s) for a in np.linspace(0,math.pi,9)],.030*s,5)
    if tassel:B.tube(np.array([(0,0,-.96*tall),(0,0,-1.18*tall),(0,0,-1.24*tall),(0,0,-1.62*tall)])*s,np.array([.02,.03,.075,.050])*s,7)
    o=B.done(m,True);me=o.data;me.materials.append(lampwood);ix=np.zeros(len(me.polygons),'i');ix[nb:]=1;me.polygons.foreach_set('material_index',ix);bpy.data.objects.remove(o);LMESH[key]=me;return me
def lamp3(loc,m,cord=.9,tassel=True):
    o=bpy.data.objects.new('lamp3',lampmesh(m,cord,tassel));o.location=loc;o.visible_shadow=False;S.collection.objects.link(o);return o
lampwood=paint('lampwood',(.030,.015,.010),(.085,.042,.026),30,bump=0)
def winglow(n,c,e_,k=.004,off=.20,sc=1.1):
    """paper windows: a lamp somewhere behind each, some dark"""
    m,N,L=nodes(n);g=N.new('ShaderNodeNewGeometry');rd=g.outputs['Random Per Island'];t=noise(N,L,sc,(1,1,1.3),3);on=smooth(N,L,rd,off,off+.02,.07,1.);p=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',on,mth(N,L,'ADD',.55,mth(N,L,'MULTIPLY',rd,.55))),smooth(N,L,t,.32,.70,.42,1.35));w_=mth(N,L,'MULTIPLY',p,e_);w_.node.name='PW';b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.16,.135,.10,1);b.inputs['Roughness'].default_value=.9;b.inputs['Emission Color'].default_value=(*c,1);L.new(w_,b.inputs['Emission Strength']);air(N,L,b.outputs[0],k,.1);return m
win=winglow('win2',(1,.50,.19),1.75,.0035)
# ---- shores
def rock(o,s_,seed,B,sq=.7):
    r=np.random.default_rng(seed);u=np.linspace(0,math.pi,26);v=np.linspace(0,math.tau,40,endpoint=False);V_,U_=np.meshgrid(v,u,indexing='ij');n_=np.stack([np.sin(U_)*np.cos(V_),np.sin(U_)*np.sin(V_),np.cos(U_)],-1);q=1+0*U_
    for i in range(9):d=r.normal(0,1,3);d/=np.linalg.norm(d);q=np.minimum(q,(.62+.34*r.random())/np.maximum(n_@d,.05))
    q=q*(1+.055*fb(n_[...,0]*3+n_[...,2]*5+seed,seed,4)+.028*fb(n_[...,1]*9-n_[...,2]*7+seed*2,seed+3,3));a=r.uniform(0,math.tau);P_=n_*q[...,None]*np.array([1.15*r.uniform(.85,1.35),.85,sq])*s_;P_=np.stack([P_[...,0]*math.cos(a)-P_[...,1]*math.sin(a),P_[...,0]*math.sin(a)+P_[...,1]*math.cos(a),P_[...,2]],-1);B.grid(np.array(o)+P_,True)
def soilmat(n,a,b,k=.0085,wet=(.014,.014,.011)):
    m,N,L=nodes(n);t=noise(N,L,2.4);t2=noise(N,L,13.,(1,1,1),5);g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);c=ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,.62),mth(N,L,'MULTIPLY',t2,.38)),(.34,a),(.50,[(p+q)/2*.92 for p,q in zip(a,b)]),(.66,b));w_=smooth(N,L,mth(N,L,'ADD',s.outputs['Z'],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t,.5),.55)),.03,.42);c=mixc(N,L,w_,wet,c);d=N.new('ShaderNodeBsdfPrincipled');L.new(c,d.inputs['Base Color']);L.new(mth(N,L,'ADD',.42,mth(N,L,'MULTIPLY',w_,.45)),d.inputs['Roughness']);d.inputs['Specular IOR Level'].default_value=.3;u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.9;u.inputs['Distance'].default_value=.05;L.new(mth(N,L,'ADD',t,mth(N,L,'MULTIPLY',t2,.7)),u.inputs['Height']);L.new(u.outputs[0],d.inputs['Normal']);air(N,L,d.outputs[0],k);return m
soil=soilmat('soil',*(((.050,.072,.026),(.135,.170,.066)) if MODE=='day' else ((.024,.031,.021),(.080,.094,.055))))
shorestone=paint('shorestone',(.050,.056,.054),(.175,.180,.165),3.4,bump=.9,k=.0060)
def shape_(cx,cy,rx,ry,seed,a):return 1+.16*fb(np.cos(a)*1.7+np.sin(a)*2.3+4,seed,4)+.095*fb(np.cos(a)*4.6-np.sin(a)*5.3+9,seed+7,4)
def blades2(P_,h0,h1,m,bend=.5,w=.011,seed=1,fold=.14):
    """long pointed leaves, some bent over at the middle"""
    r=np.random.default_rng(seed);n=len(P_);h=r.uniform(h0,h1,n)[:,None];a=r.uniform(0,math.tau,n)[:,None];b=h*r.uniform(.10,bend,n)[:,None];u=np.linspace(0,1,8)[None];X=b*u**1.9;Z=h*(u-.16*u**3);f_=(r.random(n)<fold)[:,None];uf=r.uniform(.45,.75,n)[:,None];ov=np.maximum(u-uf,0)*f_;X=X+h*.55*ov;Z=Z-h*1.35*ov;wd=(w*r.uniform(.7,1.35,n)[:,None])*(np.clip(u+.10,0,1)**.45)*np.clip(1-u,0,1)**.62*1.5;ca,sa=np.cos(a),np.sin(a);c_=np.stack([P_[:,:1]+ca*X,P_[:,1:2]+sa*X,P_[:,2:3]+Z],-1);tw=a+math.pi/2+u*r.uniform(-.9,.9,n)[:,None];s_=np.stack([np.cos(tw)*wd,np.sin(tw)*wd,0*wd],-1);V=np.stack([c_-s_,c_+s_],2).reshape(-1,3);k=np.arange(n)[:,None]*16+np.arange(7)[None]*2;F=np.stack([k,k+1,k+3,k+2],-1).reshape(-1,4);return mesh(V,F,m)
reedg=paint('reedg',*(((.10,.160,.050),(.23,.310,.105)) if MODE=='day' else ((.045,.070,.036),(.125,.165,.080))),2.,trans=.4,bump=0);reedd=paint('reedd',(.17,.135,.070),(.36,.295,.165),2.,trans=.35,bump=0);NB_=[0]
def blades(cx,cy,sx,sy,n,h0,h1,z0=0.,m=None,bend=.5):
    """a stand of reeds gathered in clumps, green, faded and last year's straw together"""
    NB_[0]+=1;r=np.random.default_rng(900+NB_[0]);m=m or reed;k=max(3,n//38);C=np.stack([r.normal(cx,sx,k),r.normal(cy,sy,k)],1);q=C[r.integers(0,k,n)]+r.normal(0,.17,(n,2))*min(1.,2.2*max(sx,sy));P_=np.concatenate([q,np.full((n,1),float(z0))],1);d=np.linalg.norm(q-np.array([cx,cy]),axis=1)
    if m is reed:
        i,j=int(n*.40),int(n*.80);blades2(P_[:i],h0,h1,reed,bend,.010,NB_[0]);blades2(P_[i:j],h0*.8,h1*.92,reedg,bend,.0125,NB_[0]+50);blades2(P_[j:],h0*.7,h1*1.02,reedd,bend*.8,.0085,NB_[0]+90,.34)
    else:blades2(P_,h0,h1,m,bend,.009,NB_[0])
PADS=[(-20.6,15.2,2.45,2.45,1.02),(-26.1,18.6,2.75,2.3,.95),(-17.2,15.05,2.3,.95,1.06),(29.4,14.35,2.4,2.4,1.0),(26.2,14.2,2.3,.95,1.04)]
def padded(X,Y,Z):
    # the ground is levelled where something is built on it
    for px,py,hx,hy,c in PADS:d=np.maximum(np.abs(X-px)-hx,np.abs(Y-py)-hy);w_=np.clip(1-d/.45,0,1);w_=w_*w_*(3-2*w_);Z=Z*(1-w_)+np.minimum(Z,c)*w_
    return Z
def offpad(x,y,m=.12):
    k=np.ones(len(x),bool)
    for px,py,hx,hy,_ in PADS:k&=~((np.abs(x-px)<hx-m)&(np.abs(y-py)<hy-m))
    return k
def bank(cx,cy,rx,ry,h,seed):
    r=np.linspace(0,1,70)**.8;a=np.linspace(0,math.tau,420,endpoint=False);Q,Aa=np.meshgrid(r,a);rr=shape_(cx,cy,rx,ry,seed,a)[:,None];X=cx+rx*Q*np.cos(Aa)*rr;Y=cy+ry*Q*np.sin(Aa)*rr;Z=h*(1-Q**3.0)-.30*Q**9+.10*fb(X*.9+Y*1.7,seed+3,4)*(1-Q**6)+.045*fb(X*3.1-Y*2.3,seed+5,4)*(1-Q**8);Z=padded(X,Y,Z);B=Bag();B.grid(np.stack([X,Y,Z],-1),True);B.done(soil,True);q=np.random.default_rng(seed+60);A=Bag();M_=Bag()
    den=fb(a*2.6,seed+8,4)
    for i in range(150):
        j=q.integers(0,420)
        if den[j]<q.uniform(-.7,.35):continue
        d=q.uniform(.90,1.03);p=(cx+rx*d*math.cos(a[j])*rr[j,0],cy+ry*d*math.sin(a[j])*rr[j,0]);big=q.random()**2.6;rock((p[0],p[1],q.uniform(-.10,.05)+(1-d)*1.2),.10+.46*big,seed*7+i,M_ if q.random()<.20 else A,q.uniform(.45,.85))
    A.done(shorestone,True);M_.done(moss_,True);n=5200;qa=q.uniform(0,math.tau,n);qr=np.sqrt(q.uniform(.0,.86,n));cl=fb(qa*7+qr*9,seed+12,4);kp=cl>-.12;qa,qr=qa[kp],qr[kp];rj=np.interp(qa,a,rr[:,0]);gx_=cx+rx*qr*np.cos(qa)*rj;gy_=cy+ry*qr*np.sin(qa)*rj;gz_=h*(1-qr**3.0)-.30*qr**9-.04;ok_=offpad(gx_,gy_);gx_,gy_,gz_=gx_[ok_],gy_[ok_],gz_[ok_]
    blades2(np.stack([gx_,gy_,gz_],1),.08,.30,tuft,.7,.0065,seed+1);m_=300
    for i in range(9):aa=q.uniform(math.pi*1.02,math.pi*1.98);d=1.02;j=int(aa/math.tau*420)%420;blades(cx+rx*d*math.cos(aa)*rr[j,0],cy+ry*d*math.sin(aa)*rr[j,0],.42,.26,int(q.uniform(50,190)),.4,q.uniform(.9,1.7),-.08)
moss_=paint('moss_',(.026,.040,.022),(.080,.105,.050),5.,bump=.8);tuft=paint('tuft',*(((.090,.140,.045),(.21,.28,.10)) if MODE=='day' else ((.030,.046,.026),(.095,.120,.060))),1.6,trans=.35,bump=0)
# ---- old willow: a trunk that leans and rights itself, a few heavy limbs, strands of very different length that swing as pendulums
SWAY=[]
def willow(o,H,seed,n,lean=0.,reach=1.):
    r=np.random.default_rng(seed+40);o=np.array(o,float);T_=Bag();u=np.linspace(0,1,18);k=H/9.;tr=o+np.stack([lean*1.3*u**1.1+.55*k*np.sin(u*3.3+seed)*u-.30*k*np.sin(u*6.)*u,.40*k*np.sin(u*2.7+seed*.7)*u,H*.50*u],1);rd_=np.linspace(.43,.22,18)*k*(1+.45*np.exp(-u*11))*(1+.09*np.sin(u*19+seed));T_.tube(tr,rd_,18)
    for i in range(6):a=i*1.05+r.uniform(-.3,.3);l=r.uniform(.7,1.5)*k;q=np.linspace(0,1,8);T_.tube(o+np.stack([np.cos(a+q*.4)*l*q,np.sin(a+q*.4)*l*q,.28*k*(1-q)**2-.10*q-.02],1),np.linspace(.17,.03,8)*k,8)
    ends=[];an=[-1.45,-2.35,-.55,.45,1.5,2.6,3.4][:7]
    for i,a0 in enumerate(an):
        a=a0+r.uniform(-.28,.28);st=tr[17 if i<2 else r.integers(11,18)];l=H*reach*((.50,.42)[i] if i<2 else r.uniform(.20,.40));ri=H*r.uniform(.10,.30);q=np.linspace(0,1,14);bent=np.cumsum(r.normal(0,.035*k,(14,3)),0)*np.array([1,1,.7]);p=st+np.stack([np.cos(a)*l*q,np.sin(a)*l*q*.88,ri*np.sin(q*1.95)],1)+bent;T_.tube(p,np.linspace(.135,.026,14)*k,9);ends.append((p[4:],1.3 if i<2 else 1.))
        for j in range(3 if i<3 else 2):
            s0=p[r.integers(4,11)];b=a+r.uniform(-1.1,1.1);l2=l*r.uniform(.32,.62);z2=H*r.uniform(.04,.17);p2=s0+np.stack([np.cos(b)*l2*q,np.sin(b)*l2*q,z2*np.sin(q*2.1)],1)+np.cumsum(r.normal(0,.022*k,(14,3)),0);T_.tube(p2,np.linspace(.055,.014,14)*k,6);ends.append((p2[3:],1.))
    T_.done(bark,True);wt=np.array([w_*r.uniform(.55,1.35)*np.linalg.norm(E_[-1][:2]-E_[0][:2]) for E_,w_ in ends]);wt/=wt.sum()
    for (E_,_),w_ in zip(ends,wt):
        ns=max(6,int(n*1.12*w_));fac=r.uniform(.45,1.25);LB=Bag();V=[];st=[]
        for i in range(ns):
            s_=E_[r.integers(0,len(E_))]+r.normal(0,.17,3)*np.array([1,1,.35]);l=min(r.uniform(.18,.62)*H*fac,s_[2]-o[2]+.35)
            if l<.25:continue
            st.append(s_);dx,dy=r.normal(.07,.07),r.normal(0,.07);q=np.linspace(0,1,10);P_=s_+np.stack([dx*l*q**1.6+.05*np.sin(q*7+i),dy*l*q**1.6,-l*q+.09*np.sin(q*3.1)],1);LB.tube(P_,np.linspace(.0075,.0025,10),3);c=int(l*15);tt=(np.arange(c)+r.random(c))/c;b=np.stack([np.interp(tt,q,P_[:,j]) for j in range(3)],1);a=r.uniform(0,math.tau,c);ln=r.uniform(.065,.140,c)[:,None];d=np.stack([np.cos(a)*.42,np.sin(a)*.42,np.full(c,-.9)],1)*ln;sd=np.stack([-np.sin(a),np.cos(a),0*a],1)*ln*.13;V.append(np.stack([b,b+d*.45+sd,b+d,b+d*.45-sd],1).reshape(-1,3))
        if not st:continue
        V=np.concatenate(V);LB.add(V,[(i*4,i*4+1,i*4+2,i*4+3) for i in range(len(V)//4)]);pv=np.mean(st,0);LB.V=[v-pv for v in LB.V];ob=LB.done(leaf);ob.location=pv;SWAY.append((ob,r.uniform(0,6.28),.62*H*fac*.6))
def sway(t,k=1.):
    # hanging strands are long pendulums: their own period, pushed by one slow wind that crosses the lake
    for o,ph,l in SWAY:
        w_=math.sqrt(1.5*9.81/max(l,.8));g_=.5+.5*math.sin(t*.55-o.location.x*.09+.8);o.rotation_euler=(k*.013*math.sin(w_*t+ph)*(.4+g_),k*(.020*g_+.014*math.sin(w_*.97*t+ph*1.7)*(.4+g_)),0)
# ---- the boat
hullm=paint('hull',(.040,.028,.021),(.125,.092,.066),7,(.9,7,7),rough=.55,bump=.5);inner_=paint('hullin',(.055,.037,.025),(.165,.115,.076),7,(.9,8,8),rough=.6,bump=.4);deckm=paint('deckwood',(.060,.043,.031),(.185,.138,.096),7,(.9,9,9),rough=.55,bump=.4)
matin=paint('matin',(.16,.115,.055),(.36,.27,.145),18,rough=.7,bump=.8);matout=paint('matout',(.060,.043,.026),(.165,.122,.070),18,rough=.75,bump=.9)
lute_b=paint('lute_b',(.050,.020,.012),(.150,.060,.030),9,(1,1,.25),rough=.28,bump=.1);lute_f=paint('lute_f',(.36,.235,.115),(.56,.395,.215),16,(3,3,.18),rough=.45,bump=.08);ivory=paint('ivory',(.50,.44,.33),(.66,.60,.47),14,rough=.4,bump=0);lutestr=paint('lutestr',(.60,.56,.44),(.78,.74,.60),20,bump=0);cloth_=paint('padcloth',(.016,.028,.040),(.042,.066,.085),40);ropem=paint('ropem',(.12,.092,.055),(.30,.235,.150),60,(1,1,1),bump=.8)
def sampan(o,yaw):
    ca,sa=math.cos(yaw),math.sin(yaw)
    def T(V):V=np.asarray(V,float);return np.stack([o[0]+V[...,0]*ca-V[...,1]*sa,o[1]+V[...,0]*sa+V[...,1]*ca,o[2]+V[...,2]],-1)
    at=lambda V:T(np.atleast_2d(np.array(V,float)));u=np.linspace(-1,1,70);hw=lambda u:.62*np.clip(1-np.abs(u)**3.2,0,1)**.72+.012;sh_=lambda u:.24+.42*np.abs(u)**3.2
    def hp(u_,v_,k=1.,dz=0.):u_,v_=np.broadcast_arrays(np.asarray(u_,float),np.asarray(v_,float));return np.stack([u_*3.3,hw(u_)*v_*k,-.16+(sh_(u_)+.16)*np.abs(v_)**2.6+dz],-1)
    v=np.linspace(-1,1,27);U,Vv=np.meshgrid(u,v,indexing='ij');B=Bag();B.grid(T(hp(U,Vv)));B.done(hullm,True);B=Bag();B.grid(T(hp(U*.985,Vv,.93,.028)));B.done(inner_,True);G=Bag()
    for e in(-1,1):
        G.tube(T(hp(u,e*1.)+np.array([0,0,.012])),.036,10);G.tube(T(hp(u,e*.90)*np.array([1,1.012,1])),.017,7)
        for v_ in(.45,.66,.80):G.tube(T(hp(u[3:-3],e*v_)*np.array([1,1.004,1])),.0055,5)
        G.tube(T([(e*3.24,0,-.17),(e*3.33,0,.12),(e*3.36,0,.45),(e*3.385,0,.70)]),np.array([.046,.046,.040,.024]),14)
    for u_ in(-.86,-.70,-.55,-.40,-.25,-.10,.05,.20,.35):G.tube(T(hp(np.full(21,u_),np.linspace(-.99,.99,21),.925,.034)),.018,7)
    G.done(deckm,True);D=Bag()
    for i in range(6):D.box(at((-.36,-.385+i*.154,.128))[0],(3.36,.146,.022),yaw)
    zz=.300;wd=lambda x,z:float(hw(x/3.3)*.93*min(1.,((z+.13)/(sh_(x/3.3)+.16))**(1/2.6)))
    for x in np.concatenate([np.arange(1.40,3.02,.150),np.arange(-2.98,-1.98,.150)]):D.box(at((x,0,zz))[0],(.143,2*wd(x,zz),.026),yaw)
    for x in(1.335,-1.915):D.box(at((x,0,.215))[0],(.030,2*wd(x,.21),.175),yaw)
    q=D.done(deckm);bev_=q.modifiers.new('b','BEVEL');bev_.width=.004;bev_.segments=2;bev_.limit_method='ANGLE'
    K=Bag();K.tube(at([(2.62,-.20,.62),(3.35,-.33,.30),(3.95,-.44,-.18),(4.45,-.52,-.55)]),np.array([.026,.026,.028,.024]),10);K.tube(at([(-3.0,0,.28),(-3.0,0,.50)]),.027,12);K.lathe([(0,0),(.034,.0),(.035,.014),(0,.020)],at((-3.0,0,.495))[0],14);tp=np.linspace(0,1,18);pole=np.stack([2.35+.55*tp**2.2,0*tp,.30+1.47*np.sin(tp*1.75)],1);K.tube(T(pole),np.linspace(.021,.011,18),8);K.done(deckm,True);W_=Bag();a=np.linspace(0,math.tau*3,60);W_.tube(at(np.stack([-3.0+.040*np.cos(a),.040*np.sin(a),.36+.030*a/6.28],1)),.0125,7);W_.tube(at([(-3.0,.04,.45),(-3.12,.02,.52),(-3.24,0,.600)]),.0125,7);a=np.linspace(0,math.tau*3.2,80);W_.tube(at(np.stack([2.86+(.17-.012*a/6.28)*np.cos(a),.02+(.17-.012*a/6.28)*np.sin(a)*.8,.326+.009*(a/6.28)],1)),.0125,7);W_.done(ropem,True)
    a=np.linspace(-.12,math.pi+.12,40);X=np.linspace(-1.75,.35,50);Xx,Aa=np.meshgrid(X,a,indexing='ij')
    cr_=lambda x:1+.085*(1-((np.asarray(x,float)+.70)/1.05)**2)                      # the hood is a little higher in the middle, as woven mats are
    for rad,mt in((1.,matout),(.972,matin)):H_=Bag();H_.grid(T(np.stack([Xx,.60*rad*np.cos(Aa),.28+.74*rad*np.sin(Aa)*cr_(Xx)+.010*np.sin(Xx*24)],-1)));H_.done(mt,True)
    P_=T(np.stack([np.stack([np.full(40,x),.60*r_*np.cos(a),.28+.74*r_*np.sin(a)],1) for x in(-1.75,.35) for r_ in(.965,1.01)]));H_=Bag();H_.grid(P_[:2]);H_.grid(P_[2:]);H_.done(matout);H2=Bag();a_=np.linspace(-.10,math.pi+.10,30)
    for x in(-1.74,-1.22,-.70,-.18,.34):
        for dx in((-.018,.018) if x in(-1.74,.34) else (0.,)):H2.tube(at(np.stack([0*a_+x+dx,.622*np.cos(a_),.28+.762*np.sin(a_)*cr_(x)],1)),.016,8)
    for q in(.30,.70,1.12,math.pi/2,math.pi-1.12,math.pi-.70,math.pi-.30):H2.tube(at([(x,.626*math.cos(q),.28+.766*math.sin(q)*float(cr_(x))) for x in np.linspace(-1.80,.40,14)]),.0105,7)
    H2.done(plank,True);Q_=Bag()
    for x in(-1.74,-1.22,-.70,-.18,.34):
        for q in(.70,math.pi/2,math.pi-.70):b_=np.linspace(0,math.tau,12);c_=np.array([x,.630*math.cos(q),.28+.770*math.sin(q)*float(cr_(x))]);Q_.tube(at([c_+np.array([.026*math.cos(t_),.024*math.sin(t_)*math.sin(q),.022*math.sin(t_)*abs(math.cos(q))+.004]) for t_ in b_]),.0045,5)
    Q_.done(ropem,True);tip=T(pole[-1:])[0];lamp3(tip+np.array([0,0,-.235]),boatglow,1.0,True);l=bpy.data.lights.new('l','POINT');l.energy=34;l.color=(1,.52,.20);l.shadow_soft_size=.11;q=bpy.data.objects.new('l',l);q.location=tip+np.array([0,0,-.235]);S.collection.objects.link(q);q.visible_camera=False;q.visible_glossy=False
    M2=Bag();gx_,gy_=np.meshgrid(np.linspace(-1.7,.30,12),np.linspace(-.45,.45,8),indexing='ij');M2.grid(T(np.stack([gx_,gy_,.146+.003*np.sin(gx_*5)*np.cos(gy_*6)],-1)));M2.done(matin,True);W2=Bag();W2.box(at((-.95,.10,.345))[0],(.52,.36,.024),yaw);W2.box(at((-.95,.10,.322))[0],(.46,.30,.026),yaw)
    for x in(-1.16,-.74):
        for y in(-.04,.24):W2.box(at((x,y,.238))[0],(.030,.030,.175),yaw)
    for y in(-.04,.24):W2.box(at((-.95,y,.200))[0],(.42,.016,.018),yaw)
    q=W2.done(lampwood);b=q.modifiers.new('b','BEVEL');b.width=.003;b.segments=2;q_=at((-.95,.10,.452))[0];lamp3(q_,hoodglow,0,False);l=bpy.data.lights.new('in','POINT');l.energy=26;l.color=(1,.54,.22);l.shadow_soft_size=.08;ob=bpy.data.objects.new('in',l);ob.location=q_+np.array([0,0,.16]);ob.visible_glossy=False;S.collection.objects.link(ob);lute(at)
def pipe_string_broken(at,f,i):
    B=Bag();q=np.linspace(0,1,26);x0=-.0225+.015*i;B.tube(at([f(.106+.085*a+.026*math.sin(a*7.5)*a,x0-.004-.030*a+.024*math.cos(a*7.5)*a,.029+.034*math.sin(a*2.9)) for a in q]),np.linspace(.0021,.0013,26),6);x1=-.0110+.0073*i;B.tube(at([f(.734-.20*a,x1+.034*math.sin(a*5.4)*a+.030*a,.0185+.040*math.sin(a*2.7)) for a in q]),np.linspace(.0021,.0013,26),6);B.done(lutestr)
def lute(at):
    """a Song pipa: pear body, pale soundboard, four ledges on the neck, thin frets below, head bent back, four pegs"""
    ax=np.array([-.30,.34,.89]);ax/=np.linalg.norm(ax);sd=np.cross(ax,[1.,.25,.2]);sd/=np.linalg.norm(sd);nr=np.cross(sd,ax);o_=np.array([-1.42,-.02,.180]);f=lambda s,x=0.,h=0.:o_+ax*s+sd*x-nr*h
    s=np.concatenate([np.linspace(0,.54,46)**1.,np.linspace(.555,.74,8)]);q=np.clip(s/.54,1e-4,1);w=.150*np.sin(np.pi*np.minimum(q**.55,1))**.74;w=np.where(q>.3,(w**4+.0205**4)**.25,w);an=np.linspace(0,math.pi,23);B=Bag();B.grid(at(np.concatenate([[f(a_,w_*math.cos(g),-min(w_*.60,.078)*math.sin(g)**.85-.003) for a_,w_ in zip(s,w)] for g in an])).reshape(23,len(s),3))
    hd=np.array([f(.728),f(.755,0,-.004),f(.782,0,-.030),f(.792,0,-.068),f(.788,0,-.108),f(.772,0,-.135)]);B.tube(at(hd),np.array([.0205,.0200,.0185,.0165,.0145,.0190]),12)
    for i,(j,sg) in enumerate(((.25,1),(.42,-1),(.58,1),(.75,-1))):c_=np.array([np.interp(j*5,range(6),hd[:,k]) for k in range(3)]);B.tube(at([c_-sd*sg*.026,c_+sd*sg*.030,c_+sd*sg*.060,c_+sd*sg*.090,c_+sd*sg*.098]),np.array([.0045,.0055,.0070,.0098,.0060]),9)
    for e in(-1,1):B.tube(at([f(a_,e*w_*1.0,.004) for a_,w_ in zip(s,w)]),.0042,6)
    B.done(lute_b,True);B=Bag();v=np.linspace(-1,1,11);B.grid(at(np.concatenate([[f(a_,w_*k,.005+.006*(1-k*k)) for k in v] for a_,w_ in zip(s,w)])).reshape(len(s),11,3));B.done(lute_f,True);I=Bag()
    for z_ in(.592,.622,.656,.694):I.tube(at([f(z_,-.0195,.012),f(z_,0,.0165),f(z_,.0195,.012)]),.0055,7)
    I.tube(at([f(.734,-.019,.012),f(.734,.019,.012)]),.0060,7);I.done(ivory,True);D=Bag()
    for z_,l_ in((.552,.026),(.520,.030),(.492,.033),(.466,.036),(.443,.038),(.421,.039)):D.tube(at([f(z_,-l_,.0135),f(z_,l_,.0135)]),.0026,6)
    D.tube(at([f(.098,-.058,.013),f(.104,-.030,.019),f(.106,0,.020),f(.104,.030,.019),f(.098,.058,.013)]),np.array([.006,.010,.011,.010,.006]),9);t_=np.linspace(-1.1,1.1,12)
    for e in(-1,1):D.tube(at([f(.330+.020*math.sin(g),e*(.062+.013*math.cos(g)),.0125) for g in t_]),np.array([.0005]+[.0028]*10+[.0005]),5)
    D.done(lampwood,True);St=Bag()
    for i in STRS:St.tube(at([f(.106,-.0225+.015*i,.029),f(.44,-.0160+.0107*i,.0235),f(.734,-.0110+.0073*i,.0185),f(.758,-.009+.006*i,.006)]),.00135,5)
    St.done(lutestr)
    for i in range(4):
        if i not in STRS:pipe_string_broken(at,f,i)
    C_=Bag();C_.lathe([(0,.0),(.120,.0),(.138,.010),(.125,.024),(.06,.030),(0,.026)],at((-1.43,-.02,.150))[0],26,(1.1,.8));C_.done(cloth_,True)
# ---- far away: low hills all round the lake so that the water always ends in land, and small islands with trees
def farring(R_,H,seed,sh_,lo,name):
    a=np.linspace(0,math.tau,2600);h=np.clip(.40+.62*fb(np.cos(a)*5.+3,seed,5)+.62*fb(np.sin(a)*5.+9,seed+1,5),0,1.5)**1.5*H+.045*H*fb(np.cos(a)*60+np.sin(a)*43,seed+2,4)+lo;h=np.maximum(h,.05);P_=np.stack([np.stack([R_*np.cos(a),R_*np.sin(a),h*k-.3*(1-k)],1) for k in np.linspace(0,1,12)],1);B=Bag();B.grid(P_);m,N,L=nodes(name);g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);t=noise(N,L,9./H,(1,1,1),6);f=smooth(N,L,mth(N,L,'ADD',s.outputs['Z'],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t,.5),H*.35)),lo*.3,lo+H*.62)
    fg=mixc(N,L,lit(N,L),[v*DK for v in FOG],FOG);ik=mixc(N,L,lit(N,L),[v*DK*sh_ for v in FOG],[v*sh_ for v in FOG]);e=N.new('ShaderNodeEmission');L.new(mixc(N,L,f,fg,ik),e.inputs[0]);o=N.new('ShaderNodeOutputMaterial');L.new(e.outputs[0],o.inputs[0]);ob=B.done(m,True);ob.visible_shadow=False;return ob
isoil=soilmat('islesoil',(.026,.036,.028),(.075,.095,.062),k=.0048);ileaf=paint('isleleaf',(.024,.042,.036),(.070,.100,.074),1.1,trans=.3,bump=0,k=.0048);itrunk=paint('isletrunk',(.022,.022,.022),(.06,.056,.052),4,bump=0,k=.0048)
def isle(cx,cy,rx,ry,h,seed,nt=6,ht=(2.6,5.2),fringe=True):
    r=np.random.default_rng(seed);a=np.linspace(0,math.tau,120,endpoint=False);q=np.linspace(0,1,22);Q,Aa=np.meshgrid(q,a);rr=shape_(0,0,1,1,seed,a)[:,None];X=cx+rx*Q*np.cos(Aa)*rr;Y=cy+ry*Q*np.sin(Aa)*rr;Z=h*(1-Q**1.7)*(1+.5*fb(X*.12+seed,seed+2,4))-.25*Q**8;B=Bag();B.grid(np.stack([X,Y,Z],-1),True);B.done(isoil,True);T_=Bag()
    for i in range(nt):
        x=cx+rx*np.clip(r.normal(0,.42),-.8,.8);y=cy+ry*r.uniform(-.4,.5);H_=r.uniform(*ht);z=h*.55;ln=r.normal(0,.5);T_.tube([(x,y,z-.4),(x+ln*.3,y,z+H_*.35),(x+ln,y,z+H_*.72)],[.13,.10,.05],6)
        for j in range(3):crown((x+ln*(.6+.3*j)+r.normal(0,.5),y,z+H_*(.52+.20*j)),H_*r.uniform(.20,.32)*(1.15-.2*j),420,seed*31+i*5+j,ileaf,.62)
    if nt:T_.done(itrunk,True)
    if fringe:
        n=int(rx*38);aa=r.uniform(0,math.tau,n);kp=fb(aa*5,seed+4,4)>-.05;aa=aa[kp];rj=np.interp(aa,a,rr[:,0]);blades2(np.stack([cx+rx*1.0*np.cos(aa)*rj+r.normal(0,.3,len(aa)),cy+ry*1.0*np.sin(aa)*rj+r.normal(0,.3,len(aa)),0*aa-.05],1),.5,1.5,ireed,.45,.030,seed)
ireed=paint('islereed',(.060,.070,.045),(.17,.165,.110),1.,bump=0,k=.0048)
def snowcap(names,amt=.55,sc=1.7):
    """last night's snow, half gone: lies where a surface looks up, in patches"""
    for m in list(bpy.data.materials):
        if m.name.split('.')[0] not in names:continue
        N,L=m.node_tree.nodes,m.node_tree.links
        for d in [n for n in N if n.type=='BSDF_PRINCIPLED']:
            s_=d.inputs['Base Color'];g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['True Normal'],s.inputs[0]);t=noise(N,L,sc,(1,1,1),6);f=mth(N,L,'MULTIPLY',smooth(N,L,s.outputs['Z'],.42,.80),smooth(N,L,t,.62-amt*.45,.74-amt*.45));old=s_.links[0].from_socket if s_.links else tuple(s_.default_value)[:3];L.new(mixc(N,L,f,old,(.70,.76,.82)),s_)
boatglow=paperglow('boatlamp',(1,.47,.16),2.3,.002,.105);hoodglow=paperglow('hoodlamp',(1,.48,.17),1.7,.002,.078);pavglow=paperglow('pavlamp',(1,.47,.16),2.2,.002,.125)
