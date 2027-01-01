"""透光 and 填白, 195.5-203.3 s, one take. The painting is washed out; the moon in it has been pierced. The real moon comes through that hole and makes one coin of light on the lower part of the same silk.
The silk is still settling: it slips a few centimetres and stops. The light does not move; the place where she was never painted comes to it. Command word HUI = grey model, to prove the geometry."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read());exec(open(os.path.join(here,'an.py'),encoding='utf-8').read());OUT=os.path.abspath(OUT);N=190;HUI='HUI' in AR
MU,MV_,MR=HJ['moon'];GU,GV,GH=HJ['her'];GV=GV-GH*.50;MV0=MV_
SL1=.0                                                                   # settled
A0,B0_=place(MU,MV_,SL1),place(GU,GV,SL1);SUN=(B0_-A0).normalized();print('MOON elevation %.1f azimuth off %.1f deg'%(math.degrees(math.asin(-SUN.z)),math.degrees(math.atan2(SUN.x,-SUN.y))),flush=True)
SLIP=lambda t:-.062*(1-e5(.35,5.35,t)**.82)+.0010*math.exp(-max(t-5.2,0)*2.4)*math.sin(max(t-5.2,0)*7.5)            # it hangs too high at first, and sinks to its place
# Exact orthographic projection of the settled mesh + its free yarns.
# 84 mm square centred on the moon. White lets moonlight through.
HOLE_SPAN=.084
m=M('painting');uv=m.co('UV');u,v,_=m.n('SeparateXYZ',{0:uv}).outputs;du,dv=m.mul(m.sub(u,MU),SW),m.mul(m.sub(v,1-MV_),SH/1.18);rr=m.mt('SQRT',m.add(m.mul(du,du),m.mul(dv,dv)));n1=m.n('TexNoise',{'Vector':uv,'Scale':46.,'Detail':8.}).outputs[0]
hole_uv=m.n('CombineXYZ',{0:m.add(.5,m.mul(m.sub(u,MU),SW/HOLE_SPAN)),
                          1:m.add(.5,m.mul(m.sub(v,1-MV_),SH/HOLE_SPAN))}).outputs[0]
hole_tex=m.img('hole.png',hole_uv,'Non-Color','CLIP')
hole_tex.interpolation='Linear'
cut=m.sub(1.,hole_tex.outputs[0])
if HUI:c=m.mix(m.img('hua/bai.png',uv,'Non-Color').outputs[0],(.30,.30,.30),(.62,.62,.62));wet=m.val('w',0.)
else:
    w0=m.img('hua/hua_xi.png',uv).outputs[0];c1=m.img('hua/hua_hong.png',uv).outputs[0];ba=m.img('hua/bai.png',uv,'Non-Color').outputs[0]
    gx,gy=m.mul(m.sub(u,GU),SW),m.mul(m.sub(v,1-GV),SH);gr=m.mt('SQRT',m.add(m.mul(gx,gx),m.mul(gy,gy)));back=m.sub(1.,m.step(m.add(gr,m.mul(m.sub(n1,.5),.05)),m.val('R0',-.1),m.val('R1',-.05)))
    dk=m.mix(1.,w0,(.74,.76,.78),'MULTIPLY');w0=m.mix(ba,dk,w0);rc_,gc_,bc_=m.n('SeparateColor',{0:c1}).outputs[:3];vm_=m.mul(m.mul(m.step(v,.224,.245),m.step(v,.321,.307)),m.step(m.sub(rc_,m.mt('MAXIMUM',gc_,bc_)),.004,.025));c=m.mix(m.mul(back,.86),w0,m.mix(vm_,w0,c1))          # only the vermilion of the rail comes back; the marks of the rain stay in the sky;fw=m.n('TexNoise',{'Vector':m.n('Mapping',{'Vector':uv,'Scale':(1,.06,1)}).outputs[0],'Scale':520.,'Detail':3.}).outputs[0];hv=m.step(m.sub(v,1-GV),-.026,.026);c=m.mix(ba,c,m.mix(m.add(m.mul(fw,.55),m.mul(hv,.45)),(.50,.485,.43),(.80,.79,.74)))
th=m.mul(m.add(m.mt('SINE',m.mul(u,SW*9200.)),m.mt('SINE',m.mul(v,SH*9200.))),m.step(m.n('CameraData').outputs['View Distance'],.25,.60,1.,0.));nor=m.bump(m.add(th,m.mul(n1,2.)),.22,.00012)
ring=m.mul(ba,m.sub(1.,m.step(rr,.050,.062)));c=m.mix(ring,c,(.30,.285,.235))
s=m.mixsh(.13,m.bsdf(c,.62,nor,.25,**{'Sheen Weight':.15}),m.n('BsdfTranslucent',{'Color':m.mix(1.,c,(.40,.43,.46),'MULTIPLY'),'Normal':nor}).outputs[0]);wx=m.mul(m.sub(u,GU+.062),SW);wy=m.mul(m.sub(1-GV-.0545,v),SH);wn=m.n('TexNoise',{'Vector':m.n('Mapping',{'Vector':uv,'Scale':(1.,9.,1)}).outputs[0],'Scale':26.,'Detail':3.},noise_dimensions='4D');rip=m.mul(m.sub(wn.outputs[0],.5),.022);WN=wn;WN.name='RIP'
st_=m.mul(m.mt('EXPONENT',m.mul(m.mt('POWER',m.mul(m.add(wx,rip),1/.0055),2.),-1.)),m.mul(m.step(wy,-.004,.008),m.sub(1.,m.step(wy,.006,m.val('LEN',.02)))));s=m.n('AddShader',{0:s,1:m.n('Emission',{0:(1.,.56,.22),1:m.mul(m.mul(st_,m.step(wn.outputs[0],.36,.56)),m.val('GOLD',0.))}).outputs[0]}).outputs[0]                # the first lamp of the town, in the painted water under her
SILK=m.out(m.mixsh(cut,m.n('BsdfTransparent').outputs[0],s));SILK.cycles.emission_sampling='NONE'
NU,NV=90,260;gu,gv=np.meshgrid(np.linspace(0,1,NU),np.linspace(0,1,NV),indexing='ij')
SLK=ss(.36,.60,gv)
def cloth(t):
    y,z,a=path(gv*SH,SLIP(t)*SLK);hang=np.clip(1-a/1.2,0,1);w=.0040*np.sin(gu*9+gv*5+.4)*hang+.0016*np.sin(gu*23+gv*11)*hang+.0011*np.sin(gu*14+gv*37)*(1-hang)
    breath=.0030*math.sin(t*1.1)*np.sin(np.pi*gv*1.7)*hang+.0016*e(6.6,7.1,t)*math.sin((t-6.6)*9)*math.exp(-max(t-6.6,0)*1.2)*np.exp(-((gv-GV)/.10)**2)
    return np.stack([(gu-.5)*SW,y-(w+breath)*hang,z+(w+breath)*(1-hang)+.0008],-1)
SO=gridmesh(cloth(0.),SILK,np.stack([gu,1-gv],-1));desk();window()
nm=M('night');x,y,z=nm.xyz('World');q=nm.noise(.55,(1,1,2.2),5,'World');NIGHT=nm.out(nm.n('Emission',{0:nm.ramp(nm.add(nm.mul(nm.step(z,.2,4.6),.75),nm.mul(q,.25)),(.10,(.040,.058,.068)),(.45,(.024,.040,.052)),(.90,(.009,.017,.028))),1:1.}).outputs[0]);NIGHT.cycles.emission_sampling='NONE';no=mesh([(-9,7,-2),(9,7,-2),(9,7,8),(-9,7,8)],[(0,1,2,3)],NIGHT);no.visible_shadow=no.visible_diffuse=False
s2=open(os.path.join(here,'c02.py'),encoding='utf-8').read();keep=SUN;SUN=Vector((0,0,-1));exec(s2[s2.index('# ---- outside: a pear bough'):s2.index('# things that fall past')]);SUN=keep
for o in(TW,FL):o.visible_camera=True;o.visible_shadow=False;o.location=Vector((-1.35,1.05,1.15));o.scale=(1.15,)*3
zt=DZ+.004+RB+FOLD;XR=SW/2+.055;BLK=mesh([(-XR,YH+.012,zt-.01),(XR,YH+.012,zt-.01),(XR,YH+.012,zt+1.2),(-XR,YH+.012,zt+1.2), (SW/2-.012,YH+.012,DZ-.05),(XR,YH+.012,DZ-.05),(XR,YH+.012,zt+.02),(SW/2-.012,YH+.012,zt+.02), (-XR,YH+.012,DZ-.05),(-SW/2+.012,YH+.012,DZ-.05),(-SW/2+.012,YH+.012,zt+.02),(-XR,YH+.012,zt+.02)],[(0,1,2,3),(4,5,6,7),(8,9,10,11)],plain('blk',(0,0,0),(.01,.01,.01)));BLK.visible_camera=BLK.visible_glossy=BLK.visible_diffuse=BLK.visible_transmission=False      # the eave and the frame of the window keep the moon off the edges of the silk: on the desk there is only the one coin
moon=light('SUN',(0,2,3),None,4.2 if not HUI else 5.,(.72,.85,1.),.0150,'moon');moon.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler();world((.008,.015,.028),(.020,.034,.056),.8);light('AREA',(-.9,-1.3,1.7),(0,-.3,.8),5.6,(.56,.70,1.),1.5,'fill');light('AREA',(.35,-.95,1.55),(0,-.28,.74),.9,(.60,.74,1.),.7,'over').visible_glossy=False
cn=light('POINT',tuple(B0_+Vector((0,.01,.06))),None,.040,(.78,.88,1.),.03,'coinglow')
C1=B0_
gm_=M('moon behind the tear');gu2,gv2,_=gm_.xyz();gd=gm_.mt('SQRT',gm_.add(gm_.mul(gu2,gu2),gm_.mul(gv2,gv2)));GMM=gm_.out(gm_.n('Emission',{0:gm_.ramp(gd,(.0,(.90,.96,1.)),(.045,(.50,.60,.66)),(.11,(.10,.15,.18))),1:1.15}).outputs[0]);GMM.cycles.emission_sampling='NONE'
_a=np.linspace(0,math.tau,48,endpoint=False);MB_=mesh(np.stack([.15*np.cos(_a),.15*np.sin(_a),0*_a],1),[tuple(range(48))],GMM);MB_.location=A0+Vector((-.045,.16,.035));MB_.rotation_mode='QUATERNION';MB_.rotation_quaternion=Vector((.5,-1.,.05)).to_track_quat('Z','Y');MB_.visible_shadow=MB_.visible_diffuse=MB_.visible_glossy=False      # through the tear one sees the light, not the window
K=[(0.,.60,-1.14,1.17, -.01,-.185,.93, 41,1.2,3.6),(1.3,.53,-1.08,1.19, .0,-.205,.89, 44,1.1,3.6),(3.1,.30,-.85,1.26, C1.x+.004,C1.y+.004,C1.z+.03, 58,.82,5.),(4.9,.060,-.610,1.300, C1.x+.002,C1.y+.004,C1.z, 84,.66,6.),(7.9,.045,-.595,1.292, C1.x+.002,C1.y+.004,C1.z, 86,.65,6.)]
# The wet night spreads part of the same moon into a shallow halo. Both
# components pass through precisely the same aperture. Keep the total flux
# and aim of the original light. This is confined to the filling of the white
# on the bridge, after the shared code imported by the other three shots.
HALO_ANGLE=.079
HALO_SHARE=.29
total_moon=moon.data.energy
moon.data.energy=total_moon*(1.-HALO_SHARE)
haze43=light('SUN',(0,2,3),None,total_moon*HALO_SHARE,(.72,.85,1.),
              HALO_ANGLE,'moon through damp air')
haze43.rotation_euler=moon.rotation_euler.copy()
cam43=camera(K,N,sm=.62,shutter=.3)
# The fixed dive in the master zooms by 5.6 about (0.622, 0.191).
# Register the existing aperture with the last coin on c42's desk.
# This is a short physical film shift. It never moves the silk or the sun.
for ff in range(-2,12):
    take=max(0.,1.-ff/10.)**2
    cam43.data.shift_x=-.0179*take
    cam43.data.shift_y=-.0692*(9./16.)*take
    cam43.data.keyframe_insert('shift_x',frame=ff)
    cam43.data.keyframe_insert('shift_y',frame=ff)
def setup(f):
    t=f/24;setco(SO,cloth(t))
    if not HUI:R_=.20*e(5.55,7.3,t)-.105+1.50*e(7.05,7.90,t);V_(SILK,'R0').default_value=R_;V_(SILK,'R1').default_value=R_+.07;V_(SILK,'GOLD').default_value=1.5*e(7.05,7.6,t);V_(SILK,'LEN').default_value=.010+.022*e(7.2,7.9,t);SILK.node_tree.nodes['RIP'].inputs['W'].default_value=t*.8
run(setup,expo=.9 if not HUI else .6,glare=.22)
