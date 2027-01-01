"""c05 · 35.05-39.43 s. Skimming the grass of the bank in March, the lake opening ahead, two orioles overtaking the lens."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read())
FOG=(1.02,.70,.53);FK,FLOW,FH=.0036,3.2,3.0;exec(open(d_+'/ye.py',encoding='utf-8').read());exec(open(d_+'/town.py',encoding='utf-8').read());N=118;townmats(True)
g1=leafy('g1',(.095,.155,.030),(.30,.38,.085),1.6,.5);g2=leafy('g2',(.055,.105,.030),(.16,.25,.060),1.6,.45);g3=leafy('g3',(.24,.24,.07),(.48,.45,.16),1.6,.5)
fw=plain('fw',(.75,.70,.62),(.95,.92,.85),30,.6,.1);fy=plain('fy',(.75,.52,.03),(.92,.72,.08),30,.6,.1)
Ts=[tuft(g1,46,.28,.62,.15,i,.0052,.55) for i in range(5)]+[tuft(g2,40,.16,.42,.16,10+i,.0060,.7) for i in range(3)]+[tuft(g3,9,.45,.80,.14,20+i,.0026,.35) for i in range(2)];Rd=[tuft(g2,26,1.0,2.0,.22,40+i,.011,.30,8) for i in range(4)]
shore=lambda x:9.5+2.6*math.sin(x*.21+.6)+1.1*math.sin(x*.57)
ck=lambda y:.75+.55*math.sin(y*.42+.4)+.22*math.sin(y*.9);cw=lambda y:.62+.16*math.sin(y*.7+1)+.05*max(0,y+2)
gz=lambda x,y:min(.42*float(ss(-1.8,3.5,shore(x)-y)),.52*float(ss(-.25,1.5,abs(x-ck(y))-cw(y))))-.10+(abs(x-ck(y))>cw(y))*.05*math.sin(x*.8)*math.sin(y*.7)
n=150;X,Y=np.meshgrid(np.linspace(-26,30,n),np.linspace(-9,19,n),indexing='ij');Z=np.vectorize(gz)(X,Y)+.02*fb(X*1.3+Y*2.1,3,4);soil=plain('soil',(.045,.060,.022),(.13,.16,.055),2.,.95,.8,.02);gridmesh(np.stack([X,Y,Z],-1),soil)
r=np.random.default_rng(3);SW=[]
for i in range(15000):
    x,y=r.uniform(-15,17),r.uniform(-7.5,13)
    if y>shore(x)-.3 or abs(x-ck(y))<cw(y)+.02 or abs(x)>3+1.0*(y+8.5):continue
    k=r.uniform(.6,1.35)*(.8+.35*math.sin(x*1.7+y*.8)*math.sin(y*1.1));o=put(Ts[int(r.choice(10,p=[.12]*5+[.11]*3+[.035]*2))],(x,y,gz(x,y)-.02),r.uniform(0,6.28),k);SW.append((o,x,y,r.uniform(.7,1.3)))
for i in range(420):
    x=r.uniform(-20,24);y=shore(x)+r.normal(.25,.5)
    if abs(x-1.5)<1.9:continue
    o=put(Rd[i%4],(x,y,-.12),r.uniform(0,6.28),r.uniform(.6,1.05));SW.append((o,x,y,.6))
def flower(mat,n_,s_,seed):
    q=np.random.default_rng(seed);B=Bag()
    for i in range(n_):a=i*math.tau/n_;ca,sa=math.cos(a),math.sin(a);B.add([((c*ca-d*sa)*s_,(c*sa+d*ca)*s_,z*s_) for c,d,z in((.12,-.10,0),(.6,-.30,.18),(1.,-.12,.12),(1.,.12,.12),(.6,.30,.18),(.12,.10,0))],[(0,1,2,3,4,5)])
    o=B.done(mat);o.hide_render=True;return o.data
F1,F2=flower(fw,8,.017,1),flower(fy,5,.013,2)
for i in range(1500):
    x,y=r.uniform(-9,10),r.uniform(-7,9)
    if y<shore(x)-.6 and abs(x-ck(y))>cw(y)+.15:put(F1 if r.random()<.6 else F2,(x,y,gz(x,y)+r.uniform(.22,.46)),r.uniform(0,6),r.uniform(.7,1.3),(r.normal(0,.4),r.normal(0,.4)))
lk=lakemat(tint=(.10,.14,.11),sc=.8);mesh([(-900,-20,0),(900,-20,0),(900,1500,0),(-900,1500,0)],[(0,1,2,3)],lk)
hm=hillmat('hm',(.050,.085,.070),(.13,.17,.11))
for a in((-120,300,170,110,62,1),(60,360,210,120,74,2),(230,330,170,110,52,3),(-290,420,210,130,86,4),(10,620,380,160,120,5)):hill(*a,hm)
# far bank: low land with soft trees
fl=leafy('fl',(.085,.135,.050),(.25,.32,.11),.6,.4);q=np.random.default_rng(8);B=Bag()
for i in range(70):
    x,y=q.uniform(-110,120),q.uniform(95,150);s_=q.uniform(1.6,3.6);c_=np.array([x,y,s_*.9]);P=q.normal(0,1,(420,3));P/=np.linalg.norm(P,axis=1)[:,None];P=c_+P*s_*np.array([1.1,1.,.85])*q.uniform(.55,1.05,(420,1))
    for p in P:a=q.normal(0,1,3);a/=np.linalg.norm(a);b=np.cross(a,[.2,.5,.8]);b/=np.linalg.norm(b);c=np.cross(a,b);w=.20*s_*.5;B.add([p-b*w,p+c*w*.6,p+b*w,p-c*w*.6],[(0,1,2,3)])
B.done(fl);B=Bag();B.lathe([(0,.9),(95,.7),(120,.1),(124,-.3)],(5,190,0),90,(1.3,.62));B.done(leafy('bnk',(.10,.13,.06),(.22,.26,.12),.4,.1),True)
DS=[housedata(w,d,f,g,i) for i,(w,d,f,g) in enumerate(((3.6,2.7,2,True),(4.6,3.0,2,False),(5.2,3.2,1,True)))]
for i in range(34):x=q.uniform(-62,74);place(DS[i%3],(x,120+q.uniform(0,34),.6),q.choice([0,math.pi/2])+q.normal(0,.05),1.15)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ta2.py'),encoding='utf-8').read());pagoda((24,150,.6),.90);WD=[willowdata(7.5,70+i,430) for i in range(2)];WT=[(-4.6,3.4,.30,.86,0),(-8.2,8.4,.2,1.05,1),(6.6,6.4,.25,.95,1),(11.5,9.6,.2,1.1,0),(-15.,11.,.2,1.2,0),(18.,11.,.2,1.1,1)]
for x,y,z,k,i in WT:place(WD[i],(x,y,z),r.uniform(0,6),k)
sun=light('SUN',(0,0,9),None,4.2,(1.,.74,.46),.02);sun.rotation_euler=Vector((-.30,-1.,-.30)).to_track_quat('-Z','Y').to_euler();world((.25,.37,.50),(1.10,.73,.53),1.,-.03,.40)
DN=Catkins(260,(-5,-7,.5),(6,14,3.4),7,(.005,.010))
sun.visible_glossy=False
K=[(0.,ck(-7.6),-7.6,.80, ck(-3)-.1,-1.,.62, 25,2.4,2.4),(1.2,ck(-4.8),-4.8,.62, ck(0)+.1,2.,.74, 24,3.2,2.4),(2.6,ck(-.4),-.4,.74, 1.4,9.,1.40, 24,6.,2.8),(3.35,1.15,1.75,.92, 2.2,10.,1.55, 25,4.,2.8),(3.95,1.65,3.75,.86, 2.9,12.,1.12, 26,1.6,2.4),(4.45,2.15,5.75,.80, 3.5,15.,1.05, 27,.9,2.2),(5.0,2.75,8.1,.85, 4.2,18.,1.1, 27,.9,2.2)]   # it goes on, into the tall grass of the bank
_r=np.random.default_rng(31)
for i in range(64):                                             # blades that stand in the way of the lens
    y=_r.uniform(4.4,7.6);x=np.interp(y,[3.75,5.75,8.1],[1.65,2.15,2.75])+_r.normal(0,.42);o=put(Rd[i%4],(x,y,gz(x,y)-.05),_r.uniform(0,6.28),_r.uniform(.50,.82));SW.append((o,x,y,1.1))
camera(K,N,sm=.35,shutter=.5)
def by_cam(M_):
    def g(t):c_=rail(t,K);o=rail(t,M_);return np.array([c_[0]+o[0],c_[1]+o[1],c_[2]+o[2]])
    return g
O1=[(0.,-1.6,-3.6,.9),(1.2,-1.0,-1.1,.36),(1.75,-.62,.55,.10),(2.3,-.30,1.75,.16),(3.0,.05,3.3,.50),(3.8,.4,7.,1.3),(5.,-.4,15.,3.2)];O2=[(0.,1.9,-4.6,1.2),(1.65,1.05,-1.0,.45),(2.2,.66,.65,.26),(2.75,.50,2.0,.42),(3.4,.75,4.0,.95),(4.2,1.5,8.,2.0),(5.4,1.0,17.,4.)]
Oriole(1.).bake(by_cam(O1),N,4.7,0.);Oriole(.96).bake(by_cam(O2),N,5.1,.4)
# the third comes from behind, close under the lens; its wings fill the picture, and there the shot ends: it flies on in c06e.py
O3=[(0.,.5,-6.,-.6),(3.2,.42,-1.9,-.42),(4.0,.18,-.42,-.17),(4.24,.05,-.02,-.095),(4.33,.014,.036,-.018),(4.41,.004,.047,.011),(4.50,.003,.088,.010),(4.66,.0,.36,.02),(5.23,-.05,1.7,.06),(6.2,-.2,5.,.0)]
Oriole(1.05).bake(by_cam(O3),N,5.6,.15)
def setup(f):
    t=f/24;flow(lk,t,(.04,.16));DN.at(t,(.5,.2,-.06))
    for o,x,y,k in SW:
        g=.075*math.sin(t*1.9-x*.55-y*.35)+.030*math.sin(t*4.1*k+x*2.);o.rotation_euler[0]=g*.5*k;o.rotation_euler[1]=(.05+g)*k
run(setup,expo=-.15,glare=.45,bounces=4,look='AgX - Medium High Contrast')
