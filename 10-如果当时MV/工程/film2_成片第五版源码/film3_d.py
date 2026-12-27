"""《如果当时》08—11.  All keys in song seconds, all distances in metres."""
import sys, math
from math import sin, cos, pi, atan2, exp, tan
import numpy as np
import moderngl as mg

import kit
from pathlib import Path
if 'mat_d.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_d.glsl')
from kit import (I4, PAL, nz, V3, sm, box, beam, grid, lathe, tube, place,
                 rot, umb, lerp, mixpal, run)
import sets
import hero
import gong

IN, LAMP, LOTUS, FLIGHT, OUT = 2813/24, 3108/24, 3415/24, 3720/24, 4044/24


def cached(s, name, build):
    k = ('d', name)
    if k not in s.set_:
        s.set_[k] = build()
    return s.set_[k]


def path(*keys):
    """Cubic camera rails. Pack all the independent channels into one lookup."""
    p = np.array(keys, float)
    ts, values = p[:, 0], p[:, 1:]
    vel = np.zeros_like(values)
    vel[1:-1] = (values[2:]-values[:-2])/(ts[2:]-ts[:-2])[:, None]
    def sample(t):
        i = min(max(int(ts.searchsorted(t))-1, 0), len(ts)-2)
        h = ts[i+1]-ts[i]
        u = min(max((t-ts[i])/h, 0.), 1.)
        return (values[i] + (values[i+1]-values[i])*(u*u*(3-2*u))
                + (vel[i]*(1-u)-vel[i+1]*u)*(u*(1-u)*h))
    return sample


def palette(season, **kw):
    p = PAL[season].copy()
    p.update({k: np.asarray(v, float) if isinstance(v, tuple) else v for k, v in kw.items()})
    return p


DUSK = palette('winter', skA=(.32,.387,.46), skB=(.085,.115,.174),
    upC=(.35,.39,.50), dnC=(.10,.12,.14), glow=(.46,.32,.20),
    sun=(.97,.19,.20), skyE=(.47,.57,.75), fogK=.017, fogM=.67)
JADE = palette('summer', skA=(.70,.78,.654), skB=(.17,.37,.52),
    sun=(.028,.213,-.975), upC=(.45,.66,.58), dnC=(.076,.145,.13),
    glow=(1.74,1.14,.58), skyE=(.70,.85,.91), sunE=(3.38,2.73,1.63),
    fogK=.0043, fogM=.57, m1=(.28,.44,.42), m2=(.48,.59,.52))
STORM = palette('summer', skA=(.44,.565,.61), skB=(.063,.095,.16),
    sun=(.94,.24,-.25), upC=(.50,.62,.68), dnC=(.15,.22,.265), fr=.34,
    skyE=(.76,.99,1.14), sunE=(1.28,1.29,1.25), glow=(.75,.70,.64),
    m1=(.20,.29,.33), m2=(.34,.42,.47), fogK=.018, fogM=.89)


# Extend the stage water in a private program. The gold and the two trains
# of capillary waves perturb the same reflected world as the hull wake.
_GOLD = """
if(T>=153.0){
    c=mix(c,vec3(.016,.068,.057),.87*smoothstep(.08,.2,abs(s.x+s.y)));
    c+=vec3(.56,.68,.62)*foam*(.51+.67*vn(w.xz*48.+T));
}
if(T<142.30){
    vec2 p=w.xz;
    float lag=lamp.x-p.x;
    float lane=-4.23-2.94*exp(-max(p.x,0.)*.38)+.27*sin(p.x*1.34)*smoothstep(.4,6.,lag);
    float y=p.y-lane;
    float r=fbm(p*vec2(2.1,3.8)+T*vec2(-1.,.6));
    float g=vn(p*vec2(33.,15.)+vec2(-1.23*T,.34*T)),u=vn(p*vec2(113.,33.)-T);
    float j=sin(49.*p.x+18.*r+4.*g-6.*T+2.*sin(12.*p.y+T)+sin(7.*p.x-T*3.));
    float b=exp(-pow(abs((y+(r-.5)*.49)/(.075+.42*r)),2.));
    float line=smoothstep(-.21,.68,lag)*smoothstep(-.5,.8,p.x)
        *smoothstep(.0,.8,(T-121.38)*5.6-p.x)*smoothstep(132.,128.,T);
    float sheen=b*line*mix(1.,.51,smoothstep(4.,17.,p.x))*(.026+smoothstep(.29,.94,j)*smoothstep(.38,.63,.42*r+.30*g+.28*u)*3.15
        +smoothstep(.71,.91,g)*u*1.8);
    sheen+=line*b*smoothstep(.65,.86,u)*smoothstep(.54,.70,g)*7.9;
    float k=length(vec2(lag*.59,p.y-lamp.z));
    c+=vec3(1.,.434,.083)*(sheen+exp(-2.5*k)*(.11+1.8*max(.0,j)*g));
}
"""
_RINGS = """
float foam=0.;
if(T>142.3){
    s*=1.77+.46*sin(3.17*w.x+T);
}
if(T>153.0){
    for(int i=0;i<16;i++){
        vec3 k=taps[i];
        float a=T-k.z;
        if(a<=0.||a>2.9)continue;
        vec2 h=w.xz-k.xy;
        float r=length(h), z=r-.48*a+.013*(vn(w.xz*10.+T*.42)-.5);
        if(abs(z)<.43){
            float m=exp(-z*z*64.-a*.98)*sin(z*88.)*smoothstep(.0,.065,a);
            s+=.48*m*h/max(r,.001);
            foam+=exp(-a*1.08)*(exp(-z*z*4300.)+.31*exp(-pow(abs(z+.065),2.)*5300.));
            foam+=1.5*exp(-a*12.-r*r*340.);
        }
    }
}
"""


def water_pass(s, cm, vp, eye, t, q):
    """One mirrored pass, then one depth-tested water pass. No global shader changes."""
    def build():
        f = kit.FW.replace('uniform float softk=', 'uniform float softk=.3*').replace('void main(){', 'uniform vec3 lamp,taps[16];void main(){')
        wake = Path(__file__).with_name('wake.glsl').read_text(encoding='utf8')
        f = kit.rp(f, 'void main(){', wake+'\nvoid main(){')
        f = kit.rp(f, 'vec2 wk=wake(w.xz,amp);', '''
            vec2 hull=vec2(bt.y-(T-bt.z)*bt.w,bt.x);
            vec2 wk=scull(w.xz,hull,-bt.w,T,0,0.,fwidth(w.xz))/.55;''')
        f = f.replace('vec3 nn=normalize(', _RINGS+'vec3 nn=normalize(')
        z_ = 'abs(rd.z)>.02?clamp((zr-w.z)/rd.z,.05,30.):12.'
        if f.count(z_) != 1: raise SystemExit('water: the reach of the reflection has changed')
        f = f.replace(z_, '(T<121.2&&rd.z>-.02)?9.:'+z_)      # looking straight down: the same reach as in the hero shot, so its last frame and this first one agree
        f = f.replace('o=vec4(air(c,w,eye),1);', _GOLD+'o=vec4(air(c,w,eye),1);')
        prog = s.c.program(vertex_shader=kit.VQ, fragment_shader=f)
        return prog, s.c.vertex_array(prog, [])
    p, va = cached(s, 'water', build)
    ob = q['pond']
    m = vp.copy()
    m[:, 1] *= -1.
    other = dict(q, draw=[f for f in q['draw'] if f is not water_pass and f is not drizzle])
    if 'bank_only' in ob:
        # The close crop sees only the water beyond the stair. Keep a stray
        # sliver of red from surviving after the carrier leaves the frame.
        other.update(umbs=[],things=ob['bank_only'])
    rc = s.world(s.rf, m, eye*[1,-1,1], t, other, q['pal'],
                 cm['Ls'], cm['Le'], cm['LV'].T, 0)
    if q.get('snow', 0) > 0:
        s.flakes(s.rf, rc, 2*tan(q['fov']*.5)/s.H, s.t0, other)
    s.main[1].use()
    s.c.enable_only(mg.DEPTH_TEST)
    rb = s.rf[0]
    rb.build_mipmaps()
    rb.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR
    rb.use(0)
    # takes over the reflection just as soft as the hero shot left it, then clears
    s.put(p, **cm, iVP=np.linalg.inv(vp).T, RB=0, RA=0, mixk=0., softk=float(kit.zhi.ON*(1.-.7*sm(117.5,120.6,t))),
          lamp=tuple(ob.get('lamp', (1000.,0.,0.))), per=ob.get('per', 2.4),
          rk=float(ob.get('rk',.12)), bt=ob.get('bt',(0.,0.,1e6,1.)),
          wl=ob.get('wl',(-78.,78.)), wl2=(-82.,82.), zr=ob.get('zr',-9.2),
          dpA=ob.get('deep',(.013,.021,.027)))
    if 'taps' in p and 'taps' in ob:
        p['taps'].write(ob['taps'])
    va.render(vertices=3)


def drizzle(s, cm, vp, eye, t, q):
    """Fine rain over the summer water. It starts with the first rings and grows into the storm of 12: no ring without a drop."""
    k = shower(t)
    if eye[1]<0 or k<.01: return
    import film3_c as C
    p, va = C.program(s,'rain',C.RAIN_V,C.RAIN_F)
    s.put(p,VP=vp.T,eye=tuple(map(float,eye)),T=float(t),pix=2*tan(.5*q['fov'])/s.H,strength=float(k))
    c = s.c
    c.enable_only(mg.DEPTH_TEST|mg.BLEND)
    c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA
    s.main[1].depth_mask = False
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=30000)
    s.main[1].depth_mask = True
    c.enable_only(mg.DEPTH_TEST)
def shower(t): return .62*sm(146.9,149.0,t)+.38*sm(161.5,167.,t)


def blown(s, t):
    """What the wind lifts out of the snow: under the white lie the petals of the spring before. They leave the umbrella and the landing where the
    spindrift passes, turn over in the dark and come down on the water. The night stays night."""
    def build():
        r = np.random.default_rng(412)
        n, m = 560, 190
        a, q = r.uniform(0,6.283,m), np.sqrt(r.random(m))
        an = 1.02+.18*q
        L = np.stack([q*.99*np.sin(an)*np.cos(a),-q*.99*np.cos(an)+.02,q*.99*np.sin(an)*np.sin(a)],1)
        U = hero.Hero.umat(None,hero.Hero.act(None,119.4)['A'])
        P = np.concatenate([L@U[:3,:3].T+U[:3,3],np.stack([r.uniform(-2.5,2.7,n-m),0*r.random(n-m),r.uniform(-12.6,-8.7,n-m)],1)])
        P[m:,1] = np.clip(.194+(-8.04-P[m:,2])*.531,.011,1.042)+.03
        born = 117.86+(P[:,2]+13.46)/2.94+r.uniform(-.05,.42,n)
        T = np.linspace(0,9,433)
        e = 1-np.exp(-2.4*T)
        lift, sink = r.uniform(.25,1.05,(n,1)), r.uniform(.50,.88,(n,1))
        gust, side, ph = r.uniform(1.5,3.0,(n,1)), r.normal(.25,.42,(n,1)), r.uniform(0,6.283,(n,1))
        z = P[:,2:]+gust*1.5*(1-np.exp(-T/1.5))+.10*np.sin(3.1*T+ph)*e
        x = P[:,:1]+side*T*np.exp(-T/5.)+.14*np.sin(2.3*T+ph*1.7)*e
        y = P[:,1:2]+lift*e-sink*(T-e/2.4)+.05*np.sin(4.4*T+ph)*e
        floor = np.where(z>-6.95,.002,np.where(z>-8.0,.062,np.clip(.194+(-8.04-z)*.531,.011,1.042)+.02))
        down = np.argmax(y<floor,axis=1)
        down[(y>=floor).all(1)] = len(T)-1
        # a petal that has come down stays where it is and only drifts with the water
        i = np.minimum(np.arange(len(T))[None],down[:,None])
        way = np.stack([np.take_along_axis(x,i,1),np.maximum(np.take_along_axis(y,i,1),np.take_along_axis(floor,i,1)),np.take_along_axis(z,i,1)],-1)
        k = 330
        rest = np.stack([r.uniform(1.,23.4,k),np.full(k,.002),-7.2+5.6*r.random(k)],1)
        return born, T, way, T[down], rest
    born, T, way, land, rest = cached(s,'blown',build)
    n = len(born)
    u = t-born
    j = np.clip(u,0,T[-1])/(T[1]-T[0])
    i = np.minimum(j.astype(int),len(T)-2)
    f = (j-i)[:,None]
    P = way[np.arange(n),i]*(1-f)+way[np.arange(n),i+1]*f
    P[u<0,1] = -3.                                    # still under the snow
    wet = np.maximum(u-land,0)*(P[:,2]>-6.95)
    P[:,0] += .035*wet
    P[:,2] += .012*np.sin(1.1*t+born*40.)*np.minimum(wet,1)
    A = kit.petals_at(P,97,1.55,a=np.clip(u,0,land)*5.2)
    flat = np.tile([0.,1.,0.],(n,1))
    B = kit.petals_at(P,97,1.55,N=flat)
    A[u>=land] = B[u>=land]
    O = [(A,'peach')]
    if t>120.4:
        W = rest+np.stack([.03*np.sin(.7*t+rest[:,2]*9),0*rest[:,0],.02*np.cos(.9*t+rest[:,0]*7)],1)
        O.append((kit.petals_at(W,98,1.35*sm(120.4,121.4,t)+1e-3,N=np.tile([0.,1.,0.],(len(W),1))),'peach'))
    return O


def pond(q, **params):
    q['pond'] = params
    q.setdefault('draw', []).append(water_pass)
    return q


def channel(s, t, after=False):
    """Only the landing snow takes the outgoing shot's exposed ink."""
    if not after:
        def original():
            a,b,c,d,e,f,g,buds,*_ = sets.ferry_arr()
            f,g,_ = hero.boughs(f,g,buds,__import__('os').environ.get('RUGUO_ST','/content/ruguo/st'))          # the same two trees as at the end of the shot before
            def landing(v):
                # orchard stores the three bank trees first. The rows beyond
                # them occupy the site of the new canal houses and gallery.
                x=v[:,0].reshape(-1,3)
                far=np.flatnonzero(np.min(np.abs(x),axis=1)>7.)
                return v[:3*far[0]] if len(far) else v
            return [(a,3),(b,26),(c,5),(d,9),(e,23),(f,22),(g,26),
                    (landing(f),22),(landing(g),26)],[]
        M, inst = s.set('d_original',original)
        # At the top of the spin the canopy masks the change of distant set.
        M = M[:5]+(M[5:7] if t<120.6 else M[7:9])
        things = [(v,m,I4,True) for v,m in M]
        if t<=121.11:
            import lian
            things.extend(lian.hang(s,'winter'))
        else:
            # Retain the original boughs until they leave the reflection.
            # The first seven meshes from du are the alternate landing.
            city,inst = gong.du(s, 'winter')
            things.extend(city[7:])
    else:
        things, inst = gong.du(s, 'winter')
    if after:
        things = [o for i,o in enumerate(things) if i>=7 or o[1] not in (22,26)]
    else:
        def inscription():
            a = hero.column([109.84,113.21],109.6)
            tx = s.c.texture((a.shape[1], a.shape[0]),2,a.astype('f2').tobytes(),dtype='f2')
            tx.repeat_x = tx.repeat_y = False
            tx.build_mipmaps()
            tx.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR
            return tx
        cached(s, 'verse', inscription).use(11)
        things = list(things)
        j = next(i for i,o in enumerate(things) if o[1]==26)
        things[j] = (*things[j][:1],75,I4,True,dict(TX=11))
    # A flush inner course of darker wet stone.
    def arch():
        return s.mesh(grid(lambda u,v:np.stack([24.451+3.098*u,
            3.191*np.sin(v*pi),-4.55+3.191*np.cos(v*pi)],-1), 3, 111))
    things.append((cached(s, 'arch', arch),76,I4,False))
    return things, inst


def fitout(s):
    """The reed shade on the bow and the fretwork of the starboard window."""
    A, C = [], []
    A.append(box((-.925,.81,0),(.024,1.15,1.165)))
    for z in (-.45,-.07,.07,.45):
        A.append(tube([(-.902,.26,z),(-.902,1.375,z)],.009,6))
    # Fan centred on the corner used for the cut to the lotus underside.
    xx,yy=-1.254,.924
    for j in range(16):
        a = j*pi/8+.14
        dx,dy = cos(a),sin(a)
        r = min(((-.918 if dx>0 else -1.996)-xx)/dx,
                ((1.158 if dy>0 else .475)-yy)/dy)
        if xx+r*dx < -1.47:
            r = (-1.47-xx)/dx
        C.append(beam((xx,yy,.619),(xx+r*dx,yy+r*dy,.619),.005,.005))
    for r in (.021,.028,.165,.175,.216):
        h=.002 if r<.17 else .003
        def hoop(u,v):
            q=r+h*np.cos(2*pi*v)
            return np.stack([xx+q*np.cos(2*pi*u),yy+q*np.sin(2*pi*u),.623+h*np.sin(2*pi*v)],-1)
        C.append(grid(hoop,145,13))
    for x in (-1.96,-1.94,-1.47,-1.452,-1.018,-.998):
        C.append(box((x,.82,.622),(.009,.702,.019)))
    for y in (.512,.53,1.094,1.113):
        C.append(box((-1.47,y,.631),(1.12,.011,.012)))
    return [(s.mesh(np.concatenate(x)),m) for x,m in ((A,12),(C,9))]


def ferry(s,t):
    p=boat_at(t)
    B=[]
    for v,m,M,on,*opts in gong.boat(s,p,0.,t,she=1.):
        if m in (52,53):
            attrs=dict(opts[0]) if opts else {}
            attrs['burn']=attrs.get('burn',1.)*(.78 if m==52 else .84)
            B.append((v,77,M,on,attrs))
        else:
            B.append((v,m,M,on,*opts))
    B.extend((v,m,place(p),True) for v,m in cached(s,'fitout',lambda:fitout(s)))
    return B


def boat_at(t):
    return V3(27.05+(t-LAMP)*1.20, .011*sin(2.5*t), -4.55)


def lamp_at(t):
    return gong.lamp_at(boat_at(t), 0.)


# eye, aim, up, vertical field, iris, focal distance. Rotate the horizon
# while the world is still seen from above, then let the boat level it.
_R8 = path(
    (117.2,-.66,10.05,-9.04, -.62,.4,-9.2, -1,0,0,.56,.012,9.5),
    (117.95,-.57,9.76,-9.70, -.44,.45,-10.15,-1,0,0,.564,.012,9.2),
    (118.62,-.26,8.55,-10.07, -.13,.55,-10.4,-1,0,.10,.60,.014,7.55),
    (119.45,.26,6.41,-9.55, .3,1.02,-9.2,-.87,0,.55,.674,.013,5.2),
    (120.30,.55,4.15,-8.61, .53,1.93,-8.32,-.06,.0,1.,.74,.007,2.31),
    (121.05,.41,2.60,-7.98, .62,1.51,-7.78,.89,.2,.46,.82,.004,1.02),
    (121.65,.29,1.63,-6.96, .69,.15,-5.98,.94,.45,.09,.87,.005,1.59),
    (122.3,.77,.50,-6.25, 1.75,.02,-5.72,.66,.91,.02,.78,.003,1.5),
    (123.15,2.26,.16,-5.09, 4.52,.14,-4.35,.10,1.,0,.65,.0028,2.46),
    (124.5,5.93,.24,-3.52, 11.3,.61,-4.81,0,1,0,.53,.008,9.5),
    (125.8,10.50,.47,-4.16,17.7,.96,-4.5,0,1,0,.50,.010,9.7),
    (127.25,16.38,.18,-5.14,22.3,.77,-4.47,0,1,0,.56,.009,5.8),
    (128.35,20.63,.19,-4.23,23.31,.78,-4.13,0,1,0,.65,.007,2.69),
    (129.0,22.90,.75,-3.89,23.85,1.12,-4.23,0,1,0,.64,.004,.91),
    (129.5,24.135,1.114+.011*sin(2.5*129.5),-4.015,24.45,1.12,-4.23,0,1,0,.609,.0014,.235),
    (129.9,24.68,1.16,-4.024,24.93,1.13,-4.23,0,1,0,.62,.001,.185))


def powder(s, cm, vp, eye, t, q):
    """Spindrift travels along the fixed snow surface, past the lip and out."""
    if not 117.7<t<120.7:
        return
    def build():
        v="""#version 430
in vec4 seed; uniform float T; uniform mat4 VP;
out vec2 u;out float a;
void main(){
    float age=T-117.86;
    u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float x=seed.x*6.-3.+.35*sin(2.6*age+6.*seed.w);
    float z=-13.46+age*(2.94+.76*seed.z)+1.81*(seed.y-.5)+.21*sin(x*4.+T);
    float h=clamp(.194+(-8.04-z)*.531,.011,1.042);
    float lift=.5+.5*sin(4.1*x+3.*age+5.*seed.z);
    float k=seed.w*seed.w;
    vec3 p=vec3(x,h+.038+k*(.14+.66*lift),z);
    float f=step(.93,seed.z);
    p+=vec3(u.x*mix(.007,.100,f),u.x*.0017,u.y*mix(.062,.30,f));
    a=(.28+.72*seed.y)*mix(.89,.074,f)*(.21+.79*lift)*
       smoothstep(-.11,.23,age)*smoothstep(2.80,1.85,age);
    gl_Position=VP*vec4(p,1.);gl_ClipDistance[0]=p.y;
}"""
        f="""#version 430
in vec2 u;in float a;out vec4 o;
void main(){
    float f=a*exp(-3.9*dot(u,u));
    o=vec4(vec3(1.34,1.45,1.62)*f,f);
}"""
        pr=s.c.program(vertex_shader=v,fragment_shader=f)
        seed=np.random.default_rng(81).random((14750,4)).astype('f4')
        return pr,s.c.vertex_array(pr,[(s.c.buffer(seed.tobytes()),'4f/i','seed')])
    p,va=cached(s,'spindrift',build)
    s.put(p,T=float(t),VP=vp.T)
    c=s.c
    fb=s.main[1] if eye[1]>0 else s.rf[1]
    fb.depth_mask=False
    c.enable(mg.BLEND)
    c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=14750)
    c.disable(mg.BLEND)
    fb.depth_mask=True


def printed(s, t):
    """the petals that lie in her footprints (hero.fill), so that they are still there after the cut"""
    if t>122.: return []
    O = cached(s,'printed',lambda:hero.fill())
    return [(O,'peach')]


def s08(s,t):
    c = _R8(t)
    eye, at, up = c[:3],c[3:6],c[6:9]
    fov, ap, fo = c[9:]
    if t<117.92:
        h = hero.shot(t)
        u = sm(IN,117.92,t)
        eye = lerp(h['eye'],eye,u)
        at = lerp(h['at'],at,u)
        fov, ap, fo = [a*(1-u)+b*u for a,b in zip((h['fov'],h['ap'],h['focus']),(fov,ap,fo))]
    if t>128.9:
        at = lerp(at,lamp_at(t),sm(128.9,129.38,t))
    things, inst = channel(s,t,t>=123.55)
    if t>121.11:
        things += gong.far(s,'winter',t,lights=.55)
        things += ferry(s,t)
    umbs, reflection = [], {}
    if t<123.55:
        if t>120.6:
            reflection['bank_only']=things.copy()
        U = hero.Hero.umat(None,hero.Hero.act(None,t)['A'])
        umbs.append(dict(M=U))
        things += [(s.cap,1,U,True)]
        for v,m,M,on,*opt in gong.tiny(s,'he',hero.HE,pi,t):
            B = M.copy()
            B[:3,1] *= .823
            B[1,3] += .046
            things.append((v,m,B,on,*opt))
    q = dict(pal=mixpal('winter',DUSK,sm(120.1,126.7,t)),eye=eye,at=at,
        up=up,fov=float(fov),ap=float(ap),focus=eye+nz(at-eye)*fo,
        things=things,inst=inst,umbs=umbs,expo=1.02,plain=1.-sm(117.6,121.2,t),
        sc=lerp((.2,1.2,-8.9),at,sm(120.7,123.35,t)),sr=8.6,
        snow=(1.08+.55*sin(pi*sm(117.9,120.9,t)))*(1-sm(125.2,129.12,t)),
        sdry=(24.40,27.6,-8.,-1.),dryY=4.,
        org=(max(eye[0]-3.,0.),0.,5.2*sm(117.84,120.16,t)),
        draw=[powder])
    lp = lamp_at(t)
    if t>121.50:
        q['draw'].append(gong.water_light(lp,1.2))
    q['cloud'] = blown(s,t)+printed(s,t)
    return pond(q,wl=(-10.1,65.),rk=0.,per=1.3,lamp=lp,          # snow goes into the water without a ring
        bt=(-4.55,27.05,LAMP,-1.20),deep=(.027,.033,.039),**reflection)


# Coordinates relative to the rocking deck. The first sample coincides
# with the final point on rail 8. The eye always stays outside the shade.
_R9 = path(
    (129.20,-3.06,1.025,.57, -2.60,1.12,.32, .635,.002,.00,.36),
    (129.50,-2.915,1.114,.535, -2.60,1.12,.32,.609,.0014,.0,.235),
    (129.94,-2.76,1.13,.64, -2.6,1.12,.32,.65,.0014,-.047,.207),
    (130.65,-2.27,.89,1.10, -2.62,1.13,.32,.776,.0038,-.114,.73),
    (131.37,-1.78,.535,1.68, -2.69,1.12,.34,.88,.007,-.14,1.59),
    (132.30,-.69,.37,2.44, -2.54,1.03,.32,.785,.009,-.072,2.77),
    (133.23,.86,.505,2.89, -1.86,.90,.60,.68,.015,.029,3.47),
    (134.9,.39,.94,3.86, -1.69,.82,.59,.566,.019,.05,3.82),
    (136.2,-.83,1.35,4.04, -1.62,.82,.59,.545,.018,0.,3.51),
    (137.80,-2.28,1.29,3.64, -1.55,.86,.59,.567,.018,-.036,3.14),
    (139.2,-2.72,1.16,2.33, -1.47,.875,.57,.62,.014,-.025,2.19),
    (140.45,-1.59,.89,1.47, -1.33,.89,.61,.647,.005,-.01,.90),
    (141.48,-1.227,.877,.975, -1.255,.924,.61,.64,.002,.115,.36),
    (142.292,-1.234,.918,.762, -1.254,.924,.619,.60,.00085,.18,.142),
    (142.71,-1.248,.925,.685, -1.254,.924,.619,.60,.00072,.21,.065))


def s09(s,t):
    p = boat_at(t)
    c = _R9(t)
    eye,at = p+c[:3],p+c[3:6]
    fov,ap,roll,fo = c[6:]
    day = sm(133.8,141.7,t)
    pal = mixpal(DUSK,JADE,day*.91)
    dark = sm(129.5,130.94,t)*(1.-sm(131.1,134.35,t))
    pal['skyE'] *= 1.-.57*dark
    # Stay in the gold pool, then look back through the black opening.
    things, inst = channel(s,t,True) if t<141.37 else ([],[])
    if t<141.37:
        things += gong.far(s,'winter',t,lights=.54*(1.-day)+.09)
    things += ferry(s,t)
    q = dict(pal=pal,eye=eye,at=at,fov=fov,ap=ap,roll=roll,
        focus=eye+nz(at-eye)*fo,things=things,inst=inst,umbs=[],
        sc=p+[-1.43,1.,.4],sr=7.-6.*sm(139.,141.4,t),
        draw=[gong.water_light(lamp_at(t),1.)])
    if t<140.8:
        return pond(q,wl=(-10.1,64.),rk=0.,lamp=lamp_at(t),
                    bt=(-4.55,27.05,LAMP,-1.2))
    return q


def marked(s, v, attrib=None):
    """Retain object coordinates on all close meshes."""
    a = np.column_stack((v, v[:,:3] if attrib is None else attrib)).astype('f4')
    b = s.c.buffer(a.tobytes())
    return (s.c.vertex_array(s.p[0],[(b,'3f 3f 3f','p','n','r')]),
            s.c.vertex_array(s.d[0],[(b,'3f 24x','p')]))


def plate(n, m):
    def bowl(u,v):
        a = v*2*pi
        r = u*(1.+.032*np.sin(a*7+.6)*u+.014*np.sin(a*13.+1.)*u*u)
        y = .121*r*r + (.059*np.sin(5.*a)+.026*np.sin(11.*a)+.017*np.cos(19.*a))*u**3
        y += .008*np.cos((a-.14)*16.+.83*np.sin(6.*u))*u
        return np.stack([r*np.cos(a),y,r*np.sin(a)],-1)
    v = grid(bowl,n,m)
    v[:,3:] *= -1.
    return v


def lake_lotus(s,centers,flowers):
    """The stalk and plate share an instance so the joint follows the breeze."""
    v = plate(7,43)
    stalk = tube([(0,.001,0),(.09,-1.1,.11),(-.16,-3.1,.16),(0,-8.,0)],
                 [.026,.021,.018,.023],6)
    a = np.concatenate([v,stalk])
    local = a[:,:3].copy()
    local[len(v):,1] -= 1.
    b = s.c.buffer(np.column_stack((a,local)).astype('f4').tobytes())
    z = s.c.buffer(np.asarray(centers,'f4').tobytes())
    main = s.c.vertex_array(s.p[1], [(b,'3f 3f 3f','p','n','r'),
        (z,'3f 3f 3f 3f 4f/i','o','X','Y','Z','e')])
    depth = s.c.vertex_array(s.d[1],[(b,'3f 24x','p'),
        (z,'3f 3f 3f 3f 16x/i','o','X','Y','Z')])
    petals, stems, hearts = [],[],[]
    rng = np.random.default_rng(613)
    for i,(x,h,z,op,k) in enumerate(flowers):
        c = np.array((x,h,z))
        stems.append(tube([(x+.11,-.3,z-.06),(x+.02,h*.63,z),c],.0095*k,6))
        hearts.append(tube([c-[0,.022,0],c+[0,.053*k,0],c+[0,.058*k,0]],
                     [.014*k,.036*k,.001],10))
        for ring,n in enumerate((6,9,11)):
            if op<.21 and ring>0:
                continue
            for j in range(n):
                a = 2*pi*j/n+.32*ring+i
                angle = (.31+.52*ring)*(.32+.81*op)+.06*sin(a*3+ring)
                d = V3(cos(a)*sin(angle),cos(angle),sin(a)*sin(angle))
                side = V3(-sin(a),0,cos(a))
                h1 = (.125+ring*.013)*k
                petals.append(np.r_[c+d*h1*.53,side*h1*.36,np.cross(side,d)*h1*.76,
                                     d*h1*.64,rng.random(4)])
    return ([(s.mesh(np.concatenate(stems)),36,I4,True),(s.mesh(np.concatenate(hearts)),33,I4,True)],
            [((main,depth,len(centers)),78),(s.inst(kit.H0_petal(8,6),np.array(petals)),35)])


def pads(s, along_bridge=False):
    rng = np.random.default_rng(127 if along_bridge else 568)
    cells, leaves, buds = {}, [], []
    for i in range(5400):
        if along_bridge:
            x,z = rng.uniform(-13,13),rng.uniform(-28,8)
            if -3.85 < x < 6.37 or (abs(x)<8. and -22<z<-12):
                continue
        else:
            x,z = rng.uniform(-14,23),rng.uniform(-31,3.0)
            if (z>-7. and abs(x-.61*sin(z*1.04))<1.18
                 or (abs(x+1.17)<1.27 and z< -7.)
                 or (z< -7. and z > -20. and .34<x<17.87)
                 or (z>-6. and x>2.7 and x<12.)
                 or (z< -19. and x>1.7 and x<15.7)):
                continue
        if sin(x*1.54+cos(z*1.55))+sin(z*1.39+.62*cos(x)) < -1.35:
            continue
        r = rng.uniform(.185,.472)
        cell = int(x//.84),int(z//.84)
        if any((x-X)**2+(z-Z)**2<(.72*(r+R))**2
               for j in (-1,0,1) for k in (-1,0,1)
               for X,Z,R in cells.get((cell[0]+j,cell[1]+k),())):
            continue
        cells.setdefault(cell,[]).append((x,z,r))
        h = r*rng.uniform(.75,2.6)
        if i%6==0:
            h = r*.34
        a = rng.uniform(-pi,pi)
        tilt = rng.uniform(.0,.57)*min(1.,h/r)
        M = rot(tilt,a,.0)*r
        leaves.append(np.r_[x,h,z,M.T.ravel(),rng.random(4)])
        if i%7==1:
            buds.append((x+.24,h+.33,z+.22,rng.uniform(.15,1.),rng.uniform(.82,1.38)))
    if not along_bridge:
        # Clear the sight line from the low dolly to the two figures. Filter
        # after generation to preserve the rest of the seeded distribution.
        leaves = [p for p in leaves if not (-7.9<p[2]<-7. and -.23<p[0]<.78)]
        buds = [p for p in buds if not (-7.9<p[2]<-7. and -.23<p[0]<.78)]
    return lake_lotus(s,leaves,buds)


def willow_bank(s, canal):
    """Islets of stone and long sprays of willow between two planes of haze."""
    rng=np.random.default_rng(619)
    stone,twigs,leaves=[],[],[]
    sites = [(-10.,-24.,1.18),(-17.,-13.36,1.19),(8.,-22.,1.45)] if canal else [
        (-11.,-32.,1.54),(-7.3,-36.,1.05),(6.4,-28.,1.32),
        (15.68,-20.72,1.19),(17.84,-22.10,.77)]
    for x,z,scale in sites:
        o=V3(x,.22,z)
        for j in range(6):
            stone.append(kit.Sn.move(lathe([(0,.54),(.71,.43),(1.01,.27),(1.31,-.34)],
                 1.,.71,15,.05),rot(.1,j,.19)*(.92 if j else 1.31),
                 o+[sin(j*7.4)*1.24,.0,cos(j*2.2)*.94]))
        o[1]+=.15
        lean=rng.uniform(-.55,.55)
        J=o+V3(lean,1.72,.1)*scale
        twigs.append(tube([o,o+[lean*.91,.56,0.],J+[-.15,-.41,.13],J],[.263,.19,.152,.087],11))
        for j in range(12):
            a=j*2.39997
            reach=rng.uniform(1.4,2.63)*scale
            d=V3(cos(a),0.,sin(a))
            length=rng.uniform(.86,1.63)*scale
            u=np.linspace(.0,1.,11)[:,None]
            tr=J+d*reach*u+V3(.0,1.,.0)*length*(1.-(u-1.)**2)
            tr+=.098*np.sin(u*pi*3.)*V3(d[2],.28,-d[0])
            twigs.append(tube(tr,np.linspace(.068,.006,len(tr)),7))
            for k in range(14):
                p=tr[5+k%6]
                m=V3(-d[2],0.,d[0])*rng.uniform(-.85,.85)+d*rng.uniform(.23,.83)
                height=rng.uniform(1.05,2.65)*scale
                q=p+m*(1.-np.exp(-u*7.))-V3(0.,1.,0.)*height*u**1.27
                q[:,0]+=.28*u[:,0]+.05*np.sin(u[:,0]*11.+k)
                twigs.append(tube(q,np.linspace(.009,.001,len(q)),4))
                spray = q[:-1,None,:]+np.diff(q,axis=0)[:,None,:]*np.array([.16,.49,.86])[None,:,None]
                leaves.append(spray.reshape(-1,3))
    # Batch the blade frames. Foliage never has to be rebuilt on the fly.
    v=np.concatenate(leaves)
    axis=rng.normal(0.,.50,v.shape)+[.21,-1.,.086]
    axis/=np.linalg.norm(axis,axis=1,keepdims=True)
    X=np.cross([.03,.1,1.],axis)
    X/=np.linalg.norm(X,axis=1,keepdims=True)
    k1=rng.uniform(.85,1.33,(len(v),1))
    leaves=np.column_stack((v,X*.043*k1,np.cross(axis,X)*.028,axis*.156*k1,
                            rng.random((len(v),4))))
    disc=grid(lambda u,v:np.stack([(v-.5)*np.sin(u*pi),u*u*.24,u],-1),5,3)
    return ([(s.mesh(np.concatenate(stone)),3,I4,False),
             (s.mesh(np.concatenate(twigs)),22,I4,False)],
            [(s.inst(disc,leaves),34)])


def floating(s,t,canal=False):
    """The lee of each bend collects petals. Only a few cross the wake."""
    def drift():
        r=np.random.default_rng(830)
        if canal:
            xz=[]
            for a,b in zip(sets.ZP,sets.ZP[1:]):
                side=nz((b-a)[::-1]*[1.,-1.])
                u=r.uniform(.16,.84,(34,1))
                v=r.choice([-1.,1.],(34,1))*(.68+r.exponential(.19,(34,1)))
                xz.extend(a+(b-a)*u+side*v)
            x,z=np.array(xz).T
        else:
            z=r.uniform(-17.47,-.25,506)
            x=r.uniform(-3.,15.51,506)
            x[:166]=r.normal(0.,.85,166)+.59*np.cos(z[:166])
            z[-126:]=-17.52+r.exponential(.345,126)
        V=np.stack([x,x*.0+.002,z],-1)
        return kit.petals_at(V,1273,1.76 if canal else 2.29,
                             N=np.broadcast_to([0.,1.,0.],V.shape))
    p=cached(s,('floating',canal),drift).copy()
    phase=p[:,13]*6.28
    p[:,0]+=.042*np.sin(1.72*t+phase)
    p[:,2]+=.034*np.cos(1.1*t+phase)
    k=np.clip((p[:,2]+9.5)/3.5,0.,1.)
    p[:,1]-=.35*k*k*(3.-2.*k)*.012*np.sin(t*2.1+p[:,0]*2.2+p[:,2]*1.3)
    return [(p,'lotus')]


# The lotus lake lies south of the town: from its shore one looks north over the long bridge to the backs of the houses and the towers.
# Both shots on it see the town at the same place: map (x, z) = lake (x-6, z+88).
LAKE=(6.,-.35,-88.)

def summer_quay(s):
    # A long, low bridge across the far mouth of the water alley.
    stone, wood = [], []
    for x in range(-39,39,6):
        arch=grid(lambda u,v:np.stack([x+3.-3.*np.cos(pi*u),
              2.22*v+1.82*(1-v)*np.sin(pi*u),0*u-42.95],-1),33,2)
        # Two spandrels joined by the actual vault, bearing on cutwaters.
        back=arch.copy()
        back[:,2]-=2.10
        back[:,3:6]*=-1
        vault=grid(lambda u,v:np.stack([x+3.-3.*np.cos(pi*u),
                   1.82*np.sin(pi*u),-45.05+2.10*v],-1),33,3)
        stone.extend([arch,back,vault,box((x,.63,-44),(.69,1.54,2.4)),
                      box((x,.01,-44),(.98,.62,2.77))])
    stone.append(box((39,.63,-44),(.69,1.54,2.4)))
    stone.append(box((0,2.24,-44.),(78,.20,2.2)))
    for x in range(-38,39,2):
        for z in (-43.04,-44.96):
            if z==-43.04 and x==-2: continue
            stone.append(box((x,2.63,z),(.19,.74,.21)))
            stone.append(box((x,3.03,z),(.26,.093,.28)))
            if x<38 and (z!=-43.04 or x!=-4):
                wood.append(box((x+1,2.88,z),(2.08,.085,.096)))
    for a,b in ((-4.,-2.28),(-.72,0.)):
        wood.append(beam((a,2.88,-43.04),(b,2.88,-43.04),.085,.096))
        stone.append(box((b if a==-4. else a,2.63,-43.04),(.19,.74,.21)))
    for side in (-1,1):
        stone.append(box((side*40,1.,-44),(2.1,2.68,3.1)))
        for j in range(10):
            h=2.34-.175*j
            stone.append(box((side*40,h/2-.18,-45.66-j*.35),(2.,h+.36,.39)))
        for x in (side*39.13,side*40.87):
            wood.append(beam((x,2.96,-45.50),(x,1.37,-48.81),.09,.09))
            for j in (0,3,6,9):
                stone.append(box((x,2.62-.175*j,-45.66-j*.35),(.15,.79,.15)))
    import zhen
    # The south edge of the canal blocks, in lake coordinates. Leave the
    # brook open at x=-37 and preserve the island already centred at x=15.
    for a,b in ((-69.,-39.10),(-34.90,81.)):
        stone.append(box(((a+b)/2,.01,-56.),(b-a,1.15,16.)))
        edge,_=zhen.shore(a,b,-48.,1,102+int(a),-.5,rocks=False)
        stone.extend(v[:,:6] for _,v in edge)
        rng=np.random.default_rng(102+int(a))
        for x in np.arange(a+.7,b,2.1):
            stone.append(box((x,.03,-47.46),(.86,.48,.49),.21,rng.uniform(-.4,.4),.13))
    def hill():
        """a rockery of lake stone standing in the water, grass and ferns in its pockets, reeds and boulders at the foot"""
        V=zhen.rockery(zhen.HILL,14,.045,ridge=.75)
        r=np.random.default_rng(77)
        B=np.concatenate([zhen.jia._rock(V3(r.uniform(1.2,15.6),r.uniform(-.10,.04),-18.55+r.choice([-1,1])*r.uniform(.85,1.35)),r.uniform(.14,.42),r) for _ in range(46)])
        T=V.reshape(-1,3,6)
        c,m=T[:,0,:3],T[:,0,3:]
        up=np.nonzero((m[:,1]>.62)&(c[:,1]>.35))[0]
        P,D,L,W=[],[],[],[]
        for i in r.choice(up,150):
            k=int(r.integers(7,24))
            P.append(c[i]+r.normal(0,.035,(k,3))*[1,.2,1])
            D.append(m[i]*.5+[0,.7,0]+r.normal(0,.42,(k,3)))
            L.append(r.uniform(.07,.26,k))
            W.append(r.uniform(.006,.016,k))
        for x in np.r_[r.uniform(1.,15.8,34)]:
            k=int(r.integers(12,34))
            P.append(V3(x,-.03,-18.55+r.choice([-1,1])*r.uniform(.75,1.2))+r.normal(0,1,(k,3))*[.12,.02,.07])
            D.append(V3(0,1,0)+r.normal(0,.16,(k,3)))
            L.append(r.uniform(.35,.95,k))
            W.append(r.uniform(.007,.013,k))
        P,D=np.concatenate(P),np.concatenate(D)
        k=len(P)
        return [(75,np.asarray(V,'f4')),(75,np.asarray(B,'f4')[:,:6])],kit.Sn.rows(P,D,np.tile([0.,.2,1.],(k,1))+r.normal(0,.3,(k,3)),np.concatenate(L),np.concatenate(W),r.random((k,4)))
    A,O=gong._disk('hill',hill,'zhen.py','film3_d.py')
    return ([(s.mesh(np.concatenate(stone)),3,I4,True),
             (s.mesh(np.concatenate(wood)),9,I4,True),
             (s.mesh(np.concatenate([V for _,V in A])),75,I4,True)],
            [(s.inst(kit.Sn.LEAF,O),2)])


def signed_leaves(s,t):
    """A gust rotates the shields in sequence. All pivot about a stalk joint."""
    def closeup():
        mesh=plate(36,193)
        # Flag just the backlit leaf in object coordinates. The pond never
        # switches shaders when the leaf bends out of the camera's view.
        return marked(s,mesh,mesh[:,:3]+[0.,3.,0.]),marked(s,mesh)
    lit,v = cached(s,'closeleaf',closeup)
    a = sm(142.35,143.93,t)
    c = V3(-.03-.86*a,.58+.51*a,-.02+.085*a)
    M = place(c,ry=-.44*a,rx=-1.364+1.35*a+.073*sin(t*4.)*a,rz=.22*a,k=.54)
    def hook():
        # Flared, rounded pulvinus. Its surface meets the petiole tangentially.
        def collar(u,v):
            a=pi*(u-.5)
            return np.stack([.0122*np.cos(a)*np.cos(2*pi*v),
                             .0113*np.sin(a)-.001,.0122*np.cos(a)*np.sin(2*pi*v)],-1)
        u=np.linspace(0.,1.,70)**1.65
        q=np.stack([-.326*(1.-np.exp(-3.9*u))-.022*u,-1.02*u,
                    .035*np.sin(pi*u)+.011*u+.0085*(1.-np.exp(-91.*u))],-1)
        radius=.0064+.0063*u+.0026*np.exp(-94.*u)
        mesh=np.concatenate([grid(collar,24,41),tube(q,radius,26)])
        return marked(s,mesh,mesh[:,:3]-[0.,14.,0.])
    stalk=cached(s,'hook',hook)
    O = [(lit,78,M,True),(stalk,78,place(c,k=(1.,c[1]+.24,1.)),True)]
    base = cached(s,'stalk',lambda:s.mesh(tube([(0,0,0),(-.041,-.38,.064),
                                                          (.03,-1.,.018)],.010,7)))
    for j in range(10):
        x = 2.04+j*1.12
        z = -9.36+.43*cos(j*3.6)
        pt = (x,.702+.123*sin(2.2*j),z)
        u = t-147.45-.139*j
        f = sm(.0,.62,u)
        ang = -.08+.93*f+.16*sin(6.*u)*exp(-abs(u))+.034*sin(3.4*t+j)
        mat = place(pt,ry=-.45+.23*sin(5.*j),rx=ang,rz=-.3*f,k=.59+.068*sin(3*j))
        O.extend([(v,78,mat,True),(base,36,place(pt),True)])
    return O


_R10 = path(
    (142.10,.0,.57,.095, -.03,.58,-.02,.57,.0008,.18,.113),
    (142.292,.0,.57,.13, -.03,.58,-.02,.60,.00085,.18,.15),
    (142.85,.15,.48,.61, -.16,.665,-.02,.68,.002,.083,.78),
    (143.46,.29,.28,1.32, -.04,.66,-1.20,.78,.003,-.087,1.8),
    (144.12,.46,.21,.51, -.10,.53,-3.41,.72,.004,-.10,4.5),
    (145.,.65,.44,-1.82, .33,.801,-5.7,.702,.004,.067,28.),
    (145.97,.10,1.03,-3.53, -.29,1.48,-8.,.70,.007,.038,42.),
    (146.874,.76,2.34,-5.07, .32,2.54,-12.3,.78,.010,.0,36.),
    (147.58,2.72,2.62,-6.26, 5.05,1.47,-13.6,.90,.009,-.132,8.5),
    (148.20,3.97,1.43,-7.27, 7.88,.0,-13.87,.865,.007,-.087,4.5),
    (149.,5.26,2.05,-8.65, 8.51,-1.275,-17.4, .80,.007,.044,8.7),
    (150.10,6.78,3.65,-9.93, 8.56,-1.35,-17.95,.87,.010,.043,9.7),
    (151.15,8.82,4.58,-10.85, 8.8,-1.33,-17.9,.84,.012,-.035,9.31),
    (152.3,11.95,3.34,-11.74, 11.75,-1.41,-17.91,.651,.008,-.110,7.58),
    (153.42,14.8,2.57,-12.47, 14.4,-1.43,-17.98,.534,.009,-.18,6.60),
    (154.15,15.08,1.68,-13.32, 14.4,-1.33,-17.85,.48,.005,-.105,5.35),
    (154.47,14.71,1.75,-13.67, 14.49,-.06,-15.99,.55,.004,-.084,2.8),
    (154.99,15.21,5.08,-15.81, 15.12,.0,-17.12,.742,.008,-.059,5.45),
    (155.40,15.29,7.66,-16.55, 15.17,.0,-17.26,.76,.009,-.046,7.1))


_IN = path((152.8,9.1,1.05,-16.75),(153.3,11.0,.62,-16.62),(153.8,12.9,.31,-16.45),(154.2,14.35,.19,-16.22),(154.5,15.40,.16,-15.86),
           (154.72,16.13,.17,-15.42),(154.86,16.58,.18,-15.32),(155.,16.74,.20,-15.62),(155.4,16.66,.30,-16.95),(155.8,16.6,.5,-18.4))


def verse(lines):
    # A single tone per line, including lines that cross cuts or changing light.
    return [dict(a=a,x=x,y=y,h=h,light=0,bed=1.48,tone='summer') for a,x,y,h in lines]


def s10(s,t):
    c = _R10(t)
    eye,at = c[:3],c[3:6]
    fov,ap,roll,fo = c[6:]
    # Bow towards the writing in the water, leaving sky under the last
    # brush-stroke for the verse and for the swallow's entrance.
    at[1] -= 1.07*sm(150.54,151.84,t)*(1.-sm(152.27,153.94,t))
    things, inst = cached(s,'lotus',lambda:pads(s))
    wall, ferns = cached(s,'quay',lambda:summer_quay(s))
    islands, leaves=cached(s,'willow',lambda:willow_bank(s,False))
    things = things + wall + signed_leaves(s,t) + islands
    inst = inst + leaves + ferns
    things += [(v,m,M,on,*opt)
               for v,m,M,on,*opt in gong.far(s,'summer',t,.22,off=LAKE)]
    things += gong.birds(s,t,144.5,(-7,7.13,-34.),(30.,5.,-31.5),n=7)
    umbs = []
    if t>153.1:
        # She comes in from the side, along the writing and well in front of it, leans over and goes past the end of the stone.
        # At the cut she is where the second swallow of 11 is, on the same heading.
        b, d = _IN(t), _IN(t+.014)-_IN(t-.014)
        def lean(o,h=.05):
            v0,v1 = (_IN(t+o)-_IN(t+o-h))/h,(_IN(t+o+h)-_IN(t+o))/h
            v,acc = (v0+v1)/2,(v1-v0)/h
            return max(-1.0,min(1.0,atan2((v[2]*acc[0]-v[0]*acc[2])/max(math.hypot(v[0],v[2]),.4),9.81)*1.15))
        things += swallow(s,b,d,t,sum(map(lean,(-.10,-.05,0.,.05,.10)))/5,1)
    if t<149.3:
        things += gong.tiny(s,'two',(-1.55,2.34,-43.98),0.,t)
        umbs.append(umb((-1.275,4.72+.006*sin(t*1.75),-43.234),tilt=.682+.019*cos(2*t)))
    q = dict(pal=JADE,eye=eye,at=at,roll=roll,ap=ap,fov=fov,
        focus=eye+nz(at-eye)*fo,things=things,inst=inst,umbs=umbs,
        sc=lerp((.0,.1,-.40),(8.,.55,-14.2),sm(145.1,148.7,t)),sr=9.7,
        sub=verse([(142.45,.868,.655,.285),(148.45,.898,.049,.319),
                   (154.05,.889,.244,.475)]))
    q.update(draw=[vault],cloud=floating(s,t),pab=((.74,.169,.29),(1.,.767,.69)))
    pond(q,rk=.31*sm(146.9,148.6,t),zr=-18.,deep=(.016,.048,.037))
    q['draw'].append(drizzle)
    return q


def vault(s, cm, vp, eye, t, q):
    """Layers of vapour drift at different heights above the river."""
    def build():
        v = """#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,.999995,1.);gl_ClipDistance[0]=1.;
}"""
        f = """#version 430
in vec2 uv;out vec4 o;
uniform mat4 iVP;uniform vec3 eye;uniform float T;
uniform sampler2D VERSE;uniform vec3 vD,vR,vU;
"""+kit.NZ2+"""
float curl(vec2 h){
    vec2 warp=vec2(vn(h*2.23),vn(h*2.3+3.33));
    h+=warp*.32;
    float a=0.,w=.55;
    for(int k=0;k<6;k++){
        a+=vn(h)*w;
        h=mat2(1.72,1.21,-1.21,1.72)*h+30.43;
        w*=.51;
    }
    return a;
}
void main(){
    vec4 q=iVP*vec4(2.*uv-1.,1.,1.);
    vec3 d=normalize(q.xyz/q.w-eye);
    float storm=smoothstep(162.15,167.78,T);
    vec3 c=heaven(d);
    c=mix(c,min(c,vec3(.80,.86,.82)),smoothstep(.72,.90,dot(d,sun))*smoothstep(.38,.60,d.y));
    float disc=length(d-sun);
    c+=vec3(8.,5.4,1.7)*smoothstep(.026,.023,disc)*(1.-storm);
    if(d.y>0.){
        vec2 p=(eye.xz+d.xz*(28.-eye.y)/max(.055,d.y))*.053;
        p.x+=.172*T;
        float l=curl(p);
        vec2 high=(eye.xz+d.xz*(50.-eye.y)/max(.05,d.y))*.027;
        float h=curl(high-vec2(.067*T,0.));
        float cut= .50-.16*storm+.18*smoothstep(0.,.12,d.y);
        vec3 front=mix(vec3(.84,.83,.74),vec3(.060,.089,.125),storm);
        vec3 back=mix(vec3(1.08,1.,.91),vec3(.29,.36,.414),storm);
        c=mix(c,back*(1.17-.59*h),smoothstep(.35,.72,h)*.86*mix(.85*smoothstep(.40,.66,d.y),1.,storm));
        float silver=(1.-smoothstep(.0,.15,abs(l-cut)))*(.29+.7*pow(max(dot(d,sun),0.),7.));
        vec3 b=front*(1.38-1.18*l)+silver*mix(vec3(1.5,1.3,.94),vec3(.33,.37,.38),storm);
        c=mix(c,b,smoothstep(cut-.115,cut+.156,l)*mix(mix(.14,.72,smoothstep(.42,.70,d.y)),1.,storm));
        c=mix(heaven(d),c,smoothstep(.02,.20,d.y));
    }
    // 铜雀春深锁二乔: nothing is written. The clouds part and the Bronze Bird terrace stands there in thin ink,
    // lamplight in one hall; then the ink runs and becomes the storm.
    if(T>163.2&&T<168.4&&dot(d,vD)>.2){
        vec2 p=vec2(dot(d,vR),dot(d,vU))/dot(d,vD);
        float run=smoothstep(165.7,167.3,T);
        vec2 g=p*6.+vec2(T*.10,-T*.06);
        vec2 wob=vec2(curl(g),curl(g+17.3))-.55,z=vec2(curl(g*.45+3.),curl(g*.45-9.))-.55;
        p+=wob*(.0020+.10*run)+z*.26*run*run;
        vec2 q=(p-vec2(-.215,-.345))/vec2(.72);
        if(all(greaterThan(q,vec2(-.25)))&&all(lessThan(q,vec2(1.25)))){
            vec2 m=vec2(0.);float lod=5.*run;
            for(int k=0;k<5;k++){
                float a=float(k)*2.39996;
                vec2 u=q+vec2(cos(a),sin(a))*sqrt(float(k)/5.)*.05*run;
                if(all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.))))m+=textureLod(VERSE,u,lod).rg/5.;
            }
            float veil=curl(p*2.6+vec2(T*.115,-T*.02)),thin=curl(p*6.5+vec2(T*.21,3.));
            float open_=smoothstep(.0,.40,(T-163.25)*.62-(veil-.36)*1.5-.55*abs(q.x-.5));                  // the cloud opens from the middle
            float pass=smoothstep(.46,.72,veil*.72+thin*.28+.16*(1.-q.y));                                  // and keeps drifting in front of it
            float shown=open_*(1.-.80*pass)*(1.-smoothstep(166.5,167.7,T));
            float ink=clamp(m.r*(1.+1.2*run),0.,1.)*shown;
            vec2 e=(q-vec2(.5,.60))/vec2(.60,.50);float back=smoothstep(1.,.15,length(e)+.55*(thin-.5))*open_*(1.-run);
            c=mix(c,vec3(.80,.84,.83)*(.86+.28*veil),back*.62);                                              // bright vapour behind the towers
            c=mix(c,c*vec3(.120,.150,.200)+vec3(.012,.018,.028),ink*.92);
            c+=vec3(1.15,.55,.16)*m.g*shown*(.46+.04*sin(T*7.))*(1.-run);
        }
    }
    o=vec4(c,1.);
}"""
        pr = s.c.program(vertex_shader=v,fragment_shader=f)
        return pr,s.c.vertex_array(pr,[])
    pr,vao = cached(s,'clouds',build)
    import tai
    tai.tex(s).use(13)
    z=_R11(165.0)
    F_=nz(z[3:6]-z[:3])
    R_=nz(np.cross(F_,(0.,1.,0.)))
    s.put(pr,VERSE=13,vD=tuple(F_),vR=tuple(R_),vU=tuple(np.cross(R_,F_)))
    s.put(pr,**cm,iVP=np.linalg.inv(vp).T)
    vao.render(vertices=3)

PH=48
def build_swallow(s):
    """Barn swallow. The wing is one sheet bent at elbow, wrist and along the
    primaries; a beat is stored in PH steps, so nothing hinges like a board."""
    SM=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
    def wing(ph,spread):
        # ph: position in the beat. Down stroke reaches out flat and forward,
        # the hand trails; on the way up the wrist leads and the hand folds.
        a=2*pi*ph
        arm=.62*math.cos(a)+.10                    # shoulder angle
        hand=.62*math.cos(a-1.05)-.10              # wrist lags a sixth of a beat
        tip=.55*math.cos(a-1.75)
        fold=(.12+.55*max(0.,-math.sin(a-.15))**1.2)*(1-spread)+.30*spread
        arm=arm*(1-spread)+(.14+.04*math.sin(a))*spread
        hand=hand*(1-spread)+(-.10)*spread
        tip=tip*(1-spread)+(.10)*spread
        nu,nv=74,13
        u=np.linspace(0,1,nu)
        L=.300
        # curvature of the bone line along u
        bend=arm*SM(.0,.10,u)+(hand-arm*.35)*SM(.22,.46,u)*.80+tip*SM(.50,1.,u)*.55
        sweep=-.30*SM(.0,.22,u)*(1+1.1*fold)+(.62+1.25*fold)*SM(.20,.46,u)+.38*SM(.5,1.,u)
        du=L/(nu-1)
        X=np.concatenate([[0],np.cumsum(np.cos(bend)*np.cos(sweep)*du)[:-1]])+.010
        Y=np.concatenate([[0],np.cumsum(np.sin(bend)*du)[:-1]])+.012
        Z=np.concatenate([[0],np.cumsum(np.sin(sweep)*np.cos(bend*.5)*du)[:-1]])-.052
        chord=.098*np.where(u<.36,1.-.10*u/.36,.90*(1-np.clip((u-.36)/.64,0,1)**1.25)**.80)*(1-.30*fold*SM(.3,.7,u))+.0015
        def f(uu,v):
            g=lambda q:np.interp(uu,u,q)
            c=g(chord)
            # trailing edge: scallops of the separate primaries
            k=uu*17.-4.*uu*uu
            c=c*(1-.10*v**5*np.abs(np.sin(pi*k))*(uu>.30))
            camber=.16*c*np.sin(pi*np.clip(v,0,1))*(1-.6*uu)
            tw=(.22*math.sin(a)*(1-spread))*uu         # the feathers twist with the air
            return np.stack([g(X),g(Y)+camber-tw*c*v,g(Z)+c*v],-1)
        return grid(f,nu,nv)
    def body(u,v):
        a=v*pi*2
        z=-.112+.212*u
        w=.0325*np.sin(pi*np.clip(u*.97+.03,0,1))**.66*(1.-.30*u)
        return np.stack([np.cos(a)*w,np.sin(a)*w*.92+.006-.010*u,z],-1)
    def head(u,v):
        a=v*pi*2
        y=pi*(u-.5)
        return np.stack([.0245*np.cos(a)*np.cos(y),.0225*np.sin(y)+.012,-.104+.030*np.sin(a)*np.cos(y)],-1)
    A=[grid(body,26,29),grid(head,16,23),tube([(0,.009,-.128),(0,.006,-.140),(0,.003,-.150)],[.0085,.004,.0004],9)]
    def tail(sign):
        def f(u,v):
            w=.030*(1-u)**.85*(1-.35*np.sin(pi*u))+.0016
            return np.stack([sign*(.006+.052*u**1.25+.010*u)+(v-.5)*w,-.001-.004*np.sin(pi*u)+.014*u*u,.080+.178*u-.022*(1-np.abs(2*v-1))*(1-u)],-1)
        return grid(f,26,7)
    A+=[tail(-1),tail(1)]
    A.append(grid(lambda u,v:np.stack([(.013+.022*u)*(2*v-1),-.001+.002*np.sin(pi*v),.070+u*(.040+.030*abs(2*v-1))],-1),8,11))
    beat=[marked(s,wing(k/PH,0.)) for k in range(PH)]
    soar=[marked(s,wing(k/8,1.)) for k in range(8)]
    half=[marked(s,wing(k/PH,.5)) for k in range(PH)]
    return marked(s,np.concatenate(A)),beat,half,soar


def swallow(s,p,d,t,bank=0.,num=0,glide=0.,size=1.):
    body,beat,half,soar=cached(s,'swift',lambda:build_swallow(s))
    d=nz(d)
    # Bursts of six or seven beats, then a short glide. Beats are not all alike.
    cyc=1.42+.21*num
    q=((t+.47*num)/cyc)%1.
    burst=sm(0.,.10,q)*(1-sm(.60,.76,q))
    burst*=(1.-glide)
    ph=(6.1*t+.33*num+.10*sin(2.3*t+num))%1.
    low=1.-sm(.10,.30,p[1])        # skimming the water: wings held high and flat
    burst*=1-low*.9
    dip=1.-sm(.068,.132,p[1]) if t>=155. else 0.
    heave=.013*math.sin(2*pi*ph+.9)*burst
    pitch=np.arcsin(d[1])*.75*(1.-dip)-.30*dip+.05*burst*math.sin(2*pi*ph)
    room=np.arcsin(min(1.,max(.0,(p[1]/size-.030)/.27)))
    roll=max(-room,min(room,bank))
    M=place(V3(*p)+[0,heave,0],ry=atan2(-d[0],-d[2]),rx=pitch,rz=roll,k=size)
    W=beat[int(ph*PH)%PH] if burst>.66 else half[int(ph*PH)%PH] if burst>.33 else soar[int((t*.7+num*.3)*8)%8]
    out=[(body,79,M,True)]
    for j in (-1,1):
        out.append((W,79,M@place((0.,0.,0.),rz=j*(.10*low+.03*sin(3.1*t+j)),k=(j,1,1)),True))
    return out


def turning(t,j,h=.05):
    """How far the path bends, as the angle a bird leans into it."""
    a,b,c=flying(t-h,j),flying(t,j),flying(t+h,j)
    v0,v1=(b-a)/h,(c-b)/h
    v=(v0+v1)/2
    acc=(v1-v0)/h
    side=(v[2]*acc[0]-v[0]*acc[2])/max(math.hypot(v[0],v[2]),.4)
    return max(-1.15,min(1.15,math.atan(side/9.81*1.15)))


# A leads to the outer corner, then folds back. B cuts underneath it.
_A = path(
    (154.,-1.36,8.55),(155.,-1.26,5.70),(155.95,-1.37,1.12),
    (156.41,-.80,.12),(157.27,1.95,.01),(157.69,2.10,-1.48),
    (158.13,.59,-1.91),(158.83,-1.92,-2.36),(159.78,-1.97,-5.67),
    (160.52,-1.85,-8.76),(161.33,.42,-10.69),(161.75,1.43,-10.24),
    (162.19,1.71,-9.29),(162.54,2.29,-9.31),(163.57,6.47,-9.95),
    (165.2,13.52,-15.7),(169.,26.3,-17.))
_B = path(
    (153.9,1.30,10.5),(155.,1.31,7.08),(156.08,1.32,3.44),
    (156.60,2.38,2.91),(157.32,4.61,2.56),(158.,4.81,.45),
    (158.9,4.72,-3.67),(159.54,3.45,-4.58),(160.34,1.13,-4.72),
    (160.9,.89,-5.56),(161.8,1.05,-7.86),(162.24,.96,-9.30),
    (162.66,-.45,-9.96),(163.56,-4.2,-12.76),(164.55,-6.15,-16.32),
    (165.37,-6.63,-18.61),(166.35,-6.12,-21.89),(167.28,-6.1,-25.27),
    (168.62,-6.17,-30.4),(170.,-7.,-36.))
_TA=(155.08,155.77,156.54,157.39,158.26,159.07,159.88,160.69)
_TB=(155.46,156.19,157.,157.76,158.58,159.48,160.31,161.19)
_HA = path((160.12,.172),(160.69,.0687),(161.46,.41),(162.12,.43),
           (162.54,.275),(163.08,.274),(163.84,2.01),(165.,4.7),(169.,7.1))
_HB = path((160.73,.187),(161.19,.069),(161.77,.228),(162.27,.208),
           (162.76,.51),(163.57,1.86),(164.65,4.80),(165.51,8.73),
           (166.46,12.28),(167.24,13.14),(168.55,13.65),(169.,13.70))


# Each bird touches the water only now and then. In between it climbs away in a
# long swing, leans over at the top and drops back in: never along a ruler.
_DIP=((155.08,156.54,158.26,159.88,160.69),(155.46,157.,158.58,160.31,161.19))
_LINE=np.vstack([[[0.,15.]],sets.ZP,[[-1.5,-32.]]]).astype(float)

def _away(p):
    """from the nearest plank of the bridge towards open water"""
    a,b=_LINE[:-1],_LINE[1:]
    d=b-a
    u=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1)
    q=p-(a+d*u[:,None])
    r=np.linalg.norm(q,axis=1)
    w=np.exp(-3.*(r-r.min()))
    v=(q/np.maximum(r,.05)[:,None]*w[:,None]).sum(0)
    return v/max(np.linalg.norm(v),1e-3)

def flying(t,j):
    x,z=(_A,_B)[j](t)
    times=_DIP[j]
    if t<times[-1]:
        f=np.interp(t,times,np.arange(len(times)))
        if t<times[0]:
            f=(t-times[0])/1.5
        k=int(math.floor(f))
        u=f-k
        # quick out of the dip, slow over the top
        q=u**.82
        big=(1.05,.62,.92,.24)[k%4] if j==0 else (.70,1.10,.78,.24)[k%4]
        h=.068+big*math.sin(pi*q)**1.35
        out=(.95,.70,1.05,.10)[k%4] if j==0 else (.80,1.10,.72,.10)[k%4]
        a=_away(np.array([x,z],float))
        side=out*math.sin(pi*q)**2
        along=.42*math.sin(2*pi*u)*out
        x+=a[0]*side-a[1]*along
        z+=a[1]*side+a[0]*along
    else:
        h=(_HA,_HB)[j](t)[0]
        s_=sm(164.,165.2,t)*(1-sm(166.,166.9,t))
        x+=.34*math.sin(4.1*t+j*2.)*s_
    return V3(x,h,z)

SPLASHES=np.array(([(*(np.asarray(flying(t,j))[[0,2]]),t) for j in (0,1) for t in _DIP[j]]+[(0.,0.,1e6)]*16)[:16],'f4').tobytes()

def bridge():
    # Deck of the nine bends, laid from corner to corner without
    # overlapping plank ends. The middle opening is clear down to y=.84.
    plank,stone,trim=[],[],[]
    points=np.vstack([[[0.,15.]],sets.ZP,[[-1.5,-32.]]])
    def xyz(q,h):
        return (q[0],h,q[1])
    for j,(a,b) in enumerate(zip(points,points[1:])):
        d=(b-a)/np.linalg.norm(b-a)
        n=np.array((d[1],-d[0]))
        length=np.linalg.norm(b-a)-1.18
        start=a+.59*d
        count=int(round(length/.173))
        h=length/count
        for k in range(count):
            p=start+(k+.5)*h*d
            plank.append(beam(xyz(p-.589*n,1.048),xyz(p+.589*n,1.048),h-.006,.10))
        for side in (-1,1):
            c=start+n*.536*side
            stone.append(beam(xyz(c,.949),xyz(c+length*d,.949),.147,.20))
            for y,wd in ((1.25,.045),(1.51,.084)):
                trim.append(beam(xyz(c,y),xyz(c+length*d,y),wd,wd))
            for u in np.linspace(0.,length,int(length/1.65)+2):
                g=c+u*d
                stone.extend([box(xyz(g,1.294),(.113,.589,.113)),
                              box(xyz(g,1.61),(.159,.062,.159))])
    for o,p,e in zip(points,points[1:],points[2:]):
        d=(p-o)/np.linalg.norm(p-o)
        g=(e-p)/np.linalg.norm(e-p)
        if abs(d@g)>.5: continue
        corner=p+.536*(d-g)
        for end in (p+.536*d+.60*g,p-.536*g-.60*d):
            stone.append(beam(xyz(corner,.949),xyz(end,.949),.147,.20))
            for y,wd in ((1.25,.045),(1.51,.084)):
                trim.append(beam(xyz(corner,y),xyz(end,y),wd,wd))
        stone.extend([box(xyz(corner,1.294),(.113,.589,.113)),
                      box(xyz(corner,1.61),(.159,.062,.159))])
    for p in points:
        for j in range(7):
            plank.append(box(xyz(p+[(j-3)*1.18/7,0],1.048),(.162,.10,1.18)))
        stone.append(box(xyz(p,.901),(1.17,.194,1.17)))
        for dx in (-.39,.39):
            for dz in (-.39,.39):
                f=p+[dx,dz]
                stone.extend([tube([xyz(f,-.3),xyz(f,.84)],[.104,.088],12),
                              box(xyz(f,.729),(.259,.20,.259))])
    # The two ends used to stop above open water. One is a stone landing,
    # the other has a causeway and steps to the long bridge.
    stone.append(box((0,.34,17.),(4.2,1.50,3.0)))
    for j in range(6):
        stone.append(box((0,.31-.09*j,18.63+.29*j),(2.5,1.50-.18*j,.34)))
    stone.append(box((-1.5,.34,-34.),(3.35,1.50,3.)))
    stone.append(box((-1.5,.95,-37.91),(1.62,.28,4.95)))
    for j in range(8):
        h=1.09+(j+1)*1.25/8
        stone.append(box((-1.5,h/2-.16,-40.53-j*.32),(1.62,h+.32,.34)))
    for side in (-1,1):
        x=-1.5+side*.71
        for z in (-35.5,-37.92,-40.33):
            stone.append(box((x,.61,z),(.20,1.93,.21)))
        trim.append(beam((x,1.55,-35.5),(x,1.55,-40.33),.08,.08))
        trim.append(beam((x,1.55,-40.33),(x,2.80,-42.92),.08,.08))
        for j in (3,7):
            stone.append(box((x,1.32+(j+1)*1.25/8,-40.53-j*.32),(.14,.58,.14)))
    return [(np.concatenate(plank),33),(np.concatenate(stone),3),
            (np.concatenate(trim),9)],[]


# Up is carried continuously from -Z through +Y to +Z as the eye
# dives under the timbers and pulls up into the storm.
_R11 = path(
    (154.65,-.25,7.9,8.1, .0,0,6., .67,-.14),
    (155.,-.14,7.02,6.80,.0,0.,5.91,.735,-.108),
    (156.04,.31,6.03,2.28, .12,.0,1.95,.82,.104),
    (157.07,2.14,5.56,1.61, 2.76,0.,1.19,.86,.145),
    (158.25,3.82,5.77,.17, 2.73,.06,-1.13,.86,-.127),
    (159.08,2.40,5.39,-1.42, 1.17,.12,-3.52,.91,-.153),
    (159.93,1.31,3.62,-3.26, .45,.15,-5.33,.88,-.064),
    (160.51,1.09,2.12,-4.21, .747,.19,-5.99,.80,.097),
    (161.07,.91,.76,-4.72, .933,.19,-6.67,.77,.119),
    (161.57,.88,.29,-6.46, 1.06,.209,-7.65,.806,.04),
    (161.96,1.017,.234,-7.55, 1.1,.26,-8.99,.85,-.019),
    (162.32,1.27,.268,-8.44, 1.16,.305,-9.75,.969,-.015),
    (162.88,.67,.46,-9.49, -1.04,.64,-10.72,.846,-.186),
    (163.55,-1.31,.75,-10.74, -4.09,1.82,-12.53,.74,-.216),
    (164.63,-4.19,2.71,-14.06, -6.18,4.93,-16.48,.655,.062),
    (165.68,-6.04,7.10,-17.94,-6.58,9.40,-19.7,.72,.127),
    (166.47,-6.33,11.22,-21.03,-6.12,12.27,-22.17,.778,.03),
    (167.,-6.21,12.76,-24.18,-6.12,13.22,-24.34,.798,-.046),
    (167.3,-6.017,13.057,-25.35,-6.017,14.05,-25.55,.897,-.096),
    (167.73,-5.62,13.39,-26.49,-5.32,14.713,-27.77,.895,-.09),
    (168.5,-4.67,14.49,-27.62,-4.04,15.27,-30.17,.849,-.039),
    (169.26,-3.66,15.21,-28.55,-3.53,15.56,-32.19,.819,.0))


def s11(s,t):
    c = _R11(t)
    eye,at = c[:3],c[3:6]
    fov,roll = c[6:]
    u=sm(157.85,160.70,t)
    up = V3(0.,u,sm(165.,167.,t)-1.+u)
    b=flying(t,1)
    target=V3(b[0],.16,b[2]-.094)
    at=lerp(at,target,sm(159.52,160.44,t)*(1.-sm(161.14,161.79,t)))
    at=lerp(at,b,sm(162.09,162.61,t)*(1.-sm(162.9,163.6,t)))
    if t>166.2:
        k=sm(166.2,167.19,t)
        # The camera slides below the stiff inner remiges, never through them.
        bird=flying(t,1)
        eye=lerp(eye,bird+[.095+.68*(t-167.27),-.068-.72*(t-167.27)**2,
                                .006-1.18*(t-167.27)],k*(1.-sm(167.30,167.82,t)))
        follow=lerp(nz(bird-eye),V3(.0,1.,-.17),sm(167.04,167.265,t))
        at=lerp(at,eye+follow,k*(1.-sm(167.30,167.83,t)))
    pal=mixpal(JADE,STORM,sm(161.,166.8,t))
    things,inst=cached(s,'bend',lambda:pads(s,True))
    islands,leaves=cached(s,'trees_11',lambda:willow_bank(s,True))
    wall,ferns=cached(s,'quay',lambda:summer_quay(s))
    distant,sprays=cached(s,'willow',lambda:willow_bank(s,False))
    inst = inst+leaves+ferns+sprays
    things=things+islands+wall+distant+[(v,m,I4,True) for v,m in s.set('d_zig',bridge)[0]]
    things+=gong.far(s,'summer',t,.26,off=LAKE)
    for j in (0,1):
        b=flying(t,j)
        d=flying(t+.014,j)-flying(t-.014,j)
        bank=sum(turning(t+o,j) for o in (-.10,-.05,0.,.05,.10))/5+.08*sin(1.9*t+j*1.54)
        things+=swallow(s,b,d,t,bank*(1.-sm(165.7,166.81,t)),j,sm(166.15,166.9,t))
    focus=lerp(at,flying(t,1),sm(159.63,161.,t)*(1.-sm(167.28,167.51,t)))
    ap=.009-.007*sm(160.1,161.,t)+.011*sm(163.3,164.4,t)-.012*sm(165.6,166.97,t)
    q=dict(pal=pal,things=things,inst=inst,umbs=[],eye=eye,at=at,up=up,
           fov=fov,roll=roll,focus=focus,ap=ap,sr=8.,sc=at,draw=[vault],
           sub=verse([(154.05,.889,.244,.475),(162.13,.060,.562,.366)]),
           cloud=floating(s,t,True),expo=1.-.64*sm(167.3,168.5,t))
    if t<165.21:
        pond(q,taps=SPLASHES,rk=.13,zr=-22.,deep=(.007,.031,.022))
    q['draw'].append(drizzle)
    return q


SHOTS = [(IN, s08), (LAMP, s09), (LOTUS, s10), (FLIGHT, s11)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
