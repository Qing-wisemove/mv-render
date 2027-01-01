"""The things the camera comes close to, made again and finer. Runs at the end of kit_lake.py."""
from mathutils import Euler,Quaternion
def uvset(o,co):
    me=o.data;l=me.uv_layers.new();ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',co[ix].astype('f').ravel());return o
# ---- old stone, and words cut into the same stone: no patch behind them, damp and moss at the foot
def stonemat(name,png=None):
    m,N,L=nodes(name);x,y,z=obj_xyz(N,L);t=noise(N,L,2.6,(1,1,1),7,True);t2=noise(N,L,15.,(1,1,1),6,True);st=noise(N,L,5.,(1.6,1.6,.16),4,True);c=ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,.38),mth(N,L,'MULTIPLY',t2,.62)),(.32,(.100,.110,.105)),(.50,(.158,.167,.158)),(.68,(.225,.232,.218)));c=mixc(N,L,smooth(N,L,st,.52,.72,0.,.55),c,(.060,.068,.062));gm=smooth(N,L,mth(N,L,'ADD',z,mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t,.5),1.1)),.10,.62,.85,0.);c=mixc(N,L,mth(N,L,'MULTIPLY',gm,smooth(N,L,t2,.40,.60,.35,1.)),c,(.038,.054,.026));hgt=mth(N,L,'ADD',mth(N,L,'MULTIPLY',t2,.5),mth(N,L,'MULTIPLY',t,.6))
    if png:
        g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(os.path.join(here,png));g.image.colorspace_settings.name='Non-Color';g.extension='CLIP';ink=mth(N,L,'MULTIPLY',g.outputs[0],smooth(N,L,t2,.30,.46,.62,1.));c=mixc(N,L,mth(N,L,'MULTIPLY',ink,.88),c,(.030,.031,.027));hgt=mth(N,L,'ADD',hgt,mth(N,L,'MULTIPLY',g.outputs[0],-1.5))
    b=N.new('ShaderNodeBsdfPrincipled');L.new(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.86;b.inputs['Specular IOR Level'].default_value=.22;u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.8;u.inputs['Distance'].default_value=.008;L.new(hgt,u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);air(N,L,b.outputs[0],.0055,.4);return m
stele=stonemat('stele')
def papermat(name,png,wet=0.,glow_=.0):
    """old hemp paper: yellowed, a little uneven, brown-black ink; lit by whatever lamp is near it"""
    m,N,L=nodes(name);t=noise(N,L,22.,(1,1,1),7,True);t2=noise(N,L,3.2,(1,1,1),4,True);c=ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,.4),mth(N,L,'MULTIPLY',t2,.6)),(.34,(.36,.265,.145)),(.52,(.52,.415,.255)),(.66,(.62,.52,.345)));g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(os.path.join(here,png));g.image.colorspace_settings.name='Non-Color';g.extension='CLIP';ink=mth(N,L,'MULTIPLY',g.outputs[0],smooth(N,L,t,.28,.62,.72,.97));c=mixc(N,L,ink,c,(.028,.018,.012));d=N.new('ShaderNodeBsdfDiffuse');L.new(c,d.inputs[0]);tr=N.new('ShaderNodeBsdfTranslucent');L.new(c,tr.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.30;L.new(d.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);e_=N.new('ShaderNodeEmission');L.new(mixc(N,L,1. if False else mth(N,L,'MULTIPLY',ink,1.),(.62,.38,.17),(.02,.012,.008)),e_.inputs[0]);e_.inputs[1].default_value=glow_;ad=N.new('ShaderNodeAddShader');L.new(x.outputs[0],ad.inputs[0]);L.new(e_.outputs[0],ad.inputs[1]);air(N,L,ad.outputs[0],.004,.2);W_E.append(e_.inputs[1]);return m
_wp=wordpanel
def wordpanel(P_,png,kind,name,glow_=.10):
    if kind=='carved':return _wp(P_,png,kind,name)
    n,k=P_.shape[:2];U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,k),indexing='ij');B=Bag();B.grid(P_);return uvset(B.done(stonemat(name,png) if kind=='stone' else papermat(name,png,0.,glow_),True),np.stack([U,V],-1).reshape(-1,2))
def tablet(loc,yaw,w,h,pngs,k=1.):
    """an old standing stone with a round head, its edges knocked about by the years"""
    def f():
        r=np.random.default_rng(int(abs(loc[0])*100));ht=h+.17;hs=ht-.30*w;L_=np.stack([np.full(40,-w/2),np.linspace(0,hs,40)],1);g=np.linspace(math.pi,0,60);A_=np.stack([w/2*np.sign(np.cos(g))*np.abs(np.cos(g))**.80,hs+(ht-hs)*np.sin(g)**.80],1)[1:-1];Rr_=L_[::-1]*np.array([-1,1]);O_=np.concatenate([L_,A_,Rr_]);n=len(O_);s_=np.linspace(0,1,n);in_=.004*np.abs(fb(s_*50,17,4))
        for _ in range(9):in_=in_+r.uniform(.006,.024)*np.exp(-((s_-r.uniform(.04,.96))/r.uniform(.003,.009))**2)
        c_=np.array([0,ht*.5]);d_=c_-O_;d_/=np.linalg.norm(d_,axis=1)[:,None];O_=O_+d_*in_[:,None];V=np.concatenate([np.stack([O_[:,0],np.full(n,-.02),O_[:,1]],1),np.stack([O_[:,0],np.full(n,.15),O_[:,1]],1)]);F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)];bev(mesh(V,F,stele),.010,3);B=Bag();B.box((0,.065,-.04),(w+.40,.60,.26));B.box((0,.065,.115),(w+.27,.46,.09));bev(B.done(stele),.016,3);cw=(w-.10)/len(pngs)
        for i,p in enumerate(pngs):
            asp=PNGA[p];hh=min(h-.10,cw*asp);cw2=hh/asp;xc=w/2-.05-cw*(i+1)+cw/2;U,V_=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,9),indexing='ij');wordpanel(np.stack([xc+U*cw2/2,0*U-.0208,.14+(h-hh)/2+V_*hh],-1),p,'stone','tab'+p)
        M_=Bag()
        for i in range(11):rock((r.uniform(-w*.85,w*.85),r.uniform(-.26,-.10) if i%3 else .25,.0),r.uniform(.05,.13),800+i,M_,.6)
        M_.done(shorestone,True)
    O=group(f,loc,yaw,k);r=np.random.default_rng(int(abs(loc[0])*70));n=240;a=r.uniform(0,math.tau,n);q=r.uniform(.42,1.05,n)*k*w;P_=np.stack([loc[0]+np.cos(a)*q*1.15,loc[1]+np.sin(a)*q*.62-.05,np.full(n,loc[2]+.0)],1);blades2(P_,.08,.20,tuft,.7,.006,int(abs(loc[0])*10));return O
def strip(png,name,glow_=.10):
    """a narrow old sheet tied by a thread to the first hoop of the mat hood"""
    y0,z0,h,hw_=.285,.440,.43,.048;U,V=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,40),indexing='ij');o1=wordpanel(np.stack([-1.795+.007*np.sin(V*4.2)-.022*np.clip(.16-V,0,1)**1.5*8+.003*U*np.sin(V*6),y0-U*hw_,z0+h*V],-1),png,'paper',name,glow_);B=Bag();B.tube([(-1.795,y0-hw_-.012,z0+h),(-1.795,y0+hw_+.012,z0+h)],.0052,8);B.tube([(-1.795,y0-hw_*.8,z0+h),(-1.775,y0,z0+h+.055),(-1.795,y0+hw_*.8,z0+h)],.0013,5);B.tube([(-1.775,y0,z0+h+.055),(-1.752,y0-.004,z0+h+.115)],.0013,5);o2=B.done(lampwood,True)
    for q in(o1,o2):q.location=(1.2,3.4,0);q.rotation_euler=(0,0,.16);B0.append((q,q.location.copy()))
    return o1
# ---- the peony: a round bud held by green sepals opens into broad cupped guard petals round a crowded, crinkled heart with a little gold in it
def petalmat():
    m,N,L=nodes('peony2');uv=N.new('ShaderNodeUVMap');s=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],s.inputs[0]);t=noise(N,L,70.,(1,1,1),5,True);t2=noise(N,L,16.,(1,1,1),3,True);g=N.new('ShaderNodeNewGeometry');v_=mth(N,L,'SUBTRACT',s.outputs['Y'],.5);u_=mth(N,L,'ADD',s.outputs['X'],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t2,.5),.30));c=ramp(N,L,u_,(.02,(.070,.0015,.005)),(.30,(.20,.0035,.010)),(.72,(.43,.0085,.016)),(1.,(.63,.030,.036)))
    fan=mth(N,L,'MULTIPLY',v_,mth(N,L,'SUBTRACT',62.,mth(N,L,'MULTIPLY',s.outputs['X'],16.)));vn=mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'COSINE',mth(N,L,'ADD',fan,mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t2,.5),3.)))),7.);c=mixc(N,L,mth(N,L,'MULTIPLY',vn,.34),c,(.13,.002,.007));hv=N.new('ShaderNodeHueSaturation');L.new(c,hv.inputs['Color']);L.new(mth(N,L,'ADD',.76,mth(N,L,'MULTIPLY',g.outputs['Random Per Island'],.44)),hv.inputs['Value']);L.new(mth(N,L,'ADD',.496,mth(N,L,'MULTIPLY',g.outputs['Random Per Island'],.010)),hv.inputs['Hue']);c=hv.outputs[0]
    b=N.new('ShaderNodeBsdfPrincipled');L.new(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.46;b.inputs['Specular IOR Level'].default_value=.32
    if 'Sheen Weight' in b.inputs:b.inputs['Sheen Weight'].default_value=.22;b.inputs['Sheen Tint'].default_value=(1,.45,.42,1)
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.0012;L.new(mth(N,L,'ADD',mth(N,L,'MULTIPLY',vn,-.8),mth(N,L,'MULTIPLY',t,.9)),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);q=N.new('ShaderNodeBsdfTranslucent');L.new(c,q.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.42;L.new(b.outputs[0],x.inputs[1]);L.new(q.outputs[0],x.inputs[2]);air(N,L,x.outputs[0]);return m
def pleafmat():
    m,N,L=nodes('pleaf');uv=N.new('ShaderNodeUVMap');s=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],s.inputs[0]);g=N.new('ShaderNodeNewGeometry');t=noise(N,L,24.,(1,1,1),5);v_=mth(N,L,'ABSOLUTE',mth(N,L,'SUBTRACT',s.outputs['Y'],.5));rib=smooth(N,L,v_,.0,.045,1.,0.);sv=mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'SINE',mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',s.outputs['X'],mth(N,L,'MULTIPLY',v_,.55)),24.))),22.);vn=mth(N,L,'MAXIMUM',rib,mth(N,L,'MULTIPLY',sv,.42));c=ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,.6),mth(N,L,'MULTIPLY',g.outputs['Random Per Island'],.4)),(.25,(.016,.040,.017)),(.55,(.034,.078,.028)),(.80,(.070,.120,.042)));c=mixc(N,L,mth(N,L,'MULTIPLY',vn,.55),c,(.13,.19,.085));b=N.new('ShaderNodeBsdfPrincipled');L.new(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.40;b.inputs['Specular IOR Level'].default_value=.38;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.0016;bp.invert=True;L.new(vn,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);q=N.new('ShaderNodeBsdfTranslucent');L.new(mixc(N,L,.35 if False else mth(N,L,'MULTIPLY',vn,.3),c,(.10,.17,.05)),q.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.24;L.new(b.outputs[0],x.inputs[1]);L.new(q.outputs[0],x.inputs[2]);air(N,L,x.outputs[0]);return m
pred=petalmat();pleaf=pleafmat();psep=paint('psepal',(.045,.085,.032),(.115,.170,.070),60,trans=.2,rough=.5,bump=.1);pstem=paint('pstem',(.050,.070,.030),(.125,.115,.060),30,(1,1,.2),rough=.45,bump=.1);pgold=paint('pgold',(.42,.24,.030),(.68,.44,.075),90,trans=.2,bump=0)
#          n  r0    length half-width angle-open curl  ruffle  curvature-open
PRINGS=((5,.012,.070,.047,1.44,-.66,.45,.050),(6,.011,.069,.045,1.14,-.70,.60,.042),(7,.010,.066,.039,.86,-.56,.80,.035),(8,.009,.063,.033,.64,-.42,1.0,.030),(9,.007,.060,.029,.46,-.30,1.15,.026),(9,.006,.055,.024,.30,-.18,1.25,.022),(7,.004,.048,.019,.17,-.06,1.25,.017))
NU,NV,NST=18,14,34
def peony_shape(op,seed=1):
    r=np.random.default_rng(seed);V=[];u=np.sin(np.pi/2*np.linspace(0,1,NU))**1.08;v=np.sin(np.pi/2*np.linspace(-1,1,NV))*.35+np.linspace(-1,1,NV)*.65;du=np.diff(u)[:,None];U,Vv=np.meshgrid(u,v,indexing='ij')
    prof=(.20+.80*np.sin(np.pi/2*np.clip(U/.66,0,1))**1.25)*(1-.10*np.clip((U-.75)/.25,0,1)**2)
    def sweep(ang,l_,r0,half,Rc,a,tip,disp):
        am=(ang[1:]+ang[:-1])/2;Z0_=np.zeros((1,NV));R_=r0+l_*tip*np.cumsum(np.concatenate([Z0_,np.sin(am)*du]),0);Z_=l_*tip*np.cumsum(np.concatenate([Z0_,np.cos(am)*du]),0);ph=Vv*half/Rc;lat=Rc*np.sin(ph);inn=Rc*(1-np.cos(ph))+disp;R_=R_-inn*np.cos(ang);Z_=Z_+inn*np.sin(ang);return np.stack([R_*math.cos(a)-lat*math.sin(a),R_*math.sin(a)+lat*math.cos(a),Z_],-1).reshape(-1,3)
    for k,(n_,r0,L_,wd,ao,cu,rf,Ro) in enumerate(PRINGS):
        for i in range(n_):
            a=i*math.tau/n_+k*.61+r.normal(0,.10);q=min(1,max(0,op*1.30-k*.05));q=q*q*(3-2*q);ls,ws,p1,p2,p3,da,ds=r.uniform(.90,1.10),r.uniform(.90,1.12),*r.uniform(0,6.28,3),r.normal(0,.09),r.uniform(.6,1.4)
            closed=1.05-2.30*U-.05*k*(1-U);opened=(ao+da)-cu*0+(cu)*(U-.15)*1.2+.20*ds*np.maximum(U-.72,0)*(3. if k<2 else 1.);ang=closed*(1-q)+opened*q;l_=L_*ls*((.60-.030*k)*(1-q)+q);w_=wd*ws*((.60+.02*k)*(1-q)+q);Rc=(.0185-.0016*k)*(1-q)+Ro*q
            amp=q*rf*(L_/.07);disp=amp*(.0034*np.sin(Vv*5.2+p1)*U**2+.0024*np.sin(Vv*9.5+p2+U*3)*U**3+.0013*np.sin(Vv*17+p3)*U**4)+q*.0022*np.sin(U*5+p1)*U;tip=1-U**1.6*(.30*np.abs(Vv)**3.2+(.030*np.cos(Vv*2.4+p2)**2+.016*np.sin(Vv*6.5+p1)*min(rf,1.4))*(.35+.65*q));V.append(sweep(ang,l_,r0*(.55+.45*q),w_*prof,Rc,a,tip,disp))
    for i in range(5):                                      # sepals
        a=i*math.tau/5+.3;q=min(1,op*1.6);q=q*q*(3-2*q);sz=(1.,.85,1.1,.8,.95)[i];ang=(1.16-1.95*U)*(1-q)+(1.95+.35*U)*q;pr=np.sin(np.pi*np.clip(U*.93+.07,0,1))**.75*(1-.25*U);V.append(sweep(ang,.0285*sz,.0125,.0125*sz*pr,.0200*(1-q)+.03*q,a,1+0*U,0*U-.0012))
    np_=len(V);G_=np.arange(NU*NV).reshape(NU,NV);q4=np.stack([G_[:-1,:-1],G_[1:,:-1],G_[1:,1:],G_[:-1,1:]],-1).reshape(-1,4);F=np.concatenate([q4+j*NU*NV for j in range(np_)]);b0=np_*NU*NV;S3=[];F3=[]
    for i in range(NST):                                    # stamens, short and gold, only seen when it is open
        a=i*2.4;s=max(.02,min(1,(op-.35)/.5));l_=.020*s*r.uniform(.75,1.15);o_=.15+.42*r.random();b=np.array([.0035*math.cos(a)*math.sqrt(i/NST)*2,.0035*math.sin(a)*math.sqrt(i/NST)*2,.004]);d=np.array([math.sin(o_)*math.cos(a),math.sin(o_)*math.sin(a),math.cos(o_)]);e1=np.array([-math.sin(a),math.cos(a),0]);e2=np.cross(d,e1)
        for t_,w_ in((0,.0004),(.72,.0004),(.76,.0015),(1.,.0011)):
            for g in range(4):S3.append(b+d*l_*t_+(e1*math.cos(g*math.pi/2)+e2*math.sin(g*math.pi/2))*w_*s)
        k0=b0+i*16
        for j in range(3):F3+=[(k0+j*4+g,k0+j*4+(g+1)%4,k0+j*4+4+(g+1)%4,k0+j*4+4+g) for g in range(4)]
    return np.concatenate(V+[np.array(S3)]),np.concatenate([F,np.array(F3)])
PNP=sum(q[0] for q in PRINGS)
def peony(loc,op,k=1.,seed=1,tilt=(0,0)):
    V,F=peony_shape(op,seed);me=bpy.data.meshes.new('peony');me.from_pydata(V.tolist(),[],F.tolist());o=bpy.data.objects.new('peony',me);S.collection.objects.link(o)
    for m in(pred,psep,pgold):me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));nq=(NU-1)*(NV-1);ix=np.zeros(len(F),'i');ix[PNP*nq:(PNP+5)*nq]=1;ix[(PNP+5)*nq:]=2;me.polygons.foreach_set('material_index',ix);sb=o.modifiers.new('s','SUBSURF');sb.levels=1;sb.render_levels=1;co=np.tile(np.stack(np.meshgrid(np.linspace(0,1,NU),np.linspace(0,1,NV),indexing='ij'),-1).reshape(-1,2),(PNP+5,1));uvset(o,np.concatenate([co,np.zeros((NST*16,2))]));o.location=loc;o.scale=(k,)*3;o.rotation_mode='QUATERNION';o['seed']=seed;settilt(o,*tilt);return o
def settilt(o,tx,ty):o.rotation_quaternion=Euler((tx,ty,0)).to_quaternion()@Quaternion((0,0,1),int(o['seed'])*1.7)
def peony_set(o,op):V,_=peony_shape(op,int(o['seed']));o.data.vertices.foreach_set('co',V.astype('f').ravel());o.data.update()
def peonybush(loc,ops,seed=5,k=1.,main=(0,0)):
    """stems that bend under the flower, leaves in threes with their veins, one head to every entry of ops"""
    r=np.random.default_rng(seed);B=Bag();O=[];loc=np.array(loc,float);tips=[];LV=[];Bd=Bag();nu,nv=13,9
    def leaflet(b,d,l_,w_,lobe=False):
        u=np.linspace(0,1,nu)[:,None];v=np.linspace(-1,1,nv)[None];g=math.atan2(d[1],d[0]);el=d[2];pr=np.sin(np.pi*np.clip(u**.82*.97+.015,0,1))**.95*(1+(.34*np.exp(-((u-.52)/.10)**2) if lobe else 0)*np.sign(v)*(v>0));wd=w_*pr;dr=r.uniform(.30,.62);tw=r.normal(0,.35);X=l_*u*(1-.10*dr*u);Z=l_*(el*u-dr*u**2)+np.abs(v)**1.3*wd*.50+.0024*np.sin(u*17+tw*9)*np.abs(v)*(l_/.1);Y=v*wd;Z=Z+Y*tw*u;P_=np.stack([b[0]+(X+0*v)*math.cos(g)-Y*math.sin(g),b[1]+(X+0*v)*math.sin(g)+Y*math.cos(g),b[2]+Z],-1);LV.append(P_)
    for i,op in enumerate(ops):
        a=i*2.4+r.normal(0,.3);sp=r.uniform(.13,.30) if i else .04;h=r.uniform(.40,.60) if i else .66;u=np.linspace(0,1,16);bow=.05*np.sin(u*3.1);S_=loc+k*np.stack([math.cos(a)*(sp*u**1.6+bow*.6),math.sin(a)*(sp*u**1.6+bow*.6),h*u-.03*u**6*op],1);tl=main if i==0 else (-math.sin(a)*(.25+.20*op),math.cos(a)*(.25+.20*op));hd=np.array([math.sin(tl[1]),-math.sin(tl[0]),1.]);hd/=np.linalg.norm(hd);kk=k*r.uniform(.84,1.06) if i else k*1.12;S_=np.concatenate([S_,(S_[-1]+hd*.012*kk)[None],(S_[-1]+hd*.024*kk)[None]]);B.tube(S_,np.r_[np.linspace(.0072,.0046,16)*k,.0050*k,.0105*kk],12);O.append(peony(S_[-1]-hd*.004*kk,op,kk,seed+i,tl));tips.append(S_)
        for q in(2,3,5,6,8,10,12):
            for sg in(0,1):
                if q==12 and sg:continue
                g=r.uniform(0,6.28);b=S_[q];st=k*r.uniform(.07,.13)*(1-.03*q);d=np.array([math.cos(g),math.sin(g),.55]);e_=b+d*st;B.tube([b,b+d*st*.35+np.array([0,0,.008]),b+d*st*.7+np.array([0,0,.007]),e_],np.array([.0027,.0021,.0018,.0015])*k,7)
                for w_ in(-.85,0.,.85):
                    gg=g+w_+r.normal(0,.10);l_=k*r.uniform(.080,.125)*(1.18 if w_==0 else .90)*(1-.025*q);b2=e_ if w_==0 else e_-d*st*.10;leaflet(b2,np.array([math.cos(gg),math.sin(gg),r.uniform(.15,.50)]),l_,l_*r.uniform(.17,.225),r.random()<.35)
    B.done(pstem,True);B=Bag();[B.grid(P_) for P_ in LV];uvset(B.done(pleaf,True),np.tile(np.stack(np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'),-1).reshape(-1,2),(len(LV),1)));return O,tips
# ---- a climbing shrub that grows over part of a stone
def vine(x0,x1,y,z0,z1,n,seed,thin=1.):
    r=np.random.default_rng(seed);B=Bag();V=[]
    for i in range(9):
        x=r.uniform(x0,x1);q=np.linspace(0,1,14);h=r.uniform(.55,1.)*(z1-z0);P_=np.stack([x+.05*np.sin(q*6+i)+r.normal(0,.05)*q,y-.02-.05*q+.02*np.sin(q*9+i),z0+h*q],1);B.tube(P_,np.linspace(.0065,.0016,14),5);m=int(n/9);t=r.random(m)**.8;c=np.stack([np.interp(t,q,P_[:,j]) for j in range(3)],1)+r.normal(0,1,(m,3))*np.array([.050,.035,.045]);a=r.normal(0,1,(m,3))*np.array([1,.5,1]);a[:,2]-=.5;a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(a,np.array([0,-1.,.25])+r.normal(0,.35,(m,3)));b/=np.linalg.norm(b,axis=1)[:,None]+1e-9;s_=r.uniform(.016,.034,(m,1));V.append(np.stack([c,c+a*s_*.45+b*s_*.42,c+a*s_*1.15,c+a*s_*.45-b*s_*.42],1).reshape(-1,3))
    B.done(bark,True);V=np.concatenate(V);mesh(V,np.arange(len(V)).reshape(-1,4),bush)
# ---- west of the bridge: a small house you can see into
def westhouse(lit_):
    def f():
        A=Bag();A.box((0,0,.32),(5.0,3.9,.9));A.box((0,-2.25,.12),(1.7,.55,.50));A.box((0,0,.735),(5.16,4.06,.10));A.box((0,-2.62,-.02),(1.7,.36,.40));bev2(A.done(ashlar));A2=Bag();Cq=Bag();C_=Bag();T2=Bag();Wl=Bag()
        for x in(-2.0,-.75,.75,2.0):
            for y in(-1.45,1.45):C_.tube([(x,y,.90),(x,y,2.9)],.088,24);colbase(A2,Cq,(x,y,.77),.80);dougong(T2,(x,y,2.86),(((0,y),.42),),.55)
        Wl.box((0,1.36,1.85),(3.9,.12,2.2));Wl.box((-1.92,0,1.85),(.12,2.8,2.2));Wl.box((1.92,0,1.85),(.12,2.8,2.2));Wl.box((0,0,2.93),(3.9,2.8,.06))
        for x in(-1.37,1.37):Wl.box((x,-1.38,1.85),(1.16,.12,2.2))
        Wl.box((0,-1.38,1.12),(1.42,.12,.72));T2.box((0,0,.79),(3.8,2.7,.05));T2.box((0,-1.50,1.50),(1.70,.36,.07));T2.box((0,-1.44,2.62),(1.62,.18,.12));T2.box((0,-1.45,2.92),(4.4,.14,.16));T2.box((0,-1.47,.83),(3.9,.08,.12))
        for x in(-.75,.75):T2.box((x,-1.45,2.06),(.10,.16,1.12))
        for x in(-1.37,1.37):T2.box((x,-1.455,1.42),(1.10,.03,.045));T2.box((x,-1.455,2.62),(1.10,.03,.045))
        for y in(-1.45,1.45):beamq(T2,(-2.05,y,2.80),(2.05,y,2.80),.12,.18)
        for y in(-1.80,1.80):beamq(T2,(-2.5,y,3.02),(2.5,y,3.02),.09,.10)
        Wl.box((0,-1.42,.88),(3.9,.16,.24));Wl.box((0,1.42,.88),(3.9,.16,.24));C_.done(col_,True);bev2(A2.done(ashlar),.008);Cq.done(ashlar,True);Wl.done(wall_);T2.done(trim);roof_((0,0,3.06),1.,2.85,2.25,1.45,1.50,.42,rib=.22,orn=.6)
        In=Bag();In.box((.25,.35,1.55),(1.25,.55,.05))                       # inside: a low table, books, a scroll on the wall, a hanging blind half raised
        for x in(-.30,.80):
            for y in(.13,.57):In.box((x,y,1.18),(.05,.05,.72))
        for i in range(4):In.box((.62+.02*i,.36,1.60+.038*i),(.24,.32,.034))
        In.box((-.30,1.27,1.60),(.46,.02,.03));In.box((-.30,1.27,2.50),(.46,.02,.03));bev(In.done(trim),.004,2);Sc=Bag();Sc.box((-.30,1.28,2.05),(.38,.006,.88));Sc.done(paint('wscroll',(.40,.34,.24),(.56,.50,.37),5,bump=0))
        Es=Bag()                                            # begonia lattice in the east wall: the window we sit behind later
        qiuwen(Es,lambda a,b:(1.995,a,b),-.52,.42,1.63,2.72,.17,.0115)
        for y in(-.54,.44):Es.tube([(1.995,y,1.60),(1.995,y,2.75)],.030,8)
        for z in(1.60,2.75):Es.tube([(1.995,-.54,z),(1.995,.44,z)],.030,8)
        Es.done(col_,True);Ep=Bag();Ep.box((1.984,-.05,2.175),(.006,.96,1.13));Ep.done(WWIN)
        Bl=Bag()
        for i in range(17):Bl.box((0,-1.30,2.56-i*.019),(1.36,.010,.012))
        Bl.tube([(-.68,-1.30,2.23),(.68,-1.30,2.23)],.022,8);Bl.done(matin)
        def lf(sg):
            B=Bag()
            for u in(.015,.665):B.box((-sg*u,0,0),(.034,.036,1.06))
            for z in(-.515,.515,-.20):B.box((-sg*.34,0,z),(.68,.034,.034))
            for i in range(1,8):B.box((-sg*.68*i/8,0,.155),(.012,.016,.70))
            for z in np.linspace(-.10,.42,5):B.box((-sg*.34,0,z),(.66,.016,.012))
            B.box((-sg*.34,0,-.355),(.66,.018,.28));B.done(trim);G_=Bag();G_.box((-sg*.34,.012,.155),(.65,.003,.70));G_.done(WWIN)
        for sg in(-1,1):group(lambda:lf(sg),(sg*.68,-1.52,2.06),sg*(2.05 if lit_ else 0.))
        if lit_:lamp3((.02,.40,1.70),paperglow('roomlamp',(1,.47,.16),2.0,.002,.105),0,False);group(lambda:None,(0,0,0))
    global WWIN;m=paint('wwin',(.20,.18,.14),(.30,.27,.21),18,trans=.45,bump=0,k=.004);WWIN=m;O=group(f,(-26.1,18.6,.55),.10,.96)
    if lit_:
        for p_,w_,s_ in(((.02,.10,1.95),30.,.14),((-.9,.5,2.3),12.,.3)):c_,q_=math.cos(.10),math.sin(.10);lamp_l((-26.1+.96*(p_[0]*c_-p_[1]*q_),18.6+.96*(p_[0]*q_+p_[1]*c_),.55+.96*p_[2]),w_,(1,.50,.20),s_)
    return O
# ---- a lamp-boat: carved rail, latticed cabin, two lamps behind the paper
def redboat():
    def f():
        a=np.linspace(-1,1,60);hb=.64*np.clip(1-np.abs(a)**3.2,0,1)**.7+.012;sh=.30+.42*np.abs(a)**3;v=np.linspace(-1,1,19);U,Vv=np.meshgrid(a,v,indexing='ij');B=Bag();B.grid(np.stack([U*3.6,hb[:,None]*Vv,-.16+(sh[:,None]+.16)*np.abs(Vv)**2.6],-1));B.done(redlac,True);D=Bag()
        for x in np.arange(-3.2,3.21,.16):q=x/3.6;D.box((x,0,.225+.16*abs(q)**5),(.152,2*.96*(.64*(1-abs(q)**3.2)**.7),.03))
        D.done(deckm);T2=Bag()
        for sg in(-1,1):
            T2.tube(np.stack([a*3.6,sg*hb,sh+.01],-1),.036,9);T2.tube(np.stack([a*3.58,sg*hb*.985,sh-.10],-1),.016,7);T2.tube(np.stack([a*3.52,sg*hb*.955,sh-.19],-1),.010,6);T2.tube([(sg*3.52,0,-.17),(sg*3.62,0,.25),(sg*3.68,0,.80)],np.array([.05,.05,.036]),10)
            for y in(-.44,.44):                                                     # a low rail fore and aft of the cabin
                X0_,X1_=sg*1.95,sg*2.75;T2.tube([(X0_,y,.62),(X1_,y*.80,.64)],.020,7);T2.tube([(X0_,y,.45),(X1_,y*.80,.47)],.012,6)
                for q in np.linspace(0,1,4):T2.tube([(X0_+(X1_-X0_)*q,y*(1-.2*q),.24),(X0_+(X1_-X0_)*q,y*(1-.2*q),.66)],.018,7)
        bays=np.linspace(-1.75,1.75,5)
        for x in bays:
            for y in(-.46,.46):T2.tube([(x,y,.2),(x,y,1.62)],.036,9)
        for y in(-.46,.46):
            for z,h_ in((.27,.10),(.62,.05),(1.38,.04),(1.55,.075)):T2.box((0,y,z),(3.56,.055,h_))
        for i in range(4):
            for y in(-.47,.47):
                x0,x1=bays[i]+.04,bays[i+1]-.04;m_=(x0+x1)/2;T2.box((m_,y,1.0),(.030,.030,.74))
                for x in np.linspace(x0,x1,9):T2.box((x,y,1.08),(.011,.016,.58))
                for z in(.76,.90,1.04,1.18,1.30):T2.box((m_,y,z),(x1-x0,.016,.011))
                T2.box((m_,y*.985,.45),(x1-x0,.022,.26))
        for x in(-1.80,1.80):T2.box((x,0,1.50),(.05,.90,.14));T2.box((x,-.34,.90),(.03,.20,1.24));T2.box((x,.34,.90),(.03,.20,1.24))
        bev(T2.done(trim),.004,1);W2=Bag()
        for i in range(4):
            for y in(-.445,.445):W2.box(((bays[i]+bays[i+1])/2,y,1.0),(.80,.010,.78))
        W2.done(RWIN)
        Sh=Bag()                                             # other people's evening: guests at table, drawn on the paper by their own lamps
        for i,(x,kind) in enumerate(((-1.38,0),(-1.02,1),(-.52,0),(-.12,2),(.36,1),(.78,0),(1.22,2),(1.50,1))):
            for y in(-.4535,.4535):
                h_=(.0,.03,-.02)[i%3];sq=(1.,.012);Sh.lathe([(0,.63),(.150,.63),(.158,.72),(.135,.80),(.085,.855),(.036,.880),(.034,.905)],(x,y,h_),24,sq);Sh.lathe([(0,.895),(.034,.905),(.050,.935),(.052,.965),(.040,.995),(0,1.008)],(x+.008,y,h_),20,sq);Sh.lathe([(0,1.0),(.018,1.006),(.021,1.024),(0,1.040)],(x-.012,y,h_),14,sq)
                if kind==1:Sh.tube([(x+.09,y,.80+h_),(x+.17,y,.84+h_),(x+.150,y,.93+h_)],np.array([.026,.019,.014]),6);Sh.lathe([(0,.93),(.022,.935),(.028,.955)],(x+.150,y,h_),12,sq)
                if kind==2:Sh.tube([(x-.09,y,.78+h_),(x-.19,y,.74+h_),(x-.25,y,.80+h_)],np.array([.026,.018,.011]),6)
        Sh.V=[np.stack([v[:,0],np.sign(v[:,1])*np.clip(np.abs(v[:,1]),.449,.458),v[:,2]],1) for v in Sh.V];Sh.done(SILH);roof_((0,0,1.62),1.,2.20,.84,1.45,.46,.13,rib=.13,orn=.30)
        for x,y,z in((-1.98,-.62,1.30),(-1.98,.62,1.30),(1.98,-.62,1.30),(1.98,.62,1.30)):lamp3((x,y,z),RLAMP,1.6,True)
        P_=Bag();P_.tube([(3.2,0,.38),(3.35,0,1.25),(3.62,0,1.52),(3.80,0,1.46)],.016,8);P_.done(trim,True);lamp3((3.80,0,1.22),RLAMP,1.0,True)
    global RWIN,RLAMP,SILH
    SILH=glow('silh',(1,.20,.045),.15,k=.004)
    m,N,L=nodes('rwin');x,y,z=obj_xyz(N,L);h_=0.
    for x_ in(-.52,.40):dx=mth(N,L,'SUBTRACT',x,x_);dz=mth(N,L,'SUBTRACT',z,.98);q=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'ADD',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',dx,dx),.55),mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',dz,dz),1.6)),-6.));h_=q if isinstance(h_,float) else mth(N,L,'ADD',h_,q)
    t_=noise(N,L,9.,(1,1,1),5,True);cu=smooth(N,L,mth(N,L,'ABSOLUTE',mth(N,L,'SUBTRACT',mth(N,L,'ABSOLUTE',x),1.42)),.06,.20,.42,1.);w_=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',mth(N,L,'ADD',.17,mth(N,L,'MULTIPLY',h_,1.25)),cu),mth(N,L,'ADD',.72,mth(N,L,'MULTIPLY',t_,.56)));e_=N.new('ShaderNodeEmission');L.new(ramp(N,L,w_,(.15,(1.,.27,.070)),(.6,(1.,.40,.13)),(1.3,(1.,.55,.23))),e_.inputs[0]);L.new(w_,e_.inputs[1]);air(N,L,e_.outputs[0],.004,.2);RWIN=m;RLAMP=paperglow('rlamp',(1,.30,.085),1.9,.003,.095);O=new(f);O+=[lamp_l((0,0,1.0),46.,(1,.42,.17),.5),lamp_l((0,-1.1,1.1),26.,(1,.32,.12),.3)];return [(o,o.location.copy(),o.rotation_euler.copy()) for o in O]
# ---- cups on a stone table
def cups(loc,ped=True,snowy=False):
    def f():
        A=Bag();A.lathe([(0,.0),(.200,.0),(.205,.035),(.175,.055),(.172,.085),(.135,.115),(.112,.20),(.110,.33),(.140,.43),(.205,.500),(.385,.520),(.412,.532),(.420,.556),(.414,.582),(.402,.590),(0,.590)],(0,0,0),72);A=A.done(stele if ped else ashlar,True) if ped else None
        if snowy:
            a=np.linspace(0,math.tau,120,endpoint=False);u=np.linspace(0,1,26);ed=np.clip(.372+.040*fb(np.cos(a)*2.+3,5,4)+.045*fb(np.sin(a)*3.+7,6,4),.24,.405);Aa,Uu=np.meshgrid(a,u,indexing='ij');rr=ed[:,None]*Uu;X=rr*np.cos(Aa);Y=rr*np.sin(Aa);th=.020+.011*fb(X*5+Y*4+2,8,4)+.012*(X*.5-Y*.9)/.4;Z=np.maximum(.587+np.maximum(th,.005)*np.clip((1-Uu**6),0,1)**.6-.004*(Uu>.99),.584)
            for x,y in((-.115,.02),(.115,-.03)):d=np.hypot(X-x,Y-y);Z=Z+.011*np.exp(-((d-.062)/.018)**2)
            B=Bag();B.grid(np.stack([X,Y,Z],-1),True);B.done(snow_,True)
        for j,(x,y) in enumerate(((-.115,.02),(.115,-.03))):
            if snowy:
                g=np.linspace(0,math.tau,40,endpoint=False);u=np.linspace(0,1,10);Gg,Uu=np.meshgrid(g,u,indexing='ij');rr=.0385*Uu;Z=.6385+.016*(1-Uu**2.2)*(1+.25*np.cos(Gg-1.2+j))+.0035*np.sin(Gg*3+j)*Uu;B=Bag();B.grid(np.stack([x+rr*np.cos(Gg)-.003,y+rr*np.sin(Gg),Z],-1),True);B.done(snow_,True)
            B=Bag();B.lathe([(0,.590),(.019,.590),(.020,.596),(.018,.600),(.030,.614),(.040,.634),(.0445,.653),(.0432,.6545),(.0405,.6535),(.037,.634),(.025,.612),(0,.606)],(x,y,0),64);B.done(celadon,True);T2=Bag();T2.lathe([(0,.640),(.0385,.640)],(x,y,0),40)
            if not snowy:T2.done(paint('tea%.1f'%x,(.05,.035,.012),(.09,.065,.022),4,rough=.05,bump=0))
    return group(f,loc)
def steam(loc,k=1.,xs=(-.115,.115),tall=.42):
    """warm breath over a cup: thin, pale, gone within a hand's breadth or two, two of them leaning together"""
    m,N,L=nodes('steam');g=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],s.inputs[0]);mp=N.new('ShaderNodeMapping');L.new(g.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(9,9,3.6);t_=N.new('ShaderNodeTexNoise');t_.inputs['Scale'].default_value=1.7;t_.inputs['Detail'].default_value=6;L.new(mp.outputs[0],t_.inputs[0]);z=mth(N,L,'DIVIDE',s.outputs['Z'],tall);n_=mth(N,L,'SUBTRACT',t_.outputs[0],.5);wob=mth(N,L,'MULTIPLY',n_,mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'MAXIMUM',z,0.),1.2),.40));al=0.
    for i,x_ in enumerate(xs):
        lean=mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'MAXIMUM',z,0.),1.5),.055-x_*.86);dx=mth(N,L,'ADD',mth(N,L,'SUBTRACT',mth(N,L,'SUBTRACT',s.outputs['X'],x_),lean),wob);w_=mth(N,L,'ADD',.0055 if len(xs)==1 else .011,mth(N,L,'MULTIPLY',z,.040));q=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'DIVIDE',dx,w_)),2.),-1.));q=mth(N,L,'MULTIPLY',q,(1.,.72)[i%2]);al=q if isinstance(al,float) else mth(N,L,'ADD',al,q)
    fd=mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',1.,z),0.),1.6),mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',z,9.),1.));v=N.new('ShaderNodeValue');v.outputs[0].default_value=k;a_=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',al,fd),mth(N,L,'MULTIPLY',v.outputs[0],mth(N,L,'MULTIPLY',smooth(N,L,t_.outputs[0],.34,.68),.95)));e_=N.new('ShaderNodeEmission');e_.inputs[0].default_value=(.52,.62,.66,1);e_.inputs[1].default_value=.62;tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');L.new(mth(N,L,'MINIMUM',a_,.6),x.inputs[0]);L.new(tr.outputs[0],x.inputs[1]);L.new(e_.outputs[0],x.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x.outputs[0],o.inputs[0]);ob=mesh([(-.30,0,0),(.30,0,0),(.30,0,tall),(-.30,0,tall)],[(0,1,2,3)],m);ob.location=loc;ob.visible_shadow=False;return ob,mp,v
# ---- lanterns carried two by two; a lamp on a bracket at every post of the bridge
PLAMP=paperglow('plamp',(1,.44,.14),2.2,.003,.115)
def lanternpair(n=1):o=lamp3((0,0,0),PLAMP,1.5,True);return o
def rowlamps():
    m=paperglow('rowlamp',(1,.44,.14),1.,.003,.100);N,L=m.node_tree.nodes,m.node_tree.links;oi=N.new('ShaderNodeObjectInfo');sc=N.new('ShaderNodeSeparateColor');L.new(oi.outputs['Color'],sc.inputs[0]);L.new(mth(N,L,'MULTIPLY',sc.outputs[0],mth(N,L,'ADD',1.75,mth(N,L,'MULTIPLY',oi.outputs['Random'],.55))),PW(m).inputs[1]);O=[];Ar=Bag()
    for x in np.arange(XB0,XB1+.1,1.525):
        y,z=float(by(x))-1.08,float(deck(x));Ar.tube([(x,y,z+.965),(x,y-.20,z+1.015),(x,y-.315,z+1.005),(x,y-.33,z+.975)],np.array([.020,.017,.013,.010]),8);Ar.tube([(x,y-.02,z+.80),(x,y-.17,z+.995)],.010,6);o=lamp3((x,y-.32,z+.735),m,1.15,True);o.color=(0,0,0,1);O.append((o,lamp_l((x,y-.20,z+.76),0.,(1,.45,.18),.09)))
    Ar.done(lampwood,True);return O
def setrow(O,i,v):O[i][0].color=(v,v,v,1);O[i][1].data.energy=7.5*v;O[i][1].hide_render=v<.004
# ---- petals: never black against the sky, never on the lens
def fallmat():
    m,N,L=nodes('fallpetal');g=N.new('ShaderNodeNewGeometry');c=ramp(N,L,g.outputs['Random Per Island'],(0.,(.74,.72,.64)),(1.,(.96,.94,.88)));d=N.new('ShaderNodeBsdfDiffuse');q=N.new('ShaderNodeBsdfTranslucent');L.new(c,d.inputs[0]);L.new(c,q.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.55;L.new(d.outputs[0],x.inputs[1]);L.new(q.outputs[0],x.inputs[2]);e_=N.new('ShaderNodeEmission');e_.inputs[0].default_value=(*[v*1.05 for v in FOG],1);ad=N.new('ShaderNodeAddShader');L.new(x.outputs[0],ad.inputs[0]);L.new(e_.outputs[0],ad.inputs[1]);air(N,L,ad.outputs[0],.006,.3);return m
FALLP=fallmat()
u_=np.linspace(-1,1,4);SHP=np.array([(-1,0,.02),(-.45,.46,.20),(.35,.58,.16),(.92,.22,.02),(.84,0,.07),(.92,-.22,.02),(.35,-.58,.16),(-.45,-.46,.20)],float)
def storm(n,box,size=(.016,.030),seed=3,mt=None):
    r=np.random.default_rng(seed);k=len(SHP);me=bpy.data.meshes.new('st');me.from_pydata([(0,0,0)]*(k*n),[],[tuple(range(k*i,k*i+k)) for i in range(n)]);me.materials.append(mt or FALLP);o=bpy.data.objects.new('st',me);S.collection.objects.link(o);p=np.stack([r.uniform(*b,n) for b in box],1);w=r.normal(0,1,(max(4,n//90),2))      # they come in loose drifts, not evenly
    c=np.stack([r.uniform(*box[0],len(w)),r.uniform(*box[1],len(w))],1);j=r.integers(0,len(w),n);on=r.random(n)<.55;p[on,:2]=(c[j]+r.normal(0,1,(n,2))*np.array([1.7,1.3]))[on];return dict(o=o,p=p,s=r.uniform(*size,n)*r.uniform(.75,1.1,n),ph=r.uniform(0,6.28,n),v=r.uniform(.45,.95,n),box=box)
def fall(C_,t,k=1.,wind=(.35,.05),floor=.02,up=0.,dx=0.,near=1.7):
    b=C_['box'];p,s_,ph,v=C_['p'],C_['s'],C_['ph'],C_['v'];C_['o'].hide_render=k<.003
    if k<.003:return
    w=lambda i,q:(q-b[i][0])%(b[i][1]-b[i][0])+b[i][0];z=w(2,p[:,2]-(v-up)*t);x=w(0,p[:,0]+wind[0]*v*t)+.22*np.sin(t*1.3+ph)+dx;y=w(1,p[:,1]+wind[1]*v*t)+.15*np.cos(t*1.1+ph);on=z<=floor+.03;z=np.maximum(z,floor);A,B_,C2=np.where(on,0,t*1.6+ph),np.where(on,0,np.sin(t*1.9+ph)),np.where(on,ph,t+ph)
    ca,sa,cb,sb,cc,sc=np.cos(A),np.sin(A),np.cos(B_),np.sin(B_),np.cos(C2),np.sin(C2);M=np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],-1).reshape(-1,3,3);P_=np.stack([x,y,z],-1);d=np.linalg.norm(P_-np.array(cam.location),axis=1);s2=s_*min(k,1.)*np.clip((d-near)/.8,0,1)
    V=np.einsum('nij,mj->nmi',M,SHP)*s2[:,None,None]+P_[:,None];C_['o'].data.vertices.foreach_set('co',V.astype('f').ravel());C_['o'].data.update()
def ropemesh(n=30,r_=.016,mt=None):
    B=Bag();B.tube(np.stack([np.linspace(0,1,n),0*np.linspace(0,1,n),0*np.linspace(0,1,n)],1),r_,9);return B.done(ropem2,True)
ropem2=paint('ropew',(.11,.085,.050),(.30,.235,.150),60,(1,1,1),bump=.8)
def ropeset(o,p,q,sag,r_=.0135,n=30):
    u=np.linspace(0,1,n)[:,None];P_=np.array(p,float)*(1-u)+np.array(q,float)*u;P_[:,2]-=sag*4*u[:,0]*(1-u[:,0]);P_[:,2]=np.maximum(P_[:,2],-.05);B=Bag();B.tube(P_,r_,9);o.data.vertices.foreach_set('co',np.concatenate(B.V).astype('f').ravel());o.data.update()
def loopring():
    """the eye of the mooring line: a loop with its splice, dropped over the post"""
    B=Bag();a=np.linspace(0,math.tau,40);B.tube(np.stack([.118*np.cos(a),.118*np.sin(a),.012*np.sin(a*2)],1),.0135,9);B.tube(np.stack([.126*np.cos(a),.126*np.sin(a),.026+.010*np.cos(a)],1),.0135,9);b=np.linspace(0,1,8);B.tube(np.stack([.118+.13*b,-.02*b,-.01-.02*b],1),np.linspace(.024,.0145,8),9);return B.done(ropem2,True)
def mooring(p=(-12.55,11.9),top=1.15):
    B=Bag();q=np.linspace(0,1,14);B.tube(np.stack([p[0]-.05*(1-q),p[1]+0*q,-.7+(top+.7)*q],1),(.092+.006*np.sin(q*21))*(1+0*q),18);B.lathe([(0,.012),(.070,.010),(.090,-.004),(.092,-.03)],(p[0],p[1],top),18);B.done(post,True);return loopring()
def ringset(o,p,to):o.location=p;o.rotation_euler=(0,0,math.atan2(to[1]-p[1],to[0]-p[0]))
def shiftgirl(x):
    """she is modelled at mid bridge; put her at another place on it"""
    d=(x-1.0,float(by(x))-float(by(1.0)),float(deck(x))-float(deck(1.0)))
    for o in S.collection.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in('gown','hair_her','pipa'):o.location=d
    HL_=bpy.data.objects['her'];HL_.location=HL_.location+Vector(d)
    for o in(_hob,_o):o.location=o.location+Vector(d)
def footbridge(xb,y0=-17.,y1=13.,top=1.95,base_=1.25):
    """a small timber bridge that starts and ends on the ground"""
    h=lambda y:base_+top*np.sin(np.pi*np.clip((y-y0)/(y1-y0),0,1))**1.15;r=np.random.default_rng(int(abs(xb)*10));D=Bag();P_=Bag();Rl_=Bag();F_=Bag();ys=np.linspace(y0,y1,60)
    for y in np.arange(y0,y1,.245):D.box((xb+r.normal(0,.015),y,h(y)),(2.0+r.uniform(-.06,.06),.225,.060))
    for e in(-.74,.74):P_.tube(np.stack([0*ys+xb+e,ys,h(ys)-.17],1),.125,9)
    for y in np.arange(y0+3.,y1-1.5,3.75):
        beamq(P_,(xb-1.26,y,h(y)-.40),(xb+1.26,y,h(y)-.40),.20,.20)
        for e in(-.86,.86):P_.tube([(xb+e*1.13,y,-1.2),(xb+e,y,h(y)-.48)],np.array([.140,.118]),20);plate(P_,[(-.50,.07),(.50,.07),(.50,.02),(.32,-.07),(-.32,-.07),(-.50,.02)],(xb+e*.86,y,h(y)-.27),(0,1,0),(0,0,1),(1,0,0),.15)
        beamq(P_,(xb-1.12,y+.12,.60),(xb+1.12,y+.12,.60),.07,.14)
        if h(y)>1.9:beamq(P_,(xb-.94,y-.12,.70),(xb+.88,y-.12,h(y)-.60),.065,.115);beamq(P_,(xb+.94,y+.12,.70),(xb-.88,y+.12,h(y)-.60),.065,.115)
    for e in(-.98,.98):
        for hh,rr in((.90,.046),(.60,.032),(.09,.042)):Rl_.tube(np.stack([0*ys+xb+e,ys,h(ys)+hh],1),rr,10)
        Y=np.arange(y0,y1+.01,1.5)
        for y in Y:Rl_.box((xb+e,y,h(y)+.47),(.120,.120,1.02));budcap(Rl_,(xb+e,y,h(y)+.985),.86)
        for y in Y[:-1]:
            for q in(.40,1.10):Rl_.tube([(xb+e,y+q,h(y+q)+.09),(xb+e,y+q,h(y+q)+.60)],.019,8);Rl_.tube([(xb+e,y+q,h(y+q)+.60),(xb+e,y+q,h(y+q)+.70),(xb+e,y+q,h(y+q)+.80),(xb+e,y+q,h(y+q)+.88)],np.array([.040,.028,.046,.040]),10)
            Rl_.tube([(xb+e,y+.40,h(y+.4)+.34),(xb+e,y+1.10,h(y+1.1)+.34)],.016,8)
    for yy,sg in((y0,-1),(y1,1)):                           # masonry that takes the end of the bridge down into the bank
        for j in range(6):
            for i in range(4):F_.box((xb-1.02+i*.68+(.12 if j%2 else -.04),yy+sg*(.34+.04*j),h(yy)-.17-j*.21),(.665,.80,.20))
        F_.box((xb,yy+sg*.34,h(yy)-.06),(2.75,.86,.11))
        for i in range(5):F_.box((xb+r.normal(0,.05),yy+sg*(1.02+i*.62),h(yy)-.10-i*.035-.20),(1.5+r.uniform(-.2,.2),.58,.42),r.normal(0,.06))
    D.done(plank);P_.done(post,True);Rl_.done(plank);bev2(F_.done(ashlar))
def bridgehead(ops,main=(0,0)):
    """the stone and the peony by the bridge: the same stone, the same vine, the same six stems whenever we come back; only the flowers differ"""
    gz=ground(-16.9,12.3);PB,TP=peonybush((-16.9,12.3,gz-.03),ops,5,1.05,main);tablet((-17.75,12.75,gz-.05),.10,.78,1.35,['w_hongyao1.png','w_hongyao2.png']);vine(-18.24,-18.06,12.70,gz-.02,gz+.95,900,77);return gz,PB
# ================================================================ landmarks: the same things in the same places in every shot of the lake
def stonetable(loc):
    def f():
        A=Bag();A.lathe([(0,.0),(.200,.0),(.205,.035),(.175,.055),(.172,.085),(.135,.115),(.112,.20),(.110,.33),(.140,.43),(.205,.500),(.385,.520),(.412,.532),(.420,.556),(.414,.582),(.402,.590),(0,.590)],(0,0,0),72);A.done(stele,True)
    return group(f,loc)
def dewleaf(tip,k=1.,yaw=0.):
    """the long leaf with one drop at its point: the same leaf wherever it is seen"""
    def f():
        LF=Bag();a=np.linspace(0,1,22);LL=np.stack([.30-.21*a,-.16-.20*a,1.30+.085*np.sin(a*2.1)-.075*a**2.2],1);hw=.044*np.sin(np.pi*np.clip(a*.94+.03,0,1))**.8;U,V=np.meshgrid(a,np.linspace(-1,1,11),indexing='ij');sd=np.array([-.56,.60,-.57]);P_=LL[:,None]+sd[None,None]*(hw[:,None]*V)[...,None]+np.array([0,0,1.])*(.012*np.abs(V)**1.3+.0012*np.sin(U*30)*np.abs(V))[...,None];o0=np.array([.09,-.36,1.2985]);LF.grid(P_-o0);uvset(LF.done(pleaf,True),np.stack([U,(V+1)/2],-1).reshape(-1,2));St_=Bag();St_.tube(np.array([(.52,.46,.05),(.50,.42,.50),(.455,.26,.84),(.40,.06,1.04),(.350,-.10,1.20),LL[0]])-o0,[.0050,.0046,.0042,.0038,.0034,.0030],9);St_.done(pstem,True)
    return group(f,tip,yaw,k)
CLOUD=None
def cloudset(x,a=1.):
    """a bank of cloud in front of the moon: x metres off its centre, 0 = right over it. returns how much of the light it takes"""
    global CLOUD
    if CLOUD is None:
        m,N,L=nodes('mooncloud');ox,oy,oz=obj_xyz(N,L);t=noise(N,L,.0105,(1,1,3.4),8,True);t2=noise(N,L,.034,(1,1,3.0),7,True);el=mth(N,L,'ADD',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',ox,ox),1/205.**2),mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',oz,oz),1/43.**2));bd=mth(N,L,'SUBTRACT',mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,1.5),mth(N,L,'MULTIPLY',t2,.55)),mth(N,L,'MULTIPLY',el,.95));al=smooth(N,L,bd,.16,.92);v=N.new('ShaderNodeValue');v.name='A';e_=N.new('ShaderNodeEmission');L.new(ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',t2,.7),mth(N,L,'MULTIPLY',al,.3)),(.30,(.135,.190,.205)),(.55,(.085,.135,.158)),(.80,(.052,.092,.115))),e_.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');x_=N.new('ShaderNodeMixShader');L.new(mth(N,L,'MULTIPLY',al,v.outputs[0]),x_.inputs[0]);L.new(tr.outputs[0],x_.inputs[1]);L.new(e_.outputs[0],x_.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x_.outputs[0],o.inputs[0]);CLOUD=mesh([(-260,0,-66),(260,0,-66),(260,0,66),(-260,0,66)],[(0,1,2,3)],m);CLOUD.visible_shadow=False;CLOUD['v']=1
    CLOUD.location=(57.+x,378.,80.+.02*x);CLOUD.data.materials[0].node_tree.nodes['A'].outputs[0].default_value=.97*a;return a*math.exp(-(x/95.)**2)
OPS_NOW=[0.,.03,0.,.06,.02,0.];OPS_THEN=[1.,.86,.70,.95,.55,.78];FZ=1.33;EYE=None;RL=[];PB=[]
def landmarks(house=False,ops=None,main=(0,0),table=True):
    """the house west of the bridge, the pavilion's table, the two stones, the peony, the mooring post, a lamp on every post of the bridge"""
    global FZ,EYE,RL,PB,gz
    bpy.context.view_layer.update();FZ=ground(-20.6,14.6,2.6);westhouse(house);gz,PB=bridgehead(ops or OPS_NOW,main);tablet((-24.5,11.6,ground(-24.5,11.6)-.08),.50,.62,1.55,['w_xiangshi.png'])
    if table:stonetable((-20.6,14.75,FZ))
    EYE=mooring();EYE.hide_render=True;RL=rowlamps()
    for i in range(len(RL)):setrow(RL,i,0.)

WALK=[]
def walker(girl):
    """a passer-by seen from across the lake: a robe and a bent head in the colour of the evening"""
    if not WALK:
        c1=paint('walk1',(.095,.120,.130),(.150,.180,.190),6,(4,4,1),k=.018);c2=paint('walk2',(.150,.150,.150),(.225,.220,.215),6,(4,4,1),k=.018)
        for g_,c_ in((False,c1),(True,c2)):q=new(person,(0,0,0),0.,.97,c_,g_);WALK.append([o.data for o in q if o.data.materials[0].name not in('pipa','hair_her','hair')]);[bpy.data.objects.remove(o) for o in q]
        Ht=Bag();Ht.lathe([(0,1.835),(.05,1.822),(.255,1.700),(.250,1.690),(0,1.745)],(0,.0,0),28);Ht.lathe([(.075,1.72),(.105,1.60),(.150,1.46),(.215,1.36),(.235,1.22)],(0,.02,0),24,(1.,.72));h1=Ht.done(paint('hat',(.17,.150,.110),(.28,.250,.185),20,k=.018),True);WALK[0].append(h1.data);bpy.data.objects.remove(h1);Vl=Bag();Vl.lathe([(0,1.815),(.070,1.795),(.108,1.72),(.118,1.62),(.138,1.50),(.205,1.38),(.225,1.20),(.215,1.02)],(0,.015,0),28,(1.,.76));h2=Vl.done(c2,True);WALK[1].append(h2.data);bpy.data.objects.remove(h2)
        St_=Bag();St_.tube([(0,0,0),(.16,0,.30),(.40,0,.52),(.46,0,.50)],np.array([.011,.010,.008,.006]),7);WALK.append(St_.done(lampwood,True).data);bpy.data.objects.remove(bpy.data.objects[-1]) if False else None
    out=[]
    for me in WALK[1 if girl else 0]:o=bpy.data.objects.new('wk',me);S.collection.objects.link(o);out.append(o)
    s=bpy.data.objects.new('wkst',WALK[2]);S.collection.objects.link(s);return out,s
def walkset(W_,x,sg,dy,t,u,ph):
    """on the bridge at x, walking the way sg points; the lantern hangs from the stick in the forward hand"""
    out,s=W_;y=float(by(x))+dy;z=float(deck(x))+.04;b=.018*abs(math.sin(t*3.1+ph));yw=(0. if sg>0 else math.pi)+math.pi/2
    for o in out:o.location=(x,y,z+b);o.rotation_euler=(0,0,yw);o.scale=(u,)*3
    s.location=(x+sg*.18,y-.14,z+b+1.02);s.rotation_euler=(0,0,0. if sg>0 else math.pi);s.scale=(u,)*3;return Vector((x+sg*.64,y-.14,z+b+1.52-.27))
