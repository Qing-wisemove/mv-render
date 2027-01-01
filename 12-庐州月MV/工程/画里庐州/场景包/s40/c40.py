"""洗画 and 空绢, 181.4-192.5 s, one take. Rain has come in through the open window and runs down the painting. The lens goes down with the head of the water, from the bare moon over the bend of the silk on to the bridge;
what was green goes first, the vermilion last. Then everything has run off, the lens has risen, and two places stand clear that were never painted. The water is computed (xi.py); four maps a frame drive colour, wetness, relief."""
import os
A_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c43.py'),encoding='utf-8').read()
i0=A_src.index("m=M('painting')");i1=A_src.index("NU,NV=90,260");exec(A_src[:i0]);N=267
m=M('washed');uv=m.co('UV');IM={}
def seq(k,cs):q=m.img('xi/%s0000.%s'%(k,'png' if k=='h' else 'jpg'),uv,cs,'EXTEND');q.interpolation='Linear' if k!='j' else 'Cubic';IM[k]=q.image;return q.outputs[0]
J_,C_,Hq,Ww=seq('j','sRGB'),seq('s','sRGB'),seq('h','Non-Color'),seq('w','Non-Color');h_=m.mul(Hq,Hq);D=m.mul(h_,8.);Fc=m.step(D,.001875,.0275);sc=m.n('SeparateColor',{0:C_}).outputs;Aa=m.mt('MINIMUM',m.mt('DIVIDE',m.add(m.add(sc[0],sc[1]),sc[2]),.36),1.)
(u0_,u1_),(v0_,v1_)=JN['u'],JN['v'];mp_=m.n('Mapping',{'Vector':uv,'Location':(-u0_/(u1_-u0_),-v0_/(v1_-v0_),0),'Scale':(1/(u1_-u0_),1/(v1_-v0_),1)}).outputs[0];nq=m.img('xi/n0000.jpg',mp_,'sRGB','EXTEND');IM['n']=nq.image;x_,y_,_=m.n('SeparateXYZ',{0:mp_}).outputs
J_=m.mix(m.step(m.mt('MINIMUM',m.mt('MINIMUM',x_,m.sub(1.,x_)),m.mt('MINIMUM',y_,m.sub(1.,y_))),.003,.02),J_,nq.outputs[0])                 # near her the drawing is four times as fine (jinxi.py)
lum=m.n('RGBToBW',{0:J_}).outputs[0];J_=m.mix(m.mul(m.sub(1.,m.step(lum,.10,.42)),m.val('FADE',0.)),J_,(.40,.36,.275));wt=m.n('CombineColor',{0:m.sub(1.,m.mul(Ww,.344)),1:m.sub(1.,m.mul(Ww,.309)),2:m.sub(1.,m.mul(Ww,.274))}).outputs[0];Bc=m.mix(1.,J_,wt,'MULTIPLY');Bc=m.mix(Aa,Bc,(0,0,0));base=m.mix(1.,Bc,C_,'ADD')
base=m.mix(m.mul(m.img('hua/yin_can.png',uv,'Non-Color').outputs[0],m.val('CAN',1.)),base,(.215,.024,.015));u,v,_=m.n('SeparateXYZ',{0:uv}).outputs;th=m.mul(m.add(m.mt('SINE',m.mul(u,SW*9200.)),m.mt('SINE',m.mul(v,SH*9200.))),m.step(m.n('CameraData').outputs['View Distance'],.25,.60,1.,0.));wn=m.bump(th,.18,.00012);nor=m.n('Bump',{'Height':h_,'Strength':.55,'Distance':.008,'Normal':wn}).outputs[0]
rg=m.add(m.mul(m.sub(m.sub(.72,m.mul(Ww,.25)),.13),m.sub(1.,Fc)),.13);s=m.mixsh(m.mul(m.add(.05,m.mul(Ww,.10)),m.sub(1.,Aa)),m.bsdf(base,rg,nor,.45),m.n('BsdfTranslucent',{'Color':base,'Normal':nor}).outputs[0]);SILK=m.out(s)
i2=A_src.index("zt=DZ+.004+RB+FOLD");exec(A_src[i1:i2]);SO.data.materials[0]=SILK
for o in(TW,FL):o.visible_camera=True
# a night of rain: no moon, the grey of the wet sky through the window, and one lamp still burning on the desk
world((.020,.034,.050),(.040,.062,.082),1.);w_=light('AREA',(-.2,1.9,2.2),(0,-.1,1.0),26.,(.58,.76,1.),1.5,'sky');light('AREA',(-1.1,-1.35,1.75),(0,-.25,.9),15.,(.62,.78,1.),1.9,'room');light('AREA',(.75,-.95,1.9),(0,-.15,.95),7.5,(.80,.88,1.),.6,'room2');[setattr(q,'visible_glossy',False) for q in S.objects if q.name.startswith(('sky','room2'))];lp=light('POINT',(-.62,-.42,1.02),None,2.2,(1.,.58,.27),.03,'lamp')
rm=M('rain');RN=rm.out(rm.mixsh(.80,rm.n('Emission',{0:(.45,.60,.70),1:.55}).outputs[0],rm.n('BsdfTransparent').outputs[0]));RN.cycles.emission_sampling='NONE';r=np.random.default_rng(3);RD=[]
def rain(t):
    V=[]
    for x,y,p,sp,l,w in RD:
        z=2.4-((p+sp*t)%2.2);x_=x+.10*(2.4-z);V+=[(x_-w,y,z),(x_+w,y,z),(x_+w+.10*l,y,z-l),(x_-w+.10*l,y,z-l)]
    return V
for i in range(420):y=r.uniform(.12,2.6);RD.append((r.uniform(-1.5,1.4)*(1+.4*y),y,r.uniform(0,2.2),r.uniform(5.,6.5),r.uniform(.10,.20),r.uniform(.0005,.0011)*(1+.5*y)))
RO_=mesh(rain(0.),[(4*i,4*i+1,4*i+2,4*i+3) for i in range(len(RD))],RN);RO_.visible_shadow=False
def at(v,u=.5):return place(u,v,float(-.062*ss(.36,.60,v)))
pt=lambda v,u,back,upz,side=0.:(lambda c:(c.x+side,c.y-back,c.z+upz,c.x,c.y,c.z))(at(v,u))
K=[(0.,*pt(.205,.545,.40,.02,.12),50,.42,3.4),(2.4,*pt(.185,.53,.46,.05,.10),46,.48,3.4),(3.7,*pt(.225,.50,.56,.10,.06),42,.57,3.6),(4.6,*pt(.40,.49,.51,.28,.03),40,.58,3.6),(5.4,*pt(.60,.49,.37,.44,.00),41,.58,3.8),(6.4,*pt(.712,.49,.22,.52,-.015),45,.56,4.),(7.6,*pt(.735,.495,.17,.54,-.02),47,.57,4.),(9.1,*pt(.505,.515,.90,.80,.00),32,1.20,5.),(9.95,*pt(.470,.525,.90,.70,.00),32,1.14,5.),(10.55,*pt(.215,.56,.46,.10,.01),41,.47,4.6),(10.98,*pt(.200,.565,.13,.01,.0),46,.13,4.6),(11.3,*pt(.200,.565,.085,.004,.0),46,.085,4.6)]   # from high enough: she must keep her height
camera(K,N,sm=.42,shutter=.3)
def setup(f):
    t=f/24
    for k,im in IM.items():im.filepath=os.path.join(here,'xi','%s%04d.%s'%(k,min(f,266),'png' if k=='h' else 'jpg'));im.reload()
    V_(SILK,'FADE').default_value=.52*e(5.6,9.0,t);V=cloth(0.);V[...,1]+=(.0035*np.sin(t*2.6+gv*7+gu*3)+.002*np.sin(t*4.1+gu*9))*ss(.45,.05,gv)*(1-.7*e(7,9.5,t));setco(SO,V);setco(RO_,rain(t));lp.data.energy=2.2*(1+.10*math.sin(t*7.3)+.07*math.sin(t*13.1))*(1-e(3.3,3.75,t));w_.data.energy=26.*(1-.35*e(8.,10.5,t))
run(setup,expo=.80,glare=.18,bounces=5)
