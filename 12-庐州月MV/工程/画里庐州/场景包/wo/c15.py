"""悬笔, 75.4-79.5 s. The living bridge of the last shot is a painting on a table: beyond its edges lies dark wood. The lens goes down to the one place that is bare. A lamp from behind on the left; the shadow of a brush arrives before the brush
and touches her shoulder. Ink gathers at the tip. It trembles, and goes away without having touched the silk."""
import os
A_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c43.py'),encoding='utf-8').read();exec(A_src[:A_src.index("m=M('painting')")]);N=98;exec(open(os.path.join(here,'bi15.py'),encoding='utf-8').read())
m=M('flat');uv=m.co('UV');u,v,_=m.n('SeparateXYZ',{0:uv}).outputs;c=m.img('hua/hua_ban.png',uv).outputs[0];ba=m.img('hua/bai.png',uv,'Non-Color').outputs[0];th=m.mul(m.add(m.mt('SINE',m.mul(u,SW*9200.)),m.mt('SINE',m.mul(v,SH*9200.))),m.step(m.n('CameraData').outputs['View Distance'],.35,.80,1.,0.));fw=m.n('TexNoise',{'Vector':m.n('Mapping',{'Vector':uv,'Scale':(1,.06,1)}).outputs[0],'Scale':520.,'Detail':3.}).outputs[0]
c=m.mix(ba,c,m.mix(fw,(.56,.52,.42),(.70,.655,.54)));SILK=m.out(m.bsdf(c,.66,m.bump(m.add(th,m.mul(fw,1.6)),.22,.00012),.2,**{'Sheen Weight':.15}))
gu,gv=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,160),indexing='ij');s_=gv*SH-FOLD-(math.pi/2-TILT)*RB;yb=YH-RB*(1-math.cos(math.pi/2-TILT));zb=DZ+.004+RB-RB*math.sin(math.pi/2-TILT)
FLAT=np.stack([(gu-.5)*SW,yb-s_*math.cos(TILT),zb-s_*math.sin(TILT)+.0008+.0009*np.sin(gu*14+gv*37)+.0060*np.exp(-gv*26)+.0060*np.exp(-(1-gv)*26)],-1);gridmesh(FLAT,SILK,np.stack([gu,1-gv],-1))
wd_=wood('desk',(.024,.013,.009),(.105,.058,.036),0,7,.36,.5,(.15,.092,.060));B=Bag()
for i in range(-6,6):
    q0,q1=.02+.17*i,.02+.17*i+.1685;B.add([(x,-q*math.cos(TILT),DZ-q*math.sin(TILT)-h) for x in(-1.4,1.4) for q in(q0,q1) for h in(.041,.001)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
bevel(B.done(wd_),.003,3);stn=plain('stone',(.030,.030,.027),(.092,.088,.078),24,.46,.3,.0006);B=Bag()
for v_,x_ in((.10,-.03),(.93,.05)):p=FLAT[30,int(v_*159)];B.box((x_,p[1],p[2]+.0095),(.255,.026,.017),.03)
bevel(B.done(stn),.004,4)
lampstand();lamp=light('POINT',tuple(LAMP_),None,8.4,(1.,.70,.42),.008,'lamp');light('AREA',(.5,.9,1.9),(0,-.2,.74),3.2,(.50,.68,1.),1.1,'window').visible_glossy=False;light('AREA',(-.2,-1.2,2.2),(0,-.2,.74),4.4,(.66,.76,1.),1.4,'room').visible_glossy=False;world((.010,.015,.024),(.020,.028,.040),1.)
# the dish hangs a finger's breadth under the flame: lit by it, it would be a white ball. It is lit by hand: oil round a wick, warm in the middle, dark to the rim
dm=M('oil');dx,dy,_=dm.xyz('World');dr=dm.mt('SQRT',dm.add(dm.mul(dm.sub(dx,LAMP_.x+.012),dm.sub(dx,LAMP_.x+.012)),dm.mul(dm.sub(dy,LAMP_.y),dm.sub(dy,LAMP_.y))));DSH=dm.out(dm.n('Emission',{0:dm.ramp(dr,(.0,(1.,.62,.26)),(.010,(.62,.30,.10)),(.024,(.19,.082,.030)),(.040,(.050,.030,.020))),1:1.}).outputs[0]);DSH.cycles.emission_sampling='NONE'
for o in list(S.collection.objects):
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='dish':o.data.materials[0]=DSH
CW=Vector((0.,B0_.y,B0_.z));wide=1.42*50/36
K=[(0.,CW.x+.002,CW.y-.10,CW.z+wide*.995, CW.x,CW.y+.012,CW.z, 50,wide,6.),(.45,CW.x+.004,CW.y-.13,CW.z+wide*.93, CW.x,CW.y+.010,CW.z, 50,wide*.93,6.),(2.0,*EYE_,*TGT_,84,.65,5.),(4.2,*EYE_,*TGT_,84,.65,5.)]
camera(K,N,sm=.30,shutter=.35);HOV=SHOULDER+HOFF
def setup(f):
    t=f/24;a=e5(1.25,2.45,t);w=e(3.05,3.70,t)**1.4;tr=e(2.3,2.6,t)*(1-w);off=Vector((.085,.090,.150))*(1-a)+Vector((.200,.010,.130))*w+Vector((.0006*math.sin(t*31)+.0004*math.sin(t*47+1),.0005*math.sin(t*37+2),.0007*math.sin(t*29)))*tr+Vector((0,0,-.0030*math.sin(math.pi*e(2.45,3.05,t))))
    br.location=HOV+off;hair((1.,0.),.02);r_=.0006+.0020*e(2.0,2.95,t);drop(br.location-AXIS*.0002,r_*(1-.35*w));[setattr(o,'hide_render',t<1.30) for o in HND+[TF]];DROP.hide_render=True;lamp.visible_glossy=False;lamp.data.energy=8.4*(1+.035*math.sin(t*6.7)+.025*math.sin(t*12.1))
run(setup,expo=.75,glare=.14)
