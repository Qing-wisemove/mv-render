"""c08 · 47.05-51.2 s. Bare silk, very near. The finest brush draws one line, thin as a hair and still wet; the lens rides beside the tip,
then rises, and the line is the rail of the bridge. c09line.npy = the rail as seen in the first picture of c09 (shares of the frame); c09ink.png = that picture in ink."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());N=101
OUT=os.path.abspath(OUT)  # make relative output independent of the .blend file
WX=.60;WY=WX*9/16                                          # the piece of silk that is the next picture: 60 cm wide
p=os.path.join(d_,'c09line.npy');Lp=np.load(p) if os.path.exists(p) else np.stack([np.linspace(-.05,1.05,200),.52-.10*np.sin(np.pi*np.linspace(0,1,200))],1)
LN=np.stack([(Lp[:,0]-.5)*WX,(.5-Lp[:,1])*WY],1);s_=np.r_[0,np.cumsum(np.hypot(*np.diff(LN,axis=0).T))];TOT=s_[-1];at=lambda q:np.array([np.interp(q,s_,LN[:,0]),np.interp(q,s_,LN[:,1])])
m=M('silk');th=95.;u,v,_=m.xyz();w1=m.mt('SINE',m.mul(m.add(u,m.mul(m.noise(14,(.3,3,1),3),.00045)),24500.));w2=m.mt('SINE',m.mul(m.add(v,m.mul(m.noise(14,(3,.3,1),3),.00045)),21000.));fa=m.step(m.n('CameraData').outputs['View Distance'],.075,.20,1.,0.);wv=m.mul(m.mt('MAXIMUM',w1,w2),fa);sl=m.add(m.step(m.noise(300,(.02,1,1),3),.60,.78),m.step(m.noise(300,(1,.02,1),3),.62,.80));mo=m.noise(5,d=6);c=m.ramp(m.add(m.mul(mo,.8),m.mul(sl,.08)),(.34,(.58,.51,.385)),(.66,(.71,.645,.505)));c=m.mix(m.mul(m.step(wv,.0,1.,1.,0.),m.mul(fa,.20)),c,(.36,.31,.22))
ip=os.path.join(d_,'c09ink.png')
if os.path.exists(ip):g=m.img(ip,m.co('UV'),'sRGB','EXTEND').outputs[0];r0=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;fr=m.add(m.mt('ABSOLUTE',m.sub(r0[1],m.val('RY',.5))),m.mul(m.sub(m.noise(16,d=6),.5),.16));fx=m.mt('MAXIMUM',m.mul(m.sub(r0[0],m.val('PX',0.)),1.),0.);cov=m.mul(m.sub(1.,m.step(m.add(fr,m.mul(fx,2.)),m.sub(m.val('GROW',0.),.05),m.val('GROW2',0.001))),1.);c=m.mix(m.mul(cov,.97),c,g)
if os.path.exists(ip):
    # At GROW=0 flecks of the wet silk can already sample the picture.
    # Preserve exactly the old threads under the first stroke. The UV
    # strip holds only the support of that mask, including filter taps.
    ATLAS08=g.node
    MAIN08=ATLAS08.image
    PRE08=bpy.data.images.load(os.path.join(d_,'c08under.png'))
    PRE08.colorspace_settings.name='sRGB'
s0=m.bsdf(c,.62,m.bump(m.add(m.mul(wv,.5),m.mul(sl,.55)),.30,.00009),.22,**{'Sheen Weight':.12});SILK=m.out(s0);HX,HY=WX*.9,WY*1.2
gridmesh(np.stack([*np.meshgrid(np.linspace(-HX,HX,60),np.linspace(-HY,HY,60),indexing='ij'),np.zeros((60,60))],-1),SILK,np.stack(np.meshgrid(np.linspace(.5-HX/WX,.5+HX/WX,60),np.linspace(.5-HY/WY,.5+HY/WY,60),indexing='ij'),-1))
# ---- the line: a ribbon of ink lying on the silk; full where the tip has passed, wet for a second, its edge drawn into the threads
nl=2600;q=np.linspace(0,TOT,nl);P=np.stack([np.interp(q,s_,LN[:,0]),np.interp(q,s_,LN[:,1])],1);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Nn=np.stack([-T[:,1],T[:,0]],1);wd=.00034*(1+.28*fb(q*22,3,4)+.22*np.sin(q*9));wd=np.clip(wd,.00020,.00060);v5=np.linspace(-1,1,7)
G=np.stack([np.stack([P[:,0]+Nn[:,0]*wd*a*1.7,P[:,1]+Nn[:,1]*wd*a*1.7,np.full(nl,.00006)+.00007*(1-a*a)],1) for a in v5],1);UV=np.stack(np.meshgrid(q,v5,indexing='ij'),-1);m=M('ink');u,v,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;age=m.sub(m.val('HEAD',0.),u);av=m.add(m.mt('ABSOLUTE',v),m.mul(m.sub(m.noise(2600,d=4),.5),.42));body=m.sub(1.,m.step(av,.52,.66));fea=m.mul(m.sub(1.,m.step(av,.55,1.02)),.34);al=m.mul(m.mt('MAXIMUM',body,fea),m.step(age,0.,.0006));wet=m.mul(m.step(age,.06,.0,0.,1.),1.);ic=m.mix(m.step(m.noise(900,d=3),.35,.7),(.006,.007,.009),(.020,.022,.026));sh=m.bsdf(ic,m.sub(.62,m.mul(wet,.54)),m.bump(m.noise(700,d=3),.10,.0001),.5,**{'Coat Weight':m.mul(wet,.9),'Coat Roughness':.04});INK=m.out(m.mixsh(al,m.n('BsdfTransparent').outputs[0],sh));gridmesh(G,INK,UV)
# ---- the brush: weasel hair, bamboo, a silk loop; the tip trails behind the way it goes
hairm=M('hairb');x,y,z=hairm.xyz();st=hairm.noise(2600,(1,1,.02),3);hc=hairm.ramp(st,(.3,(.045,.026,.013)),(.7,(.25,.15,.070)));dk=hairm.sub(1.,hairm.step(z,.009,.021));hc=hairm.mix(hairm.mul(dk,.96),hc,(.007,.007,.009));HM=hairm.out(hairm.bsdf(hc,hairm.sub(.55,hairm.mul(dk,.40)),hairm.bump(st,.5,.0003),.5));bam=wood('bamb',(.21,.115,.045),(.47,.30,.135),2,30,.28,.12);br=link(bpy.data.objects.new('brush',None));L0=.024
na,nz=88,72;zz=np.linspace(0,1,nz);RR=.0030*np.interp(zz,[0,.04,.15,.35,.6,.82,1.],[.02,.085,.27,.60,.92,1.05,.92])
def pressed(dx,dy,pr,RT,Lh,na,nz,back,spread=1.15,seed=0.):
    """a round brush under the hand's weight: the point lies on the silk and trails behind the way it goes, the belly swells and settles, the hairs above stay upright. unit = the brush's own size"""
    v=np.linspace(0,1,nz);bk=back*pr*(1-v)**1.75-.10*back*pr*np.sin(np.pi*v);hz=Lh*(1-.17*pr)*v**(1.+.62*pr);T1=np.gradient(-bk);T2=np.gradient(hz);n_=np.hypot(T1,T2)+1e-12;N1,N2=-T2/n_,T1/n_;lat=1+spread*pr*np.exp(-((v-.19)/.17)**2)+.10*pr*np.exp(-((v-.55)/.2)**2);thk=1-.60*pr*np.exp(-((v-.07)/.17)**2)+.10*pr*np.exp(-((v-.55)/.2)**2);a=np.linspace(0,math.tau,na,endpoint=False)[:,None];g=1+(.035*np.sin(a*11+seed)+.026*np.sin(a*23+2)+.014*np.sin(a*41))*(v[None]<.96)*(.6+.8*(1-v[None]));split=.16*pr*(1-v[None])**5*np.sin(a*5+1.3)
    c=RT[None]*lat[None]*g*(np.cos(a)+split);s_=RT[None]*thk[None]*g*np.sin(a);al=-bk[None]+N1[None]*s_;up=np.maximum(hz[None]+N2[None]*s_,RT.max()*.012);return np.stack([dx*al-dy*c,dy*al+dx*c,up],-1)
def tuftP(d,pr=.42):return pressed(d[0],d[1],pr,RR,L0,na,nz,.0135,1.3)
B=Bag();B.grid(tuftP((1.,0.)),True);TF=B.done(HM,True);TF.parent=br;B=Bag();B.lathe(prof([(.0028,L0-.001),(.0034,L0+.001),(.0036,L0+.004),(.0036,L0+.10),(.0037,L0+.19),(.0034,L0+.196),(0,L0+.197)],6),(0,0,0),40);o=B.done(bam,True);o.parent=br;HND=[o];B=Bag();B.lathe(prof([(.0035,L0-.0015),(.0041,L0),(.0041,L0+.0045),(.0036,L0+.006)],5),(0,0,0),40);o=B.done(plain('horn',(.012,.010,.009),(.04,.034,.028),40,.25,.1),True);o.parent=br;HND.append(o)
prog=lambda t:TOT*(.10+.30*e(-.25,1.7,t)+.60*max(0,min(1,(t-1.25)/2.05))**1.7)
k0=light('AREA',(-.42,.34,.30),(0,0,0),1.5,(1.,.80,.56),.10,'key');k1=light('AREA',(.5,.6,.55),(0,0,0),1.6,(.62,.76,1.),.5,'sky');world((.10,.105,.12),(.12,.115,.11),1.)
def cam(t):
    h=at(prog(t));u=e5(1.75,3.75,t);D=.985*WX/2/math.tan(math.radians(39.6)/2);E=np.array([(h[0]-.020)*(1-u),(h[1]-.058)*(1-u)-.045*u,.021*(D/.021)**u]);T_=np.array([(h[0]-.006)*(1-u),(h[1]+.004)*(1-u),0.]);return (*E,*T_,50.,max(.03,np.linalg.norm(E-np.array([*(h*(1-u)),0.]))),7.+2*u)
def level08(t):
    # The early handles leave the first 60 filtered poses untouched.
    # Finish the tilt so the full 60 cm picture fills the sensor.
    a=cam(t)
    if t<=2.95:return a
    x,y,z,tx,ty,tz,lens,focus,stop=a
    k=e5(2.95,4.04,t)
    dt=t*24.-98.
    # h=(song frame-1224)/6.72 in the compositor. The incoming
    # picture is clamped to f0 until song frame 1229. Carry the tilt
    # just past that time so the weighted motion does not reverse.
    tr=dt-2.25
    dx,dy=.000075*k*tr,-.00019*k*tr
    d0=.985*WX/2/math.tan(math.radians(39.6)/2)
    dz=k*(WX*lens/36.-d0-.00029*dt)
    # A tiny remaining offset keeps track-to away from its vertical pole.
    ey=y+.04455*k
    return x+dx,ey+dy,z+dz,tx+dx,ty+dy,tz,lens,focus+dz+(ey*ey-y*y)/(2*(z+dz)),stop
KK=[(i/12,*level08(i/12)) for i in range(int(N/2)+2)];camera(KK,N,sm=.10,shutter=0.)
def setup(f):
    t=f/24;h=prog(t);p_=at(h);d=at(h+.002)-at(h-.002);d/=np.linalg.norm(d)+1e-9;bd=.0046;pr=.42+.05*math.sin(t*2.1)+.03*math.sin(t*5.3);up=e(3.25,3.7,t);V_(INK,'HEAD').default_value=h+bd*1.15-.0135*pr+.0013;          # the ink begins under the hairs, never behind them
    br.location=(p_[0]+d[0]*bd*1.15,p_[1]+d[1]*bd*1.15,.10*up);g=tuftP(d,pr*(1-up));tl=(-.14,.16);z_=L0*(1-.17*pr*(1-up))
    for o in HND:o.rotation_euler=(tl[0],tl[1],0);o.location=(-math.sin(tl[1])*L0,math.sin(tl[0])*L0,z_-math.cos(tl[0])*math.cos(tl[1])*L0)
    g=g;TF.data.vertices.foreach_set('co',np.asarray(g,'f').ravel());TF.data.update()
    if os.path.exists(ip):
        tex=PRE08 if f<60 else MAIN08
        if ATLAS08.image!=tex:ATLAS08.image=tex
        gr=1.05*e(2.45,4.05,t);V_(SILK,'GROW').default_value=gr;V_(SILK,'GROW2').default_value=gr+.001;V_(SILK,'PX').default_value=.5+p_[0]/WX+2.*e(3.2,3.9,t);V_(SILK,'RY').default_value=.5+p_[1]/WY*(1-e(2.6,3.6,t))+.04
run(setup,expo=.55,glare=.12,bounces=4)
