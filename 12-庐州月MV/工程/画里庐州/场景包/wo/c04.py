"""浮名, 32.4-35.05 s. Lamp-lit paper flecked with gold; the brushed words loosen and go up as smoke, and there is only an empty sheet."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());N=76;SD=os.path.join(d_,'zihua');WX,WY=1.6,.9
m=M('sheet');t=m.noise(5,d=7);fx=m.noise(150,(.05,1,1),4);fy=m.noise(150,(1,.05,1),4);vo=m.n('TexVoronoi',{'Vector':m.co(),'Scale':34.});rv=m.n('SeparateColor',{0:vo.outputs['Color']}).outputs;ds=vo.outputs['Distance'];wb=m.mul(m.sub(m.noise(90,d=4),.5),.30);fl=m.mul(m.sub(1.,m.step(m.add(ds,wb),m.mul(rv[1],.24),m.add(m.mul(rv[1],.24),.03))),m.step(rv[0],.52,.55));v2=m.n('TexVoronoi',{'Vector':m.co(),'Scale':120.});r2=m.n('SeparateColor',{0:v2.outputs['Color']}).outputs;fl2=m.mul(m.sub(1.,m.step(v2.outputs['Distance'],.10,.16)),m.step(r2[0],.74,.76));g=m.mul(m.mt('MAXIMUM',fl,fl2),m.val('GOLD',1.));c=m.ramp(m.add(m.mul(t,.7),m.mul(m.add(fx,fy),.15)),(.34,(.40,.335,.235)),(.66,(.55,.475,.345)));c=m.mix(m.val('PALE',0.),c,(.71,.645,.505));nb=m.bump(m.add(m.mul(m.add(fx,fy),.4),m.mul(g,1.4)),.4,.0006)
A=m.bsdf(c,.75,nb,.15);G_=m.n('AddShader',{0:m.bsdf((.80,.60,.28),.34,nb,.5,Metallic=.45),1:m.n('Emission',{0:(1.,.60,.18),1:.10}).outputs[0]}).outputs[0];SH=m.out(m.mixsh(g,A,G_));gridmesh(np.stack([*np.meshgrid(np.linspace(-1.2,1.2,30),np.linspace(-.8,.8,30),indexing='ij'),np.zeros((30,30))],-1),SH)
OUT=os.path.abspath(OUT)
exec(open(os.path.join(here,'incense.py'),encoding='utf-8').read())
incense_update=plume(True)
SI=[]
INKDIR=os.path.join(here,'plume','ink')
if os.path.isfile(os.path.join(here,'zihua_mask.png')):
    for i,(h,al,sc) in enumerate(((.0008,.97,1.),(.030,.42,1.012))):
        m=M(f'wd{i}');q=m.img(os.path.join(here,'zihua_mask.png'),None,'Non-Color');SI.append(q);d=m.mt('MINIMUM',m.mul(m.mt('POWER',q.outputs[0],.9),1.12),1.);w=mesh([(-WX/2*sc,-WY/2*sc,h),(WX/2*sc,-WY/2*sc,h),(WX/2*sc,WY/2*sc,h),(-WX/2*sc,WY/2*sc,h)],[(0,1,2,3)],m.out(m.mixsh(m.mul(d,m.mul(al,m.val('A',1. if i==0 else 0.))),m.n('BsdfTransparent').outputs[0],m.bsdf((.016,.014,.014),.8,spec=.1))),uv=[(0,0),(1,0),(1,1),(0,1)]);w['a']=i;w.visible_shadow=i==0
lp=light('AREA',(.95,.55,.42),(0,0,0),12.,(1.,.76,.52),.10,'lamp');light('AREA',(-.8,-.6,.9),(0,0,0),6.5,(.52,.68,.88),.6,'cool');world((.03,.03,.04),(.04,.04,.05),1.)
K=[(0.,.20,-.50,.74, .13,.03,0, 40,.9,2.8),(1.7,.09,-.33,1.00, .045,.02,0, 40,1.0,3.2),(3.3,.0,-.05,1.52, 0,0,0, 48,1.52,5.)]
travel(K,N,True)
def setup(f):
    t=f/24;V_(SH,'GOLD').default_value=1-e(2.1,3.0,t);V_(SH,'PALE').default_value=.0+1.*e(2.0,3.05,t);g=int(round(6+f*1.42)) if f<=11 else (22 if f<=40 else min(95,int(round(22+(f-40)*2.05))))
    incense_update(f)
    # Before deposition this is the folded incense. When the original
    # sequence is supplied, resume it at the original, unshifted cache index.
    path=os.path.join(SD,'f%04d.png'%g)
    path=os.path.join(INKDIR,'f%04d.png'%g)
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    for q in SI:
        q.image.filepath=path
        q.image.reload()
    if len(SI)>1:bpy.data.materials['wd1'].node_tree.nodes['A'].outputs[0].default_value=e(1.75,2.20,t)
    lp.data.energy=11*(1-.45*e(2.0,3.05,t));lp.data.color=(1.,.76+.08*e(2.0,3.05,t),.52+.14*e(2.0,3.05,t))
run(setup,trans=256,expo=.55,glare=.3,bounces=4)
