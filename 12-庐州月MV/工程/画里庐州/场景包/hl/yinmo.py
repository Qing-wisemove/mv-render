"""The image dries in place. The cloth and the lake are both Cycles renders.
No screen space transition graphic. Intersect the same ray with the silk and
with the c13 gate, including its small tilt, and use the wet side's colour
at that spot on the return. All noise is measured on silk, in thread space.
"""
import struct,zlib
def load_rgb(p):
    im=bpy.data.images.load(os.path.abspath(p),check_existing=False)
    try:
        im.colorspace_settings.name='Non-Color'
        w,h=im.size
        if (w,h)!=(W,W*9//16):raise ValueError("image dimensions: "+p)
        v=np.empty((h,w,4),'f')
        im.pixels.foreach_get(v.ravel())
        return v[::-1,:,:3].copy()
    finally:
        bpy.data.images.remove(im)
def save_rgb(p,v):
    h,w,_=v.shape
    def chunk(tag,d):
        return struct.pack('>I',len(d))+tag+d+struct.pack('>I',zlib.crc32(tag+d))
    a=np.clip(v*255+.5,0,255).astype('uint8').reshape(h,w*3)
    lines=np.pad(a,((0,0),(1,0))).tobytes()
    with open(p+'.part','wb') as dst:
        dst.write(b'\x89PNG\r\n\x1a\n')
        dst.write(chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0)))
        dst.write(chunk(b'IDAT',zlib.compress(lines,3)))
        dst.write(chunk(b'IEND',b''))
    os.replace(p+'.part',p)
def sample(v,x,y,cubic=False):
    h,w=v.shape[:2]
    x=np.clip(x,0,w-1.0002);y=np.clip(y,0,h-1.0002)
    i=x.astype('i');j=y.astype('i')
    a=x-i.astype('f');b=y-j.astype('f')
    if cubic:
        a=a*a*(3.-2.*a)
        b=b*b*(3.-2.*b)
    if v.ndim==3:a=a[...,None];b=b[...,None]
    return (1.-b)*((1.-a)*v[j,i]+a*v[j,i+1])+b*((1.-a)*v[j+1,i]+a*v[j+1,i+1])
def blur1(a,r,axis):
    pad=[(0,0)]*a.ndim;pad[axis]=(r+1,r)
    s=np.cumsum(np.pad(a,pad,mode='edge'),axis=axis,dtype='f')
    z=2*r+1
    return (s[:,z:]-s[:,:-z])/z if axis==1 else (s[z:]-s[:-z])/z
def soften(a,r):
    return blur1(blur1(a,r,1),r,0)
def silk_pose(f):
    # lib.camera applies a Gaussian filter to its marks before keying.
    # Match that exact sampling at the centre of the shutter, not just
    # the unfiltered position of the dolly.
    if f<=104:
        return room_marks(f)[:4]
    k=[]
    for i in range(f-5,f+6):
        p,d,_,ln,_,_=room_marks(i)
        k.append([*p,*(p+d),ln])
    v=soft(np.array(k),.036)[5]
    p=v[:3]
    d=v[3:6]-p
    d=d/np.linalg.norm(d)
    up=A([0.,-d[2],d[1]])
    return p,d,up,v[6]

def uv_rays(f):
    # Upper sky and the desk are a single piece. The part of this sheet
    # where the living bridge exists is entirely below the bend.
    H=W*9//16
    p,dir_,up,l=silk_pose(f)
    x=((np.arange(W,dtype='f')+.5)/W-.5)[None,:]*float(36/l)
    y=(H*.5-.5-np.arange(H,dtype='f'))[:,None]*float(36/l/W)
    dy=float(dir_[1])+y*float(up[1]);dz=float(dir_[2])+y*float(up[2])
    c,s=cos(TILT),sin(TILT)
    centre=A(place(HU,HV))+.0008*Z
    dp=centre-p
    depth=float(c*dp[2]-s*dp[1])/(c*dz-s*dy)
    for j in range(2):
        u=(float(p[0])+x*depth)/SW+.5
        v=HV+((float(dp[1])-dy*depth)*c+(float(dp[2])-dz*depth)*s)/SH
        if j==0:depth=depth+.0011*c*np.sin(14.*u+37.*v)/(c*dz-s*dy)
    # Invert the two integer crop offsets in muhua.py. Project into the
    # chosen frame's gate, not the gate of the preceding frame.
    b,foc=map(float,FOCUS46[f+6,3:5])
    b=radians(b-ALPHA0)
    qy=(HV-v)*SH/DP
    dep=cos(b)+qy*sin(b)
    sx=.5+(u-HU)*SW/DP*foc/(36*dep)
    sy=.5-((qy*cos(b)-sin(b))*foc/(36*dep))*(W/H)
    return u,v,sx,sy

def print_on_silk(wet,dry,f):
    H=W*9//16
    u,v,x,y=[np.asarray(q,'f') for q in uv_rays(f)]
    if f>104:
        # The second sample footprint would otherwise abruptly soften the
        # rail. Compensate for the bilinear filter before the UV pull.
        k=(.193+.078*(f==105))*(1.-.53*e(107.,116.,f))
        for axis in (0,1):
            wet=wet+k*(2.*wet-np.roll(wet,1,axis)-np.roll(wet,-1,axis))
        wet=sample(np.clip(wet,0.,1.),x*W-.5,y*H-.5)
    elif f>=101:
        wet=wet+(.115*e(100.,105.,f))*(soften(wet,1)-wet)
    # Small directional patches aligned with the wash. No temporal seeds.
    def pigment(nx,ny,seed):
        n=np.random.default_rng(seed).uniform(-1.,1.,(ny+9,nx+9)).astype('f')
        px=4+(u+.005*np.sin(21*v+u*8))*nx
        py=4+(v+.004*np.sin(33*u-11*v))*ny
        return sample(n,px,py,True)
    pool=.69*pigment(9,23,160)+.41*pigment(25,33,638)+.21*pigment(63,77,417)
    fleck=pigment(183,336,77)
    warp=pigment(389,29,71)
    fibre=pigment(56,624,100)
    rough=.91*pool+.22*fleck+.16*warp+.12*fibre
    # The stain starts on near reflections. The piles take the ink up
    # to the floor timbers. Vermilion comes through on each slat. Hills
    # and low cloud wet the last clear fibres from behind the tower.
    lum=dry@np.array([.235,.661,.104],'f')
    ink=ss(.347,.098,lum)
    wdepth=ss(.745,.833,v)
    river=ss(.730,.767,v)
    diff=.5*(1.-np.cos(u*10.+v*4.1))
    truss=ss(.666,.700,v)*ss(.753,.721,v)
    onset=105.9+2.2*diff+3.35*rough
    onset=onset-river*(4.4+3.75*wdepth)-1.7*truss*ink
    onset-=ss(.607,.502,v)*4.4
    onset-=1.4*ss(.11,.018,np.minimum(u,1.-u))
    # Horizontal dragging in water; the cross grain in the sky stops it.
    onset+=.49*river*fibre-.63*ink
    edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    support=ss(.0,.042,edge)
    hue=ss(.025,.15,wet[...,0]-wet[...,1])
    onset+=hue*(1.75-.45*ink)
    # Hang on to the sky light until the low bank of cloud covers it.
    onset=np.maximum(onset,96.+2.2*ss(.749,.699,v))
    weight=ss(onset,onset+7.6+.87*pool,float(f))
    weight=np.maximum(weight,ss(112.,119.,float(f)))
    if f>104:weight=1.-(1.-weight)*support
    if f<103:
        inside=ss(.005,.053,np.minimum(u,1.-u))
        weight*=inside
    spread=max(1,int(W/600+.5))
    weight=.74*weight+.26*soften(weight,spread)
    # Restore broken strokes ahead of the lighter pools. Darkened wet
    # boundary is local to the colour field rather than a second silhouette.
    b=weight*(1.-weight)
    shadows=np.maximum(0.,soften(lum,spread*3)-lum)
    stamp=np.clip(weight+1.26*shadows*b,0.,1.)
    pre=blur1(wet,spread*3,1)
    drag=wet+(pre-wet)*(river*b*1.53)[...,None]
    comp=drag+(dry-drag)*stamp[...,None]
    tone=1.-b*(.117+.11*rough-.048*fleck+.041*warp)
    comp*=tone[...,None]
    return comp

