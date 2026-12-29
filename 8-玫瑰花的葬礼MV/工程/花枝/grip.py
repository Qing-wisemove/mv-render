"""55.11 - 61.02   he holds it tighter and tighter, and it slips out below."""
from wind import *
import flood,overture
from flora import unit
HEART=V(0.,2.05,0.)
def scene(t):
    s=flood.night_(t,0.,.80,.35);del s.house;L=unit(V(-.55,.60,.35))[0];s.light=L;a=t<58.86;u=t-55.11;k=float(S(.1,3.5,u))**1.2;w=t-58.86
    shake=(.012*k*np.sin(47.*t)+.009*k*np.sin(71.*t+1.))*(1. if a else max(0.,1-3*w));C=HEART+V(shake,.6*shake,0)
    op=mix(.92,.10,k) if a else mix(.10,.55,S(.05,1.2,w));R=mix(.80,.66,k)*(1+.02*np.sin(8.6*t)*k)
    N=unit(V(.08,.30,.95))[0];s.rose(C,0,R,N,turn=.4+.35*k,key=81,n=340,openness=op,bright=.92+.25*k,hole=mix(.34,.10,k) if a else .12)
    if a:s.rose(C+N*(.10-.06*k)*R,1,R*mix(.40,.21,k),N,turn=.2-.5*k,key=63,n=120,openness=mix(.55,.10,k),bright=1.75+.55*float(np.sin(5.2*t)))      # what he is holding
    # what he can still gather flies in and is wound round it
    n=620;(aa,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,8200);q=(aa+.16*t)%1.;gather=k if a else 1-.55*float(S(0.,1.4,w));r=mix(2.1,.80,q**.6*(.35+.65*gather))+.12*X;th=tau*b+(4.8+3.2*k)*q+1.3*t
    y=mix(1.5*(2*c-1),.42*(2*c-1),q);P=C+np.stack([r*np.cos(th),y+.10*Y,r*np.sin(th)*.9],1);P[:,1]=np.maximum(P[:,1],.10)
    if not a:P=P+np.stack([.5*X,-.55*w*w*(.5+d)-.1*w,.5*Z],1)*float(S(0.,.8,w));P[:,1]=np.maximum(P[:,1],.06)
    G=P-C;keep=np.where((G[:,2]>.15)&(np.hypot(G[:,0],G[:,1])<.74),0.,1.)          # the heart of the flower stays in sight
    flood.cloud(s,flood.rows(P,0,.085*S(0.,.15,q)*(.6+.8*e)*keep,8201,.75),kids=7,size=.024,spread=1.7,thick=1.6,flutter=.02,lie=.2,full=.03,near=1.1,volume=.55)
    # the red: a light in the middle of the flower, then one petal falling
    if not a:
        y=C[1]-.60-.78*w**1.75;P1=V(.10*sin(2.6*w),max(.05,y),.40+.10*w)
        s.petals(P1[None],1,.155*float(S(0.,.12,w)),8210,rpy=(np.array([.5+1.3*w]),np.array([.35+.9*sin(2.2*w)]),np.array([.5+1.6*w])),bright=1.7,spread=0.,metal=.4,close=True)
        if y<.06:s.ring(P1[0],P1[2],w-1.44,1.)
    for q_ in range(3):
        v=np.linspace(0,1,140);rr=.84+.16*q_+.35*(1-k);s.trails.append((C+np.stack([rr*np.cos(tau*v+q_*2.1+1.7*t),.20*np.sin(2*tau*v+q_)*(1-.5*k),rr*np.sin(tau*v+q_*2.1+1.7*t)],1),0,.010,(.55*k if a else .55*max(0.,1-2.*w))))
    if a:overture.glide(s,t,55.11,58.86,((.9,2.25,5.4),(.6,2.20,4.3),(.15,2.15,3.45)),((0.,1.98,0.),(0.,2.03,0.)),(42.,40.))
    else:overture.glide(s,t,58.86,61.02,((.95,1.95,4.3),(.9,1.45,4.3),(.75,1.0,4.4)),((.02,1.72,.1),(.05,.62,.4)),(42.,42.))
    s.murk=(0.,1.,0.);return s
