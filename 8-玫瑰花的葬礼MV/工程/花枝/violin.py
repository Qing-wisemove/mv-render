"""Red is the violin, blue is the bow. Every surface is a rank of ordinary petals.
Local frame: x across, y along the neck, z towards the listener. Body length 1."""
from wind import *
from flora import face,unit
L=1.42
_Y=np.array([0,.012,.04,.10,.18,.27,.33,.352,.40,.50,.60,.648,.67,.74,.81,.90,.96,.988,1.])
_W=np.array([0,.095,.185,.258,.284,.262,.222,.236,.168,.150,.168,.208,.196,.216,.224,.190,.118,.058,0])
def width(y):return np.interp(y,_Y,_W)
def arch(x,y):
    w=np.maximum(width(y),1.e-4);return .056*np.sqrt(np.clip(1.-(x/w)**2,0,1))*np.sin(pi*np.clip(y,0,1))**.45
RIB=.052
CONTACT=.485          # where the hair meets the strings
def board(y):return .098-.040*(y-.57)/.85
def stringz(y):return np.where(y<.40,np.interp(y,[.29,.40],[.150,.176]),np.interp(y,[.40,1.42],[.176,.082]))+RIB*.0
def long_(w,wrap=0.):return -(61.+64*np.round(np.clip(w,0,1)*63)+4096*np.round(wrap*1024))
@lru_cache(None)
def body():
    """rows: x y z, normal, lip direction, size, hue, brightness, gilt, shape code. Few, long, flowing petals."""
    out=[];rng=np.random.default_rng(12)
    def add(p,n,t,size,hue,bright,gilt=.1,code=None):
        p=np.atleast_2d(p);k=len(p);q=np.empty((k,14))
        q[:,:3]=p;q[:,3:6]=unit(np.broadcast_to(n,(k,3)));q[:,6:9]=np.broadcast_to(t,(k,3));q[:,9]=size;q[:,10]=hue;q[:,11]=bright;q[:,12]=gilt;q[:,13]=long_(.4) if code is None else code;out.append(q)
    # petals which settle on the plate and become its varnish
    P=[]
    for r,y in enumerate(np.arange(.03,.98,.036)):
        w=width(y)-.012;m=max(2,int(round(2*w/.040))+(r%2));P.append(np.stack([np.linspace(-w,w,m),np.full(m,y)],1))
    P=np.concatenate(P);x,y=(P+rng.uniform(-.010,.010,P.shape)).T
    add(np.stack([x,y,RIB+.014+arch(x,y)],1),(0,0,1),np.stack([x*2.6,(y-.5)*1.25+.02,0*x],1),.036,1.,.9,.10,0.)
    # neck and fingerboard: long dark petals, laid like the scales of a bud
    for k,y in enumerate(np.arange(.60,1.43,.058)):
        w=.034-.012*(y-.57)/.85
        for sd in (-1,1):add((sd*w*.45,y,board(y)-.004+.0012*(k%2)),(sd*.35,0,1),(sd*.05,1,.02),.060,1.,.13,.10,long_(w*.92/.060))
        if y>.97:add((0,y,board(y)-.034),(0,0,-1),(0,1,0),.060,1.,.34,.10,long_(.46))
    # tailpiece: three slender petals gathered to a point
    for sd,yy,l in ():add((sd*.016,yy,.128+.006*(sd==0)),(sd*.25,0,1),(sd*.10,1,0),l,1.,.20,.25,long_(.26))
    g=np.concatenate(out);g.flags.writeable=False;return g
@lru_cache(None)
def lines():
    """Fine gold drawing: outline, sound holes, bridge. Local polylines with width and strength."""
    u=np.linspace(0,1,150);y=.5-.5*np.cos(pi*u);w=width(y);k=np.ones(7)/7;w=np.convolve(np.pad(w,3,'edge'),k,'valid')
    out=[(np.stack([sd*(w+.006),y,0*y+RIB+.010],1),.0085,1.15) for sd in (-1,1)]
    v=np.linspace(-1,1,70)
    for sd in (-1,1):
        x=sd*(.112-.030*np.sin(v*pi*.5));yy=.405+.105*v
        c=.016*S(.80,1.,abs(v));x=x+sd*np.sign(v)*c*1.5;yy=yy-np.sign(v)*c*1.1
        out.append((np.stack([x,yy,RIB+arch(x,yy)+.066],1),.0100,1.25))
    v=np.linspace(-1,1,40);out.append((np.stack([.046*v,.40+0*v,.176-.020*v*v],1),.0110,1.2))
    for sd in (-1,1):out.append((np.stack([sd*(.046+.012*np.linspace(0,1,16)),.40+0*np.linspace(0,1,16),np.linspace(.138,.112,16)],1),.0090,1.))
    return out
@lru_cache(None)
def stick():
    """A slim rose stem, wrapped by long petals. x runs from the bloom to the tip."""
    n=44;x=(np.arange(n)+.5)/n;a=np.arange(n)*2.39996
    h=.013+.020*np.sin(2.2*pi*x)*(1-x)*x*2.-.006*np.sin(pi*x);r=.0088-.0038*x
    p=np.stack([x*1.18,h+r*np.cos(a),r*np.sin(a)],1)
    return p,np.stack([0*a,np.cos(a),np.sin(a)],1)
STICK=long_(.20,.115)
def plates(s,M,O,reveal):
    if reveal<=.001:return
    ax=M@V(0,0,1);up=M@V(0,1,0);g=np.zeros((3,12),'f4')
    g[:,:3]=O+L*(M@V(0,-.62,0));g[:,3]=L
    az,el,ro=face(np.tile(ax,(3,1)),np.tile(up,(3,1)))
    g[:,4],g[:,5],g[:,6]=az,el,ro;g[:,7]=1.;g[:,8]=.5;g[:,9]=(.42,.8,.8);g[:,10]=(-60.,-59.,-58.);g[:,11]=3.+min(.9995,reveal)
    s.groups[0].append(g)
@lru_cache(None)
def blooms():
    """Roses packed inside the outline: large ones first, small ones in the gaps. x, y, radius, tone, key."""
    rng=np.random.default_rng(5);u=np.linspace(0,1,400);yy=.5-.5*np.cos(pi*u);E=np.concatenate([np.stack([sd*width(yy),yy],1) for sd in (-1,1)])
    got=[]
    for r,tries in ((.098,500),(.080,900),(.064,1400),(.050,2000),(.038,2600),(.028,3200)):
        y=rng.uniform(.03,.97,tries);x=rng.uniform(-1,1,tries)*width(y)
        for p in np.stack([x,y],1):
            if r>.066 and abs(p[0])<.05 and p[1]>.30:continue
            if np.hypot(*(E-p).T).min()<r*.93:continue
            if any(np.hypot(p[0]-q[0],p[1]-q[1])<.86*(r+q[2]) for q in got):continue
            got.append((*p,r,rng.uniform(.72,1.12),int(rng.integers(20,90))))
    return got
def garden(s,M,O,grow,note,age,turn_,life=None,lean=None):
    """The belly of the violin is a bed of roses. Each note opens them outward from the bow."""
    e=.004
    for i,(x,y,r,tone,key) in enumerate(blooms()):
        d=np.hypot(x,y-CONTACT);k=float(S(.55*d,.45+.55*d,grow))
        if k<=.01:continue
        z=RIB+.062*(1-(x/max(width(y),1e-3))**2)*np.sin(pi*y)**.55
        n=unit(np.array([x*1.1,(y-.5)*.35,1.]))[0]
        wave=float(np.exp(-((age-.10-d*.62)/.16)**2))*note
        p=np.array([x,y,z])-n*r*.40
        q=1. if life is None else float(life(d));nw=M@n if lean is None else unit(M@n+lean)[0]
        s.rose(O+L*(M@(p-V(0,.62,0))),1,r*1.13*L*k*(1+.05*wave)*(.62+.38*q),nw,turn=i*1.7+turn_,key=key,n=26+int(r*900),openness=min(1.,.62+.20*tone*.5+.38*wave)*q,bright=tone*(1.16+.45*wave)*(.08+.92*q))
def turn(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=cos(yaw),sin(yaw),cos(pitch),sin(pitch),cos(roll),sin(roll)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
def put(s,P,N,T,size,hue,bright,gilt,key,code=None):
    n=len(P);az,el,ro=face(N,T);(a,b,*_),_r=seeds(n,key)
    g=np.empty((n,12),'f4');g[:,:3]=P;g[:,3]=size;g[:,4]=az;g[:,5]=el;g[:,6]=ro;g[:,7]=hue;g[:,8]=a;g[:,9]=bright;g[:,10]=.9+.3*b;g[:,11]=gilt
    if code is not None:
        code=np.broadcast_to(code,(n,));k=code<0;g[k,10]=code[k];g[k,11]=3.
    s.groups[0].append(g);return g
