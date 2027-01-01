"""A rendered frame as an ink painting on silk: washes laid from light to dark, contour lines of uneven weight, colour let in afterwards.
ink(a) -> (line, wash) ; silk(H,W) ; paint(a, colour 0..1) -> picture. Nothing here moves by itself: the silk belongs to the picture."""
import numpy as np
try:from scipy.ndimage import gaussian_filter as G,zoom,map_coordinates as mc
except ModuleNotFoundError:from offline_nd import gaussian_filter as G,zoom,map_coordinates as mc
L_=np.array([.30,.55,.15],'f4')
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def fbm(H,W,s,seed,o=5,st=(1,1)):
    r=np.random.default_rng(seed);a=np.zeros((H,W),'f4')
    for i in range(o):
        n=(max(2,int(H/s/st[0]*2**i))+3,max(2,int(W/s/st[1]*2**i))+3);z=zoom(r.normal(0,1,n).astype('f4'),(H/(n[0]-3)*1.03,W/(n[1]-3)*1.03),order=1 if i>2 else 3)[:H,:W];a+=np.pad(z,((0,H-z.shape[0]),(0,W-z.shape[1])),'edge')*.55**i
    return a/a.std()
_S={}
def silk(H,W):
    if (H,W) not in _S:
        k=H/1080;y,x=np.mgrid[:H,:W].astype('f4');wv=np.sin(x*2.2/k+fbm(H,W,60*k,1,3)*.8)*.5+np.sin(y*2.2/k+fbm(H,W,60*k,2,3)*.8)*.5;th=fbm(H,W,3.*k,3,2,(1,40))+fbm(H,W,3.*k,4,2,(40,1));m=fbm(H,W,420*k,5,5);v=1+.006*wv+.0055*th+.028*m;c=np.array([.845,.795,.680],'f4')*v[...,None];d=np.hypot((x/W-.5)*1.9,(y/H-.5)*1.7);c*=(1-.16*ss(.62,1.25,d))[...,None];_S[H,W]=(np.clip(c,0,1),m,fbm(H,W,9*k,6,4),fbm(H,W,34*k,7,4))
    return _S[H,W]
def ink(a):
    """a: float rgb 0..1. line and wash, both 0..1"""
    H,W,_=a.shape;k=H/1080;_,m,f,g=silk(H,W);l=a@L_;l=np.clip(l,0,1);lo,hi=np.percentile(l[::6,::6],(1.5,97));l=np.clip((l-lo)/(hi-lo+1e-4),0,1)
    b1=G(l,1.1*k);b2=G(l,2.6*k);b3=G(l,7.*k);dg=np.clip((b2-b1)*1.0,0,1)/(b2*.55+.13);line=ss(.020,.115,dg);dg2=np.clip(b3-b2,0,1)/(b3*.6+.16);line=np.maximum(line,.55*ss(.06,.26,dg2));line*=np.clip(.86+.20*f,.35,1.1)
    t=G(l,1.6*k);w=np.clip(1-t,0,1)**1.55;step=lambda x,c,s:1/(1+np.exp(-(x-c)/s));q=.30*step(w+.022*g,.26,.030)+.30*step(w+.022*g,.50,.030)+.34*step(w+.022*f,.76,.030);wash=.55*q+.45*w;wash=wash*(1+.07*g+.05*f);return np.clip(line,0,1),np.clip(wash,0,1)
INK=np.array([.070,.080,.096],'f4')
def paint(a,col=0.,wash_k=1.,line_k=1.,blank=None):
    """col 0 = ink only, 1 = full colour; both may be maps. blank: map of silk never painted (the moon, her)"""
    H,W,_=a.shape;s,m,f,g=silk(H,W);li,wa=ink(a);e=lambda v:v[...,None] if isinstance(v,np.ndarray) and v.ndim==2 else v
    d=1-(1-np.clip(wa*.80*wash_k,0,.93))*(1-np.clip(li*.90*line_k,0,.95));p=s*(1-d[...,None])+INK*d[...,None]
    if blank is not None:p=p*(1-e(blank))+s*1.04*e(blank)
    tint=np.clip(a*1.0,0,1);lum=(a@L_)[...,None];pig=s*np.clip(tint/(lum+.10)*.62+.38,0,1.5)*np.clip(.30+.95*lum,0,1.12);q=e(np.clip(col,0,1)) if isinstance(col,np.ndarray) else np.clip(col,0,1);h1=ss(0,.55,q);h2=ss(.35,1.,q);half=pig*(1-.55*d[...,None])+INK*.55*d[...,None];return np.clip((p*(1-h1)+half*h1)*(1-h2)+a*h2,0,1)
def moonwash(H,W,cx,cy,R,k=1.):
    """烘云托月: the moon is not painted; a pale wash is laid round it and leaves it bare"""
    _,m,f,g=silk(H,W);y,x=np.mgrid[:H,:W].astype('f4');d=np.hypot(x-cx*W,y-cy*H)+1.1*g*H/1080;R=R*W;a=np.clip(.44*np.exp(-np.maximum(d-R,0)/(W*.085))+.13*np.exp(-np.maximum(d-R,0)/(W*.24)),0,1)*ss(R-1.2*H/1080,R+2.2*H/1080,d)*(1+.16*g+.10*m);return np.clip(a*k,0,.8)
MOON1=(.6805,.2335,.0375)
