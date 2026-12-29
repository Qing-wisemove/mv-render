"""A drum kit grown out of roses: bass drum, snare, two toms, hi-hat, crash and ride. Local frame in metres of the stage (2.5 to 1): floor y=0, the player sits behind it (-z) and faces +z."""
from wind import V, S, mix, tau, pi, sin, cos, seeds, np, lru_cache
from piano2 import Surface, X, Y, Z
import flora
def n_(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
# name: centre of the struck face, radius, normal, depth of the shell
DRUMS=dict(kick=(V(0.,.74,.52),.70,V(0.,0.,1.),.92),snare=(V(.44,1.52,-.92),.42,n_((-.05,1.,-.10)),.34),tom=(V(-.27,1.98,-.12),.34,n_((-.06,1.,-.36)),.40),floor=(V(-1.14,1.42,-.92),.50,n_((.06,1.,-.08)),.66))
PLATES=dict(hat=(V(1.26,1.92,-.80),.42,n_((-.02,1.,-.05))),crash=(V(.50,2.80,.16),.54,n_((-.10,1.,-.34))),ride=(V(-1.26,2.36,-.22),.60,n_((.16,1.,-.26))))
def axes(n):
    a=n_(np.cross(n,X if abs(n[1])>.8 else Y));return a,np.cross(n,a)
def ring(c,n,r,m=33):
    a,b=axes(n);t=np.linspace(0,tau,m);return c+r*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*b)
@lru_cache(None)
def body():
    b=Surface();names=[]
    for k,(name,(c,r,n,d)) in enumerate(DRUMS.items()):
        a,e=axes(n);b.tag=10*k
        for h,w in ((0.,.026),(d,.022)):b.border(ring(c-n*h,n,r*1.03),w*(1.2 if name=='kick' else 1.),n)
        m=max(9,int(round(r*tau/.185)));rows=max(2,int(round(d/.19)))
        for i in range(rows):
            for j in range(m):
                t=tau*(j+.5*(i%2))/m;u=cos(t)*a+sin(t)*e;b.rose(c-n*(d*(i+.5)/rows)+u*(r-.02),min(.125,.62*d/rows+.02),u,15)
        for j in range(8 if r>.5 else 6):
            t=tau*(j+.25)/(8 if r>.5 else 6);u=cos(t)*a+sin(t)*e;b.wire([c-n*.03+u*r*1.10,c-n*(d-.03)+u*r*1.10],.010,.9)
        b.tag=10*k+1
        if name=='kick':                                                      # the front of the bass drum is one great rose
            b.rose(c+n*.02,r*.90,n,44,.80)
        else:
            for t in np.arange(20)*tau/20:
                u=cos(t)*a+sin(t)*e;b.add(c+.45*r*u+n*.004,r*.57,n+.05*u,u,2.,.60+.04*cos(3*t),.035,.08)
    for k,(name,(c,r,n)) in enumerate(PLATES.items()):
        a,e=axes(n)
        for dy in ((0.,-.045) if name=='hat' else (0.,)):
            b.tag=50+10*k+(1 if dy else 0)
            for q,(rr,sz,m_) in enumerate(((.70,.30,30),(.44,.30,20),(.18,.26,10))):       # three close rings of small petals: round, not ragged
                for t in np.arange(m_)*tau/m_+q*.2:
                    u=cos(t)*a+sin(t)*e;b.add(c+n*(dy+.010*q)+u*r*rr,r*sz,n+.05*u,u,8.,.36+.05*cos(2*t),.012,.5)
            b.rose(c+n*(dy+.05),.075,n,15)
            b.wire(ring(c+n*(dy+.004),n,r*.99),.013,1.2);b.wire(ring(c+n*(dy+.010),n,r*.62),.005,.6)
        b.tag=50+10*k+5;f=V(c[0]*1.02,.02,c[2]+.05);b.rod(f,c-n*.05,.016,4.,.6,5)
        for t in (0.3,2.4,4.5):b.rod(f+V(0,.30,0),f+V(.30*cos(t),0.,.30*sin(t)),.012,4.,.5,3)
    b.tag=90
    for s_ in (-1,1):b.rod(V(s_*.60,.52,.34),V(s_*.84,.0,.50),.020,4.,.6,4)
    c,r,n,d=DRUMS['snare'];b.rod(c-n*d,V(c[0],.05,c[2]),.018,4.,.6,4);c,r,n,d=DRUMS['tom'];b.rod(c-n*d*.9,V(-.05,1.42,.02),.020,4.,.6,4)
    for t in (0.6,2.7,4.8):
        c,r,n,d=DRUMS['floor'];b.rod(c-n*.1+V(cos(t),0,sin(t))*(r+.03),V(c[0]+cos(t)*(r+.05),0.,c[2]+sin(t)*(r+.05)),.016,4.,.6,3)
    return b.bake()
def play(ages):
    """ages: seconds since the last stroke of each voice. Returns rows and wires, skins giving way and plates swinging."""
    g,tag,lines=body();g=g.copy();flash={}
    for k,(name,(c,r,n,d)) in enumerate(DRUMS.items()):
        a=ages.get(name,9.);f=float(np.exp(-a/.10)) if a>=0 else 0.;flash[name]=f;m=tag==10*k+1;g[m,:3]-=n*(.030*f*np.cos(70*min(a,1.)));g[m,9]*=1+.55*f
    swing={}
    for k,(name,(c,r,n)) in enumerate(PLATES.items()):
        a=ages.get(name,9.);f=float(np.exp(-a/(.55 if name!='hat' else .12))) if a>=0 else 0.;flash[name]=f;m=(tag>=50+10*k)&(tag<55+10*k);ax,e=axes(n);w=(.16 if name!='hat' else .03)*f*np.sin(11.*a);d=g[m,:3]-c;g[m,:3]=c+d+np.outer((d@e)*w,n);g[m,5]+=w*.6;g[m,9]*=1+.8*f;swing[50+10*k]=(c,e,n,w,f)
    out=[]
    for p,w,l,j in lines:
        q=swing.get(j-j%10) if j>=50 and j<90 and j%10<5 else None
        if q:d=p-q[0];p=p+np.outer((d@q[1])*q[3],q[2]);l=l*(1+1.4*q[4])
        out.append((p,w,l))
    return g,out
