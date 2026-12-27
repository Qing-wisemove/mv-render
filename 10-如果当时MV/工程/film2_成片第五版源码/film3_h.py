"""《如果当时》20–22 / h. Geometry and light are evaluated in song time."""
import sys
import os
import math
import numpy as np
import kit
from pathlib import Path
from kit import (run, I4, V3, PAL, nz, place, lerp, sm, key, mixpal, umb, grid,
                 box, tube, beam, mg, trees, rot, F, H0_petal)
import sets as G
import gong as g
import jia, zhen
if "mat_h.glsl" not in kit.EXTRA:
    kit.EXTRA.append("mat_h.glsl")

START = 6473 / 24
END = 7588 / 24
HE = V3(0, .22, -8.52)
POEM = '人生若只如初见何事秋风悲画扇'
WIN = dict(PAL['winter'], skA=V3(.48,.535,.60), skB=V3(.22,.29,.40),
           fogK=.0081, fogM=.66, upC=V3(.60,.67,.77), dnC=V3(.38,.41,.47),
           skyE=V3(1.28,1.43,1.63), fr=.33, sun=V3(.94,.31,-.38),
           sunE=V3(2.1,1.56,1.13), glow=V3(.32,.195,.095))

def memo(s, name, fn):
    if not hasattr(s, '_h_cache'):
        s._h_cache = {}
    if name not in s._h_cache:
        s._h_cache[name] = fn()
    return s._h_cache[name]

# A thin bank of high cloud. The far-plane triangle only shades the open
# sky. It also goes through the mirror pass, including the disc and halo.
SKY = """#version 430
in vec2 u;
uniform mat4 iVP;
uniform vec3 eye;
uniform float T;
out vec4 o;
""" + kit.NZ2 + """
void main(){
    vec4 h=iVP*vec4(u*2.-1.,1.,1.);
    vec3 d=normalize(h.xyz/h.w-eye);
    vec3 c=heaven(d);
    vec2 q=d.xz/max(d.y+.21,.10)+vec2(T*.009,.45);
    float cloud=fbm(q*vec2(2.1,4.6)+fbm(q*4.)*.36);
    cloud=.76*cloud+.24*fbm(q*vec2(7.,23.)+cloud*.9);
    vec3 s=normalize(vec3(sun.x,.225,sun.z));
    float r=length(d-s);
    float light=exp(-r*6.8);
    float disc=1.-smoothstep(.020,.022,r);
    float veil=1.-.68*smoothstep(.44,.75,cloud);
    vec3 dawn=vec3(1.,.68,.44);
    c*=1.+(cloud-.48)*.57;
    c+=dawn*light*.43*veil;
    c=mix(c,vec3(4.,2.84,1.78)*veil,disc);
    c+=dawn*.38*exp(-max(0.,r-.02)*27.);
    o=vec4(c,1.);
}
"""

def sky(s,cm,VP,eye,t,q):
    def build():
        v=kit.VQ.rstrip()[:-1]+'gl_ClipDistance[0]=1.;gl_Position.z=.999998;}'
        p=s.c.program(vertex_shader=v,fragment_shader=SKY)
        return p,s.c.vertex_array(p,[])
    p,va=memo(s,'sky',build)
    s.put(p,**cm,iVP=np.linalg.inv(VP).T)
    va.render(vertices=3)

def stage(pal, eye, at, fov, ap, **kw):
    return dict(pal=pal, eye=eye, at=at, fov=fov, ap=ap, things=[], inst=[],
                draw=[sky], umbs=[], sr=10., **kw)

def add(s, q, name, fn, M=I4):
    things, inst = s.set('h_'+name, fn)
    q['things'].extend((v,m,M,True) for v,m in things)
    q['inst'].extend(inst)

def town(s,q,t,season,lamps):
    q['things'] += g.far(s,season,t,lights=lamps)

def calligraphy(s):
    return g.ink(s,POEM,rows=7,px=288,font='xing',size=1.0)

# Local version of the stage's oiled-paper shader. One mesh, one depth surface
# for the paper, fibres, old ink and granular thaw line. No coplanar decals.
FROST = """
 vec2 Pp = L.xz;
 vec2 uv = vec2(.5+Pp.x/.245, (.833-Pp.y)/.754);
 float mark=texture(CV,uv).r;
 if(min(uv.x,uv.y)<0. || max(uv.x,uv.y)>1.)mark=0.;
 float fibre = vn(Pp*vec2(1400.,430.));
 mark=0.;
 al=mix(al,vec3(.009,.008,.012),mark*.98);
 tr*=1.-.98*mark;
 vec2 Pq=mat2(.829,.559,-.559,.829)*Pp; Pq+=.0021*(vec2(fbm(Pq*430.),fbm(Pq.yx*430.+7.))-.5);      // turned and bent, so that no row of grains runs along the picture
 float lump=fbm(Pp*13.)+.31*fbm(Pq*69.)+.20*(.62*fbm(Pq*301.)+.38*fbm(Pq*893.+3.));
 float settle=clp.w>1.5?1.:smoothstep(294.70,297.45,T);      // the snow comes down over it once it has left the water
 float front=1.03-1.97*smoothstep(299.7,302.4,T)-1.75*(1.-settle);
 float left=front-.94*Pp.y+.58*Pp.x+(lump-.67)*.42;
 float bed=smoothstep(-.013,.014,left-.28)*(1.-smoothstep(.72,.78,rr+.16*(lump-.65)));
 bed=max(bed,smoothstep(.98,1.14,lump)*.75*settle);
 float ice=bed;
 al=mix(al,vec3(.73,.775,.84)*(.515+.54*lump+.14*fibre),ice);
 tr*=1.-.97*ice;
 n=bump(n,(lump+.041*fibre)*ice,.0031);
 wr=.37*ice;
 gl=.07-.045*ice;ro=.36;
"""
# The crest which hides the cut breaks up on the shore canopy. Both
# passes use the next camera's 3-D pose. Keep the undulating edge on
# that mesh, so the last ribs and the ink stay registered through 295.
RETURN = """
 // Looking down into the berth, the near-normal water reflection sees
 // the unlit underside. Let the red return only at grazing incidence,
 // together with the holder and his reflection.
 if(eye.y<0.){
    float incidence=abs(normalize(eye-w).y);
    float shine=1.-smoothstep(.32,.68,incidence);
    vec3 back=vec3(.117,.120,.132)+.044*o.rgb;
    o.rgb=mix(back,o.rgb,shine);
 }
 if(T<295.&&clp.w>1.5){
    float k=smoothstep(294.49,294.986,T);
    float radial=length(L.xz);
    float front=.86-1.13*k+.055*sin(54.*radial+T*18.);
    o.a=smoothstep(front-.135,front+.135,radial-.49)*smoothstep(294.49,294.73,T);
 }
"""
def paper_program(s):
    frag = kit.FS.replace('gl=.10;ro=.32;if(where==2',FROST+'if(where==2')
    frag = frag.rstrip()[:-1]+RETURN+'}'
    v = kit.VS.replace('L=mat>=40?r:p;', 'L=p;')
    v = v.replace('void main(){','uniform float wipe;void main(){',1).replace('w=q;N=m;', '''if(T<295.&&wipe>.5){
       q.y+=.018*sin(length(p.xz)*54.+T*18.)*(1.-smoothstep(294.58,294.97,T));}
       w=q;N=m;''')
    p = s.c.program(vertex_shader=v,fragment_shader=frag)
    b = s.c.buffer(F.umbrella(1.)[0].astype('f4').tobytes())
    return p, s.c.vertex_array(p,[(b,'3f 3f','p','n')]), calligraphy(s)

def draw_paper(s,cm,VP,eye,t,q):
    p, va, letters = memo(s,'paper',lambda:paper_program(s))
    letters.use(8)
    s.put(p,**cm,wipe=float(bool(q.get('wipe'))),mat=6,M=q['paper'].T,CV=8,SM=3,where=9,clp=(0.,0.,0.,2. if q.get('wipe') else 1.))
    va.render()

def near_paper(s,q,U):
    q['paper'] = U['M']
    q['things'].append((s.umbmesh(1.)[1],9,U['M'],True))
    q['draw'].append(draw_paper)

# Loose crystals leave the frost line with precisely the same breakup mask
# as the solid paper. Initial positions use the actual umbrella profile.
POWDER = """#version 430
in vec3 point;
in vec3 seed;
uniform mat4 M,VP;
uniform float T;
uniform vec3 eye;
out vec2 uv;
out float v;
""" + kit.NZ2 + """
void main(){
    vec2 Pp=point.xz;
    vec2 Pq=mat2(.829,.559,-.559,.829)*Pp; Pq+=.0021*(vec2(fbm(Pq*430.),fbm(Pq.yx*430.+7.))-.5);      // turned and bent, so that no row of grains runs along the picture
 float lump=fbm(Pp*13.)+.31*fbm(Pq*69.)+.20*(.62*fbm(Pq*301.)+.38*fbm(Pq*893.+3.));
    float b=.94*Pp.y-.58*Pp.x-(lump-.67)*.42+.28;
    float z=clamp((1.03-b)/1.97,0.,1.);
    float dt=T-299.70-2.70*(.5-sin(asin(1.-2.*z)/3.));
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    v=0.; gl_ClipDistance[0]=1.;
    if(dt<=0. || dt>.97 || b>1.02 || length(Pp)>.76){
        gl_Position=vec4(-2.,-2.,0.,1.);return;
    }
    float a=seed.x*31.4+dt*9.;
    vec3 pos=point+vec3(.42+1.45*seed.z,.41+.82*seed.x,.54*(seed.y-.48))*dt;
    pos+=vec3(.086*sin(a),-1.63*dt,.13*cos(a))*dt;
    vec3 W=(M*vec4(pos,1)).xyz;
    vec3 D=eye-W;
    vec3 X=normalize(cross(D,vec3(0,1,0))),Y=normalize(cross(X,D));
    float size=(.00034+.00161*seed.y*seed.y)*(1.-smoothstep(.53,.97,dt));
    size*=smoothstep(.025,.18,length(D));
    v=.56+.44*seed.x;
    gl_Position=VP*vec4(W+(uv.x*X+uv.y*Y)*size,1);
}"""
ICE = """#version 430
in vec2 uv;
in float v;
out vec4 o;
void main(){
    if(dot(uv,uv)>.98)discard;
    o=vec4(vec3(.86,.914,1.)*v,1.);
}"""

def shed(s,cm,VP,eye,t,q):
    def build():
        n=17800
        r=np.random.default_rng(705)
        a=r.uniform(0,2*math.pi,n)
        k=.81*np.sqrt(r.random(n))
        rad=.9752*(math.cos(1.02)-np.cos(1.02+.36*k))/.36
        h=.9752*(math.sin(1.02)-np.sin(1.02+.36*k))/.36
        h+=.002-.014*abs(np.sin(a*14))**.8*k**1.5
        A=np.column_stack([rad*np.cos(a),h,rad*np.sin(a),r.random((n,3))])
        p=s.c.program(vertex_shader=POWDER,fragment_shader=ICE)
        b=s.c.buffer(A.astype('f4').tobytes())
        return p,s.c.vertex_array(p,[(b,'3f 3f/i','point','seed')]),n
    p,va,n=memo(s,'powder',build)
    s.put(p,**cm,M=q['paper'].T)
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=n)

def overhang():
    """One snow-bent branch above the far end of the camera's run."""
    reach=[[(-14.1,2.25,12.35),(-14.30,3.08,11.00),(-14.5,3.68,9.76),
            (-13.68,3.92,8.45),(-12.90,4.03,7.57),(-12.43,3.4,6.34)]]
    w,ice,_=trees.tree((-14.25,.91,12.4),57,4.15,.13,density=.32,reach=reach)
    return [(w,22),(ice,26)],[]

def shore_umbrella(t):
    wind = 1-sm(310.,312.,t)
    dip = math.exp(-((t-300.8)/.93)**2)
    return umb((.108+.016*wind*math.sin(1.4*t),2.423+.008*math.cos(t*1.3)-.031*dip,
                -8.016+.023*dip), .34+.028*dip+.012*math.sin(.84*t)*wind,
               .035, .03*dip, spin=.02*math.sin(1.34*t)*wind)

def lens22(M,t):
    # Macro track lies in the umbrella's local space. Ease out into world
    # space before the swing past the empty mooring.
    e = key(t,(294.4,(.784,-.005,1.21)), (295.,(.661,.00,1.078)),
            (297.5,(.077,.061,.985)), (299.6,(-.39,.142,.837)),
            (301.,(-.24,.32,.82)), (302.35,(-.18,.66,1.55)),
            (303.,(.13,1.12,2.55)))
    a = key(t,(294.,(.468,-.266,.625)), (295.,(.395,-.254,.631)),
            (297.7,(-.086,-.273,.708)), (299.8,(-.216,-.274,.643)),
            (301.5,(.035,-.188,.415)), (302.5,(.055,-.142,.34)),
            (303.,(.02,-.06,.10)))
    w = sm(302.08,303.35,t)
    eye = lerp(M[:3,:3]@e+M[:3,3],key(t,
        (301.,(-.9,2.4,-7.2)),(302.6,(.0,3.8,-7.23)),(303.35,(.52,7.6,-6.62)),
        (304.,(2.12,10.,-3.4)),(305.,(3.15,7.,5.82)),(307.4,(-3.5,1.64,8.52)),
        (310.,(-12.52,1.05,8.31)),(312.,(-18.68,1.68,9.04)),(317.,(-20.74,2.15,8.50))),w)
    at = lerp(M[:3,:3]@a+M[:3,3],key(t,
        (302.,(.1,2.42,-8.08)),(303.3,(.09,2.34,-8.11)),(305.,(.55,.94,-8.4)),
        (307.5,(1.42,.81,-8.18)),(310.,(3.80,.79,-7.48)),
        (312.,(7.47,1.11,-4.78)),(317.,(7.84,1.15,-3.92))),w)
    fov,ap,roll = key(t,(294.,(.462,.002,-.19)),(296.,(.505,.0032,-.09)),
        (299.8,(.56,.0019,.19)),(302.,(.69,.0025,.035)),(303.55,(.85,.009,-.11)),
        (305.,(1.032,.016,-.039)),(307.7,(.96,.018,.014)),(312.,(1.07,.038,0.)),
        (317.,(1.078,.044,0.)))
    return eye,at,fov,ap,roll,lerp(at,HE+[0,1.4,0],w)

def s22(s,t):
    U=shore_umbrella(t)
    eye,at,fov,ap,roll,focus=lens22(U['M'],t)
    q = stage(WIN,eye,at,fov,ap,roll=roll,focus=focus,
              sc=(0,1.7,-8.2), expo=.96, sub=[lyric(291.6,light=0,tone='spring',h=.44)], snow=.23+.42*sm(298.,301.,t)-.36*sm(310.,312.,t),
              org=(-12.45*sm(305.,312.,t),0.,6.*sm(305.,312.,t)), fade=1-sm(312.45,316.04,t))
    q['things'],q['inst'] = g.du(s,'winter')
    near_paper(s,q,U)
    if 299.65<t<303.45:
        q['draw'].append(shed)
    q['things'] += g.tiny(s,'he',HE,.18,t)
    # Prepare the far bank with the landing. Cull the entire bank during
    # the macro, so there is no mesh construction on the outward swing.
    distant=g.far(s,'winter',t,lights=.58)
    bough,_=s.set('h_bough',overhang)
    if t>301.65:
        q['things'] += distant
        q['things'].extend((v,m,I4,True) for v,m in bough)
    if t>302.3:
        q['water'] = dict(wl=(-10.,60.),per=1.3,zr=-8.42,rk=0.,
                          deep=(.035,.047,.063))
        q['things'] += g.birds(s,t,305.,(-22,5.48,-22),(20,8.4,-17),n=7)
    return q

# 20. The reverse side of the bridge. Banks are built in the same coordinate
# system as the landing, so travelling through the arch needs no world swap.
def gallery(A):
    # Keep the tablets in front of the rear wall, between the paper windows.
    for i in range(11):
        x=32.+2.4*i
        A.append((3,g._round(x,0,-9.45,[(.98,.21),(1.10,.21),(1.21,.145)],1.,14)))
        A.append((9,tube([(x,1.18,-9.45),(x,3.98,-9.45)],.108,14)))
        for y,w,h,d in ((3.47,.29,.13,.29),(3.63,.50,.18,.32),(3.81,.67,.17,1.18)):
            A.append((9,box((x,y,-9.45),(w,h,d))))
        A.append((9,beam((x,3.79,-8.93),(x,4.28,-12.83),.14,.17)))
        A.append((9,box((x,2.64,-12.55),(.16,3.34,.16))))
        for dx in (-.56,.56):
            A.append((9,beam((x,3.19,-9.45),(x+dx,3.77,-9.45),.08,.11)))
        if i==10: continue
        c=x+1.2
        A.append(jia._wall((c,2.64,-12.73),(2.4,3.32,.24),i,.98,3.32))
        jia._lattice(A,c,2.56,-12.58,1.36,1.48,1.,i+17.)
        for dx in (-.34,0.,.34):
            A.append((9,box((c+dx,2.56,-12.54),(.034,1.48,.044))))
        for y in (2.18,2.94):
            A.append((9,box((c,y,-12.54),(1.36,.036,.046))))
        for y,h,d in ((1.34,.095,.25),(1.57,.055,.06),(3.32,.06,.08),(3.82,.19,.24)):
            A.append((9,box((c,y,-9.45),(2.4,h,d))))
        for j in range(1,12):
            A.append((9,box((x+.2*j,3.55,-9.45),(.034,.42,.048))))
            if j%2==0:
                A.append((9,box((x+.2*j,1.28,-9.45),(.055,.57,.055))))
        if i in (0,3,6,9):
            A.extend(jia.lantern(V3(c,3.24,-8.97),.89))
    for a,b,lift in ((31.24,39.2,0.),(39.2,48.8,.26),(48.8,56.76,0.)):
        jia._slope(A,a,b,-8.70,-13.16,3.98+lift,.46,.18)
        A.append((9,box(((a+b)/2,3.92+lift/2,-8.94),(b-a,.16+lift,.14))))
        A.append((9,box(((a+b)/2,4.29+lift/2,-12.69),(b-a,.24+lift,.31))))
        if lift:
            # Transfer the raised centre roof to the same columns as the two wings.
            for x in (39.2,41.6,44.,46.4,48.8):
                A.append((9,beam((x,4.05,-8.94),(x,4.51,-12.69),.15,.18)))
                for z,y in ((-9.45,3.96),(-12.55,4.34)):
                    A.append((9,box((x,y,z),(.21,.38,.21))))
            for x in (a,b):
                A.append(jia._wall((x,4.22,-10.96),(.18,1.,4.15),x,3.72,1.))
                A.append((9,beam((x,4.69,-8.81),(x,4.85,-13.16),.23,.12)))

def flowering():
    points=[(30.3,.80,-10.55,1.42,8,.2),(34.62,.96,-9.21,.81,13,.8),
            (42.05,.97,-9.18,.83,5,2.6),(51.,.96,-9.28,.84,8,4.),
            (30.,.78,12.58,1.13,5,.2),(46.,.78,12.45,1.27,8,4.),
            (54.,.78,12.6,1.17,5,2.3)]
    W,S,fl=G.grove(points)
    return W,S,fl

def spring_squall():
    # Two fronts propagate in +x, one delayed by the width of the channel.
    r=np.random.default_rng(19911)
    n=240000
    bank=r.integers(0,2,n)
    x=28.4+35.*r.random(n)**.81
    z=np.where(bank==0,r.normal(-8.75,.82,n),r.normal(10.84,.88,n))
    y=.06+3.15*r.random(n)**2
    # A few of the far-bank petals were already aloft over the water.
    z-=bank*r.random(n)**6*2.4
    t0=269.48+.128*(x-28.)+r.uniform(-.20,.43,n)
    k=r.random((n,4))
    drag=1.5+1.9*k[:,0]
    dx=drag*r.normal(5.25,1.87,n)
    dz=drag*(1.-2.*bank)*r.uniform(.2,5.4,n)
    dy=drag*(r.uniform(.55,5.75,n)+.9*np.sin(x*1.6)-.28*y)
    return np.column_stack([x,y,z,dx,dy,dz,k,t0])

def water_flowers():
    r=np.random.default_rng(1003)
    n=6200
    x=r.uniform(28.,53.,n)
    z=np.where(r.random(n)<.52,-9.+r.random(n)**2*3.4,11.6-r.random(n)**2*12.6)
    return np.stack([x,x*0+.006,z],1),np.tile([0.,1.,0.],(n,1)),1.35

def leaf_storm(s,cm,VP,eye,t,q):
    """Ginkgo keys cartwheeling over the stone gallery on the second gust."""
    def build():
        n=6800
        r=np.random.default_rng(618)
        P=np.stack([r.uniform(26.,46.,n),r.uniform(.8,7.5,n),r.uniform(-9.,11.,n)],1)
        birth=r.uniform(277.35,279.93,n)+.054*(P[:,0]-38.)
        D=np.column_stack([r.uniform(2.,11.,n),r.uniform(-2.,4.,n),r.uniform(-3.,4.,n)])
        O=np.column_stack([P,D,r.random((n,4)),birth])
        buf=s.c.buffer(O.astype('f4').tobytes())
        return s.c.vertex_array(s.pbu,[(buf,'3f 3f 4f 1f/i','o','d','e','b')]),n
    va,n=memo(s,'gold',build)
    s.put(s.pbu,**cm,SM=3,pS=2.55,pA=(.53,.13,.014),pB=(.99,.63,.072),sink=1.24)
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=n)

def carpet():
    r=np.random.default_rng(331)
    x=r.uniform(31.53,56.47,2300)
    z=r.uniform(-11.61,-9.01,len(x))
    return np.stack([x,x*0+1.002,z],1),np.tile([0.,1.,0.],(len(x),1)),1.43

def pond():
    r=np.random.default_rng(292)
    leaves, blooms, stems=[],[],[]
    for i in range(1330):
        x,z=r.uniform(27.9,55.),r.uniform(-1.8,11.55)
        if i%3==0: z=r.uniform(-8.86,-6.52)
        # Leave a lane along the dolly.
        if 32.8<x<46. and z>7.14: continue
        if -1.88<z<7.6 and 33.8+.17*z<x<39.12+.71*z: continue
        h=r.uniform(.21,.90)
        up=nz(V3(r.normal(0,.26),1,r.normal(0,.27)))
        X=nz(np.cross(up,[0.,0.,1.]))
        R=r.uniform(.185,.482)
        tip=np.array([x,h,z])
        leaves.append(np.r_[tip,X*R,up*R,np.cross(X,up)*R,r.random(4)])
        stems.append(tube([(x+.07,-.06,z),(x-.025,h*.48,z-.045),tip],.007,5))
        if i%10: continue
        tip=tip+[.13,.43,-.16]
        stems.append(tube([(x,-.05,z),tip],.009,5))
        for k in range(17):
            a=k*2.399+i
            b=.32+.92*k/17.
            d=V3(math.sin(b)*math.sin(a),math.cos(b),math.sin(b)*math.cos(a))
            v=V3(math.cos(a),0,-math.sin(a))
            blooms.append(np.r_[tip+.088*d,v*.054,np.cross(d,v)*.084,d*.098,r.random(4)])
    def pad(u,v):
        a=v*2*np.pi
        h=.16*u*u+.064*np.sin(7*a)*u**3+.035*np.sin(11*a+1)*u**4
        return np.stack([u*np.sin(a),h,u*np.cos(a)],-1)
    return [(np.concatenate(stems),36)],[(grid(pad,10,43),np.array(leaves),92),
                                          (H0_petal(),np.array(blooms),35)]

def voyage(s,q,t,p,shadows=0.,lamp=1.,pair=True):
    q['things']+=g.boat(s,p,0.,t,lamp=lamp,she=shadows,two=True)
    q['draw'].append(g.water_light(g.lamp_at(p,0.),lamp))
    hub=p+[1.464,2.405+.013*math.sin(1.7*t),.38]
    if pair:
        q['things']+=g.tiny(s,'he',p+[.966,.223,.027],.53,t)
        q['things']+=g.tiny(s,'she',p+[1.514,.223,-.016],.51,t)
        q['umbs']=[umb(hub,.226+.032*math.sin(t*1.7),.56,.023*math.cos(t*1.29))]
    # Keep the reflection camera. Only ripples draws this stretch of water.
    wa=q['water']
    wa.update(reach=wa['wl'],wl=(500.,501.),ship=(p[0],p[2],1.2,0.))
    q['dry']=(p[0]-2.25,p[0]+2.62,p[2]-.90,p[2]+.90)
    q['dryY']=2.30
    return hub

def lyric(a,y=.28,light=0,x=.053,h=.49,tone='winter'):
    return dict(a=a,x=x,y=y,h=h,light=light,bed=2.15,tone=tone)

def late_summer():
    return dict(lyric(276.,light=1,tone='night',x=.047,y=.31,h=.47),
                col=(1.,.945,.813),edge=(.079,.048,.075),bed=3.25)

def fan_leaf():
    def leaf(u,v):
        a=(v-.5)*2.73
        r=u*(.91+.034*np.sin(19*a)-.14*np.exp(-a*a*51))
        return np.stack([np.sin(a)*r,.081*np.cos(9*a)*u+.085*u*u,
                         np.cos(a)*r-.39],-1)
    return grid(leaf,12,79)

def textured(s,vertices):
    data=np.column_stack([vertices,vertices[:,:3]]).astype('f4')
    buf=s.c.buffer(data.tobytes())
    return (s.c.vertex_array(s.p[0],[(buf,'3f 3f 3f','p','n','r')]),
            s.c.vertex_array(s.d[0],[(buf,'3f 24x','p')]))

def pass_by(s,q,t,cut,which,span=.47):
    """A tumble across the field, near enough to catch the focus.
    Shape is in its tangent plane, the surface itself is cupped."""
    a=(t-cut)/span
    if abs(a)>1.14: return
    f=nz(q['at']-q['eye'])
    x=nz(np.cross(f,[0,1.,0]))
    y=np.cross(x,f)
    near=(.185,.238,.277)[which]
    front=q['eye']+f*(near+.39*a*a)
    bank=1 if which!=1 else -1
    center=front+bank*x*a*2.38+y*(.29*a-.055*which)
    if which==0:
        mesh=memo(s,'petal',lambda:textured(s,H0_petal(29,31)))
        m=94
        b=1.055
    elif which==1:
        def pad(u,v):
            h=v*6.283
            d=u*(1.+.035*np.cos(h*7))
            return np.stack([d*np.cos(h),u*u*(.115+.035*np.sin(h*9)),d*np.sin(h)],-1)
        mesh=memo(s,'pad',lambda:textured(s,grid(pad,18,79)))
        m=92
        b=.63
    else:
        mesh=memo(s,'golden',lambda:textured(s,fan_leaf()))
        m=91
        b=1.34
    M=place(center)
    M[:3,:3]=np.stack([x,f,y],1)@rot(a*.33,.18+a*1.4,a*.38)*b
    q['things'].append((mesh,m,M,False))
    q['focus']=lerp(q['focus'],front,sm(.86,.22,abs(a)))
    q['ap']=.0032

def s20(s,t):
    p=V3(26.35+1.20*(t-START),.013*math.sin(2.5*(t-248.)),-4.55)
    # Start on the coil between the two dark rails left by shot 19.
    eye=key(t,(269.45,(27.94,1.17,-4.625)),(START,(28.59,1.04,-4.612)),
        (269.92,(29.63,.91,-4.562)),
        (270.19,(30.02,1.33,-4.51)),(270.73,(31.23,1.70,-4.55)),
        (271.8,(35.,3.92,-3.80)),
        (272.62,(40.32,7.3,2.73)),(273.56,(44.55,6.48,8.05)),
        (275.,(43.84,2.47,9.67)),(276.,(42.30,1.17,10.07)),
        (277.4,(39.55,.68,10.86)),(278.25,(36.22,1.32,10.42)),
        (279.7,(30.86,6.49,8.86)),(280.48,(29.63,9.58,8.35)),
        (281.14,(32.57,10.18,11.35)),(281.66,(35.68,8.05,14.22)),
        (282.,(37.41,7.48,15.15)),(282.25,(38.6,7.48,15.65)))
    at=key(t,(269.45,(28.12,.41,-4.571)),(START,(28.815,.328,-4.564)),
        (269.92,(29.856,.635,-4.55)),
        (270.10,(30.87,.95,-4.57)),(270.7,(36.,2.5,-4.86)),
        (271.8,(41.3,5.54,-6.70)),(272.67,(44.25,4.62,-8.85)),
        (273.7,(32.5,2.,-4.55)),(275.,(34.1,1.15,-4.6)),
        (276.,(34.7,1.33,-4.55)),(277.55,(36.1,1.21,-4.55)),
        (278.7,(37.92,1.76,-4.55)),(280.25,(40.12,1.98,-4.54)),
        (281.03,(39.8,1.37,-4.55)),(281.35,(40.55,1.8,-3.25)),
        (281.79,(38.7,4.92,12.17)),(282.,(37.74,5.12,14.89)),(282.3,(38.,5.34,14.88)))
    fov,ap,roll=key(t,(269.,(.785,.002,.01)),(270.4,(.86,.006,-.044)),
        (272.6,(1.15,.009,.15)),(273.1,(1.23,.013,.032)),(274.26,(1.20,.015,-.045)),
        (276.,(1.28,.012,-.038)),(278.,(1.32,.016,.047)),
        (280.5,(1.24,.023,-.08)),(281.5,(1.20,.014,-.02)),(282.,(.72,.003,.082)))
    bloom=1.-sm(275.83,276.15,t)
    gold=sm(278.,278.36,t)
    cold=sm(280.13,280.62,t)
    season='spring' if t<276. else 'summer' if t<278.2 else 'autumn' if t<280.4 else 'winter'
    pal=mixpal(mixpal(mixpal('summer','spring',bloom),'autumn',gold),WIN,cold)
    pal['sun']=nz(lerp([.85,.38,-.25],[-.68,.37,-.76],sm(271.,274.,t)))
    pal['glow'] *= .60
    pal['fogK']=.008
    pal['fogM']=.60
    q=stage(pal,eye,at,fov,ap,roll=roll,sc=lerp(at,p,.27),water=dict(
        wl=(-10.,12.),zr=-6.2,rk=0.,deep=(.025,.047,.043)),
        org=(36.,0.,3.),snow=cold*.68,tintk=.73,tint=(.96,.58,.61),
        sub=[dict(lyric(269.8,light=0,tone='spring',x=.047,y=.31,h=.47),bed=3.5),
             late_summer()])
    q['sr']=14.
    q['expo']=.94-.716*(1-sm(START,270.32,t))
    q['fade']=.62+.38*sm(START,269.96,t)
    # the same town as in every other shot; only what blooms and falls here belongs to this one
    A,B=g.du(s,season)
    q['things']+=A
    q['inst']+=B
    s.set('h_pond',pond)  # prepare the summer instancing buffers with the town
    q['things'] += [(v,m,place((43.9,.83,-9.96))@M,k) for v,m,M,k in G.steles(s)]
    q['things']+=g.far(s,season,t,lights=.66)
    q['things']+=g.boat(s,(63.-.59*(t-270.),.012,4.6),math.pi,t,lamp=.44)
    q['things'] += g.birds(s,t,270.,(52,5.7,-15.),(32,8.,11.),n=7)
    hub=voyage(s,q,t,p)
    q['draw'].append(ripples)
    q['focus']=lerp(at,hub,sm(272.85,274.25,t)*(1.-sm(281.3,282.,t)))
    def orchard():
        w,sn,fl=flowering()
        return (s.mesh(w),s.mesh(sn),s.inst(trees.flower_far(),fl),s.inst(G.LEAFM,fl))
    wood,rime,peach,leaves=memo(s,'trees',orchard)
    q['things'].append((wood,22,I4,True))
    if season=='spring':
        q['inst'].append((peach,21))
        q['bursts']=[('h_gust',spring_squall,'peach',1.20)]
        q['carpets']=[('h_drift',water_flowers,'peach',1.),('h_silk',carpet,'peach',1.)]
    elif season=='winter':
        q['things'].append((rime,26,I4,True))
    else:
        q['inst'].append((leaves,34))
        if season=='summer':
            add(s,q,'pond',pond)
        else:
            q['lfA'],q['lfB']=kit.GOLD
            q['carpets']=[('h_silk',carpet,'osman',1.),('h_drift',water_flowers,'osman',.42)]
            q['draw'].append(leaf_storm)
    for i,beat in enumerate((276.,278.2,280.4)):
        pass_by(s,q,t,beat,i)
    return q

# The bead enters the centre of the reflection. Small satellites land after
# the main impact. The displaced normal field below then takes over.
DROP_V="""#version 430
uniform vec3 epic,eye;
uniform mat4 VP;
uniform float T;
out vec2 xy;
void main(){
    xy=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float dt=T-291.50;
    float k=float(gl_InstanceID);
    float w=6.23+.33*sin(2.4*k);
    vec3 C=epic;
    float scale=.063;
    if(k<.5){
        C.y+=-dt*w-4.905*dt*dt;
    }else{
        dt-=.016;
        float a=k*2.39996;
        float vel=.4+.73*fract(k*.742);
        C.xz+=vec2(sin(a),cos(a))*(.055+dt*vel);
        C.y+=dt*(1.12+.84*fract(k*.227)-4.905*dt);
        scale*=.14+.073*cos(k);
    }
    vec3 D=normalize(eye-C),X=normalize(cross(vec3(0,1,0),D)),Y=cross(D,X);
    vec3 W=C+(xy.x*X+xy.y*Y*(k<.5?1.50:1.1))*scale;
    gl_Position=VP*vec4(W,1);
    gl_ClipDistance[0]=W.y;
}"""
DROP_F="""#version 430
in vec2 xy;
out vec4 o;
void main(){
    float r=length(xy*vec2(1.+.22*xy.y,1.));
    if(r>1.)discard;
    vec3 c=mix(vec3(.042,.038,.03),vec3(1.38,.97,.59),
               smoothstep(.81,.52,r)*(.83-.52*xy.y));
    c+=vec3(5.)*exp(-42.*dot(xy-vec2(-.28,.47),xy-vec2(-.28,.47)));
    c+=vec3(1.24,1.12,1.07)*smoothstep(.8,.99,r);
    o=vec4(c,1.);
}"""
def drop(s,cm,VP,eye,t,q):
    def build():
        p=s.c.program(vertex_shader=DROP_V,fragment_shader=DROP_F)
        return p,s.c.vertex_array(p,[])
    p,va=memo(s,'drop',build)
    s.put(p,**cm,epic=tuple(IMPACT))
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=1 if t<T_DROP else 43)

def strand(s,cm,VP,eye,t,q):
    if eye[1]<0: return
    M=shore_umbrella(t)['M']
    e,a,fov,_,roll,_=lens22(M,t)
    R=np.eye(4)
    R[:3,:3]=rot(0.,0.,roll)
    v=kit.persp(fov,s.W/s.H,.03,320.)@R@kit.look2(e,a,[0,1,0])
    c=s.c
    c.disable(mg.DEPTH_TEST)
    c.enable(mg.BLEND)
    c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
    draw_paper(s,dict(cm,VP=v.T,eye=tuple(e)),v,e,t,dict(paper=M,wipe=True))
    c.disable(mg.BLEND)
    c.enable(mg.DEPTH_TEST)

# A single physical impact, added to the small ripples in the common
# reflection shader. Work in metres, before the reflected ray is projected.
RINGS="""
    vec2 delta=w.xz-epic;
    float dt=T-291.50;
    float r=length(delta),a=atan(delta.y,delta.x);
    float z=r-dt*2.1;
    float phase=z*10.3+.22*sin(7.*a)*dt;
    float strength=smoothstep(0.,.12,dt);
    float front=exp(-z*z*3.7);
    float behind=smoothstep(.21,-.43,z);
    float wave=front*sin(phase*1.6)+behind*(.39*sin(phase)+.21*sin(phase*1.7));
    s+=strength*normalize(delta+1e-6)*wave*.36;
    s+=strength*behind*.021*vec2(sin(w.z*15.+T*5.),cos(11.*w.x+T*4.));
"""

def water_program(s):
    vs=kit.VQ.replace('void main(){','void main(){gl_ClipDistance[0]=1.;')
    fs=kit.FW.replace('uniform vec4 bt;', 'uniform vec4 bt;uniform vec2 epic;')
    wake=Path(__file__).with_name('wake.glsl').read_text(encoding='utf8')
    fs=kit.rp(fs,'void main(){',wake+'\nvoid main(){')
    # Use the actual vessel centre. Keep the steep view quiet.
    fs=kit.rp(fs,'vec2 wk=wake(w.xz,amp);','''
        vec2 wk=scull(w.xz,bt.xy,bt.z,T,0,0.,fwidth(w.xz))*(T<282.?.72:1.)/.55;''')
    fs=fs.replace('vec3 nn=normalize(vec3(-s.x',RINGS+'vec3 nn=normalize(vec3(-s.x')
    fs=fs.replace('o=vec4(air(c,w,eye),1);','''
      float red=smoothstep(.019,.104,c.r-c.g);
      c*=1.+red*vec3(.57,-.13,-.17)*strength;
      vec3 haze=air(c,w,eye);
      float arch=mix(.035,1.,smoothstep(269.71,270.16,T));
      o=vec4(arch*mix(haze,c,smoothstep(292.55,294.35,T)*.79),1);''')
    fs=fs.replace('gl_FragDepth=cp.z/cp.w*.5+.5;', 'gl_FragDepth=cp.z/cp.w*.5+.4999998;')
    p=s.c.program(vertex_shader=vs,fragment_shader=fs)
    return p,s.c.vertex_array(p,[])

def ripples(s,cm,VP,eye,t,q):
    if eye[1]<0: return
    pr,va=memo(s,'wave',lambda:water_program(s))
    wa=q['water']
    # The default stage builds its mip chain only after the draw hooks.
    # Refraction must sample the current sub-frame even at grazing angles.
    s.rf[0].build_mipmaps()
    s.rf[0].filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
    s.rf[0].use(0)
    s.put(pr,**cm,iVP=np.linalg.inv(VP).T,RB=0,RA=0,mixk=0.,per=wa.get('per',1.3 if q.get('snow',0.)>.3 else 2.4),rk=wa['rk'],
          bt=wa['ship'],wl=wa['reach'],wl2=(-80.,80.),zr=wa['zr'],dpA=wa['deep'],
          epic=tuple(IMPACT[[0,2]]))
    va.render(vertices=3)

# 21. The same quay a year later. Rack from the stone edge into the
# reflection, then swing around the stern rather than crossing the canopy.
T_DROP = 291.5
DROP_E = V3(2.,2.86,10.67)
DROP_A = V3(7.76,-1.45,-4.55)
IMPACT = lerp(DROP_E,DROP_A,DROP_E[1]/(DROP_E[1]-DROP_A[1]))

def buds(s):
    _,_,_,_,_,_,_,near,far=G.ferry_arr()
    near,far=jia.clear(near),jia.clear(far)
    r=np.random.default_rng(321)
    # Start on the twig over the lowest step. The flowering front runs
    # up its parent branch, then jumps the circle of the moon gate.
    fl=np.concatenate([near,far[::6]])
    reach=np.maximum(0.,fl[:,2]+9.8)
    fl[:,2]+=1.16*np.tanh(reach/1.16)-reach
    fl[:,0]+=np.sign(fl[:,0])*reach*.59
    fl[:,1]+=reach*.34
    order=np.argsort(fl[:,1]*.14-fl[:,2]*.59+fl[:,0]*.08+r.normal(0,.68,len(fl)))
    fl=fl[order]
    fl[:,3:12]*=1.7
    return s.inst(trees.flower_far(),fl)

def stone_petals():
    r=np.random.default_rng(105)
    x=r.uniform(-2.18,2.18,880)
    z=r.uniform(-8.298,-8.045,len(x))
    return np.stack([x,x*0+.055,z],1),np.tile([0.,1.,0.],(len(x),1)),1.16

def open_quay(s,q,t):
    q['things'],q['inst']=g.du(s,'winter')
    if q['pal']['snowy']<.5:
        q['things']=[item for item in q['things'] if item[1] not in (1,26)]
    m=dict(w=0.,s=1.).get(DREAM,sm(287.75,289.65,t))
    if m>0.:
        a,b,n=memo(s,'buds',lambda:buds(s))
        q['inst'].append(((a,b,max(1,int(n*m))),21))
        import zhen
        for (v,o,k),leaf in zhen.willows(s,'spring')[1]:          # the willows put out leaves with the peach
            q['inst'].append(((v,o,max(1,int(k*m))),leaf))
        q['falls']=[('peach',m*.14,.77)]
        q['carpets']=[('h_stone',stone_petals,'peach',1. if DREAM else sm(288.35,291.,t))]
        q['tint']=(.99,.47,.51)
        q['tintk']=.65
    town(s,q,t,'winter',.64)
    return q

# 4:46.5 to 4:51 is two worlds on one camera, joined by a ring on the water (dream.py): DREAM=w the snow, the boat with nobody in it; DREAM=s the spring, the two of them.
# Without DREAM the seasons only cross-fade, as before.
DREAM=os.environ.get('DREAM','')
HIT21,T21=V3(-2.05,0.,-.25),287.74
def omen(t):
    """one petal comes down on the snow-dark water"""
    u=min(max((t-286.62)/(T21-286.62),0.),1.)
    P=HIT21+V3(.55*(1-u)+.16*math.sin(5.2*u)*(1-u),.004+1.75*(1-u)**1.25,-.42*(1-u)+.10*math.cos(6.*u)*(1-u))
    if t>T21: P=P+V3(.03*(t-T21),0,.05*(t-T21))
    k=2.6*(1-sm(289.5,290.4,t))+1e-3
    a=kit.petals_at(P[None],5,k,a=np.array([5.*(1-u)]))
    if u>=1.: a=kit.petals_at(P[None],5,k,N=np.array([[0.,1.,0.]]))
    return [(a,'peach')]

def s21(s,t):
    p=V3(-5.25+1.2*(t-282.),.009*math.sin(t*1.7),-4.55)
    eye=key(t,(281.6,(-1.23,1.16,-8.18)),(282.,(-.76,.83,-8.01)),
        (282.85,(.41,.62,-7.18)),(284.,(-.13,.21,-6.68)),
        (284.8,(-1.45,1.95,-6.11)),(285.5,(-5.53,1.67,-5.22)),
        (286.13,(-4.65,1.12,-4.37)),(286.68,(-3.42,1.03,-2.43)),
        (287.75,(-1.12,.92,2.63)),(289.53,(3.2,1.20,4.14)),
        (290.34,(5.42,1.62,8.92)),(290.95,(4.27,2.31,10.58)),(291.5,DROP_E),
        (292.52,(.54,5.25,10.48)),(293.7,(2.64,7.75,10.65)),
        (295.,(8.14,7.65,10.98)))
    at=key(t,(281.8,(-.8,.45,-8.81)),(282.,(-.68,.312,-8.55)),
        (283.,(.24,.09,-8.78)),(284.,(.25,.11,-8.5)),
        (285.14,(.05,.68,-8.5)),(285.78,(-2.42,.80,-7.29)),
        (286.17,(-2.825,1.025,-4.26)),(286.42,(-2.73,1.031,-4.23)),(286.72,(-2.46,.94,-4.16)),
        (287.65,(-3.12,.87,-4.18)),(289.44,(-1.72,.78,-4.18)),
        (290.,(-3.65,.62,-4.15)),(290.45,(-4.48,.23,-4.33)),
        (291.17,(5.22,-.73,-4.55)),(291.5,DROP_A),
        (292.53,(7.85,-6.69,-4.55)),(293.31,(9.38,-5.55,-4.55)),(293.88,(10.43,-3.03,-4.55)),
        (295.,(11.83,-2.12,-4.55)))
    fov,ap,roll=key(t,(281.85,(.38,.003,.12)),(282.9,(.88,.006,.025)),
        (284.,(.985,.006,-.03)),(285.72,(.67,.008,-.096)),
        (286.17,(.462,.005,.04)),(286.46,(.368,.008,.046)),(286.98,(.59,.012,.048)),(288.3,(.822,.018,.032)),
        (289.52,(.786,.018,-.028)),(290.31,(.753,.021,-.04)),(290.91,(1.097,.018,-.032)),(291.5,(1.062,.012,-.01)),
        (292.54,(.622,.013,.035)),(293.7,(.29,.011,.064)),(294.97,(.067,.005,-.03)))
    k=dict(w=0.,s=1.).get(DREAM,sm(287.68,290.,t))
    pal=mixpal(WIN,'spring',k*(1-sm(294.14,295.,t)))
    pal['sun']=nz(V3(.63,.31,-.72))
    pal['glow']*=1.-.67*k
    pal['fogK']*=1.-.23*k
    q=stage(pal,eye,at,fov,ap,roll=roll,sc=lerp([0,1,-8.52],p,sm(285.,287.,t)),
        water=dict(rk=0.,zr=-7.42+2.87*sm(285.,287.,t),
                   wl=(-10.,12.),deep=(.029,.041,.046),per=1.3),snow=.49*(1-k),
        sub=[late_summer(),lyric(282.3,x=.047,h=.42,y=.443),lyric(288.4,light=0,tone='spring',x=.051,h=.44),
             lyric(291.6,light=0,tone='spring',h=.44)])
    open_quay(s,q,t)
    voyage(s,q,t,p,(k if DREAM else sm(287.97,288.77,t))*(1-sm(290.15,290.66,t)),.62+.49*k,DREAM!='w')
    if DREAM: q['cloud']=omen(t)
    q['focus']=lerp(at,p+[-1.47,.82,.60],sm(286.32,287.,t)*(1-sm(290.,290.7,t)))
    if 290.86<t<291.95:
        q['draw'].append(drop)
    q['draw'].append(ripples)
    if t>=294.49 and not DREAM:                # dream.py makes a longer way back out of it
        q['draw'].append(strand)
    return q

SHOTS = [(START,s20),(282.,s21),(295.,s22)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
