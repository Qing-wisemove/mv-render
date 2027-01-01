"""The room of the last act: a window, the painting that hangs before it and runs down on to the desk. Needs lib.py. Metres; the window is the plane y=0, the night is at y>0, we are at y<0.
path(s,slip): the line of the silk, s = metres from its upper edge. place(u,v,slip) -> world point of a place on the painting (v from the top)."""
import json
from mathutils import Matrix
HJ=json.load(open(os.path.join(here,'hua','hua.json')));SW=.66;SH=1.10;DZ=.74;YH=-.055;FOLD=.485;RB=.045;TILT=math.radians(3.)
# near her every painting has a place that is painted three times as fine (hua/jin): it comes by itself wherever hua/<name>.png is loaded
JN=json.load(open(os.path.join(here,'hua','jin','jin.json')));_img0=M.img
class _Two:
    def __init__(s,o,im):s.outputs=[o];s.image=im
def _img(s,file,uv=None,cs='sRGB',ext='CLIP',seq=None):
    q=_img0(s,file,uv,cs,ext,seq);f=os.path.join(here,'hua','jin',os.path.basename(file))
    if not file.replace('\\','/').startswith('hua/') or not os.path.exists(f):return q
    (u0,u1),(v0,v1)=JN['u'],JN['v'];mp=s.n('Mapping',{'Vector':uv or s.co('UV'),'Location':(-u0/(u1-u0),-v0/(v1-v0),0),'Scale':(1/(u1-u0),1/(v1-v0),1)}).outputs[0];p=_img0(s,f,mp,cs,'EXTEND');x,y,_=s.n('SeparateXYZ',{0:mp}).outputs
    b=s.mt('MINIMUM',s.mt('MINIMUM',x,s.sub(1.,x)),s.mt('MINIMUM',y,s.sub(1.,y)));return _Two(s.mix(s.step(b,.003,.02),q.outputs[0],p.outputs[0]),q.image)
M.img=_img
def path(s,slip=0.):
    """hangs, turns over a soft bend, lies on the desk that slopes a little towards us. returns y,z and the normal that looks into the room / up"""
    s=np.asarray(s,float)+slip-FOLD;arc=(math.pi/2-TILT)*RB;a=np.clip(s/RB,0,math.pi/2-TILT)
    y=np.where(s<0,YH,YH-RB*(1-np.cos(a)));zb=DZ+.004+RB*(1-math.sin(math.pi/2-TILT));z=np.where(s<0,DZ+.004+RB-s,DZ+.004+RB-RB*np.sin(a));o=np.maximum(s-arc,0);y=y-o*math.cos(TILT);z=z-o*math.sin(TILT)
    return y,z,a
def place(u,v,slip=0.):y,z,a=path(v*SH,slip);return Vector((float((u-.5)*SW),float(y),float(z)))
def desk():
    B=Bag()
    for i in range(5):
        q0,q1=.02+.17*i,.02+.17*i+.1685;V=[(x,-q*math.cos(TILT),DZ-q*math.sin(TILT)-h) for x in(-.875,.875) for q in(q0,q1) for h in(.041,.001)];B.add(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o=B.done(wood('desk',(.024,.013,.009),(.105,.058,.036),0,7,.36,.5,(.15,.092,.060)));bevel(o,.003,3);return o
LEAVES=[]
def swing(a1,a2):
    """turn the two leaves: degrees from shut"""
    for n,hx,sg in LEAVES:n.matrix_world=Matrix.Translation(hx)@Matrix.Rotation(math.radians(a1 if sg>0 else a2),4,'Z')@Matrix.Translation(-hx)@Matrix.Rotation(math.pi,4,'Z')
def window(ang=(58,-101)):
    """his window, the very one of c02 and c19: the same two papered lattices, the old hole in one of them, swung open outwards; the painting hangs in the opening from the lintel"""
    global HOLEPAPER
    s2=open(os.path.join(here,'c02.py'),encoding='utf-8').read();g=globals();n0=set(S.collection.objects);k_=(g.get('SUN'),g.get('N'));exec("HX,HZ=.045,1.36",g);exec(s2[s2.index('# ---- paper'):s2.index('# ---- the room')],g);g['SUN'],g['N']=k_
    for q in('WET','WET2','WET3','WET4'):V_(PAPER,q).default_value=.034
    for q in('HOLE','HOLE2'):V_(PAPER,q).default_value=.0165
    R180=Matrix.Rotation(math.pi,4,'Z')
    for o in [q for q in S.collection.objects if q not in n0]:
        me=o.data;V=np.array([v.co for v in me.vertices]);F=[tuple(p.vertices) for p in me.polygons]
        if np.ptp(V[:,0])<1e-6:continue
        for sg in(-1,1):
            keep=[f for f in F if (V[list(f),0].mean()*sg>.0)];ix=sorted({i for f in keep for i in f});mp={a:b for b,a in enumerate(ix)}
            if not keep:continue
            VV=V[ix].copy();VV[:,0]=np.clip(VV[:,0]*sg,.0,1.03)*sg if o is not None else VV[:,0];n=mesh(VV,[tuple(mp[i] for i in f) for f in keep],me.materials[0],me.polygons[0].use_smooth);hx=Vector((-sg*1.02,.05,0));a=math.radians(ang[0] if sg>0 else ang[1]);n.matrix_world=Matrix.Translation(hx)@Matrix.Rotation(a,4,'Z')@Matrix.Translation(-hx)@R180;LEAVES.append((n,hx,sg))
            if len(o.modifiers):bevel(n,.0022,2)
        bpy.data.objects.remove(o)
    oak=wood('casing',(.014,.0095,.008),(.056,.037,.028),2,22,.5,.7,(.072,.054,.043));B=Bag()
    for x in(-1.075,1.075):B.box((x,.03,1.44),(.075,.10,1.32))
    B.box((0,.03,.815),(2.24,.15,.055));B.box((0,.03,2.085),(2.24,.11,.08));bevel(B.done(oak),.003,3);B=Bag()
    for a_,b_ in(((-2.36,.03,1.5),(2.5,.12,3.0)),((2.36,.03,1.5),(2.5,.12,3.0)),((0,.03,.39),(2.3,.12,.80)),((0,.03,2.65),(2.3,.12,1.06))):B.box(a_,b_)
    B.done(plain('lime',(.20,.20,.19),(.36,.355,.33),1.6,.9,.5,.004));B=Bag();zr=DZ+.004+RB+FOLD+.010
    B.tube([(-.40,YH+.004,zr),(.40,YH+.004,zr)],.0085,16,True);B.done(oak,True);B=Bag()
    for sg in(-1,1):B.tube([(sg*.36,YH+.004,zr+.006),(sg*.20,YH+.012,zr+.33),(sg*.20,.0,2.05)],.0016,6)
    B.done(plain('cord',(.10,.08,.05),(.22,.18,.12),60,.9,.3))
