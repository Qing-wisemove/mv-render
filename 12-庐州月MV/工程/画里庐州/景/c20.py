"""还是那枚光, 95.3-99.5 s. The same coin of moonlight on the same line of the same page. The light does not move: a roll of bare silk, let go, runs open across the desk and over the book, and the coin now lies on the silk."""
import os
D0_=os.path.dirname(os.path.abspath(__file__));exec(open(D0_+'/lib.py',encoding='utf-8').read());s2=open(D0_+'/c02.py',encoding='utf-8').read();s8=open(D0_+'/c08.py',encoding='utf-8').read().replace('m.mul(sl,.08)','m.mul(sl,.13)').replace('m.noise(300,','m.noise(130,')
I1_=s2.index('# ---- what else lies there');J1_=s2.index("B=Bag();ed=Bag();th_");K1_=s2.index('# ---- outside: a pear bough');Q1_=s2.index('# ---- the move')
exec(s2[s2.index('HX,HZ='):I1_]);BX0=BX;BX=BX+.50;BY0=BY;BY=BY+.03;exec(s2[I1_:J1_]);BX,BY=BX0,BY0;exec(s2[K1_:Q1_]);N=102;H=Vector((HX,0,HZ))
for _,_,L_,_ in FALLS:
    for q in L_:q[0].hide_render=True
for i,(o,t0,l) in enumerate(TP):turn(o,99.,l,0.,i)
for q in('HOLE','HOLE2'):V_(PAPER,q).default_value=.0165
for o,*_ in MO:o.hide_render=True
bo.hide_render=True
# ---- bare silk: 34 cm wide, open from its roller towards the book, held by a stone rule; the free edge still remembers the roll
here=d_=D0_;WX=.60;WY=WX*9/16;exec(s8[s8.index("m=M('silk')"):s8.index("HX,HY=WX*.9")].rstrip().rstrip(';'));HX,HZ=.045,1.36
TK=.00045;XL=HIT.x-.50;XE=HIT.x+.150;X0_=HIT.x-.20;R_END=.0125;BL=BX+PW_*.5+.035-PW_-.006
def ground(x):x=np.asarray(x,float);return DZ+.0016+.0195*ss(BL-.040,BL+.004,x)                    # the desk, then up on to the book
def radius(x):return np.sqrt(R_END**2+(XE+.10-x)*TK/np.pi*2.2)
NU,NV2=170,44;u_=np.linspace(0,1,NU);v_=np.linspace(-.17,.17,NV2);U,V=np.meshgrid(u_,v_,indexing='ij')
def sheet(xr):
    x=XL+U*(xr-XL);back=np.clip((xr-x)/.10,0,1);lift=.0011*np.sin(x*46+V*17)*np.sin(np.pi*np.clip(back,0,1)*.5)+.0008*np.sin(V*33+x*21)+.010*np.exp(-(x-XL)*70);return np.stack([x,BY-.005+V,ground(x)+.0022+lift*back],-1)
SO=gridmesh(sheet(X0_),SILK);RS=[];an=np.linspace(0,math.tau*4.2,200)
def roll(xr):
    R=radius(xr);sp=R-.0052*(1-an/an[-1]);return np.stack([np.stack([sp*np.cos(an+math.pi*1.5),0*an+BY-.005+q,sp*np.sin(an+math.pi*1.5)],1) for q in np.linspace(-.17,.17,12)],1)
RO=gridmesh(roll(X0_),SILK);rw=wood('rollw',(.030,.014,.010),(.12,.060,.036),1,16,.35,.4);yy=np.array([-.206,-.201,-.197,-.172,.172,.197,.201,.206])+BY-.005;B=Bag();B.tube(np.stack([0*yy,yy,0*yy],1),np.array([.0066,.0088,.0088,.0062,.0062,.0088,.0088,.0066]),24,True)
for sg in(-1,1):B.box((.0045,BY-.005+sg*.2062,0),(.0035,.0008,.0012))
RW=B.done(rw,True)
B=Bag();B.box((XL+.045,BY-.005,DZ+.0140),(.026,.255,.017),.018);bevel(B.done(plain('stone',(.030,.030,.027),(.092,.088,.078),24,.46,.3,.0006)),.004,4)
# ---- let go, it runs: first quickly, then slower and slower until friction holds it; it hesitates where it climbs the book
T0,TE=.85,3.05;TT_=np.linspace(0,4.4,881);vv_=np.where((TT_>T0)&(TT_<TE),np.clip((TT_-T0)/.16,0,1)*(1-(TT_-T0)/(TE-T0))**.85,0.);xx=np.concatenate([[0],np.cumsum((vv_[1:]+vv_[:-1])/2)]);xx/=xx[-1];xb=X0_+(XE-X0_)*xx;vv_=vv_*(1-.42*np.exp(-((xb-BL+.012)/.016)**2));xx=np.concatenate([[0],np.cumsum((vv_[1:]+vv_[:-1])/2)]);xx/=xx[-1];XT=X0_+(XE-X0_)*xx;TH_=np.concatenate([[0],np.cumsum(np.diff(XT)/radius(XT[1:]))])
wp.data.energy=3.6;wp.data.color=(.82,.88,.94);fill.data.energy=.7;moon.data.color=(.86,.92,1.)
K=[(-.1,HIT.x-.003,HIT.y-.014,TOP+.050, HIT.x,HIT.y,TOP, 45,.052,4.5),(.10,HIT.x-.004,HIT.y-.020,TOP+.066, HIT.x,HIT.y,TOP, 45,.068,4.4),(.62,HIT.x-.014,HIT.y-.100,TOP+.262, HIT.x+.001,HIT.y-.003,TOP, 40,.285,3.8),(1.4,HIT.x-.030,HIT.y-.135,TOP+.330, HIT.x-.022,HIT.y-.002,TOP, 37,.36,3.8),(4.4,HIT.x-.075,HIT.y-.205,TOP+.420, HIT.x-.055,HIT.y+.004,TOP, 34,.47,3.8)]
camera(K,N,sm=.30,shutter=.3);spot.data.energy=118.;bounce.data.energy=.10
def setup(f):
    t=f/24;xr=float(np.interp(t,TT_,XT));setco(SO,sheet(xr));setco(RO,roll(xr));c_=(xr,0,float(ground(xr))+.0030+float(radius(xr)));a=float(np.interp(t,TT_,TH_))
    for o in(RO,RW):o.location=c_
    RW.rotation_euler=(0,a,0);bounce.location=HIT+Vector((0,-.01,.05+.02*e(1.6,2.2,t)))
    for o in(TW,FL):o.rotation_euler=(.010*math.sin(t*1.3),.016*math.sin(t*1.05+.6)+.006*math.sin(t*2.7),.010*math.sin(t*.8))
run(setup,expo=1.25,glare=.18)
