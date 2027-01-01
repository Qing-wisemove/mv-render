"""Old bamboo paper, block-printed: the page of the book of his childhood. Used by c02 (moonlight) and c03 (lamplight). Needs lib.py."""
def oldpage(m,png,uv=None,back=None,holes=True,seed=0.,lit=1.):
    """shader socket: warm uneven paper with fibres and the marks of the mould, browned by hands at the edges, foxed, once wet; ink that took better in some places than in others"""
    U=uv or m.co('UV');u,v,_=m.n('SeparateXYZ',{0:U}).outputs
    def N(sc,st=(1,1,1),d=6,dist=0.,o=0.):
        mp=m.n('Mapping',{'Vector':U});mp.inputs['Scale'].default_value=(st[0]*.68,st[1],1);mp.inputs['Location'].default_value=(seed+o,seed*1.7+o,o);return m.n('TexNoise',{'Vector':mp.outputs[0],'Scale':sc,'Detail':d,'Distortion':dist}).outputs[0]
    big=N(2.6,d=7);mid=N(11,d=8,o=2.);fine=N(60,d=6,o=4.);fb1=N(95,(1,.10,1),5,1.6,6.);fb2=N(95,(.10,1,1),5,1.6,8.);fib=m.mt('MAXIMUM',m.step(fb1,.60,.74),m.step(fb2,.61,.75))
    laid=m.mt('POWER',m.add(.5,m.mul(.5,m.mt('SINE',m.add(m.mul(v,math.tau*150.),m.mul(mid,2.5))))),2.)                       # the bamboo screen left its lines
    c=m.ramp(m.add(m.mul(big,.42),m.add(m.mul(mid,.34),m.mul(fine,.24))),(.30,(.335,.262,.160)),(.50,(.500,.412,.272)),(.70,(.610,.520,.365)));c=m.mix(m.mul(fib,.26),c,(.70,.62,.46));c=m.mix(m.mul(laid,.060),c,(.30,.23,.14))
    ed=m.mt('MINIMUM',m.mt('MINIMUM',u,m.sub(1.,u)),m.mul(m.mt('MINIMUM',v,m.sub(1.,v)),1.46));br=m.sub(1.,m.step(m.add(ed,m.mul(m.sub(mid,.5),.10)),.0,.13));c=m.mix(m.mul(br,.52),c,(.245,.168,.090))
    cu,cv=m.sub(u,.97),m.mul(m.sub(v,.05),1.46);gr=m.mt('EXPONENT',m.mul(m.add(m.mul(cu,cu),m.mul(cv,cv)),-42.));c=m.mix(m.mul(gr,.42),c,(.215,.150,.085))
    fx=m.n('TexVoronoi',{'Vector':m.n('Mapping',{'Vector':U,'Scale':(.68,1,1),'Location':(seed,seed,0)}).outputs[0],'Scale':17.});fr=m.n('SeparateColor',{0:fx.outputs['Color']}).outputs;fo=m.mul(m.sub(1.,m.step(m.add(fx.outputs['Distance'],m.mul(m.sub(fine,.5),.22)),.02,.15)),m.step(fr[0],.80,.86));c=m.mix(m.mul(fo,.42),c,(.27,.150,.062))
    wt=N(1.5,d=6,dist=.5,o=11.);tide=m.mul(m.step(wt,.545,.562),m.sub(1.,m.step(wt,.562,.60)));wetp=m.step(wt,.555,.575);c=m.mix(m.mul(tide,.40),c,(.235,.150,.075));c=m.mix(m.mul(wetp,.13),c,(.36,.27,.16))
    if back:bu=m.n('CombineXYZ',{0:m.sub(1.,u),1:v}).outputs[0];g2=m.img(back,bu,'Non-Color').outputs[0];c=m.mix(m.mul(g2,.105),c,(.12,.09,.06))
    wob=m.n('CombineXYZ',{0:m.add(u,m.mul(m.sub(fine,.5),.0022)),1:m.add(v,m.mul(m.sub(N(60,d=6,o=15.),.5),.0016))}).outputs[0];g=m.img(png,wob,'Non-Color').outputs[0]
    take=m.mul(m.step(m.add(m.mul(N(5.,d=5,o=19.),.62),m.mul(fine,.38)),.33,.56,.50,1.),m.step(N(150,d=4,o=23.),.30,.47,.62,1.));ink=m.mix(m.step(mid,.35,.65),(.052,.043,.036),(.022,.019,.018));c=m.mix(m.mul(m.mul(g,take),.93),c,ink)
    h=m.add(m.add(m.mul(mid,1.6),m.mul(fine,.7)),m.add(m.mul(fib,.45),m.mul(laid,.22)));h=m.add(h,m.mul(g,-.22));nor=m.bump(h,.55,.00042);d=m.n('BsdfDiffuse',{'Color':c,'Roughness':.6,'Normal':nor}).outputs[0];tr=m.n('BsdfTranslucent',{'Color':m.mix(.5,c,(.75,.58,.36)),'Normal':nor}).outputs[0];sh=m.mixsh(.13,d,tr)
    rough=m.add(ed,m.mul(m.sub(N(26,d=7,o=27.),.5),.013));cut=m.step(rough,.0004,.0012)
    if holes:                                              # two or three channels eaten by worms, with a pale ragged rim
        for hu,hv,hr in((.235,.655,.0062),(.262,.628,.0038),(.71,.215,.0050)):
            du,dv=m.sub(u,hu),m.mul(m.sub(v,hv),1.46);r=m.mt('SQRT',m.add(m.mul(du,du),m.mul(dv,m.mul(dv,.55))));cut=m.mul(cut,m.step(m.add(r,m.mul(m.sub(fine,.5),.011)),hr,hr+.0010))
    return m.mixsh(cut,m.n('BsdfTransparent').outputs[0],sh)
def cockle(S_,V_,seed=0.,k=1.):
    """what years and damp do to a leaf: slow swellings, a wave along the outer edge, a lifted lower corner. S_ 0..1 from the spine, V_ -0.5..0.5"""
    r=np.random.default_rng(int(seed)+3);p=r.uniform(0,6.3,6);w=S_**1.3;return k*(.00085*np.sin(S_*7.5+V_*5.+p[0])*w+.00060*np.sin(S_*3.1-V_*13.+p[1])*w+.00095*np.sin(V_*21.+S_*3.+p[2])*S_**4+.0062*np.clip((S_-.74)/.26,0,1)**2*np.clip((-V_-.24)/.26,0,1)**1.6+.0022*np.clip((S_-.86)/.14,0,1)**2*np.clip((V_-.34)/.16,0,1)**1.5)
