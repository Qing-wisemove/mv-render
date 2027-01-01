"""The whole film, 0-256 s.  quanpian.py WIDTH OUT.mp4 [from to]     or   quanpian.py WIDTH OUT.jpg t1 t2 ...  (stills)
Every shot is taken from the newest folder that has it (PICK). A shot that is not there yet is shown as bare dark silk, so the film can always be put together. Up to 62.6 s the joins are those of hecheng.py; the later ones are here,
each one an action of painting or of looking at a painting."""
import sys,os,subprocess,json,shutil,math
import numpy as np
ARG=json.loads(os.environ['QUANPIAN']) if 'QUANPIAN' in os.environ else sys.argv[1:];os.environ['QUANPIAN']=json.dumps(ARG);HERE=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'quan',ARG[0],'x.mp4']
exec(open(os.path.join(HERE,'hecheng.py'),encoding='utf-8').read().split("if __name__=='__main__':")[0])
P_=UP+'/片/';FPS_=24;TMP=f'{HERE}/_work/quan{W}'
PICK=dict(s01h=['hd/c00','y26/c00'],c00=['hd/c00','y26/c00'],c01c=['hd/c01c','y1/c01c'],c02=['hd/c02','y15b/c02'],c03=['hd/c03','y15/c03'],c04=['hd/c04','y1/c04'],c05=['hd/c05'],bimao=['hd/bimao','y1/bimao'],c06e=['hd/c06e','y30/c06e'],c07=["hd/c07","y16/c07b"],c08=['hd/c08','y1/c08'],c09=['hd/c09','y1/c09'],c10=['hd/c10','y1/c10'],c11=['hd/c11','y26/c11'],
 c12=['hd/c12','y20/c12f'],c13=['hd/c13','y15c/c13'],c15=['hd/c15','y27/c15'],c16=['hd/c16','y15/c16'],c17=['hd/c17','y15/c17'],c18=['hd/c18','y19/c18'],c19=['hd/c19','y25/c19c'],c20=['hd/c20','y15/c20'],c25=['y15c/c25'],c25g=[],c25s=['hd/c25s','y23/c25s3'],c25b=['y23/c25b'],c26=['hd/c26','t4/c26'],c27=['hd/c27','y23/c27'],c28=['hd/c28','y16/c28b'],c28m=['hd/c28m','y16/c28m'],c29=['hd/c29','y15/c29'],c30=['hd/c30','y21/c30'],
 c31=['hd/c31','y19/c31'],c33=['hd/c33','y15/c33'],c34=['hd/c34','y28/c34'],c36=['hd/c36','y25/c36'],c35=['hd/c35','y15c/c35'],c37=['hd/c37','y26/c37'],c39=['hd/c39','y19/c39'],c40=['hd/c40','y25/c40b'],c42=['hd/c42','y18/c42'],c43=['hd/c43','y25/c43g'],c44=['hd/c44','y26/c44'],c45=['hd/c45','y19/c45'],c46=['hd/c46','y23/c46'],c47=['hd/c47','y21/c47'],c48=['hd/c48','y27/c48'],c49=['hd/c49','y26/c49'],c50=['hd/c50','y26/c50'],c51=['hd/c51','y26/c51'])
J.update(json.loads((_PROJECT/'镜头.json').read_text(encoding='utf-8-sig')))
J.update(c03=[27.0666,144],c04=[32.40,76],c16=[79.2916,100],c17=[83.2083,96],c18=[87.0,98],c15=[76.10,98],c06e=[39.28,116],c12=[62.2,128],c20=[95.36,102],c47=[218.22,110]);J.update(c00=[0.,478],s01h=[374/24,104],bimao=[35.45,52],c26=[115.4,96],c27=[119.2,100],c25g=[99.4,372],c25s=[99.4,372],c25b=[99.4,372],c28m=[123.2,134],c29=[127.2,77],c30=[130.4166,108],c31=[134.9166,178],c34=[147.0416,100],c36=[151.2083,192],c35=[159.2083,100],c44=[203.1,100],c46=[210.8,185],c49=[228.9,280],c50=[240.2,160],c51=[245.80,242])
ALPHA={'bimao','c25b'};DEEP={'c25g'}
# Read the owner's MKVs. The optional directory is useful for conforming new
# takes before replacing the HD masters. Preview PNGs never shadow these files.
def src(k):
    alt=os.environ.get('QUAN_HD')
    key='c00' if k=='s01h' else k
    if alt and (Path(alt)/(key+'.mkv')).is_file():
        return (Path(alt)/(key+'.mkv')).resolve().as_posix()
    return next((P_+p+'.mkv' for p in PICK.get(k,[]) if os.path.exists(P_+p+'.mkv')),None)

have=lambda k:once(('have',k),lambda:src(k) is not None)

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
        vf=("select='gte(n,374)'," if k=='s01h' else '')+f'scale={W}:{H}:flags=lanczos'
        opt=['-pix_fmt','rgba',str(d/'f%04d.png')] if k in ALPHA else [
             '-q:v','1','-qmin','1','-pix_fmt','yuvj444p',str(d/'f%04d.jpg')]
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2',
                        '-i',source,'-vf',vf,'-fps_mode','passthrough','-start_number','0','-threads','2']+opt,check=True)
        marker.write_text(tag,encoding='utf8')
        print('unpacked',k,Path(source).name,flush=True)


frame00=frame
def frame0(k,t,a4=False):
    try:return frame00(k,t,a4)
    except FileNotFoundError:                                  # an older, shorter take stands in: hold its last picture
        n=len([f for f in os.listdir(f'{TMP}/{k}') if f[0]=='f' and f[1:5].isdigit()]);return frame00(k,J[k][0]+(n-1)/24,a4)
def dark():return once('darksilk',lambda:SK()*np.array([.085,.10,.11],'f4'))
def frame(k,t,a4=False):
    if not have(k):return dark()
    a=frame0(k,t,a4)
    if k=='c06e':w=(.50+.42*e(39.6,40.8,t))*(1-e(42.25,43.35,t));return a*(1-w)+cool(a)*w if w>0 else a
    if k=='c43':h_=ss(.62,.98,a@L_)[...,None];return a*(1-h_*np.array([.12,.155,.215],'f4'))               # moonlight on old silk: never plain white
    return a*.45+cool(a)*.55 if k=='c05' else a
def cool(a):
    l=(a@L_)[...,None];g=a[...,1:2]-np.maximum(a[...,0:1],a[...,2:3]);leaf=np.clip((g-.02)/.10,0,1);mid=a-l;b=l*np.array([.925,1.012,1.055],'f4')+np.array([-.012,.0,.012],'f4')+mid*.42;w=np.clip((l-.62)/.28,0,1)*.35;b=b*(1-w)+(l*np.array([1.,1.,.965],'f4'))*w;lv=l*np.array([.93,1.03,.86],'f4')+mid*.62*np.array([.85,1.,1.],'f4');b=b*(1-leaf)+lv*leaf;return a*.25+np.clip((b-.5)*1.10+.485,0,1)*.75
# ------------------------------------------------------------------ ways from one picture into the next
def U(t,a,b):return min(1.,max(0.,(t-a)/(b-a)))
sm=lambda u:u*u*(3-2*u)
def zoomed(a,z,cx=.5,cy=.5):
    y,x=yx();return np.stack([map_coordinates(a[...,i],[(y-cy*H)/z+cy*H,(x-cx*W)/z+cx*W],order=1,mode='nearest') for i in range(3)],-1)
def bloom(a,b,u,seed=71,cx=.5,cy=.5,dirn=(0,0),soft=.34,grain=.16):
    """the next picture soaks through like ink through paper: a slow uneven front with its own damp rim"""
    y,x=yx();d=np.hypot((x/W-cx)*1.78,y/H-cy)*(0 if dirn!=(0,0) else 1)+dirn[0]*(x/W)+dirn[1]*(y/H);d=d/max(d.max(),1e-4);n=grain*nz(170,seed)+.05*nz(38,seed+1);m=ss(0,1,(u*(1+soft+.55)-.25-d+n)/soft);return lerp(a,b,m)*(1-.10*soak(m)[...,None])
def through_dark(a,b,u,keep=.06):
    v=abs(2*u-1);v=sm(v);p=a if u<.5 else b;return p*(keep+(1-keep)*v)+(1-v)*dark()*.55
def rainwipe(a,b,u,seed=81):
    y,x=yx();n=nz(5,seed,(90,1))*.12+nz(22,seed+1,(18,1))*.10;m=ss(0,.22,u*1.62-y/H*.34-.16+n);p=lerp(a,b,m);return p*(1-.10*soak(m)[...,None])+soak(m)[...,None]*np.array([.030,.040,.045],'f4')
def bars(a,b,u,n=17,seed=90):
    """slats: one picture is seen between the strips of the other"""
    y,x=yx();s=.5+.5*np.sin(y/H*math.tau*n);m=ss(-.18,.18,u*1.36-.18-s);return lerp(a,b,m)
def iris(a,b,u,p,q,r0=.0,seed=95,rim=(.16,.17,.17)):
    """a disc of light at p grows and wanders to q; in it lies the next picture"""
    y,x=yx();v=sm(u);cx,cy=p[0]+(q[0]-p[0])*v,p[1]+(q[1]-p[1])*v;d=np.hypot((x/W-cx)*1.78,y/H-cy)+.010*nz(70,seed);r=r0+2.1*u**2.0;f=.02+.16*v;m=ss(r+f,r-f,d)*min(1,u*8);g=np.exp(-((d-r)/(.03+.12*v))**2)*(1-v)*.5;return lerp(a,b,m)+g[...,None]*np.array(rim,'f4')

def painted(a,b,u,rect):
    """the living picture turns out to be a painting: outside its sheet the table comes first, inside it the silk"""
    y,x=yx();x0,y0,x1,y1=rect;ins=ss(-.004,.004,np.minimum(np.minimum(x/W-x0,x1-x/W),np.minimum(y/H-y0,y1-y/H)));m=np.maximum((1-ins)*sm(U(u,0,.55)),ins*sm(U(u,.35,.95)));return lerp(a,b,m)
def seasons(t):
    if have('c25s'):return frame('c25s',t)            # assembled by 场景包/sj/siji.py
    from zhang import grow
    f=min(371,max(0,int(round((t-J['c25'][0])*24))));a=frame('c25',t)
    if not have('c25g'):return a
    g=once(('g',f),lambda:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{f/24+.001:.4f}','-i',src('c25g'),'-frames:v','1','-vf',f'scale={W}:{H}:flags=bilinear','-f','rawvideo','-pix_fmt','rgb48le','-'],capture_output=True).stdout,'<u2').reshape(H,W,3).astype('f4')/65535)
    return grow(a,g,f/24,frame('c25b',t,True) if have('c25b') else None)
# Output -> source, in _project's 640x360 pixel-edge coordinates. Track
# the window plane on the FINAL plates (mirror centre, middle post and
# lattice intersections). Smooth projected positions in time, never images.
# Each output frame uses one exposure. For each key, store the shot,
# source time in film frames, and eight inverse homography coefficients.
_WINDOW={
    1045:('c06e',1045,(1.00180187,0.000976719556,-0.800852509,-0.000373325481,1.00287267,-0.0379764303,-1.4303125e-06,2.62783251e-06)),
    1046:('c06e',1046,(1.00783986,-7.42668248e-05,-2.60158001,0.00012804485,1.00781532,-1.14302948,-1.21999007e-07,-6.64518013e-07)),
    1047:('c06e',1046,(0.929987705,0.00417868344,18.2700766,-0.0111919595,0.944823318,12.4000954,-3.9676554e-05,1.26889296e-05)),
    1048:('c06e',1047,(0.969004756,0.00173410859,8.22837819,-0.00465899827,0.975094499,5.74331555,-1.61403503e-05,5.25882735e-06)),
    1049:('c06e',1048,(0.996858288,-2.61521248e-05,0.918756307,-5.28118357e-05,0.997210109,0.821118256,-9.59932437e-07,-3.42988867e-07)),
    1050:('c07',1048,(0.997651588,-0.0010938968,0.583914556,0.00100137847,0.997082155,0.865587096,7.24882063e-07,-3.41925947e-06)),
    1051:('c07',1050,(0.99638717,-0.000676482765,0.942071991,0.000100382416,0.996278192,0.884822472,-8.85739059e-07,-2.08179492e-06)),
    1052:('c07',1052,(0.999968836,-9.11646273e-05,-0.00819097682,-7.31842249e-06,0.99992314,0.0161024277,-1.15832232e-07,-2.80733855e-07)),
    1053:('c07',1053,(0.999858097,-8.26467281e-05,0.039232778,7.28417091e-06,0.999845364,0.0188386092,-3.95159898e-08,-2.8171273e-07)),
}

def window_entry(t):
    f=round(t*24)
    if f not in _WINDOW:return F('c06e' if f<1045 else 'c07',t)
    k,g,h=_WINDOW[f]
    p=_project(F(k,g/24),np.array((*h,1.)).reshape(3,3))
    # Match the two densities at the same pose. No double exposure.
    def ratio():
        a,b=(_luma(F(s,1049/24)).mean() for s in ('c06e','c07'))
        return float(np.clip(b/max(.01,a),.92,1.08))
    gain=once('window_density',ratio)
    return p*gain**(e(1046,1054,f)-int(k=='c07'))

def doors(t):
    f=t*24.
    b=frame('c29',t)
    if f>=3088:return b
    a=frame('c28',t)
    k=frame('c28m',t) if have('c28m') else dark()*0
    y,x=yx()
    u=U(t,127.05,128.60);v=sm(u)
    op=np.clip(G(k[...,1],2.2*H/720)*1.02,0,1)
    # The open centre of c28m reads 209/255. Restore transmission in the
    # existing aperture only. Its edge and the travel of the leaves stay put.
    if f>3070:
        white=max(.1,float(op[H//2,W//2]))
        op+=e(3070,3088,f)*(np.minimum(1.,op/white)-op)
    bb=zoomed(b,1.30-.30*(1-(1-u)**2.2),.47,.5)
    d=np.hypot((x/W-.47)*1.35,(y/H-.52))
    lit=ss(1.25*v+.02,1.25*v-.42,d)*v**.55
    # Both leaves are outside the gate from F3082. Release the last
    # vignette and any matte residue to the unmodified moving c29.
    if f>3082:
        clear=e(3082,3088,f)
        op+=(1.-op)*clear
        lit+=(1.-lit)*clear
    return a*(1-(op*min(1,v*1.15)))[...,None]+bb*(op*lit)[...,None]
F=frame
def dive(ka,kb,t,mid,pa,pb,za=5.,zb=4.,da=.62,db=.62,x=.085,fa=None,fb=None):
    """the lens goes on into a thing of the picture, faster and faster, and comes out of the like thing in the next: one movement, blurred by its own speed; the change lies where nothing but that thing is seen"""
    fa=fa or (lambda q:frame(ka,q));fb=fb or (lambda q:frame(kb,q));y,x_=yx();dt=1/48.
    def side(f,q,p,zm,T,sg):
        a=f(q);u=lambda tt:np.clip(1-sg*(mid-tt)/T,0,1.25);zz=lambda tt:math.exp(math.log(zm)*float(u(tt))**2.3);z0,z1=zz(q-dt*.5),zz(q+dt*.5);n=1 if abs(z1/z0-1)<.004 else int(np.clip(abs(z1/z0-1)*W*.30,7,56));o=0.
        for i in range(n):
            z=z0+(z1-z0)*(i/(n-1) if n>1 else .5);k=min(1.,(1-1/z)/(1-1/zm)) if zm>1 else 0;cx,cy=.5+(p[0]-.5)*k,.5+(p[1]-.5)*k;X_=(x_/W-.5)/z+cx;Y_=(y/H-.5)/z+cy
            o=o+np.stack([map_coordinates(a[...,c],[Y_*H,X_*W],order=1,mode='nearest') for c in range(3)],-1)
        o=o/n;b=H*.012*math.exp(-((q-mid)/.09)**2);return G(o,(b,b,0)) if b>.6 else o
    if t<mid-x:return side(fa,t,pa,za,da,1)
    if t>mid+x:return side(fb,t,pb,zb,db,-1)
    A,B=side(fa,t,pa,za,da,1),side(fb,t,pb,zb,db,-1);m=ss(mid-x,mid+x,t);ma,mb=A.mean((0,1)),B.mean((0,1));c=ma*(1-m)+mb*m;return (A+(c-ma)*.85)*(1-m)+(B+(c-mb)*.85)*m
def disc(k,t):
    """where the bare moon stands in a picture: centre and radius in shares of the width"""
    def go():
        l=G(frame(k,t)@L_,H*.006);y,x=yx();c=l[int(H*.25):int(H*.75),int(W*.25):int(W*.75)];th=.5*(np.percentile(c,99)+np.percentile(l,20));from scipy.ndimage import label
        lb,n=label(l>th);best=max(range(1,n+1),key=lambda i:(lb==i).sum()*math.exp(-((x[lb==i].mean()/W-.5)**2+(y[lb==i].mean()/H-.5)**2)*12)) if n else 0;m=lb==best;return x[m].mean()/W,y[m].mean()/W,math.sqrt(m.sum()/math.pi)/W
    return once(('disc',k,round(t*24)),go)
def settle(ka,kb,t,mid,w=.07,T=.9):
    """the same moon on both sides: the next picture begins exactly where the last one had it, and eases into its own frame"""
    b=F(kb,max(t,mid-w))
    if t<mid+T:
        A,B=disc(ka,mid),disc(kb,mid);u=1-sm(U(t,mid,mid+T));z=(A[2]/B[2])**u;tx,ty=(A[0]-B[0])*u,(A[1]-B[1])*u;y,x=yx();cx,cy=B[0]*W,B[1]*W;X_=(x-cx-tx*W)/z+cx;Y_=(y-cy-ty*W)/z+cy;b=np.stack([map_coordinates(b[...,i],[Y_,X_],order=1,mode='reflect') for i in range(3)],-1)
    m=float(ss(mid-w,mid+w,t));return b if m>=1 else F(ka,t)*(1-m)+b*m
def circ(k,t):
    """the circle of the bare moon, fitted to its rim, so that it is right when the frame cuts the moon"""
    def go():
        l=G(frame(k,t)@L_,H*.006);y,x=yx();c=l[int(H*.3):int(H*.6),int(W*.4):int(W*.6)];m=l>.5*(np.median(c)+np.percentile(l,8));cx,cy=W*.5,H*.4;P=[]
        for a in np.linspace(0,math.tau,180,endpoint=False):
            r=np.arange(4,W*.7);X_,Y_=cx+r*math.cos(a),cy+r*math.sin(a);ok=(X_>3)&(X_<W-4)&(Y_>3)&(Y_<H-4);v=m[Y_[ok].astype(int),X_[ok].astype(int)];q=np.nonzero(~v)[0]
            if len(q):P.append((X_[ok][q[0]],Y_[ok][q[0]]))
        P=np.array(P)
        for _ in range(3):
            M=np.c_[2*P,np.ones(len(P))];u,v,w_=np.linalg.lstsq(M,(P**2).sum(1),rcond=None)[0];R=math.sqrt(w_+u*u+v*v);d=np.abs(np.hypot(P[:,0]-u,P[:,1]-v)-R);P=P[d<max(R*.05,d.mean()*1.5)]
        return u/W,v/W,R/W
    return once(('circ',k,round(t*24)),go)
def arrive(ka,kb,t,mid,w=.07,T=.5):
    """the last picture goes in until its moon is the moon of the next one; the next one is not touched, so nothing outside its frame is ever asked for"""
    f=int(round(t*24));t=f/24;end=round(mid*24)                                    # whole frames only: end = first picture of the next shot that is used
    if f>=end+2:return F(kb,t)
    if t<=end/24-T:return F(ka,t)
    A,B=circ(ka,t),circ(kb,max(f,end)/24);u=U(t,end/24-T,end/24)**2;z=(B[2]/A[2])**u;cx,cy=A[0]*W,A[1]*W;gx,gy=cx+(B[0]*W-cx)*u,cy+(B[1]*W-cy)*u
    gx=min(max(gx,W-1-(W-1-cx)*z),cx*z) if z>=1 else gx;gy=min(max(gy,H-1-(H-1-cy)*z),cy*z) if z>=1 else gy
    y,x=yx();a=F(ka,t);a=np.stack([map_coordinates(a[...,i],[(y-gy)/z+cy,(x-gx)/z+cx],order=1,mode='nearest') for i in range(3)],-1);m={end:.4,end+1:.85}.get(f,0.);return a if m<=0 else a*(1-m)+F(kb,t)*m
X2=lambda ka,kb,t,mid,w=.07:lerp(F(ka,t),F(kb,t),float(ss(mid-w,mid+w,t)))
J['c33']=[142.30,118]
# ------------------------------------------------ view-dependent joins
# Single-shot gates. All measurements are packet-local or indexed by absolute
# frame: rendering just one frame is identical to rendering a whole range.
_BRIDGE_KEYS=[
    (189,[1.0000926248, -0.0363363484, 5.9614631438, 0.015837764, 1.012856903, -4.9248185381, -2.63856e-05, -5.3015e-06]),
    (195,[1.0076799982, -0.0289822267, 3.0037728843, 0.018393467, 1.0123160504, -4.9367003943, -1.18686e-05, -8.8471e-06]),
    (199,[1.0197275338, -0.0209768097, -0.4741157718, 0.0211808147, 1.0179943537, -5.6309334422, 4.1974e-06, -6.476e-07]),
    (201,[1.0108455461, -0.024434688, 1.3562539724, 0.0196111926, 1.0105108777, -4.6769479005, -3.5832e-06, -1.32135e-05]),
    (203,[1.0120497589, -0.0233175906, 0.8938493195, 0.0201050498, 1.0104607809, -4.6961020814, -1.1836e-06, -1.35728e-05])]
def reveal(t):
    """Carry only light and pigment across a tracked shoulder, posts and rails."""
    f=24*t
    def path(g):
        s=e(1773.6,1809,g)*(1-e(1809,1846.8,g))
        z=math.exp(math.log(2.43)*s)
        # The lens drifts vertically even at the apex of the push.
        y=.5+(.051-.061*e(1793,1829,g))*(1.-1./z)
        return _crop(z,.5+.009*(1.-1./z)*(1-2*e(1792,1822,g)),y)
    if f<1796:return _travel(F('c13',t),f,path)
    if f>=1816:return _travel(F('c15',t),f,path)
    R=_perspective(_BRIDGE_KEYS,f-1613)
    # c15/0000 is the physical sheet. Its edges appear only AFTER it owns
    # the entire view. The camera passes over these plates without a matte.
    S=_UNIT+(R-_UNIT)*e(1796,1815,f)
    a=_project(F('c13',t),np.linalg.inv(S)@path(f))
    if f<=1803:return a
    b=_project(F('c15',t),R@np.linalg.inv(S)@path(f))
    return _surface(a,b,e(1803,1816,f),f>=1810,.0052)

def _spot_axes(a,gate,lo,hi):
    # Positive square root of the light footprint covariance, in units
    # of the screen WIDTH (including y). This also recovers obliquity.
    x,y=_grid()
    left,top,right,bottom=gate
    y=y*H/W
    mass=ss(lo,hi,_luma(a))*((x>left)&(x<right)&(y>top*H/W)&(y<bottom*H/W))
    n=mass.sum()
    if n<4:return np.array([.5,.5*H/W]),np.eye(2)*.19
    cx=(mass*x).sum()/n;cy=(mass*y).sum()/n
    xx=x-cx;yy=y-cy
    xy=(mass*xx*yy).sum()
    A=np.array([[(mass*xx**2).sum(),xy],[xy,(mass*yy**2).sum()]])*4./n
    d,V=np.linalg.eigh(A)
    return np.array([cx,cy]),(V*np.sqrt(np.maximum(d,.00036)))@V.T

def _follow_light(c,A,centre,axes):
    M=A@np.linalg.inv(axes)
    tx,ty=(c-M@centre)*640.
    return np.array([[M[0,0],M[0,1],tx],[M[1,0],M[1,1],ty],[0,0,1.]])

def mirror(t):
    """A single optical image of the glint moves through focus onto the page.
    The outgoing reflection and incoming type never share an exposure."""
    f=t*24
    if f<2283:return F('c19',t)
    if f>=2304:return F('c20',t)
    def mirror_image(g):
        return _spot_axes(F('c19',g/24),(.06,.01,.94,.99),.54,.83)
    def page_image(g):
        return _spot_axes(F('c20',g/24),(.10,.02,.84,.98),.704,.856)
    c0,A0=once('rim_axes',lambda:mirror_image(2290))
    c1,A1=once('paper_axes',lambda:page_image(2294))
    # Continuous circle of confusion. At the turnover both plates project
    # through the SAME ellipse. At no point is type projected onto brass.
    new=f>=2292
    if new:
        p=F('c20',t)
        c,A=page_image(f)
        k=1-e(2294,2304,f)
    else:
        p=F('c19',t)
        c,A=mirror_image(f)
        k=e(2283,2290,f)
    mid=e(2287,2299,f)
    C=c0+(c1-c0)*mid
    T=A0+(A1-A0)*mid
    r=math.sqrt(abs(float(np.linalg.det(A0))))
    scale=_curve(f,[(2283,.084),(2287,.139),(2290,.219),(2291,.240),
                    (2292,.240),(2294,.218),(2298,.161),(2304,.102)],1.25)
    # Use the measured radii if either unit is re-framed.
    scale*=np.clip((r/.24)**.22,.92,1.08)
    target=T*(scale/math.sqrt(abs(float(np.linalg.det(T)))))
    centre=c+(C-c)*k
    axes=A+(target-A)*k
    mat=_follow_light(c,A,centre,axes)
    p=_project(p,mat)
    # Preserve centre/edge contrast while the lens leaves the rim. During
    # the two fully defocused exposures only the light reaches the sensor.
    x,y=_grid();dx=x-centre[0];dy=y*H/W-centre[1]
    m=np.linalg.inv(axes).astype('f')
    d=np.hypot(m[0,0]*dx+m[0,1]*dy,m[1,0]*dx+m[1,1]*dy)
    defocused=e(2286,2291,f)*(1.-e(2292,2302,f))
    outside=1.-ss(.72,1.28,d)
    b=e(2291,2301,f)
    if new:
        p=p*(1.-.65*(1.-outside)*(1.-b))[...,None]
    soft=_defocus(p,.042*defocused)
    ambient=np.array([.091,.121,.134],'f')+(np.array([.268,.229,.171],'f')*mid)
    beam=np.array([.972,.966,.938],'f')-mid*np.array([.015,.032,.083],'f')
    profile=.92*outside+.08*np.exp(-.57*d*d)
    gathered=ambient+(beam-ambient)*profile[...,None]
    return lerp(soft,gathered,defocused)

def _ridge(a,x0,x1):
    """Subpixel intercept and slope of the brightest fine line at the join."""
    l=_luma(a)
    i,j=int(.28*H),int(.56*H)
    xs=np.arange(int(x0*W),int(x1*W),dtype=int)
    stripe=l[i:j,xs]
    # The upper glint catches the light first. Avoid the diffuse fan below.
    row=(stripe-.115*np.linspace(0.,1.,j-i)[:,None]).argmax(0)
    top=stripe[row,np.arange(len(xs))]
    ok=top>np.maximum(np.median(top)*.67,.10)
    if ok.sum()<4:return .435,0.
    y=(row+i+.5)/H
    x=(xs+.5)/W-(x0+x1)*.5
    ok&=np.abs(y-np.median(y[ok]))<.038
    if ok.sum()<4:return .435,0.
    m,b=np.polyfit(x[ok],y[ok],1)
    return float(b),float(np.clip(m,-.35,.35))

def _cup_ridge(a,px):
    # Fit the tangent at the actual landing point. A straight fit across
    # the whole arc biases the apex by a few pixels at the end of the zoom.
    cy,m=_ridge(a,.455,.595)
    i,j=int((cy-.013)*H),int((cy+.013)*H)+1
    u,v=int((px-.042)*W),int((px+.042)*W)+1
    s=_luma(a[i:j,u:v])
    light=np.maximum(s-.05,0.)
    power=light.sum(0)
    ok=power>.1
    if ok.sum()<8:return cy,m
    y=((np.arange(i,j)+.5)@light[:,ok])/power[ok]/H
    x=(np.arange(u,v)[ok]+.5)/W-px
    _,slope,intercept=np.polyfit(x,y,2)
    return float(intercept),float(np.clip(slope,-.35,.35))

def string_entry(t):
    f=t*24.
    if f<3415:
        a=F('c31',t)
        def scale(g):
            return 7.**(max(0.,(g-3399.6)/15.1)**2.30)
        cy,slope=_cup_ridge(a,.5+.025*(1-1/scale(f)))
        def push(g):
            z=scale(g)
            w=e(3403,3414.65,g)
            # At unity the measured rim projects onto itself in both axes.
            # Anchor it in place first, then carry it to the string axis.
            m=_crop(z,.5+.025*(1-1/z),cy,ox=.5,oy=cy+(.5-cy)*w)
            m[1,0]=slope*w*H/W/z
            m[1,2]-=320*m[1,0]
            return m
        p=_travel(a,f,push,.48,13)
        # A soft reflection on the cup narrows and loses the leftmost glint
        # before the vibrating line takes its place. No string sampled here.
        x,_=_grid()
        return p*(1.-.32*e(3410,3415,f)*(1.-ss(.02,.56,x)))[...,None]
    b=F('c33',t)
    if f>=3431:return b
    def current_ridge(n):
        return once(('ridge33',n),lambda:_ridge(F('c33',n/24),.415,.585))
    # The string moves, but an individual mote flung from it is not a cue
    # to tilt the camera. Smooth the *measurement*, never the frames.
    n=round(f)
    cy,slope=np.array([1,3,5,3,1])@np.array([current_ridge(max(3415,n+k))
                                              for k in range(-2,3)])/13
    cy=float(cy);slope=float(slope)
    def pull(g):
        u=max(0.,(3431-g)/16.35)
        z=math.exp(math.log(3.2)*u**2.45)
        w=1-e(3414.65,3425,g)
        m=_crop(z,.5,cy, .5,cy+(.5-cy)*w)
        m[1,0]=slope*w*H/W/z
        m[1,2]-=320*m[1,0]
        return m
    p=_travel(b,f,pull,.45,11)
    # A vibrating string catches light before the soundboard. Keep a sliver
    # of that edge at full value; admit the rest of the body across 8 frames.
    x,y=_grid()
    h=(1-e(3414.5,3422.8,f))
    glint=1.16*np.exp(-((y-.50)/(.022+.049*(1-h)))**2)*ss(.18,.51,_luma(p))
    return p*(1.-.962*h*(1.-glint))[...,None]

def _has_lake_tail():
    # Pre-conform compatibility with the old 100 frame c33. Query the
    # actual last plate, never the still-frame fallback in frame0().
    try:frame00('c33',3532/24)
    except FileNotFoundError:return False
    return True

SJ=json.load(open(os.path.join(HERE,'顺接.json'),encoding='utf-8'))
def _warp(a,z,ox,oy,cx=.5,cy=.5):
    """enlarged z times round the middle, then moved by ox, oy (shares of the width)"""
    y,x=yx();return np.stack([map_coordinates(a[...,i],[(y-oy*W-cy*H)/z+cy*H,(x-ox*W-cx*W)/z+cx*W],order=1,mode='nearest') for i in range(3)],-1)
def _gate(t):
    """to the gate: the last picture of c27 is the first of c28, so it is shown once and c28 follows; the three frames between their clocks are made up little by little"""
    f=int(round(t*24))
    if f<=2960:return F('c27',t)
    if f>=2994:return F('c28',t)
    s_=f-2960+3*sm(min(1.,(f-2960)/34.));k=int(s_);r=s_-k;a=F('c28',(2957+k)/24)
    if r<.02:return a
    z,ox,oy=SJ['door'][k];return _warp(a,z**r,ox*r,oy*r)
def _rest(t):
    """c47 is still gliding when c48 already stands: c48 takes up what is left of the glide and comes to rest with it"""
    f=int(round(t*24))
    if f<=5342:return F('c47',t)
    g=.703**(f-5341);b=_warp(F('c48',t),1.,-.01669*g,-.00114*g) if f<5356 else F('c48',t)
    m={5343:.35,5344:.7}.get(f,1.);return b if m>=1 else lerp(F('c47',t),b,m)
def _lake(t):
    f=int(round(t*24));d=SJ['lake'].get(str(f),0.)
    if not d:return _lake0(t)
    y,x=yx();s_=-2*d*H;z=H/(H-s_);a=_lake0(t);return np.stack([map_coordinates(a[...,i],[y/z+s_,W/2+(x-W/2)/z],order=1,mode='nearest') for i in range(3)],-1)
def _lake0(t):
    # Latest takes carry the movement all the way through on their own.
    if once('tail33',_has_lake_tail):return F('c33' if t<3533/24 else 'c34',t)
    if t<146.35:return F('c33',t)
    if t>=148.15:return F('c34',t)
    return dive('c33','c34',t,147.50,(.5,.44),(.34,.76),6.,4.,1.0,.65)

def tear(t):
    """Look up through the very same coin of light. No cross-faded drawings."""
    f=t*24
    if f<=4681:return F('c42',t)
    if f<4693:
        a=F('c42',t)
        cx,cy,r,rx,ry=_spot(a,(.40,.32,.64,.65))
        def incoming(g):
            u=max(0.,(g-4681.0)/11.45)
            power=u**2.44
            z=math.exp(math.log(max(1.,.154/max(r,.016)))*power)
            return _crop(z,.5+(cx-.5)*(1.-1./z),.5+(cy-.5)*(1.-1./z))
        p=_travel(a,f,incoming,.52,13)
        return _defocus(p,.047*e(4688,4692.6,f))
    if f>=4713:return F('c43',t)
    a=F('c43',t)
    cx,cy,r,rx,ry=_spot(a,(.37,.015,.81,.465),.47,.64)
    # Fit the actual aperture on its first exposure. Only the camera is
    # eased. The projected spot, the hanging silk and their shadows run 1:1.
    def exit_shape():
        _,_,r0,ra,rb=_spot(F('c43',4693/24),(.37,.015,.81,.465),.47,.64)
        return np.clip([.132/max(.009,ra),.132/max(.009,rb)],2.5,9.5)
    zx,zy=once('exit_shape',exit_shape)
    def outgoing(g):
        # 4696..4712: 16 frames of smoothly decreasing logarithmic speed.
        # Linear continuation comes from the original camera after that.
        a0=max(0.,(4712.-g)/19.)**2.56
        u=1-e(4692.4,4707,g)
        z=zx**a0;h=zy**a0
        return _crop(z,cx,cy,cx+(.5-cx)*u,cy+(.5-cy)*u,zy=h)
    p=_travel(a,f,outgoing,.48,13)
    p=_defocus(p,.048*(1-e(4692.6,4698,f)))
    return p

def _moon_disc(a):
    L=_luma(a)
    h,w=L.shape
    sub=L[int(.12*h):int(.79*h),int(.32*w):int(.78*w)]
    bright=np.percentile(sub,99.8); dark=np.percentile(sub,48)
    return _spot(a,(.32,.12,.78,.79),dark+.40*(bright-dark),dark+.65*(bright-dark))

def _prior_moon():
    # Is this the new c46 which already enters the ink? Legacy plates still
    # show an entire, lit sheet and require a different optical distance.
    a=F('c46',5243/24)
    r=_moon_disc(a)[2]
    return r<.037 or float(_luma(a).mean())>.104

def moon_ink(t):
    f=t*24
    if f<5222:return F('c46',t)
    if f>=5244:return F('c47',t)
    a=F('c46',t)
    old=once('old46',_prior_moon)
    if f<5238 and not old:return a
    # f0184 of c46 is in the place of f0006 of c47. Match it against that
    # actual exposure. Let the following frame advance naturally to f0007.
    bx,by,br,_,_ = once('disc47',lambda:_moon_disc(F('c47',5243/24)))
    ax,ay,ar,_,_ = _moon_disc(a)
    u=e(5222 if old else 5238,5243,f)
    z=math.exp(math.log(max(.8,min(8.,br/max(ar,.005))))*u)
    p=_project(a,_crop(z,ax,ay,ax+(bx-ax)*u,ay+(by-ay)*u))
    if not old:return p
    # Only for older work prints: the shadow closes on the measured moon.
    # Use the light from the current crop, never mix in the second plate.
    x,y=_grid()
    d=np.hypot(x-(ax+(bx-ax)*u),(y-(ay+(by-ay)*u))*H/W)
    rr=z*ar
    shade=ss(rr*.94,rr*1.08+.002,d)
    ink=np.array([.009,.022,.035],'f')
    inside=np.minimum(1.,.61/max(.01,float(np.percentile(_luma(p),99.6))))
    return lerp(p*(1+(inside-1)*u),ink,shade*u)

def paper_hole(t):
    """Pass left of the dark upright, through the actual transmitted light.
    No pixels from the flower plate are read while there is wood in view."""
    f=t*24
    if f<=5896:return F('c50',t)
    if f<=5918:
        p=F('c50',t)
        # Each frame re-measures the bright opening. Avoid the dark line
        # of the jamb by travelling through the left half of this opening.
        cx,cy,r,_,_=_spot(p,(.14,.035,.72,.94),.815,.903)
        def push(g):
            u=e(5896,5918.5,g)
            z=math.exp(math.log(2.07)*u**1.4)
            return _crop(z,.5+(cx-.036-.5)*(1-1/z)*1.55,.5+(cy-.5)*(1-1/z))
        a=_travel(p,f,push,.47,11)
        return _defocus(a,.021*e(5913,5919,f))
    b=F('c51',t)
    if f>=5937:return b
    # The unpainted gap in the sky between the two flower heads.
    cx,cy,_,_,_=_spot(b,(.33,.015,.65,.268))
    def pull(g):
        s=max(0.,(5937-g)/18.)**2.06
        z=11.6**s
        return _crop(z,.5+(cx-.5)*(1.-1./z),.5+(cy-.5-.094*(1-e(5919,5931,g)))*(1.-1./z))
    p=_travel(b,f,pull,.49,11)
    return _defocus(p,.093*(1.-e(5919,5929,f)))

# ------------------------------------------------ two physical lengths of silk
def _cloth_atlas():
    """Fixed fibre field, sampled in material space (not attached to screen)."""
    h,w=720,1280
    seeds=np.random.default_rng(194)
    def field(n,m):
        v=seeds.normal(size=(n,m)).astype('f')
        return np.asarray(Image.fromarray(v).resize((w,h),Image.Resampling.BICUBIC))
    return (1.+.019*field(12,18)+.014*field(30,86)+.011*field(74,220)
            +.010*field(550,10)+.006*field(9,1150)+.007*field(440,910)).astype('f')

def _cloth(u,v,detail=1.):
    atlas=once('weft_atlas',_cloth_atlas)
    a=_sample(atlas,np.abs((u+1.)%2.-1.),np.abs((v+1.)%2.-1.))
    # Bind the threads to arc length so the glancing face is foreshortened.
    if detail>0:
        a=a+detail*.007*np.sin(1232*u+.5*np.sin(41.*v))*np.sin(896*v+.6*np.cos(20.*u))
    return a

def _roll_line(a):
    # The already-rendered diagonal right spindle on c20. Track its inward
    # shadow seam at several heights. Refit, ignoring the top of the desk.
    L=_luma(a)
    xx=[];yy=[]
    for v in np.linspace(.211,.688,14):
        row=L[round(H*v)]
        j=int(.74*W);k=int(.998*W)
        # First strong shadow gradient nearer the right edge than the light.
        s=max(1,round(W*.0035))
        diff=row[j+s:k]-row[j:k-s]
        index=np.argmax(diff)
        if diff[index]>.035:
            xx.append((j+index+.5*s)/W);yy.append(v-.5)
    if len(xx)>3:
        m,b=np.polyfit(yy,xx,1)
        if .04<m<.27 and .82<b<1.02:return float(b),float(m)
    return .915,.147

def turn_leaf(t):
    """Look along the c20 spindle as the reverse of the silk passes the lens."""
    f=t*24
    if f<=2369:return F('c20',t)
    if f>=2398:return seasons(t)
    x,y=_grid()
    # The cylinder continues to turn as the camera overtakes it. It first
    # occupies its own footprint on the right; at its back the next shot is
    # already on the other side, hidden until the trailing tangent clears.
    before=f<2385
    a=F('c20',t) if before else seasons(t)
    b0,sl=once('roll_seam',lambda:_roll_line(F('c20',2374/24)))
    def pos(g):
        C=b0+.032-(b0+.36)*e(2373,2398,g)**1.05
        R=.032+.013*e(2369.,2374.,g)+.778*e(2373.,2386.,g)**1.55*(1-.76*e(2386,2397.5,g))
        return C,R
    def run(g):
        if before:
            depth=e(2369,2385,g)
            z=math.exp(math.log(2.72)*depth**.86)
            c,_=pos(g)
            return _crop(z,b0+.032,.5,c,.5)
        k=(1-e(2385,2398,g))
        return _crop(1.+.34*k,.5-.118*k,.5-.025*k)
    base=_travel(a,f,run,.42,7)
    def expose(g):
        C,R=pos(g)
        ang=sl*(1-.32*e(2372,2396,g))
        axis=C+ang*(y-.5)+.007*(y-.53)**2
        r=R*(1+.083*(y-.5))
        q=(x-axis)/r
        theta=np.arcsin(np.clip(q,-1.,1.))
        n=np.sqrt(np.maximum(0.,1.-q*q))
        side=np.clip(q,-1.,1.)
        u=e(2371,2385,g)
        arc=theta*.187+(g-2371)*.065
        thread=_cloth(.16+.68*(y-.5)/(1.+R*4)+.37-.085*x,
                      arc+.075+.047*y,.62*u)
        # Shallow side light and the dark reflection of the desk on the underside.
        diffuse=.54+.36*n-.15*side+.14*np.exp(-((side+.39)/.29)**2)
        shade=diffuse*(.96+.055*(1-y))*(1-.12*(y-.40)**2)
        cool=np.array([.648,.629,.565],'f')
        roll=(shade*thread)[...,None]*cool
        rim=(.034*np.exp(-((q+.85)/.063)**2)-.029*np.exp(-((q-.89)/.097)**2))
        roll+=rim[...,None]*np.array([1.,.964,.837],'f')
        # Weight of the roll against the flat fabric, then the softer shadow
        # it throws on the work, falling rightward as it clears the lens.
        outside=np.maximum(0.,np.abs(q)-1)
        cast=(.21*np.exp(-outside*1.98)+.31*np.exp(-outside*10.))
        cast*=e(2373.,2376.,g)*(1.-e(2393.,2398.,g))
        C1,R1=pos(g+.09);C0,R0=pos(g-.09)
        edge=max(.77/W,.0048*R)+.63*abs((C1-C0)+(R1-R0)*side)
        m=ss(-edge,edge,r-np.abs(x-axis))
        if before:
            # Keep the original edge until the projected front has overtaken it.
            m*=e(2373.,2375.5,g)
        p=base*(1.-cast[...,None])
        return lerp(p,roll,m)
    p=(expose(f-.16)+expose(f)+expose(f+.16))/3.
    return _defocus(p,.0047*e(2376,2384,f)*(1-e(2386,2393,f)))

def _roller(g):
    # Perspective brings the shaft to the lens. Half-diameter is screen
    # space. The actual cylinder gets thicker only as silk winds round it.
    c=_curve(g,[(5489,1.158),(5492,.962),(5496,.746),(5499,.587),(5501,.514),
                (5505,.182),(5511,-.148),(5516,-.37)],1.15)
    r=_curve(g,[(5489,.059),(5494,.075),(5496,.094),(5497,.133),(5498,.203),
                (5499,.320),(5501,.693),(5503,.842),(5505,.809),(5508,.669),
                (5512,.338),(5515,.12),(5516,.09)],.93)
    return c,r

def _cleared(a):
    """Recover the table behind the rolled-up section of the painting.
    Continue the plank seams and side light from the two visible cheeks."""
    x,y=_grid()
    L=a[:,round(.009*W):round(.044*W)].mean(1,keepdims=True)
    R=a[:,round(.955*W):round(.997*W)].mean(1,keepdims=True)
    # Shape the edge of the light spilling across the near corner of
    # the table. Vary it in depth, so both the joinery and grain continue.
    fall=ss(-.04,.79,x+.14*(y-.83)+.018*np.cos(11*x))
    plank=lerp(L,R,fall)
    u=_cloth(x*.75,y*2.2+.009*np.sin(9.*x),0.)
    plank*=np.clip(1.+1.65*(u-1.),.80,1.14)[...,None]
    v=.326+.319*(y-.55)
    mask=ss(v+.022,v-.021,np.abs(x-.492))
    return lerp(a,plank,mask)

def scroll(t):
    """The lower face wraps round the axis, disappears onto its lap and
    reveals the woven reverse. The outgoing image is hidden by the object."""
    f=t*24.
    if f<=5489:return F('c48',t)
    if f>=5516:return F('c49',t)
    x,y=_grid()
    front=f<5503
    a=F('c48' if front else 'c49',t)
    def path(g):
        if front:
            n=.12*e(5489.,5496.,g)+.88*e(5496.,5503.,g)
            return _crop(1.+.83*n,.5-.013*n,.5+.197*n)
        u=1.-e(5503.,5516.,g)
        return _crop(1.+.35*u,.5-.04*u,.5-.097*u)
    base=_travel(a,f,path,.44,7)
    if front:desk=_project(_cleared(a),path(f))
    # A few deterministic, attached fibres soften the silhouette.
    selvedge=.0018*np.sin(13.*x+.71)+.0011*np.sin(43.*x-.4)+.00048*np.sin(273.*x)
    def expose(g):
        C,R=_roller(g)
        depth=.13*e(5489.,5496.,g)+.87*e(5496.,5502.,g)
        yaw=-.117-.071*depth+.033*e(5503,5516,g)
        axis=C+yaw*(x-.5)+.023*(x-.41)**2+selvedge
        r=R*(1.-.13*(x-.5))
        q=(y-axis)/r
        theta=np.arcsin(np.clip(q,-1,1))
        facing=np.sqrt(np.maximum(0.,1.-q*q))
        # u is axial position; v advances by angle around the shaft.
        # Silk, lap and fibres roll together. No screen-locked texture.
        mag=.88+4.5*R
        u=.50+(x-.488+.027*(y-.5))/mag
        phase=.055*(g-5489.)+.055*math.sin((g-5493.)*.35)
        v=.50+phase+.225*theta+.03*(x-.5)
        thread=1.+1.57*(_cloth(u,v,1.)-1.)
        light=.332+.575*facing-.185*np.clip(q,-1,1)
        light+=.128*np.exp(-((q+.31)/.247)**2)
        light*=.94+.12*(1.-x)-.085*(x-.49)**2
        # Warm reflected desk light above and a cooler shade on the far side.
        back=(light*thread)[...,None]*np.array([.522,.511,.470],'f')
        back+=ss(.18,1.,q)[...,None]*np.array([.006,.020,.030],'f')
        # The lap travels with the fabric. Interleaved shadow and glancing
        # highlights separate the exposed fold from the silk underneath.
        fold=-.175-1.13*e(5494.,5501.4,g)+.018*np.sin(8.*x+.56)
        if front:
            # Recover the image from the still-flat part, in arc length.
            # This bends actual rail and piers into the turn; reflection and
            # cast shadows stay on the same side throughout the pull.
            h=theta+math.pi/2
            srcy=axis-r+r*h*.865
            sx=.483+(x-.483)/(1.+.068*facing)
            lip=_sample(base,sx,srcy)
            lip*=((.75+.32*facing)*(1.-.39*ss(fold-.36,fold+.05,q)))[...,None]
            # Integrate a narrow moving seam over the shutter interval of
            # this sub-sample. This avoids parallel lines on the rolled lip.
            s=.028+.045*(1.-e(5497.,5501.,g))
            folded=ss(fold-.95*s,fold+.95*s,q)
            skin=lerp(lip,back,folded)
            line=.066*np.exp(-((q-fold-.043)/s)**2)-.046*np.exp(-((q-fold+.046)/s)**2)
            skin+=line[...,None]*np.array([1.,.939,.826],'f')
        else:skin=back
        width=(.321+.265*max(.02,C-.60))*(1.+.905*depth)
        dx=np.abs(x-.489)-width
        # Round lacquered shaft tips and the narrow dark end of the roll
        # are only visible until the sides leave the gate.
        ca,ra=_roller(g-.063);cb,rb=_roller(g+.063)
        e0=max(1./H,.005*R)+.61*np.abs((cb-ca)+(rb-ra)*np.clip(q,-1,1))
        tangent=ss(-e0,e0,r-np.abs(y-axis))
        side=ss(.004,-.004,dx-.004*facing)
        cloth=tangent*side
        distance=np.maximum(0.,np.abs(q)-1.)
        cast=(.23*np.exp(-distance*2.1)+.44*np.exp(-distance*12.5))
        cast*=ss(.064,-.002,dx)*e(5489.,5493.,g)*(1-e(5511,5516,g))
        if front:
            # Below the axle, the paper is gone. The flat wood running out
            # behind the cylinder is the desk from this same exposure.
            uncovered=ss(-.36,.26,q)*ss(.144,.056,dx)
            under=lerp(base,desk,uncovered)
            cast+=.28*np.exp(-np.maximum(0.,q-1)*.82)*ss(.058,-.003,dx)*ss(.45,1.,q)
            cast=np.minimum(.93,cast)
        else:under=base
        canvas=under*(1.-cast[...,None])
        if width<.59:
            span=.058+.009*depth
            rim=ss(-.005,.003,dx)*ss(span+.003,span-.001,dx)
            pin=.37+.15*np.exp(-((dx-span*.8)/.009)**2)+.20*ss(.015,.008,dx)
            wood=ss(-e0,e0,(pin-np.abs(q))*r)*rim
            gloss=.39+.79*np.exp(-((q+.10)/.22)**2)+.59*np.exp(-((q+.16)/.06)**2)
            spindle=np.array([.198,.121,.083],'f')*(gloss*thread)[...,None]
            canvas=lerp(canvas,spindle,wood)
            skin*=1.-.31*np.exp(-((dx+.002)/.006)**2)[...,None]
        return lerp(canvas,skin,cloth)
    # Quadrature of actual rotating material, in addition to the camera shutter.
    p=sum(expose(f+d) for d in (-.18,-.09,0.,.09,.18))*.2
    blur=.0009*e(5489,5497,f)+.0042*e(5497,5502,f)*(1-e(5504,5513,f))
    return _defocus(p,blur*(1-e(5512,5516,f)))

_early_exposure=join_exposure
def join_exposure(p,f):
    # Curves bound to the ACTUAL shots on disk, after the film grade.
    # The negative space on the same real carrier conceals each replacement.
    if 1796<=f<=1847:
        a=_meter('c13',1796);b=_meter('c15',1847)
        knots=[(1796,a+1),(1804,a+1.8),(1814,a-16),(1823,a-46),(1837,b+3),(1847,b)]
        mix=e(1796,1803,f)*(1-e(1837,1847,f))
        return _level(p,float(_luma(p).mean()*255)*(1-mix)+mix*_curve(f,knots))
    elif 2234<=f<2278:
        # The fly-through of the window is the run-in to the mirror.
        # Filter scalar meter readings only. A full aperture spans 11 frames,
        # tapering to the native exposure at either end of the move.
        n=min(5,f-2234,2278-f)
        if n==0:return p
        ys=[_meter('c19',g) for g in range(f-n,f+n+1)]
        wt=np.exp(-.5*(np.arange(-n,n+1)/2.6)**2)
        return _level(p,np.dot(ys,wt)/wt.sum())
    elif 2278<=f<=2316:
        a=_meter('c19',2278);b=_meter('c20',2316)
        knots=[(2278,a),(2282,a+9),(2293,a+65),(2298,a+74),(2306,a+46),(2316,b)]
    elif 2369<=f<=2398:
        a=_meter('c20',2369);b=_meter('c25s',2398)
        knots=[(2369,a),(2377,a+9),(2385,a+23),(2394,b-2),(2398,b)]
    elif 3400<=f<=3431:
        a=_meter('c31',3400);b=_meter('c33',3431)
        start=max(13.,b-40)
        knots=[(3400,a),(3409,a+.1),(3413,max(a+1,start-2)),(3415,start+2),(3423,b+1),(3431,b)]
    elif 4668<=f<=4712:
        a=_meter('c42',4668);b=_meter('c43',4712)
        knots=[(4668,a),(4674,a-2),(4688,b+7),(4692,b+15),(4699,b+2),(4712,b)]
    elif 5046<=f<=5077:
        # The last caption on the lantern still overlaps the original dive.
        # Preserve that move. Roll its short exposure spike into the paper.
        a=_meter('c45',5046);b=_meter('c46',5077)
        knots=[(5046,a),(5050,a+.5),(5060,a+44),(5062,a+43),
               (5073,b+3),(5077,b)]
    elif 5222<=f<=5246:
        a=_meter('c46',5222);b=_meter('c47',5246)
        knots=[(5222,a),(5228,a-6),(5242,b),(5246,b)]
    elif 5489<=f<=5516:
        a=_meter('c48',5489);b=_meter('c49',5516)
        knots=[(5489,a),(5494,a-3),(5501,a+15),(5506,b+5),(5511,b-2),(5516,b)]
    elif 5896<=f<=5937:
        a=_meter('c50',5896);b=_meter('c51',5937)
        knots=[(5896,a),(5905,a-17),(5918,a+34),(5920,a+34),(5935,b+2),(5937,b)]
    else:return _early_exposure(p,f)
    return _level(p,_curve(f,knots))


def canopy(t,mid=67.36):
    """the dark mat of the canopy goes by, and behind it lies the wide water"""
    if t<mid:return F('c12',t)
    y,x=yx();u=(t-mid)/.46;o=1.25*u**1.25;a=frame('c12',min(t,67.49));s_=map_coordinates_x(a,o*W);m=ss(1-o-.16,1-o+.02,x/W+.03*np.sin(y/H*2.6+.4));return s_*(1-m[...,None])+F('c13',t)*m[...,None]
def map_coordinates_x(a,dx):
    n=7;o=0.
    for i in range(n):
        d=min(int(dx+W*.045*(i/(n-1)-.5)),W);o=o+(np.concatenate([a[:,max(d,0):],np.repeat(a[:,-1:],max(d,0),1)],1) if d>0 else a)
    return o[:,:W]/n
F=frame
D=dict() # kept for later
SEQ=[ # until, what is seen
(38.90,lambda t:F('c05',t)),(39.38,lambda t:F('c05',t)),(39.54,lambda t:X2('c05','c06e',t,39.46,.06)),
 (1120/24,window_entry),
 (1155/24,lattice),
 (51.0,lambda t:F('c08',t)),
 (67.90,canopy),(73.90,lambda t:F('c13',t)),
 (76.95,reveal),(79.15,lambda t:F('c15',t)),(80.35,lambda t:dive('c15','c16',t,79.77,(.36,.93),(.30,.55),6.,3.6)),(83.205,lambda t:F('c16',t)),(87.163,lambda t:F('c17',t)),(90.10,lambda t:F('c18',t)),(91.40,lambda t:dive('c18','c19',t,90.72,(.34,.44),(.28,.55),5.,3.6)),
 (2280/24,lambda t:F('c19',t)),
 (2308/24,mirror),
 (2369/24,lambda t:F('c20',t)),
 (2399/24,turn_leaf),
 (114.35,seasons),(115.65,lambda t:dive(None,'c26',t,115.0,(.15,.86),(.50,.52),6.,3.4,fa=lambda q:seasons(min(q,114.86)))),(119.15,lambda t:F('c26',t)),(119.40,lambda t:lerp(F('c26',t),F('c27',t),sm(U(t,119.15,119.40)))),(123.15,lambda t:F('c27',t)),(2995/24,_gate),
 (127.05,lambda t:F('c28',t)),(128.75,doors),(130.41,lambda t:F('c29',t)),(134.91,lambda t:F('c30',t)),
 (141.65,lambda t:F('c31',t)),
 (3432/24,string_entry),
 (3533/24,_lake),
 (151.20,_lake),(159.20,lambda t:F('c36',t)),(162.65,lambda t:F('c35',t)),(163.90,lambda t:dive('c35','c37',t,163.28,(.16,.84),(.15,.32),5.,3.)),
 (169.95,lambda t:F('c37',t)),(171.25,lambda t:dive('c37','c39',t,170.62,(.50,.22),(.24,.45),7.,3.4)),(181.50,lambda t:F('c39',t)),(182.75,lambda t:settle('c39','c40',t,181.68,.12,1.0)),(191.90,lambda t:F('c40',t)),(192.95,lambda t:arrive('c40','c42',t,4618/24,.06,.40)),
 (4681/24,lambda t:F('c42',t)),
 (4713/24,tear),
 (202.55,lambda t:F('c43',t)),(203.85,lambda t:dive('c43','c44',t,203.22,(.615,.955),(.48,.42),7.,5.)),
 (206.35,lambda t:F('c44',t)),(207.55,lambda t:dive('c44','c45',t,206.95,(.30,.62),(.17,.22),5.5,4.6)),(210.25,lambda t:F('c45',t)),(211.55,lambda t:dive('c45','c46',t,210.88,(.32,.72),(.40,.25),6.,4.4)),
 (5222/24,lambda t:F('c46',t)),
 (218.50,moon_ink),
 (222.55,lambda t:F('c47',t)),(5360/24,_rest),
 (228.70,lambda t:F('c48',t)),
 (229.80,scroll),
 (239.70,lambda t:F('c49',t)),(240.95,lambda t:dive('c49','c50',t,240.32,(.05,.52),(.30,.86),5.,3.2)),
 (5896/24,lambda t:F('c50',t)),
 (5938/24,paper_hole),
 (999.,lambda t:F('c51',t))]


EARLY=picture
def picture(t):
    if t<15.62:return F('c00',t)*e(0.,1.6,t),1.
    if 32.39<=t<34.95:return (F('c03',t) if t<32.475 else F('c04',t)),1.-.4*e(34.0,34.9,t)           # through the smoke, straight on
    if t<38.9:return EARLY(t)
    if 54.73<=t<58.05:return F('c10',t),1.
    if 58.05<=t<59.25:return dive('c10','c11',t,58.62,(.585,.37),(.482,.58),6.5,5.),1.
    if 1477<=round(t*24)<=1515:return awning(t),1.
    if 51.0<=t<62.65:return EARLY(t)
    if 62.65<=t<66.9:return F('c12',t),1.
    p=next(g for b,g in SEQ if t<b)(t);k=1-e(254.75,255.86,t);return p*k,1.-.3*e(46.95,47.85,t) if t<51.3 else 1.
_picture=picture
# through the smoke of the burner into the paper: light rises evenly, it does not flare
SMOKE=dict(zip(range(774,787),(.97,.92,.84,.85,.98,1.09,1.12,1.01,.81,.87,.90,1.05,1.01)))
FLOW_G={int(k):v for k,v in json.load(open(os.path.join(HERE,'平光.json'),encoding='utf-8')).items()} if os.path.exists(os.path.join(HERE,'平光.json')) else {}      # 平光.py: no jump of brightness at a join
def picture(t):
    f=int(round(t*24));p,am=_picture(t);g=SMOKE.get(f,1.)*FLOW_G.get(f,1.)*{3627:.905,3628:.982}.get(f,1.);return (p*g if g!=1. else p),am
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as X
    os.makedirs(TMP,exist_ok=True);unpack();OUTF=ARG[1];print('missing:',' '.join(k for k in PICK if not have(k)),flush=True)
    if OUTF.endswith('.jpg'):
        L=[int(round(float(v)*24)) for v in ARG[2:]]
        with X(int(os.environ.get('QUAN_N','2'))) as p:R=[np.frombuffer(b,'u1').reshape(H,W,3) for b in p.map(one,L)]
        c=min(5,len(R));R+=[R[0]*0]*(-len(R)%c);im=Image.fromarray(np.concatenate([np.concatenate(R[i:i+c],1) for i in range(0,len(R),c)]));im.resize((min(2600,im.width),im.height*min(2600,im.width)//im.width),Image.LANCZOS).save(OUTF,quality=90)
    else:
        a,b=(float(ARG[2]),float(ARG[3])) if len(ARG)>3 else (0.,255.875);F0,F1=round(a*24),round(b*24)
        video=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-f','rawvideo',
               '-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-']
        if os.environ.get('QUAN_SILENT')=='1':
            video+=['-map','0:v','-an']
        else:
            video+=['-ss',str(F0/24),'-t',str((F1-F0)/24),'-i',SONGF,
                    '-map','0:v','-map','1:a','-c:a','aac','-b:a','256k']
        video+=['-c:v','libx264','-threads','2','-crf','14' if os.environ.get('QUAN_ONLY') else '15',
                '-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',OUTF]
        q=subprocess.Popen(video,stdin=subprocess.PIPE)
        with X(int(os.environ.get('QUAN_N','2'))) as p:
            for i,b_ in enumerate(p.map(one,range(F0,F1),chunksize=8)):
                q.stdin.write(b_)
                if i%480==0:print(f'{(F0+i)/24:.0f} s',flush=True)
        q.stdin.close()
        if q.wait():raise RuntimeError('ffmpeg encoding failed')
        print('done',OUTF)
