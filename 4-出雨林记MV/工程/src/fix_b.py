"""corrections, section b: 50.37 - 93.35 s (s08 - s14)"""
import numpy as np, meshes as m, layers, moderngl
from math import *
from lib import *
FIX, SCENE = {}, {}
def ex(n, v):
    """exposure that does not depend on the calibration table"""
    import shots; return v/shots.EX.get(n, 1.)
def lag(t, l, *k): return float(key(t-l, *k))
def shot(d, n):
    def g(f): d[n] = f; return f
    return g
# ================= s08 + s09: one take. Every drop stops in its place; the rows bend into an umbrella of nothing but drops; then one of them has a pulse
CELL, UR, UH, NRIB = .50, 4.6, 12.0, 24                                 # the umbrella has the 24 ribs and the proportions of the great one in s12
LN_, LB_ = (40, 48, 40), (-20*.50, -6., -20*.50)
def canopy(q, a):
    """a point of the umbrella: q 0 at the top .. 1 at the rim, a the angle"""
    rib = np.abs(np.sin(a*NRIB/2)); r = UR*q*(1-.035*rib*q); return np.stack([r*np.cos(a), UH+UR/.62*(.30*(1-q**1.25)-.030*rib*q), r*np.sin(a)], -1)
HA, HQ = 14*2*pi/NRIB+pi/NRIB*.98, .56; HE = canopy(np.array(HQ), np.array(HA))+[0, -.02, 0]; HN = np.array([.46, -.70, .54]); HN /= np.linalg.norm(HN)
IDEAL = '''layout(std430,binding=3) readonly buffer FB{vec4 FQ[];};uniform vec4 FM;/* umbrella clock, turn, light of the umbrella, light of the rows */uniform vec3 LB;uniform ivec3 LN;uniform vec4 LC;uniform vec4 RH;uniform vec4 RW;uniform float RP;uniform vec3 EY;
float ez(float x){x=clamp(x,0.,1.);return x*x*x*(x*(6.*x-15.)+10.);}
void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 e0=rnd(id,uint(SD)).xyz;vec3 e1=min(e0,1.-e0)*2.;float ed=smoothstep(0.,.12,min(min(e1.x,e1.y),e1.z));
 ivec3 k=ivec3(int(id)%LN.x,(int(id)/LN.x)%LN.y,int(id)/(LN.x*LN.y));vec3 g=LB+(vec3(k)+.5)*LC.x;float ts=(r.x*.75+r.y*.3)*LC.y,a=LC.z-ts,re=max(-a,0.);
 float settle=a>0.?-.055*exp(-a*4.5)*sin(a*17.):0.;float br=sin(dot(g,vec3(.42,.55,.36))-T*1.5);vec3 lp=g+vec3(.25,1.,.2)*.022*br*smoothstep(.2,1.2,a)+vec3(0,re*7.+settle,0);s=vec3(0,-7.*DTAU*step(1e-4,re),0);
 vec4 F0=FQ[id*2u],F1=FQ[id*2u+1u];bool um=F1.z>.5;float u0=um?ez((FM.x-F1.y)/1.15):0.,cs=cos(FM.y),sn=sin(FM.y);vec3 h=F0.xyz;float q=length(h.xz)/4.6,an=atan(h.z,h.x);h.y+=.075*sin(T*1.25-q*3.2)*q+.030*sin(an*3.+T*.9)*q;h+=(r.xyz-.5)*.035+.010*vec3(sin(T*1.7+r.x*40.),sin(T*1.4+r.y*40.),cos(T*1.6+r.z*40.));h.xz=mat2(cs,sn,-sn,cs)*h.xz;
 vec3 arc=vec3(0,-.55*sin(3.1416*u0),0);p=mix(lp,h,u0)+arc;float z=length(p-EY);float wv=.5+.5*sin(dot(g,vec3(.31,-.22,.40))+T*1.15);vec3 warm=vec3(1.06,1.,.89),cl=DC*mix(vec3(.70,.82,1.),warm,exp(-z*.22))*(.30+1.1*wv*wv)*exp(-z*.20)*(.22+.78*smoothstep(.3,2.2,z))*1.35*LC.w*FM.w;
 vec3 cu=DC*warm*F1.x*FM.z*(.80+.35*sin(T*1.6-q*5.+r.w*2.))*(.25+.75*smoothstep(.25,1.6,z));c=mix(cl,cu,u0)/max(ed,.02);rad=mix(RAD*(.88+.24*r.z),F0.w,u0);
 if(RH.w>0.){vec3 d=p-RH.xyz;float l=length(d);vec3 n=normalize(d+1e-4);for(int i=0;i<2;i++){float w=(l-RW[i*2]*3.0)/.38;p+=n*RW[i*2+1]*.10*exp(-w*w)/(1.+l*.45);c*=1.+1.3*RW[i*2+1]*exp(-w*w)*exp(-l*.45);}
  vec3 ax=RH.xyz-EY;float L=length(ax);ax/=L;vec3 v=p-EY;float dp=dot(v,ax);if(dp>.05){vec3 o=v-ax*dp;float ro=length(o)+1e-4,ph=atan(dot(o,normalize(cross(ax,vec3(0,0,1)))),dot(o,normalize(cross(ax,vec3(1,0,0))))),R=RH.w*dp/L*(1.+.035*sin(ph*2.+T*1.1)+.030*sin(ph*5.-T*1.7)+.09*(r.w-.5)),rn=sqrt(ro*ro+R*R);p+=o/ro*(rn-ro)*smoothstep(.0,.35,dp/L);
   float rk=smoothstep(.55,.05,(rn-R)/(R+1e-3))*smoothstep(1.4,.3,abs(dp-L))*RP*step(.58,r.w)*(.35+.65*r.y);c*=mix(vec3(1.),vec3(.60,.055,.045),smoothstep(.0,.30,rk));}}
 if(int(id)==RHI)c=vec3(0);}'''
REDV = '#version 430\nuniform vec4 HP;uniform vec3 cam;uniform mat4 VP;out vec3 wp;void main(){vec3 f=normalize(HP.xyz-cam),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);vec2 k=(vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.)*HP.w*1.9;wp=HP.xyz+r*k.x+u*k.y;gl_Position=VP*vec4(wp,1);}'
REDF = '''
in vec3 wp;out vec4 o;uniform vec4 HP,CAM;uniform vec2 BT;/* squash (signed), glow */uniform sampler2D envt;uniform float KR;
float D(vec3 p){vec3 q=(p-HP.xyz)/HP.w;q*=vec3(1.-.11*BT.x,1.+.15*BT.x,1.-.11*BT.x);float l=length(q);vec3 n=q/max(l,1e-4);float w=.030*sin(n.x*3.+T*3.1)*sin(n.y*2.6-T*2.3)+.018*sin(n.z*4.+n.y*2.+T*4.)+BT.x*.05*sin(n.x*3.+n.z*4.+T*9.)-.05*n.y+.05*n.y*n.y*n.y;return (l-1.-w)*HP.w*.62;}
void main(){vec3 d=normalize(wp-cam);float L=length(HP.xyz-cam),t=L-HP.w*1.6,h=1.;float mn=1e9;for(int i=0;i<44;i++){h=D(cam+d*t);mn=min(mn,h/t);if(h<HP.w*.002||t>L+HP.w*1.6)break;t+=h;}
 float al=smoothstep(1.4/RES.y,0.,mn);vec3 p=cam+d*t;vec2 e=vec2(HP.w*.02,0);vec3 n=normalize(vec3(D(p+e.xyy)-D(p-e.xyy),D(p+e.yxy)-D(p-e.yxy),D(p+e.yyx)-D(p-e.yyx)));
 float nv=clamp(dot(n,-d),0.,1.);vec3 rf=refract(d,n,.76);float th=0.;vec3 q=p+rf*HP.w*.05;for(int i=0;i<12;i++){if(D(q)>0.)break;th+=HP.w*.17;q+=rf*HP.w*.17;}th/=HP.w;
 vec3 ax=normalize(HP.xyz-cam),vr=normalize(cross(ax,vec3(0,1,0))),vu=cross(vr,ax),wq=p-HP.xyz;vec2 cs=gl_FragCoord.xy/RES-vec2(dot(wq,vr),dot(wq,vu))*CAM.x/L/RES,nn=vec2(dot(n,vr),dot(n,vu));float r2=dot(nn,nn);
 vec2 su=cs-nn*(.62+.55*r2)*vec2(.62*RES.y/RES.x,.62)*1.25;vec2 in_=smoothstep(vec2(0.),vec2(.05),su)*smoothstep(vec2(1.),vec2(.95),su);vec3 bg=(textureLod(envt,su,.6).rgb*1.5+textureLod(envt,su,3.).rgb*1.1)*in_.x*in_.y;float lb=min(dot(bg,vec3(.33)),1.3);
 vec3 ld=normalize(vr*-.45+vu*.80-ax*.42);float lit_=.5+.5*dot(n,ld),ca=pow(max(dot(n,normalize(vr*.42-vu*.74-ax*.40)),0.),5.);
 vec3 c=vec3(.085,.0040,.0045)*(.35+.65*th)*(.55+.45*lit_);c+=vec3(.95,.060,.045)*lb*(.55+.45*nv)*exp(-th*.12);c+=vec3(.62,.030,.024)*ca*(.55+.55*BT.y);c*=mix(.42,1.,smoothstep(.10,.60,nv));
 float rim=pow(1.-nv,2.6);c+=vec3(.70,.085,.070)*rim*(.35+.65*smoothstep(-.6,.9,dot(nn,vec2(-.4,.8))+.25))*(.8+.3*BT.y);vec3 r=reflect(d,n);float s1=pow(max(dot(r,normalize(ld-ax*.35)),0.),420.),s2=pow(max(dot(r,normalize(vr*.55+vu*.45-ax*.75)),0.),900.);c+=vec3(1.,.90,.86)*(s1*2.4+s2*.9);o=vec4(c*KR,al);}'''
def red_extra(H, r, b, glow, kr):
    def f(s, v, u, maps, dv):
        c = s.c; c.disable(moderngl.BLEND); cp = s.full('copy', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;void main(){o=texture(t,uv);}'); v['ef'].use(); s.bind(cp, t=v['hd']); s.quad(cp).render(moderngl.TRIANGLES, 3); v['ev'].build_mipmaps(); v['ev'].filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        import engine; p = s.prog('redheart', REDV, '#version 430\n'+engine.COMMON+REDF); v['hf'].use(); c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.uni(p, **u); s.uni(p, HP=np.array([*H, r], 'f4'), BT=(float(b), float(glow)), KR=float(kr)); s.bind(p, envt=v['ev']); s.quad(p).render(moderngl.TRIANGLE_STRIP, 4); c.blend_func = moderngl.ONE, moderngl.ONE
    return f
BT0 = 57.5319
def pulse(t):
    """lub-dub on the beat: (shape 0..1, [(age, strength)] of the last two beats)"""
    p = (t-BT0) % .8955; b = exp(-p*8)*min(p/.05, 1)+.55*exp(-max(p-.27, 0)*9)*(min((p-.27)/.05, 1) if p > .27 else 0); return b, p
def quiver(t):
    """each beat swells it, then it flattens, and it rings out like water"""
    f = lambda q: exp(-q*5.2)*sin(q*19.)*min(q/.03, 1) if q > 0 else 0.
    p = (t-BT0) % .8955; return -(f(p)+.55*f(p-.27)+.12*f(p+.8955)+.10*f(p+.6255))
_CL = {}
def drops_home(e):
    """for every drop of the rows: its place on the umbrella, if it has one (ribs, rings between them, rim, struts, handle)"""
    if 'b' not in _CL:
        r = np.random.default_rng(8); N = LN_[0]*LN_[1]*LN_[2]; i = np.arange(N); g = np.array(LB_)+(np.c_[i % LN_[0], i//LN_[0] % LN_[1], i//(LN_[0]*LN_[1])]+.5)*CELL; U = []; add = lambda P, rad, b: U.append(np.c_[P, np.full(len(P), rad), b*np.ones(len(P))])
        q, a = [x.ravel() for x in np.meshgrid(np.linspace(.04, 1, 104), np.arange(NRIB)*2*pi/NRIB, indexing='ij')]; q = np.clip(q+r.normal(0, .0022, len(q)), .03, 1); add(canopy(q, a), .0225, .30+.55*np.minimum(q*1.6, 1))
        for k, qq in enumerate(np.linspace(.09, 1, 46)): n = max(int(round(qq*UR*2*pi/NRIB/.105)), 1); f = (np.arange(1, n+1)-.5*(k % 2)*(n > 2))/(n+1); a = (np.arange(NRIB)[:, None]+f).ravel()*2*pi/NRIB; add(canopy(np.full(len(a), qq), a), .0175, .40)
        a = np.linspace(0, 2*pi, 24*24, endpoint=False); add(canopy(np.ones(len(a)), a), .0215, .80); y = np.linspace(UR/.62*.36, -UR/.62*.50, 118); add(np.c_[0*y, UH+y, 0*y], .024, .70); w = np.linspace(0, pi*1.05, 24); add(np.c_[.30*(1-np.cos(w))*0+.32-.32*np.cos(w), UH-UR/.62*.50-.32*np.sin(w), 0*w], .024, .70)          # shaft and a curved handle
        for x in np.linspace(0, 2*pi, 12, endpoint=False): t_ = np.linspace(0, 1, 46)[:, None]; add(np.array([0, UH+UR/.62*.02, 0])*(1-t_)+canopy(np.array(.5), np.array(x))*t_, .017, .50)
        U = np.concatenate(U); K = len(U); E0 = np.array([0, 1.4, .3]); d = g-E0; up = d[:, 1] > 1.2; dirn = lambda v: np.hypot(v[:, 0], v[:, 2])/np.maximum(v[:, 1], .1); key_ = np.where(up & (d[:, 1] < 15), dirn(d), 99+r.random(N)); o = np.argsort(key_)[:K]; m_ = np.argsort(dirn(U[:, :3]-E0)); A = np.zeros((N, 8), 'f4')
        for c in range(0, K, 500): S_, O = o[c:c+500], m_[c:c+500]; o[c:c+500] = S_[np.argsort(np.arctan2(d[S_, 2], d[S_, 0]))]; v = U[O]; m_[c:c+500] = O[np.argsort(np.arctan2(v[:, 2], v[:, 0]))]
        A[o, :4] = U[m_, :4]; A[o, 4] = U[m_, 4]; A[o, 5] = np.clip(np.hypot(U[m_, 0], U[m_, 2])/UR, 0, 1)*.85+.12*r.random(K); A[o, 6] = 1; _CL['b'] = e.c.buffer(A.tobytes()); _CL['h'] = int(o[np.argmin(np.linalg.norm(U[m_, :3]-HE, axis=1))]); _CL['K'] = K
    _CL['b'].bind_to_storage_buffer(3)
def ideal(t):
    """one slow glide: tilt up under the falling rain, rest below the crown, drift out so that it is seen to be an umbrella, then up to the red drop"""
    H = lambda a, b=(0, 0, 0): HE+HN*a+np.array(b); eye = spline(t, (50.37, (.75, 1.2, 4.6)), (51.3, (.45, 1.2, 2.5)), (52.3, (.12, 1.35, .75)), (53.2, (.55, 1.7, 1.0)), (54.0, (2.2, 2.3, 2.9)), (55.4, (4.9, 3.1, 6.2)), (57.53, (5.5, 5.4, 6.6)), (59.3, H(1.75)), (60.8, H(.70)), (61.9, H(.62)), (63.3, H(1.7, (.1, -.1, .1))), (64.75, H(3.7, (.5, -.3, .5)))); T_ = spline(t, (50.37, (.0, 3.6, -1.2)), (51.3, (0, 5.8, -.35)), (52.3, (0, 9.5, .1)), (53.2, (.03, 11.7, .02)), (54.2, (.05, 11.5, .16)), (55.0, (.0, 11.6, .05)), (55.8, (.05, 11.2, .1)), (57.4, (0, 11.2, 0))); f = lerp(T_, HE, sm(57.2, 59.2, t))-eye; f /= np.linalg.norm(f)
    p = asin(f[1]); y = atan2(f[0], -f[2]); ro = float(key(t, (50.37, -.14), (53., 0), (61.9, 0), (64.7, .08))); u = np.array([-sin(y)*sin(p), cos(p), cos(y)*sin(p)]); s = np.cross(f, u); return eye, f, u*cos(ro)+s*sin(ro)
def lattice(e, hu, t):
    drops_home(e); eye, f, up = ideal(t); a = sm(58.3, 60.8, t); big = sm(61.9, 64.6, t); b, p = pulse(t); on = sm(58., 59.4, t); rr = .026+.054*a+.030*big; w = rr*a*(1.42+.22*b); g = a*(1+.35*big); d = np.linalg.norm(HE-eye); ck = t-51.75; um = sm(52.4, 53.9, t); cd = 1-sm(50.85, 52.5, t)                      # comes in out of the cold night of s07 and warms while the rain comes to rest
    u = dict(LB=LB_, LN=LN_, LC=(CELL, 1.75, float(t-50.37), float(1-.30*a+.05*big)), RH=(*map(float, HE), float(w)), RW=np.array([p, on*(.45+.75*g), p+.8955, on*(.45+.75*g)*.6], 'f4'), EY=tuple(map(float, eye)), RP=float(.55*a), FM=(float(ck), float(-.16*(1-sm(53.4, 57.6, t))), float(.235), float(1-.80*um)))
    fo = float(key(t, (50.37, 4.2), (52.4, 5.), (53.6, 11.), (57.4, 11.), (59.2, max(d, .5)))) if t < 59.2 else max(d, .5); S = base(t, eye, eye+f*4, tau=0., sat=1., water=False, fov=56, focus=fo, apr=.0055, nearfade=float(key(t, (50.37, 2.4), (57.6, .9), (59.6, .28), (62., .28), (64.2, 2.8))), kill=0., gain=9., drops=[(HE, (1., 1., 1.), LN_[0]*LN_[1]*LN_[2], .0190, 0.)], warp=(IDEAL.replace('RHI', str(_CL['h'] if t > 57.4 else -1)), u), splash=(), haze=(.0002, 40, 0),
        lights=[dict(type='dir', dir=-f+np.array([.2, -.25, 0]), col=lerp((1., .88, .68), (.80, .92, 1.06), cd), pow=.42), dict(type='dir', dir=(.3, -1, .1), col=(.62, .76, 1.), pow=.10)], phase=(.35, 5., 5.), sky=lerp((.0012, .0014, .0019), (.015, .020, .028), cd), dcol=tuple(lerp((1, 1, 1), (.31, .35, .40), cd)), up=up)
    S['eye'] = np.asarray(eye, float); S['extra'] = red_extra(HE, rr, quiver(t)*on, b, .60) if t > 57.4 else None; return S
@shot(SCENE, 's08')
def s08(e, hu, t): S = lattice(e, hu, t); S['expo'] = ex('s08', 1.62); return S
@shot(SCENE, 's09')
def s09(e, hu, t): S = lattice(e, hu, t); S['expo'] = ex('s09', 1.62); return S

# ---- hands that really reach things
def ik(hu, R, root, side, tgt, pole, hand=None):
    """bend one arm so that the wrist arrives at tgt (body frame); pole: where the elbow points"""
    q = '.L' if side == 'Left' else '.R'; B = hu.bones(R, root); a, b, c = (hu.joint(B, n+q) for n in ('upperarm01', 'lowerarm01', 'wrist')); l1, l2 = np.linalg.norm(b-a), np.linalg.norm(c-b); v = np.asarray(tgt, float)-a; d = min(np.linalg.norm(v), (l1+l2)*.985); v /= np.linalg.norm(v)
    w = np.asarray(pole, float); w = w-v*(w@v); w /= np.linalg.norm(w); x = (l1*l1-l2*l2+d*d)/(2*d); y = sqrt(max(l1*l1-x*x, 0)); hu.aim(R, side+'Arm', v*x+w*y); hu.aim(R, side+'ForeArm', v*(d-x)-w*y)
    if hand is not None: hu.aim(R, side+'Hand', hand)
def keep(S): S['_own'] = (list(S.get('pts', ())), list(S.get('fire', ())), list(S['lights']), len(S['inst'])); return S
def restore(S, drop=()):
    """take back what a layer put on top, except the props named otherwise"""
    p, f, l, n = S['_own']; S['pts'], S['fire'], S['lights'] = p, f, l; S['inst'] = S['inst'][:n]+[x for x in S['inst'][n:] if x[0] not in drop]; return S
# ================= s10: a candle can only burn in this rain because he is the roof over it. When his strength goes the rain gets in
GIVE = ((64.7, 0.), (65.50, 0.), (65.88, -.16), (66.32, 1.10), (66.75, .95), (67.76, 1.0)); CP = np.array([0., .055, .57])
def shelter(hu, t):
    """on both knees, folded over the flame, hands round it; at 两成 the back sinks, the hands fall away"""
    R = hu.rest(); a, b, c, d = (lag(t, l, *GIVE) for l in (0., .05, .12, .22)); f = lambda k, z=0.: hu.rot((0, 0, 1), z)@hu.rot((1, 0, 0), k); br = sin(6.2832*.36*t)
    for j, x, z in (('Hips', 24, 0), ('LowerBack', 40+3*a, 3*a), ('Spine', 56+5*a+1.5*br, 8*a), ('Spine1', 68+6*a+2.2*br, 13*b), ('LeftShoulder', 66+7*b, 15*b), ('RightShoulder', 66+7*b, 15*b), ('Neck', 78+8*c, 13*c), ('Neck1', 84+12*c, 14*c), ('Head', 74+30*d, 18*d)): R[hu.J[j]] = f(x, z)
    for s, x in LR: limb(hu, R, s, x, None, None, None, (.30, -.62, .78), (-.06, -.20, -1), 82)
    alive(hu, R, .7, 1.1+.8*max(a, 0), .3, 1.); root = [0, .36-.045*a, -.06-.03*a]; g = lambda l, *k: np.array(key(t-l, *k)); hl = lerp((.10, .225, .60), (.27, .075, .66), max(b, 0)); hr = lerp((-.15, .115, .37), (-.24, .055, .33), max(c, 0)); sh = .004*sin(t*31)*(1-a)
    ik(hu, R, root, 'Left', hl+[sh, 0, 0], (1, .1, -.5), lerp((-.50, .55, .60), (.25, -.35, .9), max(c, 0))); ik(hu, R, root, 'Right', hr-[sh, 0, 0], (-.8, .1, -1), lerp((.25, -.45, .85), (-.2, -.5, .85), max(d, 0))); return hu.bones(R, root, finger={'1': 10, '2': 18, '3': 20, '4': 22, '5': 24})
def wax(e):
    """what is left of a tall candle: a stub, and the wax of all the rest set in a pool over a flat stone"""
    if 'waxpool' in e.mesh: return
    r = np.random.default_rng(6); n = 96; a = np.linspace(0, 2*pi, n, endpoint=False); lobe = 1+.22*np.sin(a*3+1)+.13*np.sin(a*5+2)+.07*np.sin(a*9); P = []
    for q, h in ((.02, .030), (.32, .029), (.55, .024), (.78, .019), (.93, .014), (1., .004), (.98, .0)): P.append(np.stack([.155*q*(lobe*q+1-q)*np.cos(a), h*(1+.35*np.sin(a*4+q*9)*q)+0*a, .155*q*(lobe*q+1-q)*np.sin(a)], -1))
    I = np.arange(len(P)*n).reshape(len(P), n); J = np.roll(I, -1, 1); g = lambda I, J: np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)]); parts = [(np.concatenate(P), g(I, J))]
    for k in range(9):                                                                    # runs of wax down the stub and over the edge of the stone
        x = r.uniform(0, 6.28); u = np.linspace(0, 1, 9); y = .066*(1-u)**1.4+.016; q = .031+.004*u+.034*u**3; parts.append(m.tube(np.stack([q*np.cos(x+.2*u), y, q*np.sin(x+.2*u)], -1), .0055+.004*u, 7))
    for x in (.4, 1.3, 2.2, 3.9, 5.2): u = np.linspace(0, 1, 8); q = .150+.050*np.minimum(u*2.2, 1); parts.append(m.tube(np.stack([q*np.cos(x), .014-.062*np.maximum(u-.35, 0), q*np.sin(x)], -1), .009-.004*u, 7))
    e.add_mesh('waxpool', *m.cat(parts), beads=16000); st = m.revolve([(.001, .055), (.17, .054), (.215, .040), (.23, .015), (.22, .0)], 40); v = st[0].copy(); v[:, [0, 2]] *= (1+.10*np.sin(np.arctan2(v[:, 2], v[:, 0])*3+.6))[:, None]; e.add_mesh('stone', v, st[1], beads=9000)
SHEL = '''uniform vec4 BR;uniform float MO;uniform vec3 EY;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){float l=length(p-BR.xyz);vec3 ax=BR.xyz+vec3(0,.12,0)-EY;float L=length(ax);ax/=L;float al=dot(p-EY,ax);if(al<L)c*=mix(.12,1.,smoothstep(.10,.62,length(p-EY-ax*al)*L/max(al,.4)));c*=mix(smoothstep(BR.w,BR.w*.35,l),1.,MO);}'''
@shot(SCENE, 's10')
def s10(e, hu, t):
    wax(e); ry = 1.32; W = m.M((0, 0, 0), ry); B = shelter(hu, t); a = lag(t, .0, *GIVE); fc = (W@np.r_[CP+[0, .115, 0], 1])[:3]; hits = np.array([66.02, 66.13, 66.21, 66.34, 66.58, 66.93, 67.31]); sp = sum(exp(-(t-h)*9) for h in hits if t >= h)
    I = float(key(t, (64.7, 1.), (66.00, 1.), (66.10, .55), (66.17, .75), (66.30, .22), (66.42, .30), (66.55, .16), (66.75, .21), (67.76, .19)))*(1+.05*sin(t*23)+.04*sin(t*37+1)+.10*(I_wob(t)))*(1-.35*min(sp, 1)); far = 1-sm(65.95, 66.6, t)
    eye = spline(t, (64.7, (1.35, .80, 2.75)), (66.2, (1.02, .60, 2.12)), (67.76, (.86, .48, 1.85))); tgt = lerp((.24, .52, .05), (.34, .36, .10), sm(65.4, 67.4, t)); R = 1.1+5.2*I
    P = []; q = np.random.default_rng(3); k = max(t-66.0, 0)
    for h in np.concatenate([hits, 66.1+1.6*q.random(9)]):                                # the rain that gets past his shoulder
        y = .17+2.6*(h-t)+4.9*(h-t)**2; x = fc+[q.uniform(-.05, .05), 0, q.uniform(-.05, .05)]
        if h > t and y < .56: P.append(np.r_[x[0], y, x[2], x[0]+.002, y+.05+.10*(h-t), x[2], .0036, .030, .024, .018])
        if 0 < t-h < .22:
            g = q.normal(0, 1, (12, 3)); b = t-h
            for z in g: P.append(np.r_[fc+np.array([z[0]*.35, 1.0+.4*abs(z[1]), z[2]*.35])*b+[0, -4.9*b*b-.02, 0], fc+np.array([z[0]*.35, 1.0+.4*abs(z[1]), z[2]*.35])*(b+.012)+[0, -4.9*b*b-.02, 0], .0018, np.array([.030, .021, .013])*(1-b/.22)])
    if k > .05:                                                                           # one thin thread of smoke from the drowned wick
        n = 260; u = np.linspace(0, 1, n); b = u*min(k*.62, .85); w = .010+.16*b; r_ = q.normal(0, 1, (n, 3)); sx = np.sin(b*9-t*2.2)*w*.8+.12*b*b; sz = np.cos(b*7-t*1.7)*w*.6; X = np.c_[fc[0]+sx+r_[:, 0]*w*.12, fc[1]+.02+b, fc[2]+sz+r_[:, 2]*w*.12]; al = sm(66.05, 66.5, t)*(1-.4*sm(66.9, 67.7, t))*(1-u)**1.2*np.minimum(u*12, 1); P += list(np.c_[X, X+[0, .012, 0], np.full(n, -.0075)-.010*u, np.outer(al*(.45+.55*np.sin(u*17-t*5)**2), (.60, .66, .76))*.00050])
    H = .115*(.38+.62*I**.8)*(1+.08*sin(t*13)); inst = [('me', W, 3, 0, ()), ('stone', W@m.M(CP-[0, .055, 0]), 10, -1, ()), ('waxpool', W@m.M(CP), 14, -1, ()), ('candle', W@m.M(CP+[0, .012, 0], 0, (.95, .80, .95)), 14, -1, ())]
    if far > 0: b = t-64.2; inst += [('box', m.M((-4.2+1.6*i+.5*sin(t*1.6+i*2), 2.0+.42*((i*2) % 3)+.16*sin(t*2.3+i*2), -4.5-2.6*b-1.1*((i*3) % 4)), t*.5+i*1.3, (.42, .003, .30), rx=.55*sin(t*1.7+i), rz=.45*cos(t*1.4+i)), 13, -1, ()) for i in range(4)]
    fl = fc+[0, H*.55, 0]; S = base(t, eye, tgt, fov=40, focus=np.linalg.norm(eye-fc), apr=.007, rb=((0, .5, .2), 1.6), ra=((0, 0, -14), 30.), inst=inst+forest('land', 3, (-45, 45, -80, 8), riv), poses=[B],
        lights=[dict(type='point', pos=fl, col=(1., .58, .28), pow=.28*I**.8, soft=.16, shadow=1, near=.03), moon((-.35, -.35, .85), .022+.030*far)], warp=(SHEL, dict(BR=(*map(float, fc), float(R)), MO=float(.35+.65*far), EY=tuple(map(float, eye)))), amb=np.array((.010, .014, .020))*(.35+.65*far), drops=[((0, 2.2, .5), (4, 2.4, 4.), 700000, .0015, 8.5), ((0, 9, -8), (18, 9, 18), 1100000*max(far, .25), .002, 8.5)],
        haze=(.012, 30, .1), splash=((900000, .0034, .34, .9), (420000, .0011, .24, 1.2)), beads={**BEAD, 10: (3000, .0010, .9, .05), 14: (16000, .0009, 1.1, .02)}, tint={**TINT, 3: (1, .96, .92, 1.5), 13: dim((1, .97, .9, 1.), far), 10: (.8, .9, 1., .5), 14: (.95, .15, .10, .55)}, spec=(.010, .22, .3), fire=[dict(mode=1, pos=fc+[0, -.004, 0], size=(H*.20, H*1.35, .02), n=2600, int=.10*(.35+.65*I), rad=.0012*H/.05, col=(1., .52, .18))], pts=[(np.array(P).reshape(-1, 10), 0)] if P else [], gain=60)
    return keep(S)
def I_wob(t): return sin(t*9.1)*sin(t*5.3+1)
@shot(FIX, 's10')
def f10(S, e, hu, t): S = restore(S, ('candle', 'box')); S['expo'] = ex('s10', 1.35); return S
# ================= s11: every streak is a needle. They all find the red star; it goes out; each one points somewhere else
STAR = np.array([4.0, 11.0, -40.])
NEED = '''uniform vec4 BR;uniform vec3 SP,EY;uniform vec4 NK;/* aligned, clock since aligning, clock since the star went, star light */
void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){uint k=id>>1;bool red=(id&1u)==0u;vec4 a=rnd(k,4001u),b=rnd(k,4002u);p=BC+(a.xyz*2.-1.)*BH;p.y=mod(p.y-(BC.y-BH.y)-TAU*(5.+2.*b.x),2.*BH.y)+BC.y-BH.y;
 vec3 d=normalize(SP-p);float y0=atan(d.x,-d.z),e0=asin(d.y);float w=5.5+3.*b.y,ta=max(NK.y-.25*b.z,0.),tl=max(NK.z-.30*b.w-.05*length(p.xz),0.);float ya=y0+(b.x-.5)*5.*exp(-ta*2.6)*cos(ta*w),ea=e0+(b.w-.5)*1.6*exp(-ta*3.)*cos(ta*w*.8);
 float sp=(b.x-.5)*2.;ya+=sp*(9.*(1.-exp(-tl*.9))+1.8*tl)+.5*sin(tl*(4.+3.*b.y)+a.x*6.)*min(tl*3.,1.);ea=mix(ea,(b.z-.5)*1.7,1.-exp(-tl*2.));
 vec3 n=vec3(sin(ya)*cos(ea),sin(ea),-cos(ya)*cos(ea));vec3 dn=normalize(mix(vec3(.02,-1.,.02),n,NK.x)+vec3(1e-4,0,0));float L=mix(.10,.085,NK.x);s=dn*L*(red?1.:-1.);rad=RAD*(.8+.5*a.w)*(red?1.12:1.);
 float ez=length(p-EY);vec3 ax=vec3(BR.x,1.0,BR.z)-EY;float al=dot(p-EY,normalize(ax)),of=length(p-EY-normalize(ax)*al);float cr=al<length(ax)?smoothstep(.25,.75,of):1.;float body=smoothstep(.42,.75,length((p-vec3(BR.x,.75,BR.z))*vec3(1.,.55,1.)));
 vec3 ct=red?mix(vec3(.62,.66,.72),vec3(1.1,.10,.07),.55*NK.w*NK.x):vec3(.55,.62,.72);c=DC*ct*smoothstep(.7,1.8,ez)*mix(.25,1.,cr)*body*smoothstep(BR.w,BR.w*.6,length((p-vec3(BR.x,1.,BR.z)).xz));if(p.y<.02)c=vec3(0);}'''
SEEK = ((67.76, 0.), (69.95, 0.), (70.32, 52.), (70.62, 50.), (71.06, -58.), (71.28, -55.), (71.7, 6.))
def seeking(hu, t):
    """he lifts his head to the star; when the needles scatter he looks where they point, one way, then the other"""
    R = hu.rest(); up = lag(t, 0, (67.76, 0), (68.55, 1.), (69.5, 1.), (70.05, .25), (71.6, .1)); a, b, c, d = (lag(t, l, *SEEK) for l in (0, .07, .13, .20)); f = lambda k: hu.rot((1, 0, 0), k); bend = 27-17*up
    for j, x in (('LowerBack', bend*.45), ('Spine', bend*.8), ('Spine1', bend), ('LeftShoulder', bend), ('RightShoulder', bend), ('Neck', bend+14-24*up), ('Neck1', bend+20-38*up), ('Head', bend+24-52*up)): R[hu.J[j]] = f(x)
    limb(hu, R, 'Left', 1, (.24, -.95, .48), (-.14, -.75, .72), (-.2, -.6, 1), (.12, -.10, 1), (.0, -1, -.06), 0); limb(hu, R, 'Right', -1, (.22, -1, .30+.1*sin(radians(d))), (.0, -.9, .46), (0, -.8, .4), (.08, -1, .08), (0, -.12, -1), 70)
    for j, k, v in (('LowerBack', .12, d), ('Spine', .24, c), ('Spine1', .36, c), ('LeftShoulder', .40, c), ('RightShoulder', .40, c), ('LeftArm', .36, d), ('RightArm', .36, d), ('LeftForeArm', .30, d), ('RightForeArm', .30, d), ('Neck', .62, b), ('Neck1', .82, b), ('Head', 1., a)): R[hu.J[j]] = hu.rot((0, 1, 0), k*v)@R[hu.J[j]]
    alive(hu, R, 1., 1.6, .8, 1.); return hu.bones(R, [0, .50, 0], finger={'1': 8, '2': 14, '3': 16, '4': 18, '5': 18})
@shot(SCENE, 's11')
def s11(e, hu, t):
    tau, r = clock(t, (67.4, 1.), (68.35, .05), (71.86, .02)); B = seeking(hu, t); W = m.M((0, 0, 0), pi-.12); lit_ = sm(67.8, 68.15, t)*(1-sm(69.2, 69.8, t))*(1-.55*(69.33 < t < 69.42))*(1-.35*(69.55 < t < 69.61))
    eye = spline(t, (67.76, (1.55, 1.05, 5.0)), (69.6, (1.95, 1.18, 4.35)), (71.6, (2.5, 1.42, 3.5))); tgt = lerp((.70, 1.28, -1.), (.35, .92, -1.), sm(69.6, 71.6, t)); nk = sm(68.15, 68.75, t)
    S = base(t, eye, tgt, tau=tau, dtau=r/48, fov=50, focus=np.linalg.norm(eye-[0, .8, 0]), apr=.006, rb=((0, .6, 0), 2.2), lights=[dict(type='point', pos=(.10, 1.25, -1.25), col=WARM, pow=.36, soft=.7), moon((-.75, -.45, .50), .022), dict(type='point', pos=(.6, 3.2, -3.4), col=(1., .10, .06), pow=.25*lit_, soft=1.)], inst=[('me', W, 3, 0, ())], poses=[B],
        warp=(NEED, dict(BR=(0., 1.2, 0., 8.5), SP=tuple(map(float, STAR)), EY=tuple(map(float, eye)), NK=(float(nk), float(max(t-68.2, 0)), float(max(t-69.62, 0)), float(lit_)))), kill=0., drops=[((0., 2.9, -2.2), (7.5, 2.9, 6.8), 110000, .0036, 0.)], amb=(.030, .036, .046), splash=((0, 0, 1, 1), (200000, .0012, .24, 1.)), beads={**BEAD, 3: (160000, .0012, 1.5, .25)}, haze=(.012, 30, .1), gain=62, ripple=(.5, .5, 0, 0))
    tw = 1+.10*sin(t*8)+.06*sin(t*19); P = [np.r_[STAR, STAR+[0, 1e-3, 0], -rr, np.array([1., .05, .03])*a*lit_*tw] for rr, a in ((.055, .55), (.10, .030), (.18, .010), (.32, .004), (.60, .0016))]; S['pts'] = [(np.array(P), 0)]; return S
@shot(FIX, 's11')
def f11(S, e, hu, t): S['pts'] = S['pts'][:1]; S['expo'] = ex('s11', float(lerp(1.75, 2.15, sm(69.8, 71.5, t)))); return S
# ================= s12: one umbrella over the whole forest. Whoever steps in under it stops being seen
UC, US = np.array([0, 0, -4.]), 26.
UNDER = '''uniform vec4 UU;uniform float DK;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){float d=length(p.xz-UU.xz),in_=smoothstep(UU.w+.6,UU.w-.4,d)*step(p.y,UU.y+3.);float bh=smoothstep(UU.z+4.,UU.z-10.,p.z)*smoothstep(UU.y+7.,UU.y-1.,p.y);c*=mix(1.,.02,DK*max(in_,bh));}'''
def bearer(hu, t, v=.80):
    """a small figure; the umbrella rides on the hand, and the hand rides on the walk"""
    R, h, d = hu.walk(t+.31, .95, .62); d0 = hu.walk(71.6+.31, .95, .62)[2]; root = [0, h-.10, 0]; ph = d*6.2832/1.36; sw = np.array([.022*sin(ph*.5), .016*sin(ph+.8), .02*sin(ph+.3)])
    ik(hu, R, root, 'Right', np.array([-.13, 1.22, .30])+sw, (-.6, -1, -.2), (.1, .6, .8)); B = hu.bones(R, root, finger={'1': 30, '2': 60, '3': 62, '4': 64, '5': 64}); w = hu.joint(B, 'wrist.R')+[.0, .04, .05]; tilt = (-.10+.045*sin(ph+.2), .05*sin(ph*.5+.9)); return B, d-d0, w, tilt
@shot(SCENE, 's12')
def s12(e, hu, t):
    from shots import me_walk; B, W, p, d = me_walk(hu, t, 71.6, 15.35, ry=pi, rate=.80, x=.55); h, f, L = lamp(hu, B, W, 15, dn=-.02); gone = sm(74.70, 75.15, t); dk = sm(74.0, 75.3, t); r = 16.1
    Bs, ds, w, ti = bearer(hu, t); ps = np.array([-3.9, 0, 13.35-ds]); g2 = sm(73.75, 74.2, t)                      # the one with the small umbrella goes in first
    eye = spline(t, (71.6, (-1.6, 1.45, 29.6)), (75, (-1.0, 1.05, 24.2)), (79., (-.1, 1.15, 17.6))); tgt = spline(t, (71.6, (0, 8.4, 0)), (73., (0, 7.4, 0)), (75.4, (.1, 6.4, 0)), (79, (.4, 5.4, 0)))
    op = key(t, (71.6, .13), (71.98, .10), (72.36, 1.07), (72.62, .97), (72.9, 1.0)); y = float(key(t, (71.6, 21.), (72.0, 17.5), (72.76, 9.0), (73.1, 9.5), (73.5, 9.35), (79, 8.9)))+.05*sin(t*1.7); U = m.M((UC[0], y, UC[2]), .13+.02*sin(t*.8), 1., rx=.012*sin(t*1.1), rz=.014*sin(t*.9+1))@np.diag([US*op, US*(1.5-.5*op), US*op, 1.])
    ny = -.62*US*(1.5-.5*op)+y; I = forest('land3', 7, (-60, 60, -60, 40), lambda x, z: max(hypot(x, z+4)-19.5, -99) if z < 12 else abs(x)-15); sm_ = 1-.93*dk; L['pow'] *= (1-.55*gone)*(1-.75*sm(77.0, 78.5, t))
    lamp_ = []; 
    if t > 74.2: q = h+[.16, -.02, 0]; a = sm(74.4, 75.1, t)*(1-.82*sm(76.6, 78.5, t))*(1+.05*sin(t*17)); lamp_ = [np.r_[q, q+[0, 1e-3, 0], -rr, np.array([1., .74, .44])*k*a] for rr, k in ((.026, .20), (.05, .030), (.085, .006))]
    S = base(t, eye, tgt, fov=58, focus=np.linalg.norm(eye-p), apr=.004, rdir=(.0, -1, .01), ra=((0, 0, 0), 38.), rb=((p[0], 1, p[2]), 1.5), lights=[L, moon((.03, -.62, .78), .070*(1-.25*dk)), moon((.03, -.24, .97), .050*(1-dk)), moon((-.8, -.5, .1), .022*sm_)],
        inst=I+[('dome', U.astype(np.float32), 6, -1, ()), ('me', W, 3, 0, ()), ('they2', m.M(ps, pi), 5, 1, ()), ('umbrella', m.M(ps, pi)@m.M(w, 0, 1., rx=ti[0], rz=ti[1])@m.M((0, .50, 0)), 12, -1, ())], poses=[B, Bs], drops=rain(eye, tgt, ((0, 13, 2), (30, 13, 30)), nf=3400000), warp=(UNDER, dict(UU=(*UC[[0]], y, UC[2], 16.1*float(op)), DK=float(dk))),
        splash=((2600000, .0044, .30, 1.7), (220000, .0010, .22, 1.15)), rings=[(0., -4., t-72.80, 9.)]*(t > 72.8)+steps(71.6, 99, 15.35, .80, x=.55, now=t, T=.76)[:12], tint={**TINT, 1: (.8, .9, 1., .55), 6: (1, 1, 1, 6.5), 2: dim((.80, 1.0, .98, 5.), 1-.80*dk), 3: dim((1, 1, 1, 1.4), 1-gone), 5: dim((1, 1, 1, 1.3), 1-g2), 12: dim((1., .72, .42, 1.5), 1-g2)},
        haze=(.02*(1-.6*dk), 60, .04), pts=[(curtain2(UC, r*op, y, t, i=.75*sm(72.30, 72.9, t)), .9)]+([(np.array(lamp_), 0)] if lamp_ else []), hide=((5, 12) if g2 > .995 else ())+((3,) if gone > .995 else ()), fade=1. if t < 78.70 else 0.)
    return keep(S)
def dim(c, k): return tuple(x*k for x in c)
def curtain2(*a, **k):
    from shots import curtain; return curtain(*a, **k)
@shot(FIX, 's12')
def f12(S, e, hu, t): n = S['_own'][3]; S = restore(S, ('they2', 'umbrella')); S['poses'] = list(S['poses'])[:2]; S['expo'] = ex('s12', float(lerp(.52, .72, sm(72.0, 74.5, t)))); return S
# ================= people around the fire: everyone on his own clock, all of them sink a little on the heavy beat
DANCE = ['94_01', '94_03', '94_05', '94_08', '90_30', '55_01', '113_04', '05_07']
def member(hu, i, tm, t, seed=0, n=24):
    q = np.random.default_rng(seed+40).random((n, 4)); R, r = hu.mocap(DANCE[(i*3+seed) % 8], 60+q[i, 0]*620+tm*30*(.80+.55*q[i, 1]), 0); r = r*[.5, 1, .5]; r[1] -= .055*hit(t-.10*q[i, 2], dec=5.)*(.5+q[i, 3]); return hu.bones(R, r)
def pool(hu, t, n=24, seed=0, tm=None): return [member(hu, i, t if tm is None else tm, t, seed, n) for i in range(n)]
# ================= s13: they throw money on the fire; every handful goes up as gold sparks; enough of them, and the star is gone
FPIT = np.array([0., 0., 0.]); TOSS = [(-1.75, 1.55, 80.62), (1.95, 1.65, 81.26), (2.85, .10, 81.71), (-1.75, 1.55, 82.16), (-2.45, -.70, 82.45), (1.95, 1.65, 82.78), (2.85, .10, 82.98), (-1.75, 1.55, 83.35), (1.75, -1.95, 83.48), (1.95, 1.65, 83.93), (-2.45, -.70, 84.02), (2.85, .10, 84.30), (-1.75, 1.55, 84.62)]; TF = .86
WHO_ = sorted({(a, b) for a, b, _ in TOSS})
def S13_ON():
    """who is in this shot: decided for all of it, so nobody can appear or vanish"""
    if 's13' not in KEPT:
        ok = set(range(46))
        for t in np.arange(79., 85.7, .1):
            for i, (r, a) in enumerate(spiral(46, t-80, 3.9, v=.10)):
                x, z = r*cos(a), r*sin(a)
                if min(hypot(x-p, z-q) for p, q in WHO_) < .95 or (z > 2.0 and -2.7 < x < 1.6) or z > 5.4: ok.discard(i)
        KEPT['s13'] = ok
    return KEPT['s13']
def face_on(hu, R):
    """take the clip's own heading out, so that +z is where the body faces"""
    a = degrees(atan2(R[hu.J['Hips']][0, 2], R[hu.J['Hips']][2, 2])); return hu.rot((0, 1, 0), -a)@R
def thrower(hu, t, k, x, z):
    """weight back, arm back, then the whole side goes into the throw and runs on after it"""
    ts = [c for a, b, c in TOSS if (a, b) == (x, z)]; u = min((t-c for c in ts), key=lambda v: abs(v-.1)); R, r = hu.mocap('142_05', 180+k*230+t*22, 0); R = face_on(hu, R); r = r*[.3, 1, .3]; f = lambda *q: key(u, *q)
    yaw = float(f((-.75, 0), (-.26, -34), (.04, 26), (.30, 34), (.95, 0))); y2 = lag(u, .05, (-.75, 0), (-.26, -34), (.04, 26), (.30, 34), (.95, 0)); lean = float(f((-.75, 0), (-.28, -9), (.06, 13), (.30, 17), (1., 0))); w = float(f((-.80, 0), (-.45, 1), (.45, 1), (1.05, 0))); r[1] -= .05*float(f((-.75, 0), (-.30, 1), (.02, .2), (.30, 1.), (1., 0)))
    for j, a, b in (('Hips', .35, .2), ('LowerBack', .55, .5), ('Spine', .8, .8), ('Spine1', 1., 1.), ('LeftShoulder', 1., 1.), ('RightShoulder', 1., 1.), ('Neck', .55, .6), ('Neck1', .4, .4), ('Head', .3, .2)): R[hu.J[j]] = hu.rot((0, 1, 0), a*yaw)@hu.rot((1, 0, 0), b*lean)@hu.near(R[hu.J[j]], .5)
    A = lambda l, *q: key(u-l, *q); arm = A(0, (-.75, (.20, -.95, .10)), (-.28, (.62, -.35, -.72)), (-.06, (.55, .25, .35)), (.05, (.20, .35, .92)), (.26, (-.22, -.42, .90)), (1., (.20, -.95, .10))); fo = A(.05, (-.75, (.05, -.75, .55)), (-.28, (.38, .55, -.70)), (-.06, (.30, .85, -.10)), (.05, (.02, .55, .85)), (.26, (-.35, -.62, .72)), (1., (.05, -.75, .55))); ha = A(.10, (-.75, (0, -.7, .7)), (-.24, (.2, .7, -.7)), (.0, (.1, .95, .3)), (.10, (0, .1, 1.)), (.28, (-.3, -.9, .4)), (1., (0, -.7, .7)))
    sl = lambda n, d, w: R.__setitem__(hu.J[n], hu.near(aimed(hu, n, d)@R[hu.J[n]].T, 1-w)@R[hu.J[n]])
    for n, d in (('RightArm', arm), ('RightForeArm', fo), ('RightHand', ha)): sl(n, (-d[0], d[1], d[2]), w)
    c = A(.04, (-.75, (.25, -.95, .1)), (-.24, (.45, -.45, .75)), (.10, (.45, -.75, -.35)), (.95, (.25, -.95, .1))); sl('LeftArm', (c[0], c[1], c[2]), w); return hu.bones(R, r, finger={'1': 12, '2': 26-20*w*(u > 0), '3': 30-24*w*(u > 0), '4': 34-26*w*(u > 0), '5': 34-26*w*(u > 0)})
def aimed(hu, n, d): return hu.align(hu.rd[hu.J[n]], d)
_PALM = {}
def palm(hu, k, x, z, tr):
    if (x, z, tr) not in _PALM: M_ = m.M((x, 0, z), atan2(FPIT[0]-x, FPIT[2]-z)); _PALM[(x, z, tr)] = (M_@np.r_[hu.joint(thrower(hu, tr, k, x, z), 'wrist.R')+[0, .02, .07], 1])[:3]
    return _PALM[(x, z, tr)]
def pyre(e):
    if 'pyre' in e.mesh: return
    r = np.random.default_rng(4); P = []
    for k in range(11): a = k*2*pi/11+r.uniform(-.15, .15); d = np.array([cos(a), 0, sin(a)]); u = np.linspace(0, 1, 5)[:, None]; b = d*(.95+.15*r.random()); c = -d*.12+[0, 1.05+.35*r.random(), 0]; P.append(m.tube(b*(1-u)+c*u+r.normal(0, .012, (5, 3)), .062-.02*u[:, 0]+.01*r.random(), 7))
    for k in range(6): a = k*pi/6+.2; d = np.array([cos(a), 0, sin(a)]); P.append(m.tube(np.stack([-d*1.05+[0, .06+.05*(k % 2), 0], [0, .09+.05*(k % 2), 0], d*1.05+[0, .06+.05*(k % 2), 0]]), .075, 7))
    e.add_mesh('pyre', *m.cat(P), beads=9000)
def coins(hu, t):
    I = []
    for x, z, tr in TOSS:
        k = WHO_.index((x, z)); a = t-tr
        if not -.05 < a < TF+.05: continue
        p0 = palm(hu, k, x, z, tr); q = np.random.default_rng(int(tr*100)).random((14, 6))
        for i in range(14):
            b = a-.13*q[i, 0]; T = TF*(.84+.30*q[i, 1])
            if not 0 < b < T: continue
            p1 = np.array([.55*(q[i, 2]-.5), 1.0+.5*q[i, 3], .55*(q[i, 4]-.5)]); v = (p1-p0)/T; v[1] += 4.9*T; p = p0+v*b+[1.25*(q[i, 5]-.5)*sin(pi*b/T), -4.9*b*b+1.1*(q[i, 3]-.5)*sin(pi*b/T), .9*(q[i, 1]-.5)*sin(pi*b/T)]; I.append((('coin', 'coinf')[i % 3 == 0], m.M(p, 2.6*q[i, 5]+b*3, .85, rx=1.2+b*(5+5*q[i, 0]), rz=b*3), 7, -1, ()))
    return I
SKY_ = None
def sparks(t, star, eye):
    """what the money turns into. Each handful lands, flares, and sends its own gold up; the wind leans it across the star"""
    P = []; sd = star/np.linalg.norm(star); s_ = np.cross(sd, [0, 1, 0]); s_ /= np.linalg.norm(s_); u_ = np.cross(s_, sd)
    for j, (x, z, tr) in enumerate(TOSS):
        a = t-tr-TF
        if a <= 0: continue
        n = 620+210*j; r = np.random.default_rng(700+j); q = r.random((n, 6)); g = r.normal(0, 1, (n, 3)); p0 = np.c_[.42*g[:, 0]*.6, .9+.8*q[:, 0], .42*g[:, 1]*.6]; D = 8.+5*q[:, 1]; c = eye+sd*D[:, None]
        tg = np.where((q[:, 2] < .16+.026*j)[:, None], c+s_*g[:, :1]*D[:, None]*.085+u_*g[:, 1:2]*D[:, None]*.075, np.c_[.9+2.5*q[:, 3]+2.2*g[:, 0], 3.+9.*q[:, 4]**.8, -.5+2.2*g[:, 2]]); k = 1.5+1.5*q[:, 5]; b = np.maximum(a-.22*q[:, 3], 0); f = 1-np.exp(-b*k)
        w = np.stack([np.sin(b*2.6+q[:, 0]*30+tg[:, 1]), .5*np.sin(b*3.1+q[:, 1]*30), np.cos(b*2.2+q[:, 2]*30)], -1)*(.05+.16*b[:, None]); pos = p0+(tg-p0)*f[:, None]+w+np.c_[.22*b, .28*b, 0*b]; vel = (tg-p0)*(k*np.exp(-b*k))[:, None]+[.22, .28, 0]
        life = 1.0+3.6*q[:, 1]**1.3+(q[:, 2] < .16+.026*j)*2.; h = np.clip(1-b/life, 0, 1)*(b > 0); tw = .62+.38*np.sin(t*(9+16*q[:, 4])+q[:, 5]*40); i_ = h**.8*tw*(.35+1.2*np.exp(-b*2.2)); P.append(np.c_[pos, pos-vel/60, np.where(q[:, 0] > .86, .017, .0095)*(.8+.5*q[:, 3]), np.outer(i_, (1., .49, .17))*.095])
    return P
S13 = np.array([33., 53., -66.])
@shot(SCENE, 's13')
def s13(e, hu, t):
    lit_ = float(key(t, (79., .05), (79.25, .12), (80.2, .75), (81., 1.))); fl = sum(exp(-(t-c-TF)*4.5)*min((t-c-TF)/.05, 1) for _, _, c in TOSS if t > c+TF); R, r = hu.mocap('142_05', 820+(t-79)*24, 0); R = face_on(hu, R); up = lag(t, 0., (79.2, .15), (80.4, 1.), (84.35, 1.), (85.5, -.55)); u2 = lag(t, .16, (79.2, .15), (80.4, 1.), (84.35, 1.), (85.5, -.55)); yw = lag(t, .05, (79.2, 0.), (80.5, 1.), (84.6, 1.), (85.6, .2)); f = lambda x, y: hu.rot((0, 1, 0), y)@hu.rot((1, 0, 0), x)
    for j, x, y, u in (('Spine', -4, -4, u2), ('Spine1', -8, -8, u2), ('LeftShoulder', -8, -8, u2), ('RightShoulder', -8, -8, u2), ('Neck', -18, -14, up), ('Neck1', -32, -22, up), ('Head', -46, -30, up)): R[hu.J[j]] = f(x*u, y*yw)@hu.near(R[hu.J[j]], .55)
    B = hu.bones(R, [0, r[1], 0]); W = m.M((-1.72, 0, 5.8), pi); h, fd, L = lamp(hu, B, W, 7, dn=.35, ang=12); eye = spline(t, (79.02, (-.35, 1.05, 9.3)), (82.3, (-.20, 1.20, 9.1)), (85.6, (-.10, 1.40, 8.95))); tgt = spline(t, (79.02, (.45, 2.55, 0)), (82.3, (.50, 3.05, 0)), (85.6, (.60, 3.55, 0)))
    go = 1-sm(83.95, 84.6, t); q = pool(hu, t, 24, 1); C = []; T_ = [thrower(hu, t, k, x, z) for k, (x, z) in enumerate(WHO_)]; n = len(q)
    for i, (rr, th) in enumerate(spiral(46, t-80, 3.9, v=.10)):
        x, z = rr*cos(th), rr*sin(th)
        if i not in S13_ON(): continue
        C.append((('fox' if i == 9 else 'they%d' % (0, 1, 2, 1, 2)[i % 5]), m.M((x, 0, z), atan2(-x, -z)+.8*sin(i*2.3)), 5, i % 24, (0, 0, 0, (i*.618) % 1)))
    C += [('they%d' % (2, 1)[k % 2], m.M((x, 0, z), atan2(FPIT[0]-x, FPIT[2]-z)), 9, n+k, ()) for k, (x, z) in enumerate(WHO_)]
    P = sparks(t, S13, eye); from shots import star, FIREW
    pyre(e); F = [dict(mode=1, pos=(0, .42, 0), size=(.62, 2.3*(.85+.25*hit(t))+.45*min(fl, 1.5), 2.6), n=150000, int=.0062*lit_*(.85+.35*hit(t)+.40*min(fl, 1.6)), rad=.010, col=(1., .44, .15)), dict(mode=1, pos=(.05, .20, .1), size=(.80, 1.0, 2.), n=50000, int=.004*lit_, rad=.010, col=(1., .30, .08)), dict(mode=2, pos=(0, 1.4, 0), size=(.8, 1, 3.4), n=420, int=.05*lit_, rad=.012, col=(1., .5, .16))]
    S = base(t, eye, tgt, fov=58, focus=8.5, apr=.004, sat=.80, ra=((0, 0, 0), 30.), rb=((-1.85, 1, 5.9), 1.5), lights=[dict(type='point', pos=(0, 1.6, 0), col=(1., .50, .22), pow=lit_*(5.5*(.85+.12*sin(t*23)+.08*sin(t*37+1)+.30*hit(t))+4.*min(fl, 1.6)), shadow=1, soft=1.4), dict(L, pow=L['pow']*.5), moon((.25, -.42, .80), .055), moon((-.3, -.5, -.7), .020)],
        inst=[('pyre', m.M((0, 0, 0), .4), 10, -1, ())]+forest('gap', 4, (-46, 46, -46, 46), lambda x, z: min(hypot(x, z)-10.5, 99 if z > -2 else 60*(abs(atan2(x+.9, 9.6-z)-.42)-.30)))+C+[('me', W, 3, n+len(T_), ())]+coins(hu, t), poses=q+T_+[B], drops=rain(eye, tgt, ((0, 11, 0), (24, 11, 24)), nf=2200000), warp=(FIREW, dict(FF=(0, 0, 2.4))), fire=F,
        pts=[(star(S13, 34*go*sm(79.0, 79.6, t)*(1+.08*sin(t*5)), .12, t=t), 0)]+([(np.concatenate(P), 0)] if P else []), splash=((1000000, .0034, .34, 1.5), (160000, .0010, .22, 1.15)), tint={**TINT, 7: (1., .62, .24, 1.2), 5: (1, 1, 1, 1.6), 9: (1., .74, .52, 1.6), 10: (1., .5, .3, .8)}, beads={**BEAD, 7: (5000, .0016, 1.3, .05), 9: (34000, .0018, 1.5, .2), 10: (9000, .0022, 1.0, .1)}, haze=(.014, 60, .05), spec=(.03, .16, .4))
    return keep(S)
@shot(FIX, 's13')
def f13(S, e, hu, t): S = restore(S, ('coin', 'coinf', 'coinb')); S['expo'] = ex('s13', 1.0); return S
# ================= s14: the crowd is one long body coiled round the fire. The fire goes cold (冷); after that the skin comes off (皮)
SN_R0, SN_DR, SN_T, COLDT, SHED = 2.6, 2.75, 2.30, 88.40, 89.52
def coil(s, t):
    """the snake's spine: arc length s (m, from the tail beside the fire) -> x, z, unit side vector, radius"""
    s = np.asarray(s, float); b = SN_DR/(2*pi); th = (np.sqrt(SN_R0**2+2*b*np.maximum(s, 0)))/b; r = b*th; a = th-SN_R0/b-.07*(t-86)-.35; wob = .22*np.sin(s*.62-t*2.6)*np.clip(s/6, 0, 1); r2 = r+wob
    c, d = np.cos(a), np.sin(a); return r2*c, r2*d, c, d, r2
def body_w(u):
    """half width of the body along it: a thin tail, a full middle, a neck, a broad head"""
    return np.interp(u, (0, .10, .45, .80, .885, .925, .965, 1.), (.0, .26, .56, .54, .28, .72, .60, .14))
SLEN = (SN_R0+SN_DR*SN_T)**2*pi/SN_DR-SN_R0**2*pi/SN_DR
def _file():
    """who stands where in the queue: (arc length, side step, place 0 tail .. 1 head)"""
    o = []
    for i, s in enumerate(np.arange(.2, SLEN, .72)):
        w = float(body_w(s/SLEN)); n = 1 if w < .30 else 2 if w < .60 else 3
        for j in range(n): o.append((s+.18*cos(i*1.7+j*2), (j-(n-1)/2)*(.78 if n == 2 else .74)+.08*sin(i*3.1+j), s/SLEN))
    return o
FILE = _file()
def where(k, t): s, o, _ = FILE[k]; x, z, c, d, r = coil(s, t); x, z = x+c*o, z+d*o; return x, z, atan2(-x, -z)+1.1*sin(k*2.3)+.3*sin(t*.9+k)
def tired(t): return clock(t, (SHED, 1.), (92.6, .28))[0]                       # without the skin they dance slower and slower
def shed_at(k): return SHED+(1-FILE[k][2])*2.45+.16*((k*.754877) % 1)
def name_(k): return 'fox' if k == 57 else 'they%d' % (0, 1, 2, 1, 2)[k % 5]
def snake_crowd(hu, t, eye=None, part=0.):
    """part: how far those right in front of the lens stand aside, so that the fire can be seen between them"""
    q = pool(hu, t, 24, 5, tired(t)); C = []; ax = -np.array([eye[0], eye[2]]); ax /= np.linalg.norm(ax); sd = np.array([-ax[1], ax[0]])
    for k in range(len(FILE)):
        x, z, ry = where(k, t)
        if part > 0:
            x0, z0, _ = where(k, 86.3); v = np.array([x-eye[0], z-eye[2]]); al, la = v@ax, v@sd; l0 = np.array([x0-.75, z0-9.3])@np.array([-.9968, -.0804]); sg = 1. if l0*(-1 if sd[0] > 0 else 1) >= 0 else -1.; wg = part*sm(-1.2, .3, al)*(1-sm(3.6, 6.2, al)); l2 = sg*sqrt(max(la*sg, 0)**2+(.95+.10*max(al, 0))**2); m_ = (l2-la)*wg; x += sd[0]*m_; z += sd[1]*m_
        C.append((name_(k), m.M((x, 0, z), ry), 5, (k*7) % 24, (0, 0, .42-.74*sm(.05, 1.0, t-shed_at(k)), (k*.618) % 1)))
    return q, C
_SH = {}
def husks(hu, t):
    """the coat of water on each of them, whole and in the shape he had at that moment: it loosens at the crown, slips off downwards to the feet, and goes up empty, caving in a little"""
    if not _SH:
        n = len(FILE); B = np.stack([member(hu, (k*7) % 24, tired(shed_at(k)), shed_at(k), 5) for k in range(n)]).astype(float); r = np.random.default_rng(12); J = np.einsum('kbij,bj->kbi', B[..., :3], hu.head)+B[..., 3]; hip = J[:, hu.ix['spine05']]; _SH.update(B=B, J=J, hip=hip, q=r.random((n, 8)), M=[m.M((w[0], 0, w[1]), w[2]) for w in (where(k, shed_at(k)) for k in range(n))])
    a = np.array([t-shed_at(k) for k in range(len(FILE))]); on = np.where(a > -.12)[0]
    if not len(on): return [], []
    B, J, hip, q, a = _SH['B'][on], _SH['J'][on], _SH['hip'][on], _SH['q'][on], a[on]; h = np.clip(J[..., 1], 0, 2.1); lt = np.maximum(a[:, None]-(1.80-h)*.34, 0)                                   # the crown first, the feet last
    lift = .78*lt**1.7*(.80+.45*q[:, 0:1])+.030*np.clip(lt*6, 0, 1); ca = np.clip((a-.45)/1.8, 0, 1)[:, None]; ca = ca*ca*(3-2*ca); u = h/1.8
    th = ca*(.62*(q[:, 1:2]-.25)*u**1.3+.16*np.sin(a[:, None]*1.7+q[:, 2:3]*6-u*2.2)); ph = q[:, 3:4]*6.283; ax = np.stack([np.cos(ph), 0*ph, np.sin(ph)], -1)*np.ones(h.shape+(1,)); K = np.zeros(h.shape+(3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -ax[..., 2], ax[..., 1], ax[..., 2], -ax[..., 0], -ax[..., 1], ax[..., 0]
    Q = np.eye(3)+np.sin(th)[..., None, None]*K+(1-np.cos(th))[..., None, None]*(K@K); sx, sz = 1-.12*ca, 1-.40*ca*(.6+.5*np.sin(u*3.+q[:, 4:5]*6)**2); A = np.zeros(h.shape+(3, 3)); A[..., 0, 0] = sx; A[..., 1, 1] = 1-.05*ca; A[..., 2, 2] = sz
    G = Q@A@B[..., :3]; rel = J-hip[:, None]*[1, 0, 1]; base_ = np.stack([rel[..., 0]*sx, rel[..., 1]*0, rel[..., 2]*sz], -1); lean = np.stack([-ax[..., 2], 0*h, ax[..., 0]], -1)*(-.5*h*np.sin(th))[..., None]; sag = -.10*ca*u*h                                            # folds over its own weight
    Jn = hip[:, None]*[1, 0, 1]+np.einsum('kbij,kbj->kbi', Q, base_)+lean+np.stack([0*h, h*np.cos(th*.6)+sag+lift, 0*h], -1); wd = (.10*np.maximum(a, 0)**1.6)[:, None]; Jn = Jn+np.stack([wd*np.sin(q[:, 5:6]*6), 0*wd, wd*np.cos(q[:, 5:6]*6)], -1)
    P = np.concatenate([G, (Jn-np.einsum('kbij,bj->kbi', G, hu.head))[..., None]], -1).astype(np.float32); I = []
    for i, k in enumerate(on): b = sm(-.12, .25, a[i])*(1-.55*sm(1.6, 4.0, a[i])); I.append((name_(k), _SH['M'][k], 11, i, (0, 0, -.5+b, (k*.618) % 1)))
    return list(P), I
@shot(SCENE, 's14')
def s14(e, hu, t):
    from shots import FIREW; k = sm(COLDT-.05, COLDT+.85, t); hot, cold = np.array([1., .50, .22]), np.array([.66, .82, .92]); col = lerp(hot, cold, k); flick = .85+.12*sin(t*23)+.08*sin(t*37+1)+.30*hit(t)*(1-.6*k)
    eye = spline(t, (85.6, (.5, 1.98, 8.9)), (86.7, (1.0, 2.12, 9.7)), (87.5, (1.0, 8.6, 9.8)), (88.3, (.4, 19.6, 6.4)), (89.6, (-1.2, 20.4, 7.0)), (90.8, (3.6, 14.6, 11.6)), (92.2, (8.2, 8.0, 13.4)), (93.35, (9.8, 5.6, 13.7))); tgt = spline(t, (85.6, (0, 1.75, 0)), (86.7, (0, 1.9, 0)), (87.5, (0, .9, .3)), (88.35, (0, 0, .5)), (89.6, (0, .3, .4)), (90.8, (.6, .9, .7)), (92.2, (1.5, 2.3, 1.2)), (93.35, (1.9, 3.7, 1.3)))
    q, C = snake_crowd(hu, t, eye, 1-sm(86.9, 89.2, t)); hi = sm(87.2, 88.4, t); pyre(e); hp, hi_ = husks(hu, t); S = base(t, eye, tgt, fov=52, focus=np.linalg.norm(eye-[0, 1, 5.5*(1-hi)]), apr=.003, sat=.80, ra=((0, 0, 0), 30.), rb=((0, 0, 0), 10.5), roll=float(key(t, (87.2, 0), (89.5, 5), (93.3, -2))),
        lights=[dict(type='point', pos=(0, 1.9, 0), col=col, pow=(6.5+5*hi)*(1-.38*k)*flick, shadow=1, soft=1.4), moon((.25, -.80, -.45), .045+.020*hi+.020*k), moon((.5, -.35, .7), .030*(1-hi))],
        inst=[('pyre', m.M((0, 0, 0), .4), 10, -1, ())]+forest('sn', 4, (-46, 46, -46, 46), lambda x, z: min(hypot(x, z)-13.5, 99 if z < 3 else abs(atan2(x, z)-.60)*14-9))+C+[(a, M_, k_, len(q)+p_, z_) for a, M_, k_, p_, z_ in hi_], poses=q+hp, hide=(11,), norain=(11,), noshadow=(11,), warp=(FIREW, dict(FF=(0, 0, 2.6))), drops=rain(eye, tgt, ((0, 11, 0), (24, 11, 24)), nn=int(700000*(1-.65*hi)), nf=int(2200000*(1-.84*hi))),
        splash=((600000, .0034, .34, 1.4), (1700000, .0021, .26, 1.5)), beads={**BEAD, 5: (8000, .0019+.0009*hi, 1.5+.6*hi, .2), 10: (9000, .0022, 1.0, .1), 11: (18000, .0019, .40, .012)}, tint={**TINT, 1: (1, 1, 1, 1-.80*hi), 5: dim((1, 1, 1, 1.3), .55*(1+.9*hi)), 11: (.84, .96, 1., 0), 10: (1., .5, .3, .8), 2: (.80, 1.0, .98, 2.6)},
        fire=[dict(mode=1, pos=(0, .42, 0), size=(.62, 2.3*(.85+.25*hit(t))*(1-.35*k), 2.6), n=140000, int=.0060*(1-.62*k)*flick, rad=.010, col=lerp((1., .44, .15), (.62, .80, .95), k)), dict(mode=2, pos=(0, 1.4, 0), size=(.8, 1, 3.4), n=700, int=.05*(1-k), rad=.012, col=(1., .5, .16))], spec=(.02, .15, .35), haze=(.014*(1-.4*hi), 60, .05))
    threads(S, C, t, .0016*(1-sm(86.9, 87.6, t))); return keep(S)
def threads(S, C, t, i, step=6):
    """thin unbroken threads going up from a few of them"""
    if i <= 0: return
    P = []; y = np.linspace(1.9, 15., 46)
    for k, x in enumerate(C[::step]):
        p = x[1][:3, 3]; X = p[0]+.05*np.sin(y*1.3+t*2.2+k); P.append(np.c_[X, y, np.full(46, p[2]), np.r_[X[1:], X[-1]], np.r_[y[1:], y[-1]+.28], np.full(46, p[2]), np.full(46, .0045), np.full((46, 3), i*sm(1.0, 2.4, hypot(p[0]-S['eye'][0], p[2]-S['eye'][2])))])
    S['pts'] = list(S.get('pts', ()))+[(np.concatenate(P), 0)]
@shot(FIX, 's14')
def f14(S, e, hu, t):
    n = S['_own'][3]; S = restore(S); S['inst'] = [('they1' if x[0] == 'fox' and i in (0,) else x[0], *x[1:]) for i, x in enumerate(S['inst'][:n])]; S['expo'] = ex('s14', float(lerp(1.15, 1.02, sm(90.5, 92.8, t)))); return S
