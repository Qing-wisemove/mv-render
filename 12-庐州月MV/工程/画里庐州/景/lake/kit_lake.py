"""The lake set shared by the film. A shot sets MODE (night, day, dusk, dawn) and options, runs this, then gives its own move."""
import sys,os,math,time
AR=sys.argv[sys.argv.index('--')+1:];OD=AR[0];W_,SP_,F0,F1,ST=map(int,AR[1:6]);LIST_=[int(v) for a in AR if a.startswith('frames=') for v in a[7:].split(',')];here=os.path.dirname(os.path.abspath(__file__));MODE=globals().get('MODE','night');AK=dict(night=1.,day=.60,dusk=.85,dawn=.52)[MODE];AGED={'lacquer','plank','post','tile','column','trim','ashlar','shorestone','hull','hullin','deckwood','leaf','bush','stemg','reed','reedg','reedd','tuft','lampwood'};DAMP={'post','ashlar'};OBJT={'hull','hullin','deckwood','matin','matout','lute_b','lute_f','ivory','padcloth','ropem','lampwood','redlac'};STRS=globals().get('STRS',(0,1,2,3))
base_=os.path.join(here,'base.py');src=open(base_ if os.path.exists(base_) else os.path.join(here,'长桥-定稿.py'),encoding='utf-8').read()
def rp(a,b,n=1):
    global src
    assert src.count(a)==n,(src.count(a),a[:90]);src=src.replace(a,b)
rp("A=sys.argv[sys.argv.index('--')+1:];","A=['x','960','8','9'];")
rp("# ------------------------------------------------ materials","FRONT=[];WAVE=[]\n# ------------------------------------------------ materials")
# the edge of the moonlight, as a mask every surface and the mist itself can read: 0 = now, 1 = then
rp("def air(N,L,sh,k=.0085,low=.55):","""def lit(N,L):
    if 'LIT' in N:return N['LIT'].outputs[0]
    g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);x=mth(N,L,'DIVIDE',mth(N,L,'MULTIPLY',s.outputs['X'],26.),mth(N,L,'MAXIMUM',mth(N,L,'ADD',s.outputs['Y'],11.),5.))
    v=N.new('ShaderNodeValue');FRONT.append(v);n=noise(N,L,.55,(1,.4,1.3),4);d=mth(N,L,'ADD',mth(N,L,'SUBTRACT',v.outputs[0],x),mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',n,.5),5.5));r=N.new('ShaderNodeMapRange');r.name='LIT';r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=-1.3;r.inputs['From Max'].default_value=1.3;L.new(d,r.inputs['Value']);return r.outputs[0]
def air(N,L,sh,k=.0085,low=.55):""")
rp("e.inputs[0].default_value=(*FOG,1);x=N.new('ShaderNodeMixShader')","L.new(mixc(N,L,lit(N,L),[v*.66 for v in FOG],FOG),e.inputs[0]);x=N.new('ShaderNodeMixShader')")
rp("def paint(n,a,b,","""def mixc(N,L,f,a,b):
    q=N.new('ShaderNodeMix');q.data_type='RGBA'
    for s_,v in((q.inputs['A'],a),(q.inputs['B'],b)):
        if hasattr(v,'node'):L.new(v,s_)
        else:s_.default_value=(*v,1)
    L.new(f,q.inputs['Factor']);return q.outputs['Result']
def paint(n,a,b,""")
rp("c=ramp(N,L,t,(.32,a),(.68,b));d=N.new('ShaderNodeBsdfPrincipled')","""c=ramp(N,L,t,(.32,a),(.68,b))
    if n=='lacquer':c=mixc(N,L,lit(N,L),ramp(N,L,t,(.30,(.066,.052,.042)),(.56,(.135,.112,.092)),(.74,(.185,.120,.090))),ramp(N,L,t,(.30,(.235,.024,.015)),(.56,(.400,.050,.026)),(.74,(.500,.078,.040))))
    if n[:3]=='mat' and n in OBJT:                          # woven bamboo
        x_,y_,z_=obj_xyz(N,L);q_=mth(N,L,'ADD',z_,mth(N,L,'MULTIPLY',y_,.8));w_=mth(N,L,'MULTIPLY',mth(N,L,'SINE',mth(N,L,'MULTIPLY',mth(N,L,'ADD',x_,q_),105.)),mth(N,L,'SINE',mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',x_,q_),105.)));t=mth(N,L,'ADD',mth(N,L,'MULTIPLY',t,.62),mth(N,L,'MULTIPLY',mth(N,L,'ADD',w_,1.),.19));c=ramp(N,L,t,(.32,a),(.68,b))
    if n in AGED:
        g_=N.new('ShaderNodeNewGeometry');hv=N.new('ShaderNodeHueSaturation');L.new(c,hv.inputs['Color']);vl=mth(N,L,'ADD',.80,mth(N,L,'MULTIPLY',g_.outputs['Random Per Island'],.40))
        if n in('lacquer','plank','deckwood','ashlar'):s_=N.new('ShaderNodeSeparateXYZ');L.new(g_.outputs['Normal'],s_.inputs[0]);vl=mth(N,L,'ADD',vl,mth(N,L,'MULTIPLY',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',s_.outputs['Z'],.55),0.),.42))
        if n in DAMP:s_=N.new('ShaderNodeSeparateXYZ');L.new(g_.outputs['Position'],s_.inputs[0]);vl=mth(N,L,'MULTIPLY',vl,smooth(N,L,mth(N,L,'ADD',s_.outputs['Z'],mth(N,L,'MULTIPLY',t,.30)),.16,.62,.40,1.))
        L.new(vl,hv.inputs['Value']);c=hv.outputs[0]
    d=N.new('ShaderNodeBsdfPrincipled')""")
rp("def noise(N,L,scale,stretch=(1,1,1),detail=6):\n    g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L.new(g.outputs['Position'],mp.inputs[0])","def noise(N,L,scale,stretch=(1,1,1),detail=6,ob=False):\n    g=N.new('ShaderNodeTexCoord' if ob else 'ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L.new(g.outputs['Object' if ob else 'Position'],mp.inputs[0])")
rp("m,N,L=nodes(n);t=noise(N,L,scale,stretch);","m,N,L=nodes(n);t=noise(N,L,scale,stretch,6,n in OBJT);")
rp("lacquer=paint('lacquer',(.17,.030,.020),(.36,.075,.045),7,(1,1,1),rough=.5)","lacquer=paint('lacquer',(.17,.030,.020),(.36,.075,.045),24,(.35,1,1),rough=.56,bump=.22)")
rp("def paint(n,a,b,scale=3.","def obj_xyz(N,L):g=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],s.inputs[0]);return s.outputs['X'],s.outputs['Y'],s.outputs['Z']\ndef smooth(N,L,v,a,b,lo=0.,hi=1.):\n    r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP'\n    for k,q in(('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)):r.inputs[k].default_value=q\n    L.new(v,r.inputs['Value']);return r.outputs[0]\ndef paint(n,a,b,scale=3.")
rp("d=mth(N,L,'MULTIPLY',cd.outputs['View Distance'],k)","d=mth(N,L,'MULTIPLY',cd.outputs['View Distance'],k*AK)")
rp("bark=paint('bark',(.018,.016,.016),(.075,.066,.060)","bark=paint('bark',(.028,.025,.023),(.105,.093,.082)")
rp("willow((-23.5,16.5,1.1),8.0,7,300,-.4)","willow((-26.7,14.2,.55),8.0,7,380,-.4)")
rp("def bank(cx,cy,","exec(compile(open(os.path.join(here,'fine.py'),encoding='utf-8').read(),'fine','exec'))\ndef bank_old(cx,cy,")
rp("bank(-21.5,15.5,8.2,6.0,1.25,5)","bank(-22.7,15.8,9.2,6.3,1.25,5)")
for q_ in('blades(cx','willow(o','sampan(o'):rp('def '+q_,'def '+q_.replace('(','_old('))
rp("Rl.box((x,by(x)+e,deck(x)+.50),(.115,.115,1.08));Rl.lathe([(0,0),(.075,.02),(.085,.07),(.05,.13),(.0,.17)],(x,by(x)+e,deck(x)+1.04),10)","Rl.box((x,by(x)+e,deck(x)+.50),(.138,.138,1.06));Cp_.lathe([(0,-.012),(.072,-.012),(.076,.0),(.060,.016),(.052,.028),(.070,.050),(.080,.078),(.076,.108),(.056,.138),(.028,.158),(0,.164)],(x,by(x)+e,deck(x)+1.035),30)")
rp("((.93,.050),(.56,.030),(.20,.034))","((.925,.053),(.625,.036),(.085,.048))");rp("deck(xs)+h_],1),r_,7)","deck(xs)+h_],1),r_,12)")
rp("Rl.tube([f_(c+q,.20),f_(c+q,.56)],.017,5)","Rl.tube([f_(c+q,.10),f_(c+q,.61)],.022,8)");rp("for h_ in(.32,.44):Rl.tube([f_(x,h_),f_(c-.36,h_)],.014,5);Rl.tube([f_(c+.36,h_),f_(x+1.525,h_)],.014,5)","for h_ in(.27,.44):Rl.tube([f_(x,h_),f_(c-.36,h_)],.0185,8);Rl.tube([f_(c+.36,h_),f_(x+1.525,h_)],.0185,8)\n        Rl.tube([f_(c-.36,.355),f_(c+.36,.355)],.0185,8)");rp("for q in np.linspace(-.6,.6,5):Rl.tube([f_(c+q,.57),f_(c+q,.92)],.013,5)","for q in(-.38,.38):Cp_.lathe([(0,.63),(.052,.63),(.060,.665),(.036,.700),(.034,.745),(.058,.800),(.074,.845),(.060,.885),(0,.89)],(c+q,by(c+q)+e,deck(c+q)),22)")
rp("Pp.tube([(x+.03,by(x)+e*1.16,-1.2),(x,by(x)+e,deck(x)-.08)],.125,9)","Pp.tube([(x+.03,by(x)+e*1.16,-1.4),(x+.02,by(x)+e*1.10,.2),(x,by(x)+e,deck(x)-.30)],np.array([.172,.158,.134]),22)");rp("    Pp.box((x,by(x),deck(x)-.36),(.20,2.75,.22));Pp.tube([(x,by(x)-1.0,.35),(x,by(x)+1.0,deck(x)-.5)],.055,6)\n","")
rp("D,Pp,Rl=Bag(),Bag(),Bag()","D,Pp,Rl=Bag(),Bag(),Bag();Cp_=Bag()");rp("Rl.done(lacquer)","Rl.done(lacquer);Cp_.done(lacquer,True)")
rp("sh=x.outputs[0]\n    air(N,L,sh,k);return m\ndef glow","""sh=x.outputs[0]
    if n in('gown','hair_her','pipa'):                      # she gathers out of the light, never pops
        tp=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');u=noise(N,L,5.,(1,1,.7),5);z_=N.new('ShaderNodeValue');z_.name='HER';HER.append(z_);r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=-.12;r.inputs['From Max'].default_value=.12;L.new(mth(N,L,'SUBTRACT',z_.outputs[0],u),r.inputs['Value']);air(N,L,sh,k*.55);o=next(q for q in N if q.type=='OUTPUT_MATERIAL');s0=o.inputs[0].links[0].from_socket;L.new(r.outputs[0],x.inputs[0]);L.new(tp.outputs[0],x.inputs[1]);L.new(s0,x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
    air(N,L,sh,k);return m
def glow""")
rp("FRONT=[];WAVE=[]","FRONT=[];WAVE=[];HER=[]")
rp("L.new(ramp(N,L,t,(.35,[v*.72 for v in ink]),(.65,[v*1.22 for v in ink])),e.inputs[0])","L.new(mixc(N,L,lit(N,L),ramp(N,L,t,(.35,[v*.50 for v in ink]),(.65,[v*.74 for v in ink])),ramp(N,L,t,(.35,[v*.80 for v in ink]),(.65,[v*1.14 for v in ink]))),e.inputs[0])")
rp("n=900;x=np.linspace(x0,x1,n);r=fb(x*f,seed)*.5+.5","n=2600;xe=x1;x1=x1*2.6;x=np.linspace(x0,x1,n);r=fb(x*f,seed)*.5+.5")
rp("r=np.maximum(r,.2);k=np.linspace(0,1,14)","r=np.maximum(r*(1-np.clip((x-xe*1.25)/(xe*1.2),0,1)**1.5),.2);k=np.linspace(0,1,14)")
rp("(-420,-30,0),(420,-30,0),(420,420,0),(-420,420,0)","(-900,-60,0),(2600,-60,0),(2600,900,0),(-900,900,0)")
rp("x.inputs['Factor'].default_value=1;L.new(base,x.inputs['A'])","hz_=N.new('ShaderNodeMapRange');hz_.interpolation_type='SMOOTHSTEP';hz_.inputs['From Min'].default_value=.0;hz_.inputs['From Max'].default_value=.13;L.new(z,hz_.inputs['Value']);L.new(hz_.outputs[0],x.inputs['Factor']);L.new(base,x.inputs['A'])")
rp("t=noise(N,L,7./H,(1,1,.55),9)","t=noise(N,L,7./H,(1,1,1.),7)")
rp("air(N,L,x.outputs[0],.0016,.5)","air(N,L,x.outputs[0],.0030,.5)")
rp("willow((27.5,15.6,1.0),7.2,9,260,-1.0)","willow((26.4,18.2,.62),8.6,9,820,-1.0,1.20)")
rp("willow((-17.6,13.4,1.0),9.4,4,430,1.5,1.15)","willow((-17.9,18.0,.62),9.8,4,680,-.9,1.10)")
rp("6,(1,6,1));plaster=paint(","6,(1,6,1),k=.0040);plaster=paint(")
rp("((7.1,4.9,2.5,1.2),(9.7,3.7,2.1,1.7))","((7.05,4.9,2.6,1.75),(9.6,3.8,2.2,2.9))")
rp("hair=paint('hair'","hair_her=paint('hair_her',(.008,.008,.010),(.02,.02,.024),20);hair=paint('hair'")
rp("robe=paint('robe'","pipa_=paint('pipa',(.10,.045,.022),(.26,.125,.055),9,(1,1,.2),rough=.4);robe=paint('robe'")
rp("K.V=[M(v) for v in K.V];K.done","K.V=[M(v) for v in K.V]\n    if girl:                                       # the lute, its neck above her shoulder\n        I=Bag();b_=np.linspace(0,1,26);w_=.150*np.sin(np.pi*b_**.62)**.85*(1-.42*b_)+.006;tl=-.50;ax=np.array([math.sin(tl),0,math.cos(tl)]);sx_=np.array([math.cos(tl),0,-math.sin(tl)]);o_=np.array([.10,.235,.92]);an=np.linspace(0,math.tau,24,endpoint=False)\n        I.grid(np.stack([o_+ax*.50*b_[:,None]+sx_*(w_[:,None]*math.cos(q))+np.array([0,1,0])*(w_[:,None]*.30*math.sin(q)) for q in an]),True);I.tube([o_+ax*.44,o_+ax*.74,o_+ax*.80+np.array([0,.03,0]),o_+ax*.90+np.array([0,.09,0])],np.array([.026,.020,.022,.012]),8)\n        for q in(.70,.75,.80,.85):I.tube([o_+ax*q-sx_*.075+np.array([0,.03,0]),o_+ax*q+sx_*.075+np.array([0,.03,0])],.0075,6)\n        I.V=[M(v) for v in I.V];I.done(pipa_,True)\n    K.done")
rp("K.done(hair,True)","K.done(hair_her if girl else hair,True)")
rp("bg.inputs[1].default_value=1.;","SKY=bg;");rp("L.new(h,hc.inputs['Factor'])","HALO=N.new('ShaderNodeValue');HALO.outputs[0].default_value=1.;L.new(mth(N,L,'MULTIPLY',h,HALO.outputs[0]),hc.inputs['Factor'])")
rp("e.inputs[1].default_value=1.9;","MOONE=e;")
rp("L.new(mth(N,L,'MULTIPLY',fa,.62),u.inputs['Strength'])","L.new(mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',fa,.62),smooth(N,L,cd.outputs['View Distance'],1.,10.,.30,1.)),u.inputs['Strength'])")
rp("t1=noise(N,L,.9,(.34,1.5,1),4);t2=noise(N,L,5.5,(.30,1.6,1),3)","t1=noise(N,L,.9,(.34,1.5,1),4);t2=noise(N,L,5.5,(.30,1.6,1),3);WAVE=[q for q in N if q.type=='MAPPING']")
rp("sampan((1.2,3.4,0),.16)","_b=set(S.collection.objects);sampan((1.2,3.4,0),.16);BOAT=[o for o in S.collection.objects if o not in _b]")
rp("    person(T(np.array([[1.15,0,.13]]))[0],yaw-math.pi/2+.5,1.,robe,False)","    exec(compile(open(os.path.join(here,'hood.py'),encoding='utf-8').read(),'hood','exec'),dict(globals(),**locals()))")
rp("Q.done(lamp_,True)","Q.done(glow('boatlamp',(1,.50,.17),5.5),True)")
rp("L.new(mth(N,L,'ADD',t1,mth(N,L,'MULTIPLY',t2,.22)),u.inputs['Height'])","L.new(mth(N,L,'ADD',mth(N,L,'ADD',t1,mth(N,L,'MULTIPLY',t2,.22)),rings(N,L)),u.inputs['Height'])")
rp("# ------------------------------------------------ water",'''RINGT=[];RINGA=[];WAKE={}
def rings(N,L):
    g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);x=mth(N,L,'SUBTRACT',s.outputs['X'],-1.6);y=mth(N,L,'SUBTRACT',s.outputs['Y'],2.3);d=mth(N,L,'SQRT',mth(N,L,'ADD',mth(N,L,'MULTIPLY',x,x),mth(N,L,'MULTIPLY',y,y)));v=N.new('ShaderNodeValue');RINGT.append(v)
    # one ring leaves the boat on every beat, .952 s apart, 1.5 m/s
    ph=mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',mth(N,L,'DIVIDE',d,1.5),v.outputs[0]),6.5973);w=mth(N,L,'POWER',mth(N,L,'ADD',.5,mth(N,L,'MULTIPLY',mth(N,L,'COSINE',ph),.5)),5.);br=smooth(N,L,noise(N,L,.75,(1,1,1),3),.34,.62,.25,1.);A_=N.new('ShaderNodeValue');RINGA.append(A_);out_=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',w,br),mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',d,-.17))),A_.outputs[0])
    val=lambda k:(lambda q:(WAKE.__setitem__(k,q),q.outputs[0])[1])(N.new('ShaderNodeValue'))
    dx=mth(N,L,'SUBTRACT',s.outputs['X'],val('x'));dy=mth(N,L,'SUBTRACT',s.outputs['Y'],val('y'));c_,s_=val('c'),val('s');xi=mth(N,L,'MULTIPLY',mth(N,L,'ADD',mth(N,L,'MULTIPLY',dx,c_),mth(N,L,'MULTIPLY',dy,s_)),-1.);et=mth(N,L,'ABSOLUTE',mth(N,L,'SUBTRACT',mth(N,L,'MULTIPLY',dy,c_),mth(N,L,'MULTIPLY',dx,s_)));b_=mth(N,L,'MAXIMUM',xi,0.);q=mth(N,L,'DIVIDE',mth(N,L,'SUBTRACT',et,mth(N,L,'ADD',.30,mth(N,L,'MULTIPLY',b_,.34))),mth(N,L,'ADD',.22,mth(N,L,'MULTIPLY',b_,.075)));wk=mth(N,L,'MULTIPLY',mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',q,q),-1.)),mth(N,L,'COSINE',mth(N,L,'ADD',mth(N,L,'MULTIPLY',xi,5.2),mth(N,L,'MULTIPLY',et,7.5))));wk=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',wk,mth(N,L,'MULTIPLY',smooth(N,L,xi,-.2,.8),mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',b_,-.13)))),val('a'));out_=mth(N,L,'ADD',out_,wk)
    dx=mth(N,L,'SUBTRACT',s.outputs['X'],val('dx'));dy=mth(N,L,'SUBTRACT',s.outputs['Y'],val('dy'));d=mth(N,L,'SQRT',mth(N,L,'ADD',mth(N,L,'MULTIPLY',dx,dx),mth(N,L,'MULTIPLY',dy,dy)));r_=mth(N,L,'SUBTRACT',d,val('dr'));w=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',r_,r_),-22.));w=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',w,mth(N,L,'COSINE',mth(N,L,'MULTIPLY',r_,30.))),val('da'));return mth(N,L,'ADD',out_,w)
# ------------------------------------------------ water''')
rp("def bloom(p,n,k):","BL=[]\ndef bloom(p,n,k):")
rp("o.scale=(k,)*3;S.collection.objects.link(o)","o.scale=(k,)*3;S.collection.objects.link(o);BL.append((o,k,26*p[0]/max(p[1]+11.,5.)))")
rp("R.uniform(-7,8),R.uniform(-6.5,12),R.uniform(.1,5.2)","R.uniform(-9,8),R.uniform(-6.5,15.5),R.uniform(.1,6.4)");rp("k=R.uniform(.012,.022)","k=R.uniform(.016,.034)")
rp("for i in range(130):v_=R.normal","DR=[]\nfor i in range(300):v_=R.normal")
rp("o.scale=(k,k*.55,k);S.collection.objects.link(o)","o.scale=(k,k*.55,k);S.collection.objects.link(o);DR.append((o,o.location.copy(),k,R.uniform(.25,.5),R.uniform(0,6.28),o.rotation_quaternion.copy()))")
rp("l.energy=1.55;","SUN=l;");rp("l.energy=420;","FILL=l;")
rp("gate((-37,92,0),1.35)","pass");rp("branch((-4.9,-7.0,5.15)","branch((-4.1,-7.0,5.15)");rp("branch((-4.6,-6.4,4.35)","branch((-3.8,-6.4,4.35)");rp("T=Bag();r=np.random.default_rng(12);","T=Bag();q_=np.linspace(0,1,16)[:,None];c_=lambda a,b,c:(1-q_)**2*np.array(a)+2*q_*(1-q_)*np.array(b)+q_**2*np.array(c);T.tube(c_((-8.6,-6.7,9.6),(-6.3,-6.9,6.1),(-4.02,-7.,5.14)),np.linspace(.125,.051,16),10);T.tube(c_((-6.7,-6.8,7.0),(-5.3,-6.5,4.95),(-3.72,-6.4,4.34)),np.linspace(.070,.033,16),9);r=np.random.default_rng(12);");rp("gx=1.6;","gx=1.0;")
rp("a=wash(2.6,(1,1,4.2),1.1);b=wash(6.5,(1,1,5.5),1.8)","a=wash(1.55,(1,1,2.3),.35);b=wash(3.6,(1,1,2.9),.7)")
rp("(.38,(.52,.60,.66)),(.50,(.95,.97,1.)),(.56,(1.30,1.26,1.18)),(.68,(1.85,1.75,1.58))","(.34,(.70,.77,.83)),(.48,(.96,.98,1.)),(.57,(1.22,1.19,1.13)),(.70,(1.55,1.49,1.38))")
rp("# ------------------------------------------------ light and lens","exec(compile(DRESS(),'dress','exec'))\n# ------------------------------------------------ light and lens")
def DRESS():
    t=open(os.path.join(here,'dress2.py'),encoding='utf-8').read()
    if MODE=='day':t=t.replace("(.030,.055,.032),(.090,.130,.065)","(.070,.115,.045),(.19,.27,.10)").replace("(.030,.046,.026),(.085,.115,.055)","(.060,.090,.035),(.16,.21,.08)")
    return t
if MODE=='day':src=src.replace("(.060,.100,.050),(.155,.215,.095)","(.135,.205,.055),(.34,.43,.13)")
PALS=dict(night=None,
 day=('(.560,.625,.575)','(0.,(.72,.75,.66)),(.10,(.58,.69,.66)),(.30,(.33,.52,.57)),(.75,(.14,.31,.43))',2.7,(1.,.90,.72),3.4),
 dusk=('(.285,.225,.215)','(0.,(.60,.34,.20)),(.10,(.40,.27,.23)),(.30,(.135,.155,.21)),(.75,(.035,.062,.115))',1.5,(1.,.62,.36),1.5),
 dawn=('(.330,.385,.400)','(0.,(.60,.53,.47)),(.10,(.43,.49,.51)),(.30,(.20,.31,.38)),(.75,(.075,.155,.235))',2.1,(1.,.86,.72),1.2))
if PALS[MODE]:
    fog_,sky_,ik_,sunc_,sune_=PALS[MODE];src=src.replace('FOG=(.150,.215,.240)','FOG='+fog_).replace('(0.,(.150,.215,.240)),(.10,(.120,.190,.225)),(.30,(.045,.092,.128)),(.75,(.012,.030,.052))',sky_)
    for a_ in('(.098,.150,.175)','(.066,.112,.135)','(.040,.074,.090)'):src=src.replace(a_,'('+','.join('%.3f'%min(.6,v*ik_*(1.0 if MODE!='dusk' else (1.35,1.,.9)[i_])) for i_,v in enumerate(eval(a_)))+')')
if MODE!='night':src=src.replace('[v*.66 for v in FOG]','[v*.97 for v in FOG]').replace('[v*.50 for v in ink]','[v*.78 for v in ink]').replace('[v*.74 for v in ink]','[v*1.10 for v in ink]')
src=src[:src.index("Q=S.render;Q.engine")];exec(compile(src,'scene','exec'))
if MODE!='night':
    for o in S.collection.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='moon':o.hide_render=True
    SUN.color=sunc_
    if MODE=='day':SUN.angle=.08;bpy.data.objects['sun'].visible_glossy=False
FPS=24;BT=60/63;
def e(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def rail(t,K):
    T=[k[0] for k in K];V=np.array([k[1:] for k in K],float);t=min(max(t,T[0]),T[-1]);i=min(max(int(np.searchsorted(T,t))-1,0),len(T)-2);h=T[i+1]-T[i];u=(t-T[i])/h
    def m(j):
        if j==0:return (V[1]-V[0])/(T[1]-T[0])
        if j==len(T)-1:return (V[-1]-V[-2])/(T[-1]-T[-2])*.6
        a=(V[j]-V[j-1])/(T[j]-T[j-1]);b=(V[j+1]-V[j])/(T[j+1]-T[j]);w=(T[j+1]-T[j])/(T[j+1]-T[j-1]);m_=a*w+b*(1-w);lo_=np.minimum(np.abs(a),np.abs(b))*2.2;return np.where(a*b<=0,0.,np.sign(m_)*np.minimum(np.abs(m_),lo_))    # never past the mark
    m0,m1=m(i),m(i+1);return V[i]*(2*u**3-3*u*u+1)+m0*h*(u**3-2*u*u+u)+V[i+1]*(3*u*u-2*u**3)+m1*h*(u**3-u*u)
l=bpy.data.lights.new('her','SPOT');l.color=(.90,.96,1.);l.spot_size=.10;l.spot_blend=1.;q=bpy.data.objects.new('her',l);q.location=(6,2,13);q.rotation_euler=(Vector((1.0,by(1.0)-.5,deck(1.0)+1))-q.location).to_track_quat('-Z','Y').to_euler();q.visible_glossy=False;S.collection.objects.link(q);HL=l
B0=[(o,o.location.copy()) for o in BOAT];BL_=[(o,o.data.energy) for o in BOAT if o.type=='LIGHT'];LAMPE=PW(boatglow);HOODE=PW(hoodglow)
_y=float(by(1.62))-1.08;_z=float(deck(1.62))+.72;_g=paperglow('herlamp',(1,.47,.16),2.2,.002,.110);_hob=lamp3((1.62,_y-.16,_z),_g,1.6,True);HERL=PW(_g)
_l=bpy.data.lights.new('hl','POINT');_l.energy=0;_l.color=(1,.56,.24);_l.shadow_soft_size=.11;_o=bpy.data.objects.new('hl',_l);_o.location=(1.45,_y+.25,_z+.1);_o.visible_glossy=False;S.collection.objects.link(_o)

cam=S.camera;R=np.random.default_rng(303)
BOUGH=[o for o in S.collection.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='bark' and len(o.data.vertices) and -9.<o.data.vertices[0].co.y<-5.5]
if globals().get('NOBOUGH',MODE!='night'):
    for o in BOUGH:o.hide_render=True
    for o,*_ in BL:o.hide_render=True
def clear_set(keep=('moon','water','farring')):
    for o in S.collection.objects:
        if o.type=='LIGHT' and o.name.startswith(('sun','fill')):continue
        m=o.data.materials[0].name if o.type=='MESH' and o.data.materials and o.data.materials[0] else ''
        if o.type in('MESH','LIGHT') and not m.startswith(keep):o.hide_render=True
exec(compile(open(os.path.join(here,'steady.py'),encoding='utf-8').read(),'steady','exec'))
def look(t,K,fstop=2.2,bob=.012,live=False):
    v=rail(t,K)
    if live:E,T=Vector(v[:3]),Vector(v[3:6])
    else:E,D_=steady(K,rail,t);E=Vector(E);T=E+Vector(D_)
    E.z+=bob*math.sin(t*1.1);cam.location=E;cam.rotation_euler=(T-E).to_track_quat('-Z','Y').to_euler();q=cam.data;q.lens=v[6];q.dof.focus_distance=max(.15,v[7]);q.dof.aperture_fstop=fstop
EXP0=S.view_settings.exposure
def lake(t,F=60.,g=1.,her=0.,dim=1.,hl=0.,petals=1.,boat=(0,0,0),bloom_=None,flow=1.,ring=0.,wake=None,drop=None,cloud=None):
    """the state of the whole lake at t: F how far the moonlight has come, g brightness of the sky, hl her small lamp, her the far figure"""
    HERL.inputs[1].default_value=2.2*hl;s_=max(min(1,hl*3),1e-4);_hob.scale=(s_,)*3;_l.energy=22*hl;LAMPE.inputs[1].default_value=2.3*dim;HOODE.inputs[1].default_value=1.7*dim;sway(t,WINDK)
    for n in RINGA:n.outputs[0].default_value=ring
    wx=wake or(0,0,0,0.);dp=drop or(0,0,0.,0.)
    if WAKE:
        for k_,v_ in zip(('x','y','c','s','a','dx','dy','dr','da'),(wx[0],wx[1],math.cos(wx[2]),math.sin(wx[2]),wx[3],dp[0],dp[1],.55*max(dp[2],0.)+.02,dp[3]*(1.6*math.exp(-1.1*dp[2]) if dp[2]>0 else 0.))):WAKE[k_].outputs[0].default_value=v_
    for l_,w_ in BL_:l_.data.energy=w_*dim
    for n in RINGT:n.outputs[0].default_value=t*flow
    for n in FRONT:n.outputs[0].default_value=F
    for n in HER:n.outputs[0].default_value=-.2+1.4*her
    q=(g-.60)/.40;SKY.inputs[1].default_value=g
    if MODE=='night':MOONE.inputs[1].default_value=max(0,.75+1.15*q);SUN.energy=.55+1.0*q;FILL.energy=330+140*q
    else:SUN.energy=sune_*g;FILL.energy=(4200 if MODE=='day' else 900)*g
    HL.energy=2900*her;c_=cloudset(*cloud) if cloud else 0.;HALO.outputs[0].default_value=1-.80*c_;SUN.energy*=1-.60*c_;bpy.data.objects['sun'].visible_glossy=False;MOONE.inputs[1].default_value*=1.25 if MODE=='night' else 1.
    for m in WAVE:m.inputs['Location'].default_value=(.10*t,-.42*t*flow,.12*t)
    for i_,m in enumerate(MIST):m.inputs['Location'].default_value=(t*(.55-.12*i_),0,.05*t)
    B_=F if bloom_ is None else bloom_
    for ob,o_ in PEAR:u=e(-1,5,B_-26*o_[0]/max(o_[1]+11,5.));ob.scale=(max(u,1e-4),)*3;ob.location=Vector(o_*(1-max(u,1e-4)))
    if BOUGH and not BOUGH[0].hide_render and abs(getattr(lake,'b',1e9)-B_)>1e-6:
        lake.b=B_
        for o,k,x in BL:u=e(x-1.,x+5.,B_);o.scale=(max(k*u,1e-5),)*3
    z=.022*math.sin(t*1.25)
    if len(boat)==4:                                        # the boat under way: centre, height and the angle it has turned from where it was built
        ca,sa=math.cos(boat[3]),math.sin(boat[3])
        for o,p in B0:
            if 'r0' not in o:o['r0']=o.rotation_euler.z
            dx,dy=p.x-1.2,p.y-3.4;o.location=(boat[0]+dx*ca-dy*sa,boat[1]+dx*sa+dy*ca,p.z+boat[2]+z);o.rotation_euler.z=o['r0']+boat[3]
    else:
        for o,p in B0:o.location=p+Vector((boat[0]+.05*t*flow,boat[1],boat[2]+z))
    for o,p,k,vv,ph,rq in DR:
        y=(p.z-vv*t-.1)%6.4+.05;o.location=(p.x+.22*math.sin(t*1.1+ph)+.10*t,p.y+.10*math.cos(t*.9+ph),y);o.rotation_quaternion=Vector((math.sin(t*1.3+ph),math.cos(t*1.7+ph),.4)).to_track_quat('Z','Y');u=petals*min(1,max(0,((Vector(o.location)-cam.location).length-1.6)/.8));o.scale=(max(k*u,1e-5),max(k*.55*u,1e-5),max(k*u,1e-5))
# ------------------------------------------------ things the shots call for
def new(fn,*a,**k):
    q=set(S.collection.objects);w=fn(*a,**k);return [o for o in S.collection.objects if o not in q]
def group(fn,loc,yaw=0.,k=1.):
    O=new(fn)
    for o in O:q=o.location.copy();ca,sa=math.cos(yaw),math.sin(yaw);o.location=(loc[0]+k*(q.x*ca-q.y*sa),loc[1]+k*(q.x*sa+q.y*ca),loc[2]+k*q.z);o.rotation_euler.z+=yaw;o.scale=[v*k for v in o.scale]
    return O
def bev(o,w=.004,n=3):m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=n;m.limit_method='ANGLE';return o
def lamp_l(p,w,col=(1,.45,.17),size=.1,g_=False):
    l=bpy.data.lights.new('l','POINT');l.energy=w;l.color=col;l.shadow_soft_size=size;o=bpy.data.objects.new('l',l);o.location=p;o.visible_glossy=g_;S.collection.objects.link(o);return o
celadon=paint('celadon',(.20,.30,.26),(.34,.45,.39),3,rough=.12,bump=0);bronze=paint('bronze',(.030,.026,.018),(.10,.080,.045),12,rough=.35);redlac=paint('redlac',(.115,.020,.014),(.265,.046,.028),6,(.8,5,5),rough=.42);jade_=paint('stemg',(.030,.060,.026),(.085,.140,.060),14,trans=.25,bump=.1)
def wordpanel(P_,png,kind,name):
    """carved: gilt in lacquer; stone: cut into a tablet; paper: ink on lamp paper or silk"""
    n,k=P_.shape[:2];U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,k),indexing='ij');B=Bag();B.grid(P_);m,N,L=nodes(name);g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(os.path.join(here,png));g.image.colorspace_settings.name='Non-Color';g.extension='CLIP';ink=g.outputs[0]
    if kind=='paper':
        d_=N.new('ShaderNodeMix');d_.data_type='RGBA';d_.inputs['A'].default_value=(1.,.50,.18,1);d_.inputs['B'].default_value=(.020,.010,.006,1);L.new(ink,d_.inputs['Factor']);e_=N.new('ShaderNodeEmission');L.new(d_.outputs['Result'],e_.inputs[0]);e_.inputs[1].default_value=1.25;air(N,L,e_.outputs[0],.004,.2);W_E.append(e_.inputs[1])
    else:
        t_=noise(N,L,6. if kind=='carved' else 9.,(1,1,.35),7);c1=ramp(N,L,t_,(.35,(.010,.008,.007)),(.68,(.030,.020,.015))) if kind=='carved' else ramp(N,L,t_,(.32,(.13,.145,.140)),(.70,(.26,.275,.26)));q=N.new('ShaderNodeMix');q.data_type='RGBA';L.new(c1,q.inputs['A']);q.inputs['B'].default_value=(.62,.38,.12,1) if kind=='carved' else (.030,.036,.036,1);L.new(ink,q.inputs['Factor']);b=N.new('ShaderNodeBsdfPrincipled');L.new(q.outputs['Result'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.36 if kind=='carved' else .85
        if kind=='carved':L.new(mth(N,L,'MULTIPLY',ink,.7),b.inputs['Metallic'])
        u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=1.;u.inputs['Distance'].default_value=.012;u.invert=True;L.new(mth(N,L,'ADD',ink,mth(N,L,'MULTIPLY',t_,-.25)),u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);air(N,L,b.outputs[0],.0060,.3)
    o=B.done(m,True);me=o.data;l=me.uv_layers.new();co=np.stack([U,V],-1).reshape(-1,2);ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',co[ix].astype('f').ravel());return o
W_E=[]
def tablet(loc,yaw,w,h,pngs,k=1.):
    """an old standing stone, moss at the foot; one or two columns of verse, the first on the right"""
    def f():
        A=Bag();u=np.linspace(0,1,12);A.box((0,.06,h/2+.10),(w,.16,h));A.lathe([(0,h+.10),(w*.30,h+.10),(w*.26,h+.16),(0,h+.21)],(0,.06,0),20,(1.6,.5));A.box((0,.06,.05),(w+.16,.32,.18));bev(A.done(ashlar),.016,3);cw=(w-.10)/len(pngs)
        for i,p in enumerate(pngs):
            x0=w/2-.05-cw*(i+1);asp=PNGA[p];hh=min(h-.10,cw*asp);cw2=hh/asp;xc=x0+cw/2;U,V=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,9),indexing='ij');wordpanel(np.stack([xc+U*cw2/2,0*U-.0215,.10+(h-hh)/2+V*hh],-1),p,'stone','tab'+p)
        M_=Bag()
        for i in range(7):rock((R.uniform(-w*.8,w*.8),R.uniform(-.22,.05),.02),R.uniform(.06,.15),800+i,M_)
        M_.done(moss,True)
    return group(f,loc,yaw,k)
from struct import unpack
PNGA={}
for f_ in os.listdir(here):
    if f_.startswith('w_') and f_.endswith('.png'):
        with open(os.path.join(here,f_),'rb') as q_:b_=q_.read(24);w0_,h0_=unpack('>II',b_[16:24]);PNGA[f_]=h0_/w0_
# ---- peony: built petal by petal, open from 0 (bud) to 1 (full); its shape can be recomputed for any frame
pred=paint('peony',(.26,.006,.012),(.62,.030,.040),9.,(1,1,1),trans=.42,rough=.62,bump=.12)
def peony_shape(op,seed=1):
    r=np.random.default_rng(seed);V=[];F=[];n0=0
    for ring,(n_,r0,L_,o0,o1,wd) in enumerate(((7,.012,.088,.34,1.42,.062),(7,.011,.086,.28,1.20,.060),(8,.010,.080,.22,.98,.054),(8,.008,.070,.16,.74,.046),(9,.006,.056,.10,.50,.036),(9,.004,.042,.05,.28,.026))):
        for i in range(n_):
            a=i*math.tau/n_+ring*.43+r.normal(0,.09);q=min(1,max(0,op*1.25-ring*.05));o_=o0*(.55+.45*q)+(o1-o0)*q**1.15+r.normal(0,.05);l_=L_*(.62+.38*q)*r.uniform(.92,1.08);w_=wd*(.45+.55*q)*r.uniform(.92,1.1);u=np.linspace(0,1,9);v=np.linspace(-1,1,8);U,Vv=np.meshgrid(u,v,indexing='ij');half=w_*np.sin(np.pi*np.clip(U*.80+.10,0,1))**.60;cup=(1-.55*q)*.55*Vv**2*half;fr=.006*q*np.sin(Vv*7+i*2.1+ring)*U**3+.004*np.sin(Vv*3+i)*U**2
            ang=o_*(.62+.52*U);rr=r0+l_*np.cumsum(np.concatenate([np.zeros((1,8)),np.sin((ang[1:]+ang[:-1])/2)/8]),0)-cup*np.cos(o_);z=l_*np.cumsum(np.concatenate([np.zeros((1,8)),np.cos((ang[1:]+ang[:-1])/2)/8]),0)+cup*np.sin(o_)*.6+fr;x=rr*math.cos(a)-Vv*half*math.sin(a);y=rr*math.sin(a)+Vv*half*math.cos(a);V.append(np.stack([x,y,z],-1).reshape(-1,3));I=np.arange(72).reshape(9,8)+n0;F+=[(I[p,q_],I[p+1,q_],I[p+1,q_+1],I[p,q_+1]) for p in range(8) for q_ in range(7)];n0+=72
    return np.concatenate(V),F
def peony(loc,op,k=1.,seed=1,tilt=(0,0)):
    V,F=peony_shape(op,seed);o=mesh(V,F,pred,True,'peony');o.location=loc;o.scale=(k,)*3;o.rotation_euler=(tilt[0],tilt[1],seed*1.7);o['seed']=seed;return o
def peony_set(o,op):V,_=peony_shape(op,int(o['seed']));o.data.vertices.foreach_set('co',V.astype('f').ravel());o.data.update()
def peonybush(loc,ops,seed=5,k=1.):
    """stems, divided leaves and one flower head per entry of ops"""
    r=np.random.default_rng(seed);B=Bag();LV=[];O=[];loc=np.array(loc,float);tips=[]
    for i,op in enumerate(ops):
        a=i*2.4+r.normal(0,.3);sp=r.uniform(.10,.30) if i else .03;h=r.uniform(.42,.62) if i else .66;u=np.linspace(0,1,9);S_=loc+k*np.stack([math.cos(a)*sp*u**1.4,math.sin(a)*sp*u**1.4,h*u],1);B.tube(S_,np.linspace(.0075,.0050,9)*k,7);O.append(peony(S_[-1],op,k*r.uniform(.88,1.06) if i else k*1.12,seed+i,(-math.sin(a)*.35*(i>0),math.cos(a)*.35*(i>0))));tips.append(S_)
        for q in(2,3,4,5,6,7):
            for sg in(0,1):
                g=r.uniform(0,6.28);b=S_[q];st=k*r.uniform(.07,.13);d=np.array([math.cos(g),math.sin(g),.42]);e_=b+d*st;B.tube([b,e_],.0024*k,4)
                for w_ in(-.75,0.,.75):
                    gg=g+w_;d2=np.array([math.cos(gg),math.sin(gg),.05-.35*abs(w_)]);l_=k*r.uniform(.075,.120);sd=np.array([-math.sin(gg),math.cos(gg),0])*l_*.21;m1=e_+d2*l_*.5+np.array([0,0,.010*k]);LV+=[(e_,e_+d2*l_*.28+sd*.85,m1+sd,e_+d2*l_-np.array([0,0,.012*k]),m1-sd,e_+d2*l_*.28-sd*.85)]
    B.done(jade_,True);V=np.array(LV).reshape(-1,3);mesh(V,np.arange(len(V)).reshape(-1,6),jade_,False);return O,tips
def dew(loc,r_):
    m=bpy.data.materials.new('dew');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=1.;b.inputs['Roughness'].default_value=.0;b.inputs['IOR'].default_value=1.33;B=Bag();a=np.linspace(0,math.pi,18);B.lathe(np.stack([np.sin(a)*(1-.16*np.cos(a)),-np.cos(a)*1.10],1)*1.,(0,0,0),28);o=B.done(m,True);o.location=loc;o.scale=(r_,)*3;return o
# ---- west of the bridge: a small house with one window on the water
def westhouse(lit_):
    def f():
        A=Bag();A.box((0,0,.32),(5.0,3.9,.9));A.done(ashlar);C_=Bag();T2=Bag();M2=Bag();Wl=Bag()
        for x in(-2.0,-.75,.75,2.0):
            for y in(-1.45,1.45):C_.tube([(x,y,.75),(x,y,3.0)],.085,10)
        Wl.box((0,.12,1.85),(3.9,2.6,2.2))
        for x in(-1.37,1.37):Wl.box((x,-1.38,1.85),(1.16,.10,2.2))
        Wl.box((0,-1.38,1.12),(1.42,.10,.72));T2.box((0,-1.50,1.50),(1.62,.34,.07));T2.box((0,-1.44,2.62),(1.62,.16,.12));T2.box((0,-1.45,2.92),(4.4,.14,.16))
        for x in(-.72,.72):T2.box((x,-1.45,2.06),(.08,.12,1.1))
        C_.done(col_,True);Wl.done(wall_);T2.done(trim);roof_((0,0,3.02),1.,2.95,2.35,1.35,1.55,.50,rib=.22)
        g_=Bag();g_.box((0,-1.33,2.06),(1.36,.02,1.06));g_.done(WWIN)
        for sg in(-1,1):                                   # two leaves, shut in the day, folded back in the moonlit past
            def lf():
                B=Bag();B.box((sg*-.34,0,0),(.68,.030,1.04)) if False else None
                for u in(.015,.665):B.tube([(-sg*u,0,-.52),(-sg*u,0,.52)],.016,6)
                for z in(-.505,.505,-.20):B.tube([(-sg*.0,0,z),(-sg*.68,0,z)],.015,6)
                for i in range(1,6):B.tube([(-sg*.68*i/6,0,-.20),(-sg*.68*i/6,0,.505)],.0065,5)
                for z in np.linspace(-.05,.40,4):B.tube([(0,0,z),(-sg*.68,0,z)],.0065,5)
                B.box((-sg*.34,0,-.355),(.66,.018,.28));B.done(trim)
            O=group(lf,(sg*.68,-1.49,2.06),sg*(1.95 if lit_ else 0.));
    global WWIN;WWIN=glow('wwin',(1,.42,.14),1.1 if lit_ else .012,k=.004);O=group(f,(-25.0,18.2,.55),.10,.96);return O
# ---- a lamp-boat with two lights behind its paper windows
def redboat():
    def f():
        a=np.linspace(-1,1,40);hb=.62*(1-np.abs(a)**3.2)**.7+.05;sh=.30+.46*np.abs(a)**3;v=np.linspace(-1,1,15);U,Vv=np.meshgrid(a,v,indexing='ij');B=Bag();B.grid(np.stack([U*3.6,hb[:,None]*Vv,-.16+(sh[:,None]+.16)*np.abs(Vv)**2.6],-1));B.grid(np.stack([U*3.4,hb[:,None]*.93*Vv,.14+.3*np.abs(U)**4],-1));B.done(redlac,True);T2=Bag()
        for sg in(-1,1):T2.tube(np.stack([a*3.6,sg*hb,sh],-1),.036,7)
        for x in(-1.75,-.6,.6,1.75):
            for y in(-.46,.46):T2.tube([(x,y,.2),(x,y,1.62)],.034,7)
        for z in(.62,1.55):
            for y in(-.46,.46):T2.box((0,y,z),(3.6,.05,.055))
        for x in np.linspace(-1.75,1.75,22):
            for y in(-.465,.465):T2.box((x,y,1.09),(.016,.022,.92))
        T2.done(trim);W2=Bag()
        for y in(-.44,.44):W2.box((0,y,1.09),(3.46,.012,.90))
        W2.done(RWIN);roof_((0,0,1.62),1.,2.25,.86,1.55,.52,.24,rib=.15)
        for x in(-2.35,-1.2,0,1.2,2.35):
            for y in(-.72,.72):
                if abs(x)<2.3 or y<0:
                    B=Bag();B.lathe([(.03,-.12),(.085,-.09),(.105,0),(.085,.09),(.03,.12)],(x,y*(1. if abs(x)<2 else .3),1.38 if abs(x)<2 else 1.10),16);B.done(RLAMP,True)
    global RWIN,RLAMP
    m,N,L=nodes('rwin');g=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],s.inputs[0]);h_=0.
    for x_ in(-.42,.42):dx=mth(N,L,'SUBTRACT',s.outputs['X'],x_);dz=mth(N,L,'SUBTRACT',s.outputs['Z'],1.0);q=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'ADD',mth(N,L,'MULTIPLY',dx,dx),mth(N,L,'MULTIPLY',dz,dz)),-9.));h_=q if isinstance(h_,float) else mth(N,L,'ADD',h_,q)
    e_=N.new('ShaderNodeEmission');e_.inputs[0].default_value=(1,.40,.13,1);L.new(mth(N,L,'ADD',.42,mth(N,L,'MULTIPLY',h_,1.6)),e_.inputs[1]);air(N,L,e_.outputs[0],.004,.2);RWIN=m;RLAMP=glow('rlamp',(1,.12,.030),1.7,k=.003);O=new(f);O+=[lamp_l((0,0,1.0),60.,(1,.40,.16),.5),lamp_l((0,-1.1,1.1),30.,(1,.25,.10),.3)];return [(o,o.location.copy(),o.rotation_euler.copy()) for o in O]
def place_boat(O,x,y,yaw,z=0.):
    ca,sa=math.cos(yaw),math.sin(yaw)
    for o,p,r_ in O:o.location=(x+p.x*ca-p.y*sa,y+p.x*sa+p.y*ca,z+p.z);o.rotation_euler=(r_.x,r_.y,r_.z+yaw)
# ---- cups on a table, steam rising together; an umbrella left against a post
def cups(loc,ped=True,snowy=False):
    def f():
        A=Bag();A.lathe([(0,.0),(.17,.0),(.19,.05),(.13,.12),(.115,.36),(.17,.50),(.40,.53),(.42,.555),(.41,.585),(0,.59)],(0,0,0),44);A=A.done(ashlar,True) if ped else None
        if snowy:U,V=np.meshgrid(np.linspace(0,1,14),np.linspace(0,math.tau,40),indexing='ij');B=Bag();B.grid(np.stack([.40*U*np.cos(V),.40*U*np.sin(V),.585+.050*np.sqrt(np.clip(1-U**4,0,1))+.006*np.sin(V*3+U*9)*U],-1));B.done(snow_,True)
        for x,y in((-.115,.02),(.115,-.03)):
            if snowy:B=Bag();B.lathe([(0,.690),(.022,.686),(.040,.668),(.0425,.652)],(x,y,.0),30);B.done(snow_,True)
            B=Bag();B.lathe([(0,.590),(.019,.590),(.020,.596),(.018,.600),(.030,.614),(.040,.634),(.0435,.652),(.0420,.6525),(.037,.634),(.025,.612),(0,.606)],(x,y,0),48);B.done(celadon,True);T2=Bag();T2.lathe([(0,.640),(.0385,.640)],(x,y,0),32);T2.done(paint('tea%.1f'%x,(.05,.035,.012),(.09,.065,.022),4,rough=.05,bump=0))
    return group(f,loc)
def steam(loc,k=1.):
    m,N,L=nodes('steam');g=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],s.inputs[0]);mp=N.new('ShaderNodeMapping');L.new(g.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(9,9,3.2);t_=N.new('ShaderNodeTexNoise');t_.inputs['Scale'].default_value=1.6;t_.inputs['Detail'].default_value=5;L.new(mp.outputs[0],t_.inputs[0]);z=mth(N,L,'DIVIDE',s.outputs['Z'],.62);wob=mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',t_.outputs[0],.5),mth(N,L,'MULTIPLY',z,.34));al=0.
    for x_ in(-.115,.115):
        c_=mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',1.,mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',z,1.5),1.)),x_);dx=mth(N,L,'ADD',mth(N,L,'SUBTRACT',s.outputs['X'],c_),wob);w_=mth(N,L,'ADD',.014,mth(N,L,'MULTIPLY',z,.050));q=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'ABSOLUTE',mth(N,L,'DIVIDE',dx,w_)),2.),-1.));al=q if isinstance(al,float) else mth(N,L,'ADD',al,q)
    fd=mth(N,L,'MULTIPLY',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',1.,z),0.),mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',z,10.),1.));v=N.new('ShaderNodeValue');v.outputs[0].default_value=k;a_=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',al,fd),mth(N,L,'MULTIPLY',v.outputs[0],mth(N,L,'ADD',.12,mth(N,L,'MULTIPLY',t_.outputs[0],.75))));e_=N.new('ShaderNodeEmission');e_.inputs[0].default_value=(.62,.72,.76,1);e_.inputs[1].default_value=.8;tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');L.new(mth(N,L,'MINIMUM',a_,.85),x.inputs[0]);L.new(tr.outputs[0],x.inputs[1]);L.new(e_.outputs[0],x.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x.outputs[0],o.inputs[0]);ob=mesh([(-.30,0,0),(.30,0,0),(.30,0,.62),(-.30,0,.62)],[(0,1,2,3)],m);ob.location=loc;ob.visible_shadow=False;return ob,mp,v
def umbrella(loc,yaw,col=((.42,.36,.24),(.62,.55,.40))):
    def f():
        B=Bag();a=np.linspace(0,math.tau,29);u=np.linspace(0,1,24);r_=.030+.052*np.sin(np.pi*u**.75)**.8;P_=np.stack([np.stack([(r_*(1+.13*np.cos(14*q)))*math.cos(q),(r_*(1+.13*np.cos(14*q)))*math.sin(q),.16+.74*u],-1) for q in np.linspace(0,math.tau,85)[:-1]]);B.grid(P_,True);B.done(paint('oilpaper',col[0],col[1],14,trans=.2,rough=.5));H=Bag();H.tube([(0,0,-.02),(0,0,1.02)],.011,10);H.lathe([(0,.88),(.030,.89),(.026,.95),(0,1.0)],(0,0,0),16);H.done(trim,True)
    O=group(f,(0,0,0));
    for o in O:o.rotation_euler=(-.24,0,yaw);o.location=loc
    return O
# ---- catkins on the wind
def catkins(n,box,seed=9):
    r=np.random.default_rng(seed);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);o=bpy.context.object;me=o.data;me.materials.append(paint('floss',(.72,.74,.70),(.92,.93,.90),30,trans=.6,bump=0));bpy.data.objects.remove(o);O=[]
    for i in range(n):o=bpy.data.objects.new('ck',me);S.collection.objects.link(o);O.append((o,np.array([r.uniform(*b) for b in box]),r.uniform(.006,.017),r.uniform(0,6.28),r.uniform(.6,1.4)))
    return O,box
def blow(C_,t,wind=(1.1,.35),k=1.,rise=0.):
    O,b=C_
    for o,p,s_,ph,v in O:
        q=[(p[0]+wind[0]*v*t-b[0][0])%(b[0][1]-b[0][0])+b[0][0],(p[1]+wind[1]*v*t-b[1][0])%(b[1][1]-b[1][0])+b[1][0],(p[2]+(rise-.05)*t-b[2][0])%(b[2][1]-b[2][0])+b[2][0]];o.location=(q[0]+.25*math.sin(t*.9+ph),q[1]+.2*math.cos(t*.7+ph),q[2]+.16*math.sin(t*1.3+ph));o.scale=(max(s_*k,1e-5),)*3
def ground(x,y,z0=6.):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z=z0
    for _ in range(60):                                     # through leaves and boughs, down to earth or paving
        h,p,n_,i_,o,_m=S.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)))
        if not h:return 0.
        if o.data.materials and o.data.materials[0].name in('soil','ashlar'):return p.z
        z=p.z-.002
    return 0.
SHP=np.array([(-1,0,0),(-.3,.60,.16),(.8,.42,.05),(1,0,0),(.8,-.42,.05),(-.3,-.60,.16)],float)
def storm(n,box,size=(.016,.030),seed=3,mt=None):
    """a whole fall of petals as one mesh: positions worked out together, frame by frame"""
    r=np.random.default_rng(seed);me=bpy.data.meshes.new('st');me.from_pydata([(0,0,0)]*(6*n),[],[tuple(range(6*i,6*i+6)) for i in range(n)]);me.materials.append(mt or petal);o=bpy.data.objects.new('st',me);S.collection.objects.link(o)
    return dict(o=o,p=np.stack([r.uniform(*b,n) for b in box],1),s=r.uniform(*size,n),ph=r.uniform(0,6.28,n),v=r.uniform(.45,.95,n),box=box)
def fall(C_,t,k=1.,wind=(.35,.05),floor=.02,up=0.,dx=0.):
    b=C_['box'];p,s_,ph,v=C_['p'],C_['s'],C_['ph'],C_['v'];C_['o'].hide_render=k<.003
    if k<.003:return
    w=lambda i,q:(q-b[i][0])%(b[i][1]-b[i][0])+b[i][0];z=w(2,p[:,2]-(v-up)*t);x=w(0,p[:,0]+wind[0]*v*t)+.22*np.sin(t*1.3+ph)+dx;y=w(1,p[:,1]+wind[1]*v*t)+.15*np.cos(t*1.1+ph);on=z<=floor+.03;z=np.maximum(z,floor);A,B_,C2=np.where(on,0,t*1.6+ph),np.where(on,0,np.sin(t*1.9+ph)),np.where(on,ph,t+ph)
    ca,sa,cb,sb,cc,sc=np.cos(A),np.sin(A),np.cos(B_),np.sin(B_),np.cos(C2),np.sin(C2);M=np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],-1).reshape(-1,3,3)
    V=np.einsum('nij,mj->nmi',M,SHP)*(s_*min(k,1.))[:,None,None]+np.stack([x,y,z],-1)[:,None];C_['o'].data.vertices.foreach_set('co',V.astype('f').ravel());C_['o'].data.update()
def ropemesh(n=30,r_=.016,mt=None):
    B=Bag();B.tube(np.stack([np.linspace(0,1,n),0*np.linspace(0,1,n),0*np.linspace(0,1,n)],1),r_,7);return B.done(mt or paint('rope',(.10,.075,.045),(.26,.20,.13),40,(1,1,1)),True)
def ropeset(o,p,q,sag,r_=.016,n=30):
    u=np.linspace(0,1,n)[:,None];P_=np.array(p,float)*(1-u)+np.array(q,float)*u;P_[:,2]-=sag*4*u[:,0]*(1-u[:,0]);P_[:,2]=np.maximum(P_[:,2],-.12);B=Bag();B.tube(P_,r_,7);o.data.vertices.foreach_set('co',np.concatenate(B.V).astype('f').ravel());o.data.update()
def bw(x,y,z,b=(0,0,0)):ca,sa=math.cos(.16),math.sin(.16);return np.array([1.2+x*ca-y*sa+b[0],3.4+x*sa+y*ca+b[1],z+b[2]])
FAR=(0,-170,0)
def lanternpair(n=1):
    B=Bag();B.lathe([(.02,-.13),(.075,-.12),(.110,-.04),(.110,.05),(.075,.13),(.02,.14)],(0,0,0),14);return B.done(PLAMP,True)
PLAMP=glow('plamp',(1,.40,.12),3.2,k=.003)
snow_=paint('snow',(.62,.68,.74),(.80,.84,.88),3.2,rough=.75,bump=.25,k=.0060)
def rowlamps():
    """one small lamp at every post of the bridge, each lit by its own object colour"""
    m,N,L=nodes('rowlamp');oi=N.new('ShaderNodeObjectInfo');sc=N.new('ShaderNodeSeparateColor');L.new(oi.outputs['Color'],sc.inputs[0]);e_=N.new('ShaderNodeEmission');e_.inputs[0].default_value=(1,.36,.10,1);L.new(mth(N,L,'ADD',.03,mth(N,L,'MULTIPLY',sc.outputs[0],3.4)),e_.inputs[1]);air(N,L,e_.outputs[0],.003,.2);B=Bag();B.lathe([(.02,-.12),(.070,-.11),(.100,-.03),(.100,.05),(.070,.12),(.02,.13)],(0,0,0),14);o=B.done(m,True);me=o.data;bpy.data.objects.remove(o);O=[]
    for x in np.arange(XB0,XB1+.1,1.525):
        o=bpy.data.objects.new('rl',me);o.location=(x,float(by(x))-1.20,float(deck(x))+.74);o.color=(0,0,0,1);S.collection.objects.link(o);O.append((o,lamp_l((x,float(by(x))-1.05,float(deck(x))+.95),0.,(1,.45,.18),.09)))
    return O
def setrow(O,i,v):s=max(min(1.,v*4),1e-4);O[i][0].scale=(s,)*3;O[i][0].color=(v,v,v,1);O[i][1].data.energy=9.*v
BUMP=[n for n in bpy.data.materials['water'].node_tree.nodes if n.type=='BUMP'][0]
WINDK=1.
exec(compile(open(os.path.join(here,'kit_more.py'),encoding='utf-8').read(),'more','exec'))
if globals().get('LAND',True):landmarks(globals().get('HOUSE',False),globals().get('OPS'),globals().get('MAIN',(0,0)),globals().get('TABLE',True))
def run(setup):
    exec(compile(open(os.path.join(here,'kit_render.py'),encoding='utf-8').read(),'render','exec'),dict(globals(),setup=setup))
