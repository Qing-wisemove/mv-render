"""A broad brush across the picture. For every stroke: when the paint reaches a point, how wet it is, where the hairs leave it bare.
strokes = [(points in shares of the frame, width share, start s, length s, load 0..1)]   field(strokes,H,W) once; then at(t)"""
import numpy as np
try:
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter as G,zoom
    import scipy.ndimage as ndi
except ModuleNotFoundError:
    import offline_nd as ndi
    from offline_nd import cKDTree,gaussian_filter as G,zoom
from mo import fbm,ss
def curve(P,n=700):
    P=np.array(P,float);T=np.linspace(0,1,len(P));u=np.linspace(0,1,n);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);i=np.minimum((u*(len(P)-1)).astype(int),len(P)-2);f=(u*(len(P)-1)-i)[:,None];a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
TAU=np.linspace(0,1,2001)
class Brush:
    def __init__(s,strokes,H,W,seed=1,rec=None,unit=1.):
        """rec: the record made by 景/ji.py; unit: how many picture heights one height of this sheet is. With it nothing about the stroke is invented: width, splits, beginning and end are those of the brush seen above it"""
        s.H,s.W=H,W;s.q=1 if H<=720 else 2;h,w=H//s.q,W//s.q;y,x=np.mgrid[:h,:w].astype('f4');s.S=[];asp=W/H
        for i,(P,wd,t0,ln,load) in enumerate(strokes):
            c=curve(P,1600);c=c*[asp,1.];T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1);q=np.stack([(x/w*asp).ravel(),(y/h).ravel()],1);wob=fbm(h,w,120*h/540,seed+i,3)*.006;q[:,1]+=wob.ravel()*(rec is None);d,k=cKDTree(c).query(q,workers=2);v=((q-c[k])*N[k]).sum(1).reshape(h,w);u=(k/(len(c)-1)).reshape(h,w);al=((q-c[k])*T[k]).sum(1).reshape(h,w)
            r=np.random.default_rng(seed*7+i);nb=max(60,int(wd*h*.62));hairs=r.normal(0,1,nb);sm_=lambda w:(lambda k:(lambda z:z/z.std())(np.convolve(np.pad(r.normal(0,1,nb),4*w,'wrap'),k/k.sum(),'same')[4*w:-4*w]))(np.exp(-.5*(np.arange(-3*w,3*w+1)/w)**2));hr=(sm_(1)*.55+sm_(3)*.75+sm_(9)*.80)*1.05;vv=v/(wd/2);ix=np.clip((vv*.5+.5)*nb,0,nb-1);j=ix.astype(int);streak=hr[j]*(1-(ix-j))+hr[np.minimum(j+1,nb-1)]*(ix-j);al2=fbm(h,w,26*h/540,seed+40+i,3);grain=fbm(h,w,5*h/540,seed+60+i,3)
            press=.72+.28*ss(0,.10,u);edge=(press*(1+.012*al2)-np.abs(vv)+.030*streak*.4)*wd/2;endc=np.where((u>=.999)|(u<=.001),np.abs(al),0.);inside=ss(-.0012,.0045,edge-endc*1.0-np.where(endc>0,.02*np.abs(streak),0))
            wet=load-.72*u**1.15-.62*np.clip(np.abs(vv)/np.maximum(press,.1)-.62,0,1)**1.5;bare=.62*streak*.5+.10*al2+.09*grain;lag=.030*np.clip(np.abs(vv),0,1.3)**2+.010*streak*.5
            if rec is None:
                s.S.append(dict(T=(t0+ln*(np.interp(u,ez(TAU),TAU)+np.clip(lag,0,.2)-.075)).astype('f4'),IN=inside.astype('f4'),W=(wet-bare).astype('f4'),V=vv.astype('f4'),D=(.55*streak+.25*grain).astype('f4'),U=u.astype('f4'),path=c,t0=t0,ln=ln,wd=wd))
            else:
                s0,s1,vm,LEN_,_,_=rec[f'rng{i}'];arc=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]*unit;si=(arc[k].reshape(h,w)+al*0-s0)/(s1-s0)*(rec[f'gap{i}'].shape[0]-1);vi=(v*unit+vm)/(2*vm)*(rec[f'gap{i}'].shape[1]-1);far=(np.abs(v*unit)>vm)|((endc:=np.where((k==0)|(k==len(c)-1),1,0).reshape(h,w))>0)
                tc=rec[f'touched{i}'].astype('f4');fill_=lambda a:np.where(tc>0,a,0);wn=G(tc,(1.2,.9))+1e-4;sm=lambda a,q=(1.2,.9):G(fill_(a),q)/(G(tc,q)+1e-4);fst=np.where(tc>0,rec[f'first{i}'],0);fst=sm(fst,(2.,2.));gp=sm(ss(.045,.26,rec[f'gap{i}']),(3.,.8));tn=sm(rec[f'tone{i}'],(2.,.7));cov=ss(.35,.62,G(ndi.maximum_filter(tc,(5,3)),(1.1,.9)))
                S1=lambda a,o=1:np.where(far,0,ndi.map_coordinates(a,[si,vi],order=o,mode='constant',cval=0.)).astype('f4');IN=S1(cov);pr=np.clip((arc[k].reshape(h,w))/(LEN_*.76),0,1.1);ev=np.clip((np.abs(v)-wd*.36)/(wd*.14),0,1);dry=(.10+1.02*pr**1.15)*(1-.45*ev);lg=np.convolve(r.normal(0,1,4000),np.ones(3)/3,'same')
                q1=ndi.map_coordinates(ndi.gaussian_filter(r.normal(0,1,(260,260)).astype('f4'),(3.2,.55),mode='wrap')*3.0,[(si*.9)%259,(vi*.98)%259],order=1).astype('f4');s.S.append(dict(T=S1(fst),IN=IN,W=(.40-.92*S1(gp)*dry+.20*q1*(.35+pr)+.05*grain-.20*pr).astype('f4'),V=vv.astype('f4'),U=u.astype('f4'),D=(.42*S1(tn)+.18*grain+.55*(S1(gp)-.35)).astype('f4'),path=c,t0=t0,ln=ln,wd=wd))
        s.b1=fbm(h,w,60*h/540,seed+90,5);s.b2=fbm(h,w,8*h/540,seed+91,4)
    def at(s,t,soak=1.1,fill=None):
        """cover (0..1), age of the paint in s, pool: darker rim of wet paint, all at full size"""
        h,w=s.H//s.q,s.W//s.q;C=np.zeros((h,w),'f4');A=np.zeros((h,w),'f4');s.den=np.zeros((h,w),'f4')
        for q in s.S:
            a=t-q['T'];on=ss(0,.05,a);gain=.62*np.clip(a/soak,0,1)**.6;c=q['IN']*on*ss(-.10,.10,q['W']+gain-.02);A=np.maximum(A,np.where(c>.02,a,0));s.den=s.den*(1-c)+q['D']*c;C=1-(1-C)*(1-c)
        if fill:                                           # water carries the paint on into what is still bare
            f=np.clip((t-fill[0])/fill[1],0,1);near=G(C,h*.10*max(f,.02))
            C=np.maximum(C,ss(.52,.72,near*.55+f*1.15+.055*s.b1+.02*s.b2-.0)*(f>0));A=np.maximum(A,C*(t-fill[0])*1.9)
        up=lambda x:x if s.q==1 else zoom(x,2,order=1)[:s.H,:s.W];C=up(C);A=up(A);k=s.H/1080;rim=np.clip(C-G(C,5*k),0,1)*2.2;return C,A,np.clip(rim,0,1)
    def tip(s,t):
        """where the brush is: (x,y share of height, direction, width, pressed 0..1) or None"""
        for q in s.S:
            u=(t-q['t0'])/q['ln']
            if -.18<=u<=1.18:
                c=q['path'];z=ez(np.clip(u,0,1));f=z*(len(c)-1);i=int(min(f,len(c)-2));p=c[i]*(1-(f-i))+c[i+1]*(f-i);d=c[min(i+6,len(c)-1)]-c[max(i-6,0)];d=d/(np.linalg.norm(d)+1e-9);ex=max(-u,u-1,0)/.18;p=p+d*(.10*ex*(1 if u>1 else -1));return p[0],p[1],d,q['wd'],1-ex
        return None
def ez(u):u=np.clip(u,0,1);return u*u*(3-2*u)*.62+u*.38
