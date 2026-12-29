"""Open pedestrian crossing. Metres, +Y up, lower landing towards +Z.
Only numpy is needed to build or inspect the mesh. No GL context at import.
"""
import numpy as np

PAVE, STONE, RAIL, STEEL, INOX, BRASS, LENS, RECESS, NOSING, SLOT, DROP = range(11)
# Each light is specified once for both the housing and its optical reflection.
STATIONS = ((-1, -20.80), (1, -14.42), (-1, -8.05), (1, -1.67),
            (-1, 4.47), (1, 10.72))
Y = np.array([0., 1., 0.])
X = np.array([1., 0., 0.])
Z = np.array([0., 0., 1.])


def _grade(z):
    return -min(18., max(0., (z - 1.50) / .33)) * .155


def _unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def _lamp(side, z):
    return (side * 1.40, _grade(z) + 3.55, z)


class _Mesh:
    """Non-indexed position, normal, surface code. All faces wound outwards."""
    def __init__(self):
        self.rows = []

    def _emit(self, p, n, mat):
        p = np.asarray(p).reshape(-1, 3)
        a = np.empty((len(p), 7), 'f4')
        a[:, :3] = p
        a[:, 3:6] = np.asarray(n).reshape(-1, 3)
        a[:, 6] = mat
        self.rows.append(a)

    def box(self, centre, size, mat, slope=0.):
        # Tilts the local z axis along a flight of stairs.
        co, si = np.cos(slope), np.sin(slope)
        basis = np.array([[1., 0., 0.], [0., co, -si], [0., si, co]])
        r = .5 * np.asarray(size)
        a = np.array([[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,-1],[1,1,1],[1,-1,1]])
        pts = np.stack((a, np.roll(a, 1, 1), np.roll(a, 2, 1)))
        pts = np.concatenate((pts, -pts[:, ::-1]))
        normal = np.concatenate((basis, -basis))
        self._emit((pts * r) @ basis + centre, np.repeat(normal, 6, axis=0), mat)

    def beam(self, a, b, width, height, mat):
        a, b = np.asarray(a), np.asarray(b)
        d = b-a
        self.box((a+b)*.5, (width, height, np.linalg.norm(d)), mat,
                 np.arctan2(d[1], d[2]))

    def pipe(self, a, b, radius, mat, seg=10, caps=True):
        a, b = np.asarray(a), np.asarray(b)
        axis = _unit(b-a)
        tangent = _unit(np.cross(axis, X if abs(axis[0]) < .9 else Y))
        q = np.arange(seg)[:, None] * (2.*np.pi/seg)
        n = tangent*np.cos(q) + np.cross(axis,tangent)*np.sin(q)
        u = np.roll(n, -1, axis=0)
        p, r = a + n*radius, b + n*radius
        h, j = a + u*radius, b + u*radius
        self._emit(np.stack((p,h,j,p,j,r),1), np.stack((n,u,u,n,u,n),1), mat)
        if caps:
            self._emit(np.stack((h,p,np.broadcast_to(a,p.shape)),1), -axis, mat)
            self._emit(np.stack((r,j,np.broadcast_to(b,p.shape)),1), axis, mat)

    def dew(self, centres, sizes):
        # Instanced in numpy. Droplets hanging from the rolled lower lip.
        rings = np.array([[.035,-1.00],[.73,-.72],[1.,-.13],[.76,.43],[.46,.96]])
        q = np.arange(6)*np.pi/3
        n = np.stack((rings[:,0,None]*np.cos(q), np.tile(rings[:,1,None],(1,6)),
                      rings[:,0,None]*np.sin(q)), -1)
        m = np.roll(n,-1,axis=1)
        ns = np.stack((n[:-1],n[1:],m[1:],n[:-1],m[1:],m[:-1]),2).reshape(-1,3)
        scale = np.asarray(sizes)[:,None,None] * [1.,1.48,1.]
        self._emit(np.asarray(centres)[:,None,:] + scale*ns, _unit(ns/scale), DROP)

    def finish(self):
        return np.concatenate(self.rows)


def _slab(g):
    box = g.box
    for a,b,y in [(-24.,1.5,0.),(7.44,14.,-2.79)]:
        box((0,y-.136,(a+b)*.5),(4.4,.272,b-a),PAVE)
        # Narrow drainage channels with perforated covers.
        for s in (-1,1):
            box((s*1.931,y+.001,(a+b)*.5),(.083,.004,b-a),SLOT)
    for j in range(18):
        z = 1.5 + j*.33
        y = -(j+1)*.155
        box((0,y-.11,z+.165),(4.40,.22,.33),PAVE)
        # Raised anti-slip inlay, brushed front face and recessed traction cut.
        z += .33
        box((0,y-.010,z-.017),(4.04,.023,.038),NOSING)
        box((0,y+.0004,z-.056),(4.03,.002,.011),SLOT)
    box((0,-.010,1.483),(4.04,.023,.038),NOSING)
    box((0,.0004,1.444),(4.03,.002,.011),SLOT)

    # Side fascias, longitudinal structural channels, and the underside.
    slope = np.arctan2(-2.79,5.94)
    g.box((0,-1.775,4.47),(4.4,.336,np.hypot(5.94,2.79)),STEEL,slope)
    for a,b in [(-24.,1.5),(1.5,7.44),(7.44,14.)]:
        for s in (-1,1):
            for x,h,w,d,mat in [(2.122,.008,.156,.235,STONE),
                                (2.122,.135,.166,.028,INOX),
                                (2.064,-.336,.156,.413,STEEL),
                                (2.064,-.546,.231,.032,RAIL)]:
                g.beam((s*x,_grade(a)+h,a),(s*x,_grade(b)+h,b),w,d,mat)
    for z in (-21.8,-10.0,.63,8.19,13.28):
        y = _grade(z)
        box((0,y-.61,z),(4.22,.33,.46),STEEL)
        box((0,y-.79,z),(3.21,.06,.56),RAIL)
        for s in (-1,1):
            box((s*1.21,y-5.78,z),(.42,10.,.46),STONE)


def _rails(g):
    sections = np.r_[np.linspace(-24.,1.5,13),np.linspace(1.5,7.44,5)[1:],
                     np.linspace(7.44,14.,4)[1:]]
    rng = np.random.default_rng(241)
    beads, radii = [], []
    for s in (-1,1):
        for z in sections:
            p = np.array([2.113*s,_grade(z),z])
            g.box(p+Y*.173,(.15,.047,.179),RAIL)
            g.box(p+Y*.637,(.069,.942,.075),STEEL)
            g.box(p+Y*1.072,(.091,.068,.103),RAIL)
            g.box(p+Y*.366-X*s*.042,(.028,.148,.074),RAIL)
            g.box(p+Y*.360-X*s*.057,(.006,.074,.031),RECESS)
            for k in (-1,1):
                g.pipe(p+Y*.196+Z*k*.061,p+Y*.208+Z*k*.061,.012,INOX,6)
            # Short saddle and hand grip on the pedestrian side.
            g.pipe(p+Y*.882,p+Y*.882-s*X*.129,.017,RAIL,8)
            g.pipe(p+Y*.875-s*X*.129,p+Y*.962-s*X*.129,.017,RAIL,8)
        for a,b in zip(sections[:-1],sections[1:]):
            p = np.array([2.113*s,_grade(a),a])
            q = np.array([2.113*s,_grade(b),b])
            g.beam(p+Y*.245,q+Y*.245,.046,.059,STEEL)
            g.beam(p+Y*1.124,q+Y*1.124,.105,.054,RAIL)
            g.beam(p+Y*1.153,q+Y*1.153,.099,.007,INOX)
            for h in [.413,.575,.737,.899]:
                g.pipe(p+Y*h,q+Y*h,.0075,RAIL,6,False)
            shift = .963*Y-s*.129*X
            g.pipe(p+shift,q+shift,.026,INOX,14)
            for u in rng.uniform(.06,.94,9):
                r = rng.uniform(.0019,.0051)
                beads.append(p+(q-p)*u+shift-(.024+r*.54)*Y)
                radii.append(r)
    g.dew(beads,radii)


def _fixtures(g):
    for s,z in STATIONS:
        p = np.array(_lamp(s,z))
        b = np.array([s*2.264,_grade(z),z])
        g.box(b-.214*Y,(.211,.515,.227),STEEL)
        g.pipe(b-.442*Y,b+.55*Y,.092,STEEL,12)
        g.pipe(b+.50*Y,b+3.37*Y,.061,RAIL,12)
        for h in [.523,.568,1.126,3.132]:
            g.pipe(b+h*Y,b+(h+.026)*Y,.074,INOX,12)
        # Radius bend capped by an opaque rain visor.
        t = np.linspace(0.,np.pi*.5,9)
        arc = [b+.337*s*(np.cos(a)-1)*X+(3.345+.337*np.sin(a))*Y for a in t]
        for u,v in zip(arc,arc[1:]):
            overlap = _unit(v-u)*.0065
            g.pipe(u-overlap,v+overlap,.061,RAIL,12,False)
        g.pipe(arc[-1],p+Y*.132,.061,RAIL,12)
        g.box(p+Y*.119,(.188,.092,.196),RAIL)
        g.box(p+Y*.079,(.910,.066,.276),STEEL)
        g.box(p+Y*.046,(.936,.018,.285),RAIL)
        g.box(p+Y*.022,(.813,.045,.198),LENS)
        for d in (-1,1):
            g.box(p+d*X*.419+Y*.022,(.023,.046,.202),RAIL)
            g.box(p+d*Z*.108+Y*.026,(.827,.036,.018),BRASS)


def build():
    g = _Mesh()
    _slab(g)
    _rails(g)
    _fixtures(g)
    return g.finish()


_VERTEX = """#version 330
uniform mat4 vp;
in vec3 inPos, inNormal;
in float inMat;
out vec3 P, N;
flat out int m;
void main(){
    P = inPos;
    N = inNormal;
    m = int(inMat+.5);
    gl_Position = vp*vec4(P,1.);
}
"""

_FRAG = """#version 330
uniform vec3 eye;
uniform float clockB, memory;
in vec3 P, N;
flat in int m;
out vec4 frag;
const vec3 stations[6]=vec3[6](LAMPS);

float hash21(vec2 p){
    vec3 h=fract(p.xyx*vec3(.1031,.11369,.13787));
    h+=dot(h,h.yzx+19.19);
    return fract((h.x+h.y)*h.z);
}
float grain(vec2 p){
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),
               mix(hash21(i+vec2(0,1)),hash21(i+vec2(1)),f.x),f.y);
}
vec2 raindrop(vec2 uv){
    // Rings are attached to the floor, with no screen-space swimming.
    vec2 i=floor(uv), w=fract(uv)-.5;
    float seed=hash21(i);
    float t=fract(clockB*1.67+seed);
    w-=.23*(vec2(hash21(i+31.),hash21(i-17.))-.5);
    float r=length(w), d=r-.34*t;
    float wave=sin(d*133.)*exp(-d*d*628.)*smoothstep(0.,.09,t)*(1.-t);
    return w*inversesqrt(.0001+r*r)*wave*step(.24,seed);
}
float railY(float z){
    return -clamp((z-1.5)/.33,0.,18.)*.155;
}
void main(){
    bool gone=(clockB>=17.429&&clockB<22.051)||(clockB>=169.633&&clockB<178.987);
    float lip=abs(P.z+5.0)-2.13;
    if(gone&&lip<.0)discard;
    vec3 v=normalize(eye-P);
    vec3 n=normalize(N);
    if(dot(v,n)<0.) n=-n;
    float dist=length(eye-P);
    vec3 warm=mix(vec3(1.,.684,.379),vec3(1.,.758,.488),memory);
    vec3 sky=mix(vec3(.074,.130,.211),vec3(.426,.392,.345),memory);
    vec3 mist=mix(vec3(.009,.022,.047),vec3(.224,.198,.164),memory);
    vec3 c=vec3(0.);
    bool flatRoad=m==0 && n.y>.97;
    bool steps=P.z>1.5 && P.z<7.44;
    float up=max(n.y,0.);
    vec3 al=vec3(.103,.136,.159);
    float gloss=.38;
    float width=.13;
    float puddle=0., marks=0.;
    vec2 uv=P.xz;
    if(flatRoad){
        float aa=max(.00015,length(fwidth(uv)));
        vec2 joint=vec2(P.x/1.036,(P.z-1.50)/1.275);
        vec2 seam=abs(fract(joint+.5)-.5)*vec2(1.036,1.275);
        float cut=steps?10.:min(seam.x,seam.y);
        float gap=(1.-smoothstep(.0008,.0031+.43*aa,cut))*min(1.,.007/aa);
        float broad=grain(uv*vec2(3.8,2.4));
        float stone=grain(uv*28.);
        float fine=(grain(uv*181.)-.5)*(1.-smoothstep(.001,.013,aa));
        // Two old paths polished by foot traffic. The aggregate catches
        // light between the abrasion and the brushed steel nosing.
        marks=1.-smoothstep(.12,.59,abs(abs(P.x)-.661+.218*(broad-.5)));
        float tread=steps?fract((P.z-1.50)/.33):.52;
        marks*=smoothstep(.13,.52,tread)*(1.-smoothstep(.77,.97,tread));
        float wet=.58*grain(uv*vec2(1.57,2.21))+.25*broad+.17*stone;
        puddle=smoothstep(.38,.58,wet+.057*marks);
        vec2 wind=vec2(grain(uv*vec2(7.,56.)),grain(uv*vec2(17.,85.)+19.))-.5;
        vec2 rain=raindrop(uv*2.61)*.076*(1.-memory);
        vec2 slope=(wind*(.055-.021*puddle)+rain)*(1.-smoothstep(.006,.065,aa));
        n=normalize(vec3(slope.x,1.,slope.y));
        al=vec3(.096,.124,.153)*(.74+.29*broad+.19*stone+.14*fine);
        al*=1.-.19*puddle-.08*marks;
        al*=1.-.78*gap;
        gloss=(.34+.51*puddle+.15*marks)*(1.-.88*gap);
        width=mix(.091,.021,puddle);
    }else if(m==0 || m==1){
        float textureB=grain(P.xy*22.+P.z);
        al=vec3(.086,.099,.114)*(.79+.38*textureB);
        if(m==0 && steps) al*=.69+.27*smoothstep(.0,.07,mod(-P.y,.155));
        gloss=.12;
    }else if(m==2){
        al=vec3(.075,.099,.122);gloss=.57;width=.082;
    }else if(m==3){
        al=vec3(.040,.055,.073);gloss=.16;
    }else if(m==4){
        al=vec3(.185,.227,.241);gloss=.76;width=.066;
    }else if(m==5){
        al=vec3(.35,.219,.083);gloss=.63;
    }else if(m==6 || m==7){
        float tube=m==6?1.:.37;
        c=warm*tube*(1.-.35*memory)*(m==6?4.25:1.26);
        al=vec3(.13);gloss=.02;
    }else if(m==8){
        float wear=grain(P.xz*vec2(25.,219.));
        float rib=sin(P.z*903.)*(1.-smoothstep(.0007,.005,fwidth(P.z)));
        al=vec3(.284,.266,.210)*(.83+.26*wear+.103*rib);
        gloss=.53;width=.125;
    }else if(m==9){
        float slot=abs(fract(P.z*20.0)-.5);
        float bars=steps?0.:smoothstep(.25,.32,slot)*smoothstep(.0,.01,abs(abs(P.x)-1.931));
        al=vec3(.015,.022,.032)+bars*.084;
        gloss=.12+.35*bars;
    }else if(m==10){
        al=vec3(.021,.046,.075);gloss=1.25;width=.134;
    }
    vec3 r=reflect(-v,n);
    float fres=pow(1.-clamp(dot(v,n),0.,1.),4.);
    float rim=smoothstep(-.1,.66,r.y);
    float edge=1.-smoothstep(.0,.42,2.13-abs(P.x));
    float occl=flatRoad?1.-.43*edge:1.;
    c+=al*sky*(.37+.62*up)*occl;
    c+=sky*(.026+.135*fres)*gloss*(.08+.92*rim);
    if(!flatRoad){
        float horizon=exp(-22.*r.y*r.y);
        c+=sky*(.04+.33*horizon)*gloss;
        c+=warm*(.034+.19*memory)*pow(max(0.,dot(r,normalize(vec3(-.5,.36,-1.)))),12.)*gloss;
    }
    // The reflected sky stays quiet. Each real luminaire paints a narrow
    // streak whose angular spread grows mainly along the wet surface.
    vec3 lamp=warm*(1.-.31*memory);
    for(int j=0;j<6;j++){
        vec3 delta=stations[j]-P;
        float dd=max(dot(delta,delta),.09);
        float inv=inversesqrt(dd);
        vec3 l=delta*inv;
        float pool=1./(1.+dd*.144);
        float nl=max(dot(n,l),0.);
        c+=lamp*al*pool*nl*.85;
        float shine=0.;
        if(flatRoad){
            float lh=length(l.xz);
            vec2 axis=l.xz/max(lh,.001);
            float across=dot(r.xz,vec2(-axis.y,axis.x));
            float elev=r.y*lh-length(r.xz)*l.y;
            float ax=across/(width+.25*inv);
            float ay=elev/(.24+.54*width);
            float face=smoothstep(-.24,.27,dot(axis,r.xz));
            float strip=exp2(-ax*ax-ay*ay);
            float halo=exp2(-ax*ax*.14-ay*ay*.61);
            shine=(.76*strip+.12*halo)*face*(.41+.75*fres)*(.55+.78*puddle);
        }else{
            float brdf=clamp(dot(r,l),0.,1.);
            shine=pow(brdf,1.6/(width*width))*(.62+.62*fres)+.082*pow(brdf,8.);
        }
        c+=lamp*gloss*shine*(.24+pool*1.73)*smoothstep(.005,.077,inv);
    }
    if(flatRoad || m==8 || m==0){
        // Recessed lamps on the posts, confined to the edges.
        float pitch=P.z<1.5?2.125:(P.z<7.44?1.485:6.56/3.);
        float start=P.z<7.44?1.5:7.44;
        float post=start+floor(.5+(P.z-start)/pitch)*pitch;
        vec3 d=vec3(2.056-abs(P.x),railY(post)+.36-P.y,post-P.z);
        float side=exp(-abs(d.x)*2.18-d.z*d.z*3.26);
        c+=lamp*side*(al*.74+gloss*.036);
    }
    if(m==10) c+=sky*(.3+1.29*fres);
    float air=1.-exp(-.021*max(dist-2.,0.));
    if(gone){
        float line=exp(-abs(lip-.027)*91.);
        c+=vec3(1.1,.5,.145)*line*(.31+.59*grain(P.xz*7.));
    }
    frag=vec4(mix(c,mist,air),1.);
}
""".replace("LAMPS",", ".join("vec3(%.5f,%.5f,%.5f)" % _lamp(s,z) for s,z in STATIONS))


class Bridge:
    def __init__(self,ctx):
        self.program=ctx.program(vertex_shader=_VERTEX,fragment_shader=_FRAG)
        self.buffer=ctx.buffer(build().tobytes())
        self.vao=ctx.vertex_array(self.program,[(self.buffer,'3f 3f 1f','inPos','inNormal','inMat')])

    def draw(self,vp,eye,time,light):
        p=self.program
        p['vp'].write(np.asarray(vp,dtype='f4').T.copy().tobytes())
        p['eye'].value=tuple(map(float,eye))
        p['clockB'].value=float(time)
        p['memory'].value=float(light)
        self.vao.render()

    def release(self):
        self.vao.release()
        self.buffer.release()
        self.program.release()

