"""Shared by c15 and c48: the same brush, the same lens, the same shoulder. Needs lib.py, an.py and the first lines of c43 (place, HJ, GU, GV ...)."""
s8=open(os.path.join(here,'c08.py'),encoding='utf-8').read();N_=N;exec(s8[s8.index("hairm=M('hairb')"):s8.index("prog=lambda t:")]);N=N_
FT=lambda x,z:place(GU+x*GH*SH/SW,HJ['her'][1]-z*GH,0.)                  # a point of the figure (figure units) on the silk
SHOULDER=FT(-.095,.80);UPN=Vector((0,-math.sin(TILT),math.cos(TILT)))
LAMP_=SHOULDER+Vector((-.455,.235,.400));HOFF=Vector((-.0206,.0107,.0180))              # so that the shadow of the tip lies exactly on her shoulder
AXIS=Vector((.17,.05,.98)).normalized();br.rotation_mode='QUATERNION';br.rotation_quaternion=AXIS.to_track_quat('Z','Y')
HOLD=lambda t:Vector((.0005*math.sin(t*31)+.0003*math.sin(t*47+1),.0004*math.sin(t*37+2),.0006*math.sin(t*29)))
EYE_=(B0_.x+.045,-.595,1.292);TGT_=(B0_.x+.002,B0_.y+.004,B0_.z)
def lampstand():
    wm=wood('stand',(.018,.010,.008),(.075,.040,.027),2,14,.35,.4);b=(LAMP_.x,LAMP_.y);zt=LAMP_.z-.045;zd=float(DZ-(-b[1])*math.sin(TILT)) if b[1]<0 else DZ;B=Bag();B.lathe(prof([(0,zd),(.055,zd),(.058,zd+.010),(.030,zd+.020),(.010,zd+.036),(.0075,zd+.12),(.0095,zt-.10),(.0075,zt-.02),(.020,zt-.006),(0,zt-.004)],6),(b[0],b[1],0),30);B.done(wm,True).visible_shadow=False
    d_=plain('dish',(.030,.045,.042),(.085,.115,.105),20,.3,.2);B=Bag();B.lathe(prof([(0,zt-.004),(.024,zt-.003),(.040,zt+.010),(.0385,zt+.012),(.022,zt+.002),(0,zt+.001)],6),(b[0],b[1],0),34);B.done(d_,True).visible_shadow=False;fm=glowm('flame',(1.,.58,.24),1.6);B=Bag();B.lathe(prof([(0,0),(.0045,.006),(.0052,.014),(.002,.027),(0,.036)],6),(b[0]+.012,b[1],zt+.010),14);o=B.done(fm,True);o.visible_shadow=False
inkm=M('drop');DRM=inkm.out(inkm.bsdf((.004,.004,.006),.04,spec=.7));B=Bag();B.lathe(prof([(0,-1.25),(.62,-.85),(.98,-.05),(.72,.70),(.22,1.35),(0,1.6)],7),(0,0,0),28);DROP=B.done(DRM,True)
def drop(p,r):DROP.location=p-Vector((0,0,r*.9));DROP.scale=(max(r,1e-6),)*3;DROP.hide_render=r<=0
def hair(d,pr):
    g=tuftP(d,pr);TF.data.vertices.foreach_set('co',np.asarray(g,'f').ravel());TF.data.update()
