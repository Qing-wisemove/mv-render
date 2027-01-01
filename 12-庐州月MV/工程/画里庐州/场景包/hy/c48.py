"""落墨, 222.6-229.2 s. The same lens as c15, the same brush, the same shoulder. The light of the moon has gone from the silk. Again the shadow comes first; this time the brush goes down. One stroke along the edge of the bare place, hair and back, and it is a woman seen from behind.
Then the lens draws back and the whole ruined painting is there: washed town, pierced moon, and she."""
import os
A_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c43.py'),encoding='utf-8').read()
a_="SILK=m.out(m.mixsh(cut,m.n('BsdfTransparent').outputs[0],s))";assert A_src.count(a_)==1
A_src=A_src.replace(a_,"""lu=m.add(m.mul(m.sub(u,HJ['her'][0]),SW/(GH*SH)/1.3),.5);lv=m.add(m.mul(m.sub(v,1-HJ['her'][1]),1/GH/1.3),1-1.15/1.3);bt=m.img('hua/bi.png',m.n('CombineXYZ',{0:lu,1:lv}).outputs[0],'Non-Color');bs=m.n('SeparateColor',{0:bt.outputs[0]}).outputs
on=m.step(m.sub(bs[0],m.val('PEN',-.1)),.012,-.006);ink=m.mul(m.mul(bs[1],on),.985);halo=m.mul(m.mul(bs[2],on),m.val('SPREAD',0.));wetk=m.mul(ink,m.step(m.sub(m.val('PEN2',-.1),bs[0]),.9,.05));s=m.mixsh(m.add(ink,halo),s,m.bsdf((.0035,.0035,.005),m.sub(.70,m.mul(wetk,.25)),nor,.10))
"""+a_)
b_="(.50,.485,.43),(.80,.79,.74)";assert A_src.count(b_)==1;A_src=A_src.replace(b_,"(.43,.415,.360),(.655,.635,.560)")          # bare old silk, not white: she must not blaze before the ink comes
exec(A_src[:A_src.index("K=[(0.")]);N=160;exec(open(os.path.join(here,'bi15.py'),encoding='utf-8').read());BJ=json.load(open(os.path.join(here,'hua','bi.json')));setco(SO,cloth(8.))
V_(SILK,'R0').default_value=1.60;V_(SILK,'R1').default_value=1.67
V_(SILK,'GOLD').default_value=0.;moon.data.energy=.12;cn.data.energy=0.
for q in S.objects:
    if q.name.startswith('fill'):q.data.energy=6.0
    if q.name.startswith('over'):q.data.energy=1.3
lamp=light('POINT',tuple(LAMP_),None,7.6,(.82,.88,1.),.010,'dawn')
CF=place(.52,.445)
K=[(0.,*EYE_,*TGT_,84,.65,5.),(4.35,*EYE_,*TGT_,84,.65,5.),(4.75,EYE_[0]-.002,EYE_[1]-.012,EYE_[2]+.0,TGT_[0],TGT_[1]+.004,TGT_[2]+.004,77,.66,5.),(6.15,CF.x+.01,CF.y-1.00,CF.z+.44, CF.x,CF.y,CF.z, 35.,1.1,5.),(6.9,CF.x+.01,CF.y-1.02,CF.z+.443, CF.x,CF.y,CF.z, 35.,1.11,5.)]
camera(K,N,sm=.42,shutter=.3);HOV=SHOULDER+HOFF;PX=np.array(BJ['px']);PZ=np.array(BJ['pz']);TI=np.linspace(0,1,420)
def pt_(q):q=min(max(q,0),1);return FT(float(np.interp(q,TI,PX)),float(np.interp(q,TI,PZ)))
def setup(f):
    t=f/24;a=e5(-.10,.80,t);dn=e5(.90,1.40,t);q=.5*e(1.40,4.10,t)+.5*max(0,min(1,(t-1.40)/2.70));up=e(4.10,4.75,t)**1.3;pen=q*1.0
    p=HOV+Vector((.070,.060,.120))*(1-a);p=p.lerp(pt_(pen),dn)+UPN*(.0003+.090*up)+Vector((.12,.04,0))*up;d=(pt_(pen+.035)-pt_(pen-.035));d=(d.x,d.y);n=math.hypot(*d)+1e-9;d=(d[0]/n,d[1]/n);pr=(.10+.34*float(np.interp(pen,TI,np.array(BJ['pw'])))/.033)*dn*(1-up)
    bk=Vector((d[0],d[1],0))*(.0046*pr/.42)*(dn*(1-up));br.location=p+bk;hair(d,max(pr,.02));drop(p,0.)
    g_=np.asarray(tuftP(d,max(pr,.02)))[:,0].mean(0);tip=br.rotation_quaternion@Vector([float(g_[q_])*br.scale[q_] for q_ in range(3)]);wt=dn*(1-up)          # the point of the hair, wherever the turn has thrown it: it stays on the ink and the shaft gives way
    br.location=br.location.lerp(p-Vector((tip.x,tip.y,0)),wt)+HOLD(t)*(1-dn)*a
    print('TIP',f,round(tip.x*1000,1),round(tip.y*1000,1),round(tip.z*1000,1),'pr %.2f'%pr,flush=True)
    V_(SILK,'PEN').default_value=-.05 if t<1.38 else pen+.004;V_(SILK,'PEN2').default_value=pen+.8*max(t-4.10,0);V_(SILK,'SPREAD').default_value=e(1.6,5.0,t);br.location.z+=0
    for o in HND+[TF]:o.hide_render=t>4.95
run(setup,expo=.95,glare=.14)
