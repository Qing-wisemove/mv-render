"""Everything joined into one unbroken picture, 15.62-67.17 s.  hecheng.py TAG WIDTH OUT.mp4 [frame ...]   (frames are counted from the start of the song)"""
import sys,os,subprocess,importlib.util,json,math
import numpy as np
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here)
sys.dont_write_bytecode=True
try:
    from scipy.ndimage import gaussian_filter as G,zoom,map_coordinates,maximum_filter
except ModuleNotFoundError:
    from offline_nd import gaussian_filter as G,zoom,map_coordinates,maximum_filter
from mo import *
from strokes import GREEN
from jiwei import lens_at
from pathlib import Path
_PROJECT=next(d for d in Path(here).parents if (d/'镜头.json').is_file())
UP=_PROJECT.as_posix()
ASSETS=_PROJECT/'素材'
SONGF=(ASSETS/'song.mp3').as_posix()
TAG,W=sys.argv[1],int(sys.argv[2])
H=W*9//16
OUT=sys.argv[3]
TMP=f'{here}/_work/{Path(TAG).name}{W}'
J=json.loads((_PROJECT/'镜头.json').read_text(encoding='utf-8-sig'))
J['s01h']=[374/24,104]
J['bimao']=[35.05,52]
J.update(c03=[27.0666,144],c12=[62.2,128])

def mod(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
Z=mod('zimu',here+'/zimu.py');Z.LRC=Path(SONGF).with_suffix('.lrc').as_posix();Z.KAI=(ASSETS/'chill_lc.otf').as_posix();Z.CUES=[];Z.SONG0=0.;Z.SONG=Z.song() if Path(Z.LRC).is_file() else []
_F={}
def frame(k,t,a4=False):
    """picture of shot k at song time t, held at its ends"""
    t0,n=J[k];f=min(max(int(round((t-t0)*24)),0),n-1);p=f'{TMP}/{k}/f{f:04d}.'+('png' if a4 else 'jpg')
    if p not in _F:
        if len(_F)>6:_F.clear()
        im=Image.open(p).convert('RGBA' if a4 else 'RGB');im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS);_F[p]=np.asarray(im,'f4')/255
    return _F[p]
def e(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
_C={}
def once(k,fn):
    if k not in _C:_C[k]=fn()
    return _C[k]
yx=lambda:once('yx',lambda:np.mgrid[:H,:W].astype('f4'));nz=lambda s,seed,st=(1,1):once(('n',s,seed,st),lambda:fbm(H,W,s*H/720,seed,5,st))
png=lambda n:once(n,lambda:np.asarray(Image.open(UP+'/景/'+n).convert('RGB').resize((W,H),Image.LANCZOS),'f4')/255);gry=lambda n:once('g'+n,lambda:np.asarray(Image.open(UP+'/景/'+n).convert('L').resize((W,H),Image.LANCZOS),'f4')/255)
def lerp(a,b,m):m=m[...,None] if isinstance(m,np.ndarray) else m;return a*(1-m)+b*m
def soak(m,k=1.):
    """a wet front: the darker line where a wash stops"""
    return np.clip(m*(1-m)*4,0,1)**2*k
SK=lambda:silk(H,W)[0]
# --------------------------------------------------------------- the four looks of the grade: melancholy, clean, nothing smeared
def grade(a,t,amt=1.):
    l=a@L_;gl=G(np.clip(l-.62,0,1)*1.6,H*.018);a=1-(1-np.clip(a,0,1))*(1-np.clip(gl[...,None]*np.array([.17,.155,.135]),0,.5)*amt);l=(a@L_)[...,None];a=l+(a-l)*(1-.10*amt);a=a+np.array([.016,.026,.034])*((1-l)**3)*amt
    y,x=yx();v=1-.17*amt*np.clip((np.hypot((x/W-.5)*1.85,(y/H-.5)*1.70)-.52)/.8,0,1)**1.7;r=np.random.default_rng(int(t*24)*7+1);g=r.normal(0,1,(H//2+1,W//2+1)).astype('f4');g=zoom(g,2,order=1)[:H,:W];return np.clip(a*v[...,None]+g[...,None]*.0065*(1-.6*l),0,1)
MX,MY,MR=MOON1
KC=[(0.,3.95,-12.3,3.62,1.4,15.,3.78,28),(1.0,3.95,-12.3,3.62,1.4,15.,3.78,28)]
def TA(t):
    """she is bare silk, but she stands on the bridge: her shape follows it when the lens rises (measured on the pictures themselves)"""
    y,x=yx();dx,dy,k=SH.get(int(round((t-17.6)*24)),(0.,0.,1.));cx,cy=CXY[0]*W,CXY[1]*H;return np.stack([(y-cy-dy*H)/k+cy,(x-cx-dx*W)/k+cx])
SH={int(k):v for k,v in json.load(open(here+'/genzong.json',encoding='utf8')).items()};CXY=(.5357,.502)
def living(t):
    """the painted bridge: ink, then colour coming out of the moon; she stays bare silk"""
    a=frame('c01c',t);y,x=yx();still=t<=18.62;q=np.hypot((x/W-MX)*1.78,(y/H-MY))
    if t<18.75:
        w=e(17.75,18.75,t);c=np.clip((w*2.9-q-.10*nz(120,31)-.05*nz(26,32))/.55,0,1);base=paint(a,c,blank=None);mw=moonwash(H,W,*MOON1)*(1-ss(.2,.9,c));base=lerp(base,np.broadcast_to(INK,base.shape),mw);return lerp(base,HERS(c),HM(t)*(1-.10*c))
    return lerp(a,HERS(1.),HM(t)*.90)
def HM(t):return G(map_coordinates(gry('ta.png'),TA(t),order=1),.45*H/720)
def HERS(c):
    """bare silk; in the living picture it holds the moonlight"""
    c=c[...,None] if isinstance(c,np.ndarray) else c;return SK()*1.02*(1-c)+(SK()*np.array([.42,.44,.43],'f4')+np.array([.205,.255,.265],'f4'))*c
CX0,CY0,CW,CH=-1.0,-.9,3.78,2.4                                 # the whole sheet of silk on the table, in picture heights; the picture itself lies inside it
def sheet():
    from bi import Brush
    h,w=int(CH*H),int(CW*H);return Brush([([((x*16/9-CX0)/CW,(y-CY0)/CH) for x,y in P_],wd/CH,t0,ln,ld) for P_,wd,t0,ln,ld in GREEN],h//8*8,w//8*8,3,rec=np.load(here+'/maoji.npz'),unit=CH)
def laid(s_,b):
    """the sheet at s_ seconds after the first touch: silk, wet malachite, and the living spring coming up through it (b fills the picture's own place)"""
    B=once('sheet',sheet);C,A,rim=B.at(s_,fill=(1.62,.95));h,w=B.H,B.W;den=B.den if B.q==1 else zoom(B.den,2,order=1)[:h,:w];sk=silk(h,w)[0];x0,y0=int(-CX0*H),int(-CY0*H);n1=once('sn1',lambda:fbm(h,w,130*H/720,45,4));n2=once('sn2',lambda:fbm(h,w,30*H/720,46,3));B2=np.pad(b,((y0,h-y0-H),(x0,w-x0-W),(0,0)),'reflect' if y0<H and x0<W else 'edge');lum=(B2@L_)[...,None];pig=sk*(np.array([.42,.57,.47],'f4')*(1-.17*np.clip(den,-1.2,1.6)[...,None])*(.72+.40*np.clip(lum,0,1.1)));q=ss(.28,1.30,A+.085*n1+.015*n2);p=lerp(pig,B2,q)*(1-.30*(rim*(1-q))[...,None]);return lerp(sk,p,C),x0,y0
def seen(X,s_):
    """the sheet as the lens sees it"""
    E,F,R_,U,l=[np.array(v) for v in lens_at(s_)];y,x=yx();a=(x/W-.5)*36/l;b=(.5-y/H)*36/l*H/W;D_=F[None,None]+a[...,None]*R_+b[...,None]*U;k=-E[2]/D_[...,2];u=(E[0]+k*D_[...,0]-CX0)*H;v=(-(E[1]+k*D_[...,1])-CY0)*H;o=np.stack([map_coordinates(X[...,i],[v,u],order=1,mode='reflect') for i in range(3)],-1);return o*(1-.10*np.clip((k-2.8)/1.2,-.5,1))[...,None]
# ------------------------------------------------ one optical plane, 24 fps
# Coordinates in the two measured homographies are pixel centres at 640x360.
# Reconstruct in output resolution, with a single resample for track + dolly.
_UNIT=np.eye(3)
_Y709=np.array([.2126,.7152,.0722],'f')
def _luma(a):
    return a@_Y709

def _blur(a,s):
    if s<.25:return a
    if a.ndim==2:return G(a,s)
    return G(a,(s,s,0))

def _sample(a,x,y):
    # Coordinates normalized to frame size, measured to pixel centres.
    h,w=a.shape[:2]
    xx=np.clip(x*w-.5,0,w-1); yy=np.clip(y*h-.5,0,h-1)
    i=yy.astype(np.int32);j=xx.astype(np.int32)
    v=(yy-i.astype('f'));u=(xx-j.astype('f'))
    if a.ndim>2:v=v[...,None];u=u[...,None]
    k=np.minimum(i+1,h-1);l=np.minimum(j+1,w-1)
    return (a[i,j]*(1-u)+a[i,l]*u)*(1-v)+(a[k,j]*(1-u)+a[k,l]*u)*v

def _grid():
    return once('_centre',lambda:((np.arange(W,dtype='f')[None,:]+.5)/W,
                                  (np.arange(H,dtype='f')[:,None]+.5)/H))

def _crop(z,px=.5,py=.5,ox=.5,oy=.5,zy=None):
    # Source point (px,py) lands at screen point (ox,oy).
    sx=1./z;sy=1./(z if zy is None else zy)
    return np.array([[sx,0,640*(px-sx*ox)],[0,sy,360*(py-sy*oy)],[0,0,1.]])

def _project(im,inv,quick=False):
    s=np.diag([W/640,H/360,1.])
    m=s@inv@np.linalg.inv(s)
    params=tuple((m/m[2,2]).ravel()[:8])
    kind=Image.Resampling.BILINEAR if quick else Image.Resampling.BICUBIC
    # Extrapolate within the guard strip, never pull a black line into frame.
    bounds=np.array([[.5,.5,1],[W-.5,.5,1],[.5,H-.5,1],[W-.5,H-.5,1.]])@m.T
    u,v=(bounds[:,:2]/bounds[:,2:]).T
    pad=int(np.ceil(max(0,-min(u),-min(v),max(u)-W,max(v)-H)))
    if pad:
        pad+=2
        im=np.pad(im,((pad,pad),(pad,pad),(0,0)),mode='edge')
        m[:2]+=pad*m[2]
        params=tuple((m/m[2,2]).ravel()[:8])
    if quick:
        a=Image.fromarray(np.uint8(np.clip(im*255+.5,0,255)))
        return np.asarray(a.transform((W,H),Image.Transform.PERSPECTIVE,params,kind),'f')/255
    def ch(c):
        return np.asarray(Image.fromarray(im[...,c].astype('f',copy=False)).transform(
            (W,H),Image.Transform.PERSPECTIVE,params,kind))
    return np.stack([ch(i) for i in range(3)],-1)

def _travel(im,f,path,shutter=.46,cap=9):
    """Integrate one moving camera over a fraction of the frame. No adjacent plate mixing."""
    lo=path(f-shutter*.5);hi=path(f+shutter*.5)
    q=np.array([[0,0,1],[640,0,1],[0,360,1],[640,360,1]])
    travel=float(np.max(np.abs(q@(hi-lo).T)))/max(.1,lo[0,0])*W/640
    if travel<1.25:return _project(im,path(f))
    n=min(cap,max(3,int(travel*.7)+1))|1
    # Midpoint quadrature on a 160–180 degree shutter.
    out=np.zeros_like(im,dtype='f')
    for u in (np.arange(n)+.5)/n-.5:
        out+=_project(im,path(f+shutter*float(u)),quick=True)
    return out/n

def _perspective(keys,f):
    t=np.clip(f,keys[0][0],keys[-1][0])
    for (a,m),(b,n) in zip(keys,keys[1:]):
        if t<=b:
            r=np.array(m)+(np.array(n)-m)*float((t-a)/(b-a))
            h=np.r_[r,1].reshape(3,3)
            off=np.eye(3);off[:2,2]=.5
            return off@h@np.linalg.inv(off)

def _surface(a,b,w,second,r):
    """Use one contour field. Only diffuse illumination and colour are shared."""
    diff=_blur(b-a,H*r)
    return b-diff*(1.-w) if second else a+diff*w

def _level(a,target):
    # A single exposure for each frame. Leave the white and black points stable
    # when there is headroom. Never feed the result into the following frame.
    a=np.clip(a,0,1).astype('f',copy=False)
    y=_luma(a);avg=float(y.mean());goal=float(np.clip(target/255.,.001,.998))
    if abs(goal-avg)<.00015:return a
    if goal<avg:return a*(goal/max(avg,1e-6))
    d=goal-avg
    head=1.-a
    w=np.minimum(.999,.07+y*2.25)
    den=float(((1-y)*w).mean())
    if den>0:
        gain=min(1.,d/den)
        a=a+head*(w*gain)[...,None]
        d-=den*gain
    if d>.00001:a=a+(1.-a)*(d/max(1-goal+d,1e-6))
    return a

def _meter(k,f,am=1.):
    def read():
        t=f/24
        p=grade(frame(k,t),t,am)
        return float(_luma(legible(p,t)).mean()*255)
    return once(('meter',k,f,am),read)

def _curve(f,points,half=1.6):
    # Rounded piecewise-linear ramps. Endpoint samples are actual exposures.
    times=np.array([v[0] for v in points],float)
    values=np.array([v[1] for v in points],float)
    if f<=times[0]:return float(values[0])
    if f>=times[-1]:return float(values[-1])
    # When a replacement take changes the level, keep both actual endpoints.
    # Constrain every interior key to what remains reachable from BOTH ends.
    if np.any(np.abs(np.diff(values))>5.10*np.diff(times)):
        rate=max(5.10,abs(values[-1]-values[0])/(times[-1]-times[0]))
        for j in range(1,len(values)-1):
            left=rate*(times[j]-times[j-1])
            right=rate*(times[-1]-times[j])
            values[j]=np.clip(values[j],max(values[j-1]-left,values[-1]-right),
                              min(values[j-1]+left,values[-1]+right))
    a=float(np.interp(f,times,values))
    for j in range(1,len(times)-1):
        q=abs(f-times[j]);r=min(half,.5*(times[j+1]-times[j]),.5*(times[j]-times[j-1]))
        if q<r:
            d=(values[j+1]-values[j])/(times[j+1]-times[j])-(values[j]-values[j-1])/(times[j]-times[j-1])
            a+=.25*d*(r-q)**2/r
    return a

# Registered at the page grain and the strokes on BOTH leaves. Rows from
# normalized patches, with a robust perspective fit, in 640-pixel units.
_PAGE_KEYS=[
    (648,[1.0036054195, -0.0079334436, 5.3246304615, 0.0072389419, 1.000437615, -8.5536315381, -7.2677e-06, -7.0563e-06]),
    (650,[1.0007807852, -0.0073245105, 6.2543396352, 0.0074070906, 0.9988658267, -8.1814212838, -9.5448e-06, -2.6534e-06]),
    (652,[0.9974519015, -0.0075113208, 7.6313556351, 0.0074502931, 0.9949287988, -7.8786484871, -9.6488e-06, -3.8095e-06]),
    (654,[0.9972379545, -0.0052206677, 7.9185329051, 0.007487285, 0.9950092124, -7.9277129248, -8.4386e-06, 7.99e-07]),
    (656,[0.996656944, -0.0021726428, 7.2541604702, 0.0062184385, 0.9939802273, -6.3872728091, -7.872e-06, 3.8291e-06]),
    (658,[0.995237592, -0.0013293225, 5.4328756938, 0.0039627154, 0.9888023766, -1.4681837597, -3.6036e-06, -6.4336e-06]),
    (660,[1.0001316661, 0.0030536642, 0.2768364555, 0.0004457359, 0.9890327622, 6.1978094597, 6.9744e-06, -1.24811e-05])]
def daybook(t):
    f=t*24
    # Slip under the foot of the lamp as daylight is lost. The black base
    # is outside the gate on the cut. It enters from above as we retreat.
    def path(g):
        u=e(634,654,g)*(1-e(654,674,g))
        z=1.+.52*u
        return _crop(z,.5-(.084-.04*e(644,664,g))*u,.5+.149*u)
    w=e(646,660,f)
    if f<646:return _travel(frame('c02',t),f,path)
    if f>=660:return _travel(frame('c03',t),f,path)
    R=_perspective(_PAGE_KEYS,f)
    # Both samples use the same projected ink. Only one supplies fine lines.
    K=_UNIT+(R-_UNIT)*e(644,663,f)
    A=np.linalg.inv(K)@path(f)
    a=_project(frame('c02',t),A)
    b=_project(frame('c03',t),R@A)
    x,y=_grid()
    u=np.hypot((x-.415)*1.78,y-.36)
    light=ss(645.5,658.5,f-2.*u)
    # At the unprinted edge, let the lamp fall across the desk seam in
    # step with the page. It should not go out on a single exposure.
    margin=ss(.195,.124,x-.167*(.76-y))*ss(.55,.80,y)
    substrate=_surface(a,b,light[...,None],f>=654,.007)
    return lerp(substrate,lerp(a,b,light),margin)

def _caption_masks(s):
    # Same baseline, spacing, pigment and face as 字幕.py. Cache the glyph,
    # never the underlying picture. A narrow penumbra follows the stroke.
    from PIL import ImageDraw,ImageFont,ImageFilter
    px=int(H*.043);font=ImageFont.truetype(Z.KAI,px)
    h=px*4+6;top=int(.925*H)-px*2-3
    mask=Image.new('L',(W,h));d=ImageDraw.Draw(mask)
    gap=px*.12;ws=[d.textlength(c,font=font) if c!=' ' else px*.55 for c in s]
    x=(W-sum(ws)-gap*(len(s)-1))/2
    for c,width in zip(s,ws):
        d.text((x,H*.925-top),c,font=font,fill=255,anchor='ls')
        x+=width+gap
    m=np.asarray(mask,'f')/255
    halo=np.asarray(mask.filter(ImageFilter.GaussianBlur(px*.55)),'f')/255
    soft=_blur(m,max(.60,px*.023))
    edge=1.-np.exp(-4.20*soft)
    return top,m[...,None],np.minimum(halo*2.8,1)[...,None],edge[...,None]

def under_edge(out,t):
    # Only the two complete cues which cross white porcelain / the lamp.
    selected=[(a,b,s) for a,b,s in Z.SONG if
              (a<=117.65<b or a<=209.9<b) and a-.12<t<b-.02]
    if not selected:return Z.under(out,t,W,H)
    out=out.copy()
    for a,b,s in Z.SONG:
        k=float(Z.e(a-.12,a+.30,t)*(1-Z.e(b-.30,b-.02,t)))
        if k<=0:continue
        top,m,h,edge=once(('caption',s),lambda:_caption_masks(s))
        n=min(len(m),H-top)
        c=out[top:top+n]
        dark=np.array([.05,.10,.13],'f')
        c+=(dark-c)*(.80*k*h[:n])
        if (a,b,s) in selected:
            c+=(np.array([.021,.046,.061],'f')-c)*(.66*k*edge[:n])
        c+=(np.array([.95,.96,.93],'f')-c)*(k*m[:n])
    return out

def join_exposure(p,f):
    if 1120<=f<=1154:
        a=_meter('c07',1120);b=_meter('c08',1154,.7)
        knots=[(1120,a),(1126,a+4),(1136,a-21),(1138,a-17),(1152,b-3),(1154,b)]
    elif 1477<=f<=1515:
        a=_meter('c11',1477);b=_meter('c12',1515)
        knots=[(1477,a),(1483,a+5),(1490,a+20),(1495,a+13),(1506,b+4),(1515,b)]
    elif 634<=f<=674:
        a=_meter('c02',634);b=_meter('c03',674)
        return _level(p,_curve(f,[(634,a),(647,a+12),(651,a+8),(663,b+3),(674,b)]))
    else:return p
    return _level(p,_curve(f,knots))


def _spot(im,region,lo=None,hi=None):
    # Radiance-weighted area and second moments. Reject remote lights by
    # restricting the search to the physical object in the current plate.
    x0,y0,x1,y1=region
    x,y=_grid()
    i,j=int(y0*H),int(x0*W)
    u,v=int(y1*H),int(x1*W)
    xx=x[:,j:v];yy=y[i:u]
    L=_luma(im[i:u,j:v])
    if lo is None:
        q,p=np.percentile(L,[30,99.65])
        lo=q+.48*(p-q);hi=max(lo+.015,q+.77*(p-q))
    mask=ss(lo,hi,L)
    n=float(mask.sum())
    if n<3:return (x0+x1)/2,(y0+y1)/2,.04,.04,.04
    cx=float((xx*mask).sum()/n);cy=float((yy*mask).sum()/n)
    rx=2*math.sqrt(float(((xx-cx)**2*mask).sum()/n))
    ry=2*math.sqrt(float(((yy-cy)**2*mask).sum()/n))*H/W
    return cx,cy,math.sqrt(n/math.pi)/W,rx,ry

def _defocus(p,s):
    # Fast wide PSF for the few frames immediately beside the lens.
    if s*H<.32:return p
    if s*H<=2.5:return _blur(p,s*H)
    from PIL import ImageFilter
    im=Image.fromarray(np.uint8(np.clip(p*255+.5,0,255)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(s*H)),'f')/255

def lattice(t):
    """Pass closely behind one upright. The brush waits until the back edge."""
    f=t*24
    if f<=1120:return frame('c07',t)
    if f>=1154:return frame('c08',t)
    x,y=_grid()
    def upright(g):
        # Follow the same upright as it advances across the lens.
        im=frame('c07',g/24)
        p=_luma(im[int(.23*H):int(.56*H)]).mean(0)
        idx=p<np.quantile(p,.86)*.6
        d=np.diff(np.r_[False,idx,False].astype('i'))
        bars=[(l/W,r/W) for l,r in zip(np.where(d>0)[0],np.where(d<0)[0]) if r-l>W*.022]
        aim=.351+.119*e(1119.,1134.,g)
        return min(bars,key=lambda b:abs((b[0]+b[1])*.5-aim)) if bars else (.43,.52)
    # Keep the object in its own camera move, from a recognisable slat to
    # the edge of the lens. The trailing edge is a real wood/air boundary.
    if f<=1136:
        p=frame('c07',t)
        l,r=upright(round(f))
        l1,r1=once('join_upright',lambda:upright(1136))
        def path(g):
            depth=e(1120,1136,g)
            z=math.exp(math.log(max(1.,1.42/(r1-l1)))*depth**1.30)
            return _crop(z,.5+((l+r)*.5-.5)*(1-1/z),.5-.104*(1-1/z))
        a=_travel(p,f,path,.61,13)
        s=e(1125,1135,f)
        return _defocus(a,.012*s)
    # Use the timber itself for the next few exposures. The projected
    # trailing edge keeps moving left, carrying a thread of warm side light.
    base=frame('c07',1136/24)
    l,r=upright(1136)
    q=(f-1136)/12
    edge=1.185-.036*(f-1136)-1.078*e(1137.,1147.,f)+.037*(y-.5)
    v=(x-edge)
    width=r-l
    wood=_sample(base,r+np.clip(v*.681,-.90,-.056)*width,
                 .392+.092*(y-.5)+.038*q)
    wood=_defocus(wood,.017)
    wood=wood*(1.+.80*q)+np.exp(-(v/.082)**2)[...,None]*np.array([.071,.055,.035],'f')
    if f<1138:return wood
    def leave(g):
        u=(1-min(1.,max(0.,(g-1137)/17)))**2
        return _crop(1+.46*u,.5+.115*u,.5-.019*u)
    b=_travel(frame('c08',t),f,leave)
    if f>=1147:return b
    b=_defocus(b,.027*(1.-e(1138,1147,f)))
    b=b*(1-.30*np.exp(-np.maximum(v,0.)/.27))[...,None]
    return lerp(wood,b,ss(-.064,.064,v))

def awning(t):
    """The shadow of the approaching awning sweeps across the moon.
    At the cut the entire view is occupied by softly lit fabric or reflection."""
    f=t*24
    x,y=_grid()
    if f<1495:
        a=frame('c11',t)
        cx,cy,r,_,_=_spot(a,(.32,.26,.72,.86),.57,.76)
        def path(g):
            u=max(0.,(g-1477)/17.3)
            z=math.exp(math.log(.97/max(.04,r))*u**2.36)
            return _crop(z,.5+(cx-.5)*(1.-1/z),.5+(cy+.019-.5)*(1.-1/z))
        p=_travel(a,f,path,.5,13)
        h=e(1484,1494,f)
        # The shadow is curved like the boat roof. Moonlight is intercepted
        # before the water leaves view, beginning at the top right.
        shade=ss(-.30,.22,1.17*h-.90+.40*x+.1*(x-.6)**2-.26*y)
        soft=1.-.66*shade*h
        light=p*soft[...,None]
        warm=np.array([1.,.889,.74],'f')
        light*=1+(warm-1)*e(1489,1495,f)
        return _defocus(light,.075*e(1490,1495,f))
    a=frame('c12',t)
    def path(g):
        m=max(0.,(1515-g)/20)
        z=math.exp(math.log(17.5)*m**2.22)
        return _crop(z,.5-(.202-.013*e(1494,1509,g))*(1.-1/z),.5-.29*(1.-1/z))
    p=_travel(a,f,path,.48,13)
    d=_defocus(p,.115*(1.-e(1494,1502,f)))
    tint=np.array([.904,1.01,1.181],'f')
    return d*(1+(tint-1)*(1-e(1495,1500,f)))


from join_scroll import ink_over
def ZD_(t):
    """after the scroll the lens does not stand still: the push of half a per cent a frame dies away slowly while the bridge comes alive, until the picture's own movement takes over"""
    n=26.;k=min(max((t-430/24)*24,0.),n);return math.exp(.0050*(k-k*k/(2*n)))
def drift(a,t):
    z=ZD_(t)
    if z<1.0002:return a
    y,x=yx();return np.stack([map_coordinates(a[...,i],[(y+.5-H/2)/z+H/2-.5,(x+.5-W/2)/z+W/2-.5],order=1,mode='nearest') for i in range(3)],-1).astype('f4')
def picture(t):
    if t<18.0:                                             # the scroll falls open, the lens goes into it
        a=frame('s01h',t);
        if t<17.62:return a,1.
        m=e(17.62,17.98,t);return ink_over(t,a,drift(living(t)*np.array([.716,.557,.407],'f4')**(1-e(17.80,18.55,t)),t),m),1-.6*m
    y,x=yx()
    if t<20.42:                                            # her moon grows until it is the paper of a window
        a=drift(living(t)*np.array([.716,.557,.407],'f4')**(1-e(17.80,18.55,t)),t)
        if t<19.43:return a,.6
        u=(t-19.43)/.97;v=u*u*u*(u*(6*u-15)+10);cx,cy=moonat(min(t,20.05));z_=ZD_(t);cx,cy=.5+(cx-.5)*z_,.5+(cy-.5)*z_;r=MRAD(min(t,20.05))*z_+v**1.25*1.45;d=np.hypot((x/W-cx),(y/H-cy)*9/16);m=ss(r+.012+.16*v,r-.004-.02*v,d)*min(1,u*7);b=frame('c02',t);wh=1-e(.10,.80,u);p=b*(1-wh)+np.array([.88,.885,.855],'f4')*wh*.96+b*wh*.04;p=lerp(a,p,m);glow=np.exp(-np.maximum(d-r,0)/.07)*(1-v)*.22*min(1,u*4);return p+glow[...,None]*np.array([.5,.55,.52]),.6+.4*v
    if t<634/24:return frame('c02',t),1.
    if t<=674/24:return daybook(t),1.
    if t<32.40:return frame('c03',t),1.
    if t<33.0:                                             # the smoke carries over: the paper appears where the smoke is densest first
        a,b=frame('c03',t),frame('c04',t);u=(t-32.40)/.60;pap=G(maximum_filter(b,(int(H*.05),int(H*.05),1)),(H*.02,H*.02,0));iw=ss(.45,1.,u);b2=pap*(1-iw)+b*iw;d=np.hypot((x/W-.12)*1.5,y/H-.05);m=ss(-.42,.42,u*2.35-.62-d*.95);glow=np.exp(-((m-.5)/.28)**2)*.10;return lerp(a,b2,m)+glow[...,None]*np.array([1.,.86,.62]),1.
    if t<34.95:return frame('c04',t),1.-.4*e(34.0,34.9,t)
    if t<35.45:return lerp(frame('c04',t),seen(np.array(silk(int(CH*H)//8*8,int(CW*H)//8*8)[0]),0.),e(34.95,35.42,t)),.6
    if t<38.4:                                             # three sweeps of malachite; the spring comes up through the wet colour
        b=frame('c05',t);s=t-35.45;X_,x0,y0=laid(s,b)
        if s<2.05:
            x_=seen(X_,s);g=frame('bimao',t,True);al=g[...,3:];x_=x_*(1-al)+g[...,:3]*al
        else:x_=X_[y0:y0+H,x0:x0+W]
        return x_,.6+.4*e(36.6,37.8,t)
    if t<39.43:return frame('c05',t),1.
    if t<39.95:                                            # willow strokes, drawn downward
        u=e(39.43,39.93,t);n=nz(7,47,(70,1))*.13+nz(28,48,(14,1))*.10;m=ss(0,.20,u*1.55-y/H*.42-.12+n);a,b=frame('c05',t),frame('c06',t);p=lerp(a,b,m);return p*(1-.16*soak(m)[...,None]*np.array([1.1,.7,1.3])),1.
    if t<43.10:return frame('c06',t),1.
    if t<43.75:                                            # a wash of indigo comes down over the town, and it is evening
        u=(t-43.10)/.65;a,b=frame('c06',t),frame('c07',t);yy=y/H+.075*nz(210,49)+.012*nz(46,50);m1=ss(0,.46,u*2.3-yy*.95);m2=ss(0,.50,u*2.3-.86-yy*.95);ind=a*np.array([.20,.30,.44],'f4')+np.array([.012,.02,.035],'f4');p=lerp(a,ind,m1);p=p*(1-.10*soak(m1)[...,None]);return lerp(p,b,m2),1.
    if t<1120/24:return frame('c07',t),1.
    if t<=1154/24:return lattice(t),1.-.3*e(46.95,47.85,t)
    if t<51.0:return frame('c08',t),.7
    if t>=54.75:return later(t)
    a=frame('c09',t)                                       # the drawing takes the colour of dusk along the bridge
    if t<53.4:
        w=e(51.25,53.2,t);c=np.clip((w*2.3-x/W*.95-.30*np.abs(y/H-.52)-.10*nz(130,52)-.05*nz(30,53)-.02)/.62,0,1);p=paint(a,c)
        k_=1-e(51.2,53.1,t)
        if k_>0:p=p*(1+(once('lum52',lambda:np.clip((G(frame('c08',51.0),(H*.07,H*.07,0))+.01)/(G(paint(frame('c09',51.0),np.zeros((H,W),'f4')),(H*.07,H*.07,0))+.01),.45,1.4))-1)*k_)      # the drawing keeps the light of the desk and brightens with the dusk, no jump
        if t<51.3:p=lerp(frame('c08',t),p,e(51.0,51.28,t))
        return p,.7+.3*w
    return a,1.
def later(t):
    y,x=yx()
    if t<55.45:                                            # it gets dark; the lamps in the water are the last to go, and where they were there are flowers
        u=(t-54.75)/.70;a,b=frame('c09',t),frame('c10',t);lamp=G(np.clip((a[...,0]-a[...,2])*2.6-.10,0,1),H*.010);dk=e(0.,.55,u);n_=a*(1-dk*.93*(1-.75*lamp*(1-e(.45,.85,u))))[...,None]+np.array([.010,.020,.030],'f4')*dk;red=G(np.clip((b[...,0]-np.maximum(b[...,1],b[...,2]))*3.0,0,1),H*.004);m=ss(0,1,np.clip((u-.34-.30*(1-red))/.36,0,1));return lerp(n_,b,m),1.
    if t<58.36:return frame('c10',t),1.
    if t<58.86:                                            # after the falling petal, inwards: the picture opens softly from where it is
        u=(t-58.36)/.50;v=u*u*(3-2*u);a,b=frame('c10',t),frame('c11',max(t,58.4));k=1+.22*v;cx,cy=.545,.70;zy=(y/H-cy)/k+cy;zx=(x/W-cx)/k+cx;a=np.stack([map_coordinates(a[...,i],[zy*H,zx*W],order=1,mode='nearest') for i in range(3)],-1);d=np.hypot((x/W-cx)*1.78,(y/H-cy));m=ss(.30,-.30,d-1.75*v+.30);return lerp(a,b,m),1.
    if t<1477/24:return frame('c11',t),1.
    if t<=1515/24:return awning(t),1.
    k=1-e(66.3,67.15,t);return frame('c12',t)*k,1.
def cross(a_,b_,t,t0,t1):
    """the coin of moonlight warms, widens and is lamplight"""
    y,x=yx();u=(t-t0)/(t1-t0);a,b=frame(a_,t),frame(b_,t);cx,cy=COIN;d=np.hypot((x/W-cx)*1.78,y/H-cy);r=1.9*u**1.5;m=ss(r+.02,r-.30-.1*u,d+.05*nz(90,54));w=np.exp(-(d/(.10+1.2*u))**2)*math.sin(math.pi*min(1,u*1.05))*.45;p=lerp(a,b,m*min(1,u*5));return p*(1+w[...,None]*np.array([.75,.42,.10]))+w[...,None]*np.array([.16,.085,.03])
COIN=(.5,.55);_M={}
def moonat(t):
    a=frame('c01c',t)@L_;k=round(t*24)
    if k not in _M:yy,xx=np.where(G(a,1.)>.90);_M[k]=(xx.mean()/W,yy.mean()/H,math.sqrt(len(xx)/math.pi)/W) if len(xx)>50 else (MX,MY,MR)
    return _M[k][:2]
def MRAD(t):moonat(t);return _M[round(t*24)][2]
def legible(p,t):
    """over the printed page the captions need quiet ground: the foot of the picture sinks a little into shadow"""
    k=e(24.0,24.6,t)*(1-e(28.3,28.9,t))
    if k<=0:return p
    y,x=yx();b=np.exp(-((y/H-.915)/.055)**2)*np.exp(-((x/W-.5)/.24)**4);b=b*.80*k;return p*(1-b[...,None])+G(p,(H*.03,H*.03,0))*np.array([.10,.10,.11])*b[...,None]
def one(f):
    t=f/24.
    p,am=picture(t)
    p=join_exposure(legible(grade(p,t,am),t),f)
    if t>20.2:p=under_edge(p,t)
    return (np.clip(p,0,1)*255+.5).astype('u1').tobytes()

ALPHA={'bimao'}
DEEP=set()
def src(k):
    d=Path(UP)/'片'/TAG
    if k=='s01h' and not (d/'s01h.mkv').exists():k='c00'
    src0=d/(k+'.mkv')
    return src0.as_posix() if src0.is_file() else None
def unpack():
    wanted=set(os.environ.get('QUAN_ONLY','').split(','))-{''}
    for k in J:
        if k in DEEP or (wanted and k not in wanted):continue
        source=src(k)
        if source is None:continue
        d=Path(TMP)/k
        d.mkdir(parents=True,exist_ok=True)
        tag=f'{Path(source).as_posix()} {Path(source).stat().st_mtime_ns} {W}'
        marker=d/'from.txt'
        if marker.exists() and marker.read_text(encoding='utf8')==tag:continue
        if marker.exists():marker.unlink()
        for pattern in ('f[0-9][0-9][0-9][0-9].jpg','f[0-9][0-9][0-9][0-9].png'):
            for f in d.glob(pattern):f.unlink()
        vf=("select='gte(n,374)'," if k=='s01h' and Path(source).stem=='c00' else '')+f'scale={W}:{H}:flags=lanczos'
        opt=['-pix_fmt','rgba',str(d/'f%04d.png')] if k in ALPHA else [
             '-q:v','1','-qmin','1','-pix_fmt','yuvj444p',str(d/'f%04d.jpg')]
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2',
                        '-i',source,'-vf',vf,'-fps_mode','passthrough','-start_number','0','-threads','2']+opt,check=True)
        marker.write_text(tag,encoding='utf8')
        print('unpacked',k,Path(source).name,flush=True)


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as X
    # The HD masters use c06e rather than the historical c06, with
    # bimao in a different directory. Use PICK for this tag in both CLIs.
    if TAG=='hd':
        args=[sys.executable,str(Path(here)/'quanpian.py'),str(W),OUT]
        if sys.argv[4:]:args.extend(str(int(v)/24) for v in sys.argv[4:])
        else:args.extend([str(375/24),str(1612/24)])
        env=os.environ.copy()
        env.pop('QUANPIAN',None)
        env.setdefault('QUAN_ONLY','c00,s01h,c01c,c02,c03,c04,c05,bimao,c06e,c07,c08,c09,c10,c11,c12,c13')
        subprocess.run(args,env=env,check=True)
        sys.exit(0)
    unpack();L=[int(v) for v in sys.argv[4:]];F0,F1=375,1612
    if L:
        with X(min(2,len(L))) as p:R=[np.frombuffer(b,'u1').reshape(H,W,3) for b in p.map(one,L)]
        c=min(4,len(R));R+=[R[0]*0]*(-len(R)%c);im=Image.fromarray(np.concatenate([np.concatenate(R[i:i+c],1) for i in range(0,len(R),c)]));im.resize((min(2800,im.width),im.height*min(2800,im.width)//im.width),Image.LANCZOS).save(OUT,quality=90)
    else:
        q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-ss',str(F0/24),'-t',str((F1-F0)/24),'-i',SONGF,'-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.4,afade=t=out:st={(F1-F0)/24-1.0}:d=1.0','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
        with X(2) as p:
            for b in p.map(one,range(F0,F1),chunksize=8):q.stdin.write(b)
        q.stdin.close();q.wait();print('done',OUT)
