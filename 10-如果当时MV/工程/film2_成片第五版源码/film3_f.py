"""219--269 17/24.  The return against the current, the choice, two springs.
All distances are in metres.  The virtual camera in 16/17 is already on
the other side of the water.  At 248 we see its edge again.
"""
import sys
from functools import lru_cache
from pathlib import Path
import floats
from math import sin, cos, pi, sqrt, exp
import numpy as np
import kit
from pathlib import Path
from kit import (V3, I4, PAL, nz, lerp, mixpal, sm, place, umb, mg,
                 box, grid, lathe, beam, tube, run)
import gong as G
import jia, math, sets, zhen
import film3_e as E
if 'mat_f.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_f.glsl')

# Nonuniform, shape-preserving cubic camera rails. One search per sample.
def rail(*rows):
    a = np.array(rows, float)
    times, v = a[:, 0], a[:, 1:]
    h = np.diff(times)[:, None]
    d = np.diff(v, axis=0)/h
    w = (2*h[1:]+h[:-1])/(3*(h[1:]+h[:-1]))
    m = np.vstack((d[0], np.where(d[1:]*d[:-1] > 0,
         d[1:]*d[:-1]/(w*d[1:]+(1-w)*d[:-1]+1e-20), 0), d[-1]))
    c = np.stack((v[:-1], h*m[:-1], h*(3*d-2*m[:-1]-m[1:]),
                  h*(m[1:]+m[:-1]-2*d)), 1)
    def sample(t):
        i = max(0, min(len(h)-1, times.searchsorted(t)-1))
        u = max(0., min(1., float((t-times[i])/h[i, 0])))
        a, b, c2, d = c[i]
        return a+u*(b+u*(c2+u*d))
    return sample

def lens(path, t):
    z = path(t)
    eye, at = z[:3], z[3:6]
    return dict(eye=eye, at=at, fov=z[6], roll=z[7], ap=z[8])

def palette(season, **kw):
    return dict(PAL[season], **{k: np.array(v) if isinstance(v, tuple) else v for k,v in kw.items()})

BLOOM = palette('spring', skA=(1.04,.75,.58), skB=(.43,.51,.64),
    sun=(-.59,.35,-.72), sunE=(3.45,2.39,1.74), skyE=(1.24,1.12,1.16),
    glow=(1.35,.82,.56), m1=(.34,.32,.42), m2=(.54,.49,.54), fogK=.0043,
    upC=(.86,.69,.62), dnC=(.21,.16,.23), fogM=.74, sprd=.10)
FROST = palette('winter', skA=(.46,.572,.74), skB=(.27,.36,.49), fogK=.0056,
    skyE=(1.22,1.42,1.68), fogM=.73, m1=(.22,.29,.38), m2=(.40,.49,.57))
HE = V3(0,.22,-8.52)
DOCK = V3(1.2,0,-6.75)
CENTER = -4.55
END = 6473/24

def course(dt):
    return E.depart(E.P15+dt)

def outbound(t):
    # No pause on the second departure. h's bow reaches x=29.55 at frame 6473.
    dt=t-248.
    return course(dt)+V3(2.54*sm(10.4,16.12,dt),0.,0.)

def batch(s, tag, make, mat=I4, shadows=True):
    things, inst = s.set('f:'+tag, (lambda: G._disk('f_'+tag, make, 'film3_f.py')) if tag in ('front','beyond','street','orchard','woods','arch') else make)
    return [(v,m,mat,shadows) for v,m in things], inst

def simpleboat(s,p,t,yaw=0.):
    return list(G.boat(s,p,yaw,t,lamp=1.))

tiny = G.tiny

def move(v, p):
    v = v.copy()
    v[:,:3] += p
    return v

def landing(winter):
    # Omit the two low branches which crossed the deck in the old take.
    st, sn, wall, wood, ring = jia.gatewall()
    m = [(st,3),(wall,5),(wood,9),(ring,23)]
    if winter:
        m.append((sn,26))  # only the unmarked upper surface
    return m, []

def moonbridge(winter):
    """The one stone bridge of the film (gong): a great arch and a small one"""
    A=[]
    G._bridge(A,winter)
    return jia.merge(A),[]

def pack(*groups):
    return [(np.concatenate(v),m) for v,m in groups if v], []

def lantern(lamp,oak,p,k):
    def form(profile):
        a = lathe(profile,1,1,16)
        a[:,:3] *= k
        return move(a,p)
    lamp.append(form([(.08,-.24),(.14,-.218),(.18,-.12),(.19,0),(.177,.12),(.145,.216),(.076,.24)]))
    oak.append(form([(.004,-.46),(.023,-.33),(.018,-.28),(.114,-.256),(.114,-.233),(.093,-.216)]))
    oak.append(form([(.093,.216),(.116,.232),(.116,.252),(.011,.27),(.009,.48)]))

def architecture(s, winter=False, bridge=True, night=False, west_lamp=.6):
    # One copy of the masonry, trees and gallery in VRAM. Only the snow
    # caps are switched on and off when rendering the opposite season.
    m = batch(s,'quay',lambda:landing(True))[0]
    m += batch(s,'front',lambda:(jia.merge(jia.waterfront()[0]),[]))[0]
    import lian
    m += lian.hang(s,'winter' if winter else 'spring')
    m += zhen.willows(s,'winter' if winter else 'spring')[0]
    m += list(G.boat(s,(-9.2,.012,-7.95),.045,3.,lamp=west_lamp))
    if not winter:
        m += list(G.boat(s,(17.4,.010,-7.75),pi+.03,5.,lamp=.5))          # the same moored boat as in film3_e.front
    if bridge:
        m += batch(s,'arch',lambda:moonbridge(True))[0]
    if not hasattr(s,'_f_street'):
        s._f_street = street(s)
    m += s._f_street
    return m if winter else [v for v in m if v[1] not in (1,26)]

def base(s, winter, t, want_bridge=True):
    season = 'winter' if winter else 'spring'
    m = architecture(s,winter,want_bridge)
    inst = woods(s,winter)+([] if winter else batch(s,'orchard',lambda:orchard(s))[1])
    m += G.far(s,season,t,lights=.48)
    return dict(pal=FROST if winter else BLOOM, things=m, inst=inst, umbs=[], draw=[],
                at=(1,.8,-7), sc=(1,1,-7), sr=11., wet=.9)

def stand(s,q,t):
    q['things'] += tiny(s,'he',HE,.68,t)
    u = G.held('he',HE,.68,t,q['eye'],lean=(0.,.10),reach=1.06,spin=.06*sin(1.89*t))
    q['umbs'].append(u)
    q['things'].append((s.cap,1,u['M'],False,dict(nU=0)))

def pair(s,q,p,t,tilt=.25,yaw=0.,actors=True):
    if actors:
        q['things'] += tiny(s,'he',p,.96,t)+tiny(s,'she',p+(.55,0,0),1.15,t)
    u = G.held('he',p,.96,t,q['eye'],lean=(.04,.10+.4*tilt),reach=1.05,spin=.16*sin(t*.81))
    q['umbs'].append(u)
    return u

def sailing(s,t,bridge=False):
    p = outbound(t)
    q = base(s,False,t,bridge)
    q['things'] += simpleboat(s,p,t)
    q['sc'] = p
    q['eye'] = lens(CAM18 if t<258.5 else CAM19,t)['eye']
    if bridge and t>=258.5:
        q['things'] += tiny(s,'he',p+(1.18,.225,-.262),1.5,t)+tiny(s,'she',p+(1.34,.225,.28),1.3,t)
        q['umbs'].append(umb(p+(1.52,2.32,0.),.49+.03*sin(t),1.38,.04,.18*sin(t)))
    else:
        pair(s,q,p+(.96,.223,-.02),t,.52,.06)
    q.update(falls=[('peach',.17,.87)],org=(p[0],0,5),dry=(p[0]-2.1,p[0]+2.23,-8.,-3.5),dryY=2.6)
    flutter(q,t)
    if t<258.5:
        spring_edge(s,q)
    q['draw'].append(mist(river=t>=258.5,cover=t<258.5))
    return q

# On the far bank the lens walks along the coping, at the height of a man's eyes, in front of the houses.
CAM18 = rail(
(248, 2.52,0.044,-5.170, 2.55,-1.68,-5.96, .208,.025,.0006),
(248.124, 2.43,0.124,-4.590, 2.63,-2.41,-5.92,.28,.057,.0012),
(248.36, 2.11,0.540,-1.820, 2.79,-4.36,-4.45,.529,.103,.0095),
(248.83, 1.68,1.240,6.140, 2.64,-5.67,-.11,.781,.071,.018),
(249.17, 1.32,1.657,11.504, 2.83,-6.36,2.79,.854,.056,.014),
(249.52, 0.89,1.660,12.124, 2.95,-6.91,2.53,.984,.04,.009),
(250.5, 0.65,1.660,12.466, 2.81,-.77,-6.14,.887,.024,.009),
(251.9, -1.3,1.660,12.040, 2.4,.05,-6.45,.80,.008,.013),
(254, 4,1.768,11.520, 4.1,.06,-6.9,.80,-.008,.015),
(256, 11.72,1.660,12.670, 5.66,.06,-7.05,.869,-.004,.017),
(256.96, 18.4,1.660,12.012, 24.68,-1.32,-2.54,.977,-.077,.011),
(257.75, 22.43,0.470,2.000, 25.28,-.86,-3.60,.883,-.16,.008),
(258.15, 23.69,0.530,-1.100, 24.85,.18,-3.00,.815,-.104,.004),
(258.5, 24.14,0.460,-2.600,25.13,.39,-2.70,.805,-.046,.002))

def s18(s,t):
    q = base(s,True,t)
    q.update(lens(CAM18,t))
    stand(s,q,t)
    branch(s,q,True)
    q['draw'].append(mist(cold=True))
    q.update(snow=.73*sm(248,251,t), org=(6,0,10))
    water(q,t,outbound(t),lambda s,u:sailing(s,u,True),sm(248,249.7,t),dip=1.-sm(248.03,248.54,t),moon=.62)
    # At 17 m/s the gaps between shutter samples resolve into individual
    # petals. Integrate a short arc around each tap on the water plane.
    dt=.0013*sm(248.13,248.32,t)*(1.-sm(249.19,249.7,t))
    sweep=(CAM18(t+dt)[:3]-CAM18(t-dt)[:3])*.5 if dt else None
    q['draw'].append(drift(outbound(t),t,k=sm(248.09,248.39,t),sweep=sweep))
    return q

CAM19 = rail(
(258.5, 27.86,.46,-2.60,26.87,.39,-2.70,.805,-.046,.002),
(259.4, 29.68,.86,.70,26.11,.89,-2.10,.804,-.078,.006),
(260.77, 34.64,1.34,5.87,26.68,.12,-4.02,.849,-.051,.009),
(262.49, 38.84,.81,5.02,26,-.01,-4.41,.92,-.015,.012),
(263.81, 40.03,.56,-4.46,26,-.021,-4.55,.96,.0,.015),
(264.82, 39.43,.43,-6.67,26,-.07,-4.8,.996,.016,.014),
(265.58, 38.25,.49,-6.22,26.3,-.38,-4.58,1.053,.078,.011),
(266,37.38,.66,-5.57,25.47,-.69,-4.55,1.126,.268,.009),
(266.82,35.91,1.86,-4.82,25.92,-1.06,-4.55,1.158,1.78,.008),
(267.76,32.04,3.06,-4.50,27.02,-.97,-4.55,.91,3.112,.007),
(268.55,30.32,1.87,-4.43,28.07,-.55,-4.55,.728,pi,.006),
(269.1,29.65,.89,-4.37,28.72,-.41,-4.54,.685,pi,.004),
(269.708,29.67,.42,-4.49,29.15,-.015,-4.55,.437,pi,.0015))

def s19(s,t):
    q = base(s,True,t)
    q.update(lens(CAM19,t))
    q['draw'].append(mist(cold=True,river=True))
    q['draw'].append(drift(outbound(t),t,k=1.-sm(265.,267.,t)))
    q.update(sc=(26,1,CENTER), expo=1.-.54*sm(269.1,END,t), snow=.66*(1.-sm(266.6,267.66,t)), org=(28,0,0))
    return water(q,t,outbound(t),lambda s,u:sailing(s,u,True),moon=1.,dip=sm(266.1,267.9,t),shock=(t-265.9)*3.,turn=sm(265.8,266,t)*(1-sm(267,267.9,t)))

def roof(x,z,y,w,d,h,n=8):
    def sweep(u,v):
        a = 2*u-1
        b = 2*v-1
        e = np.abs(a)
        return np.stack([x+w*.5*a, y+(1-np.abs(b))**1.72*h+
               (.148+.038*h)*e**5*(1+np.abs(b)), z+d*.5*b], -1)
    return grid(sweep,n,13)

def walk_roof():
    """the upper face of gong._gallery, for the petals that lie on it"""
    return grid(lambda u,v:np.stack([5.09+16.82*u,3.925+.355*v**1.73+.21*np.abs(2*u-1)**9,-8.65-4.37*v],-1),29,9)

def street(s):
    # The covered walk is the one that stands in every other shot.
    def walk():
        A=[]
        G._gallery(A)
        return jia.merge(A),[]
    # Everything beyond the landing is the one town of the film (gong.du through film3_e.beyond).
    return batch(s,'street',walk)[0]+batch(s,'beyond',lambda:(E.beyond(0)[0],[]))[0]

# Skeletons and blossom release points share one coordinate system.
GROVE = [(-4.3,.98,-10.85,3.45),(4.3,.98,-11.04,3.4),
         (.35,.94,-16.,3.7),(-8.5,.95,-11.1,4.35),(-13,.95,-11.36,4.7),
         (-20.,.97,-11.65,5.8),(-25,.95,-11.1,4.1),
         (-30,.95,-11.6,5.2),(23.5,.94,-11.9,4.85),
         
         (30,.94,-11,5.),(32.,1.,-10.8,4.),
         (-15,.95,22.3,5.4),(-7,.95,22.2,4.),(8.,.95,22.3,4.5),
         (24.,.96,22.3,5.26),(31.,.92,22.2,5.),
         (14.,.92,22.3,6.),(2.,.95,22.3,3.82),
         (25.21,.94,6.08,3.75),(26.94,.94,13.89,4.78)]
def grove_data(s):
    if not hasattr(s,'_f_trees'):
        W,F=jia.orchard([(x,y-.02,z,h) for x,y,z,h in GROVE]+[(-31.6,.92,z,h) for z,h in ((-6.4,4.2),(.6,3.7),(9.9,4.5),(16.4,4.))])
        # Preserve the exact petal trajectories. Four legacy orchard points
        # now lie in the two boat passages or in the small flood arch.
        ends=F[np.random.default_rng(7).permutation(len(F))[:9000],:3].astype(float)
        keep=np.array([abs(z)>10.5 or z<-8.4 for _,_,z,_ in GROVE]+[False]*3+[True])
        seeds=(5,8,13,21)
        counts=[len(sets.base(seeds[i%4])[2]) for i in range(len(keep))]
        for j,key in enumerate(seeds):
            W[key]=W[key][keep[j::4]]
        s._f_trees=W,F,ends,np.repeat(keep,counts)
    return s._f_trees

def orchard(s):
    _,flowers,_,mask=grove_data(s)
    return [],[(kit.trees.flower_far(),jia.bloom(flowers,1)[np.tile(mask,2)],21)]

def beyond_leaves():
    return E.beyond(1)

def woods(s,winter):
    """the same trunks all through the year, placed as instances"""
    def make():
        W=grove_data(s)[0]
        def deck(z):
            u=np.asarray(z)-CENTER
            return 4.15-np.where(u<0,.078,.0103)*u*u
        q=[jia.creeper(deck,26+k*1.60,CENTER+a,CENTER+b,k,5+int(k*3+a),n,l) for k in (-1,1) for a,b,n,l in ((-7.9,-4.4,34,2.),(-3.,3.4,48,.8),(4.2,7.9,34,2.))]
        stems=np.concatenate([V for B,_ in q for _,V in B])
        one=np.array([[0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0]],'f4')
        return [],[(sets.base(k)[0],O,22) for k,O in W.items()]+[(sets.base(k)[1],O,26) for k,O in W.items()]+[(stems,one,22),(kit.Sn.LEAF,np.concatenate([o for _,o in q]+[jia.waterfront()[1]]),2)]
    return [(v,m) for v,m in batch(s,'woods',make)[1] if winter or m!=26]+zhen.willows(s,'winter' if winter else 'spring')[1]+batch(s,'beyond_leaf',lambda:beyond_leaves())[1]

# The river is also the cut. Warp in world metres, not screen pixels; keep
# the part of the catspaw crossing a reflected figure almost calm.
WAKE = """
uniform vec2 bow;
mat2 frame(){ return mat2(bow,vec2(-bow.y,bow.x)); }
"""
SURFACE = '''#version 430
in vec2 u; out vec4 o;
uniform sampler2D pool;
uniform mat4 V, IV;
uniform vec3 eye, ship;
uniform vec2 lamp;
uniform float time, fan, dip, lunar, haze, turn, seam, shock;
''' + kit.NZ2 + WAKE + Path(__file__).with_name('wake.glsl').read_text(encoding='utf8') + '''
vec2 proj(vec3 p) {
    vec4 c=V*vec4(p,1);
    return .5+.5*c.xy/max(.00001,c.w);
}
float flag(vec2 p){
    return vn(p*vec2(2.1,17.)+time*.96)*.48+
           vn(p*vec2(4.1,46.)-time*2.)*.31+
           vn(p*vec2(17.,115.)+time*1.75)*.21;
}
void main(){
    vec4 h=IV*vec4(2.*u-1.,1.,1.);
    vec3 d=normalize(h.xyz/h.w-eye);
    if(d.y>-.00008) discard;
    float r=-eye.y/d.y;
    vec3 w=eye+d*r;
    vec4 z=V*vec4(w,1);
    gl_FragDepth=z.z/z.w*.5+.5;
    vec2 p=w.xz;
    vec2 tail=(p-ship.xz)*frame();
    float x=-tail.x;
    float low=1./(1.+r*.064);
    vec2 side=normalize(vec2(-d.z,d.x)+1.e-5);
    vec2 s=mix(p,p.yx,clamp(lunar*2.-1.,0.,1.));
    // dispersion and the V pushed out by the prow and the stern
    float a=vn(p*1.66-time*.55), b=vn(p*4.45+time*.73);
    vec2 n=vec2(0.);
    for (int k=0;k<5;k++){
        float j=float(k), th=2.4*j+1.;
        vec2 D=vec2(cos(th),sin(th));
        float K=2.71*pow(1.75,j);
        n+=D*cos(dot(p,D)*K+sqrt(9.81*K)*time*.57+1.7*j)*(.94-j*.11);
    }
    float chop=flag(p);
    float swift=abs(tail.y)-.15-max(0.,x+3.2)*.34;
    float wash=abs(tail.y)-.22-max(0.,x-2.7)*.45;
    float e1=exp(-abs(swift)*2.8)*smoothstep(-3.32,-2.5,x);
    float e2=exp(-abs(wash)*2.)*smoothstep(2.3,3.5,x);
    float W=fan*(e1+.90*e2)*exp(-.095*abs(x));
    float trail=fan*exp(-abs(tail.y)*1.75)*smoothstep(2.55,3.18,x)*exp(-.13*abs(x-3.));
    vec2 slope=frame()*vec2(.6,sign(tail.y))*W*sin(21.*swift+a*4.);
    float stitch=tail.y-.26-.053*sin(tail.x*4.+time);
    float thread=exp(-abs(stitch)*8.)*smoothstep(2.,3.,x)*exp(-.089*x);
    if(lunar>.5){
        // Shots 18/19 use a screen-space displacement, not a unit normal.
        float velocity=1.2*smoothstep(248.,249.5,time);
        slope=11.*scull(p,ship.xz,velocity,time-248.,2,0.,fwidth(p));
        W=0.; trail=0.; thread=0.;
    }
    float foam=max(0.,W*2.2-.39)*smoothstep(.29,.84,chop);
    float pulse=length(p-(lunar>.8?vec2(24.91,-4.55):vec2(-1.710,-7.881)))-shock;
    float ring=exp(-abs(pulse)*4.)*turn;
    vec2 rip=vec2(n.x+n.y*.4,n.y+.5*n.x)+vec2(a-.5,b-.5)+
         5.*slope+ring*6.*sin(24.*pulse);
    vec2 U=proj(ship+vec3(1.2*bow.x,-1.52,1.2*bow.y));
    vec2 delta=(u-U)*vec2(1.78,1);
    float safe=smoothstep(.081,.214,length(delta*vec2(.71,1.)));
    float closeup=1.-smoothstep(.25,1.1,r);
    float wave=(.082+.72*safe)*(.14+.86*smoothstep(.0,1.45,eye.y*(-d.y)*55.))*(1.-.9*dip);
    float ripple=flag(s*vec2(1.,.59));
    vec2 disp=vec2((rip.x*.58+chop-.5)*.006,(rip.y*.71+ripple*3.-1.5)*.010);
    disp*=wave*(.42+.43*low)*(1.-.17*lunar);
    // Camera rotates about the lens. Rotate the tangent vectors with it.
    vec2 horizon=normalize(proj(w+vec3(side.x,0.,side.y))-u+1.e-7);
    vec2 uv=u+mat2(horizon,vec2(-horizon.y,horizon.x))*disp;
    uv=1.-abs(1.-abs(uv));
    vec3 c=textureLod(pool,uv,0.).rgb;
    float g=smoothstep(.47,.9,ripple*.8+.19*abs(rip.x));
    float refl=clamp(.84+(.044*n.y+.054*n.x+.12*g)*safe-.29*abs(d.y),.52,1.);
    c=mix(vec3(.011,.024,.034),c,mix(refl,1.,dip));
    c*=mix(vec3(.89,.96,1.),vec3(1.05,.94,.92),lunar);
    float strength=(1.-.95*max(lunar,dip))*(1.-smoothstep(268.7,269.65,time));
    // Passing the red rim: the reflected sky yields first to the fine
    // chop and then to the blossom raft on top of it.
    if(lunar>.5 && lunar<.8){
        float pond=smoothstep(248.12,248.50,time)*(1.-smoothstep(249.31,249.98,time));
        float fleck=smoothstep(.48,.96,b*.23+chop*.54+.22*n.y);
        float line=sin(p.y*40.+n.x*1.7+a*4.+time*3.2);
        c=mix(c,c*vec3(.22,.29,.36)*(.53+.48*chop+.096*line)
              +vec3(1.,.55,.24)*fleck*fleck*(.11+.91*g),pond);
    }
    c+=vec3(.98,.65,.41)*ring*(.071+g*.46);
    c+=vec3(.29,.32,.33)*(foam*.61+.14*W*chop+ring*chop)*strength;
    vec2 axis=normalize(eye.xz-lamp);
    vec2 rel=p-lamp;
    float across=dot(rel,vec2(axis.y,-axis.x)), along=dot(rel,axis);
    float k=smoothstep(.54,.76,flag(vec2(across+.43*b,along)*vec2(2.,.67))+.087*n.y);
    float t0=max(.08,along);
    float lampwash=exp(-abs(across)*5./(.34+.18*t0)-.18*t0)*smoothstep(-.28,.31,along);
    float gold=(lampwash*1.42+trail*.26+.13*W)*(k*k*1.97+.032);
    gold+=seam*thread*(.21+2.8*k);
    c+=vec3(1.,.42,.075)*gold*strength;
    c+=vec3(.45,.59,.68)*.055*g*safe*wave;
    // Small reflections of the low sun across the distant channel.
    float dawn=max(dot(vec3(d.x,-d.y,d.z),sun),0.);
    c+=vec3(1.,.54,.21)*haze*(g*g+.05)*pow(dawn,38.)*strength;
    o=vec4(c,1);
}'''

def pool(s, cm, VP, eye, t, q):
    if eye[1] < 0.:
        return
    # Only the moored spring cut uses these gunwale rings. Keep the
    # original SURFACE source available for 3d's own insert and winter.
    key='_fberth' if 'ed_time' in q else '_fpool'
    if not hasattr(s,key):
        fs=SURFACE
        if 'ed_time' in q:
            fs=kit.rp(fs,'vec2 U=proj(ship','''
            for(int j=0;j<2;j++){
                float k=float(j);
                vec2 v=p-ship.xz-vec2(mix(-1.47,1.68,k),mix(-.62,.62,k));
                float age=fract(.32*time+.034*sin(1.53*time)+.49*k);
                float r=length(v), e=r-1.34*age;
                float env=smoothstep(0.,.12,age)*(1.-smoothstep(.40,1.,age));
                rip+=v/max(.015,r)*env*(.94*exp(-125.*e*e)*sin(42.*e)
                    +.48*exp(-165.*(e+.14)*(e+.14))*sin(45.*(e+.14)));
            }
            vec2 U=proj(ship''')
        sh=s.c.program(vertex_shader=kit.VQ,fragment_shader=fs)
        setattr(s,key,(sh,s.c.vertex_array(sh,[])))
    sh,va=getattr(s,key)
    s.c.disable_direct(0x3000)
    s.rf[0].filter=mg.LINEAR,mg.LINEAR
    s.rf[0].use(4)
    s.put(sh, V=VP.T,IV=np.linalg.inv(VP).T,pool=4,**cm,**q['_surf'])
    va.render(vertices=3)
    s.c.enable_direct(0x3000)

def water(q,t,p,mirror=None,fan=1.,seam=0.,dip=0.,moon=0.,shock=-1.,turn=0.,yaw=0.):
    # Kit renders the reflection before the main set. Take over only the
    # water surface fragments and keep the normal depth buffer for snow.
    q['water']=dict(wl=(500.,501.),mirror=mirror)
    q['_wake']=dict(bow=(cos(yaw),-sin(yaw)))
    q['_surf']=dict(time=float(t),ship=tuple(p),fan=float(fan),seam=float(seam),
                    lamp=tuple(G.lamp_at(p,yaw)[[0,2]]),**q['_wake'],
                    dip=float(dip),lunar=float(moon),turn=float(turn),
                    shock=float(shock),haze=.35)
    q['draw'].append(pool)
    return q

# Back-light in two layers. Intersect vertical curtains of travelling river
# mist with the viewing ray. The deck and figures occlude both layers.
MIST = """#version 430
in vec2 u;out vec4 o;
uniform mat4 V,IV;
uniform vec3 eye;
uniform vec4 sheet;
uniform vec3 tint;
uniform float T;
"""+kit.NZ2+"""
void main(){
    vec4 h=IV*vec4(u*2.-1.,1.,1.);
    vec3 d=normalize(h.xyz/h.w-eye);
    vec3 normal=sheet.w>.5?vec3(1,0,0):vec3(0,0,1);
    float r=(sheet.x-dot(eye,normal))/min(dot(d,normal),-.0001);
    vec3 w=eye+r*d;
    if(w.y<0.||r<.02||r>143.||dot(d,normal)>-.0001) discard;
    vec4 c=V*vec4(w,1.);
    gl_FragDepth=.5+.5*c.z/c.w;
    vec2 uv=vec2(w.z+w.x,w.y)*vec2(.17,.72)+T*vec2(-.126,.021);
    float l=vn(uv)*.5+vn(uv*2.72)*.25+vn(uv*5.41)*.125+.07;
    float y=w.y/sheet.y;
    float a=smoothstep(1.06,.15,y)*(.64+.65*l);
    float g=exp(-abs(w.x-2.)*.12);
    o=vec4(tint*(.76+.23*l+.14*g),clamp(a*sheet.z,0.,.95));
}"""

def mist(cold=False,river=False,cover=False):
    def draw(s,cm,VP,eye,t,q):
        if not hasattr(s,'_fhaze'):
            sh=s.c.program(vertex_shader=kit.VQ,fragment_shader=MIST)
            s._fhaze=sh,s.c.vertex_array(sh,[])
        sh,va=s._fhaze
        c=s.c
        c.disable_direct(0x3000)
        fbo=(s.rf if eye[1]<0 else s.main)[1]
        fbo.depth_mask=False
        c.enable(mg.BLEND)
        c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        if river:
            planes=[(-14.4,9.,.18,0.),(-4.1,10.,.24,1.),(9.8,5.,.18,1.)]
        else:
            planes=[(-17.,7.,.15,0.),(-12.73,4.,.07,0.)]
            planes.append((-9.02,4.8,.24 if cover else .05,0.))
        for p in planes:
            col=(.54,.62,.73) if cold else (.93,.74,.62) if cover else (.86,.70,.65)
            s.put(sh,**cm,V=VP.T,IV=np.linalg.inv(VP).T,tint=col,sheet=p)
            va.render(vertices=3)
        c.disable(mg.BLEND)
        fbo.depth_mask=True
        c.enable_direct(0x3000)
    return draw

# The gust sheds fresh petals onto the raft already on the water at the cut.
PETV = """#version 430
in vec3 src, twig, norm;
in vec4 r;
in float kind;
uniform mat4 VP;
uniform vec3 eye, ship, sweep;
flat out vec2 blur;
uniform float tau, age, tide;
""" + WAKE + """
out vec2 uv;
out vec3 W;
out float color,side;
void main(){
    float lag=r.x*3.5+.27*sin(src.z*1.27)+.02*abs(src.x-9.);
    float fall=smoothstep(0.,1.,(age-lag)/(2.41+4.9*r.z));
    float a=age>=0. && r.w<.42 ? 1.-fall : 0.;
    bool boat=kind>1.5;
    bool wet=kind<.5;
    float phase=r.y*63.;
    vec3 A=src;
    float t=tau;
    if(wet){
        A.x+=.24*sin(t*.73+src.z*1.6)+.13*sin(t*1.13+src.x);
        A.z+=.068*sin(t*1.61+src.x*.8);
        vec2 d=(A.xz-ship.xz)*frame();
        float push=smoothstep(-4.,-2.4,-d.x)*exp(-abs(d.y)*.75-abs(d.x)*.066);
        vec2 move=frame()[1]*sign(d.y)*push*(1.15+.2*sin(d.x*1.9));
        A.xz+=move;
    }
    vec3 normal=norm;
    if(boat){
        A.xz=frame()*A.xz;
        normal.xz=frame()*normal.xz;
        A+=ship;
    }
    float f=a*a*(3.-2.*a);
    float rise=sin(3.14159*a);
    float spin=phase+6.*a+2.*sin(a*3.+src.x*.18);
    if(age>=0. && src.z>=-7. && src.z<9. && !boat)
        spin=mix(spin,src.x*.53+6.*a+src.z*.46, .91);
    vec3 B=mix(A,twig,f);
    B.y+=rise*(.42+1.6*r.w+.28*sin(src.x*.4));
    B.xz+=rise*(vec2(cos(spin),sin(spin))*(.66+1.24*r.y)+vec2(-2.8,.32));
    float k=phase+.28*sin(t*1.8+phase)*float(wet)+(8.+r.w*16.)*a;
    float rot=.062*sin(phase+t*3.4)*float(wet)+rise*(3.+8.*r.w)+a*18.;
    vec3 N=normalize(mix(normal,vec3(0,1,0),smoothstep(.0,.26,a)));
    vec3 X=normalize(cross(N,vec3(-sin(k),0,cos(k))));
    vec3 Z=cos(rot)*cross(X,N)+sin(rot)*N;
    vec2 u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;
    float scale=(.0105+.010*r.z)*(1.+2.17*rise+.62*r.y);
    if(boat) scale*=.67+.33*rise;
    scale*=smoothstep(.07,.32,distance(B,eye));
    if(wet){
        scale*=smoothstep(.044,.32,distance(B,eye));
        vec2 deck=abs((B.xz-ship.xz)*frame());
        scale*=1.-(1.-smoothstep(.62,.85,deck.y))*(1.-smoothstep(2.4,3.3,deck.x))*(1.-a);
    }
    scale*=tide;
    vec3 ds=sweep-(B-eye)*(sweep.y/min(-.03,B.y-eye.y));
    blur=clamp(vec2(dot(ds,X)/.74,dot(ds,Z))/max(scale,.008),vec2(-3.5),vec2(3.5));
    u*=1.+abs(blur);
    if(dot(blur,blur)>.0) Z.y=0.;
    W=B+(X*u.x*.74+Z*u.y)*scale;
    gl_Position=VP*vec4(W,1.);
    gl_ClipDistance[0]=W.y;
    uv=u;
    color=r.w;
    side=abs(cos(rot))*.68+.32;
}"""
PETF = """#version 430
in vec2 uv;
in vec3 W;
in float color,side;
uniform vec3 eye;
out vec4 o;
flat in vec2 blur;
float petal(vec2 p){
    p.x*=1.1-.21*p.y;
    p.y+=.165*exp(-abs(p.x)*13.)*smoothstep(.42,.85,p.y);
    return dot(p,p);
}
void main(){
    float alpha=1.;
    if(dot(blur,blur)>.0){
        alpha=0.;
        for(int i=-6;i<=6;++i){
            vec2 st=uv+blur*(float(i)/6.);
            alpha+=(7.-abs(float(i)))*(1.-smoothstep(.67,1.19,petal(st)))/49.;
        }
        if(alpha<.001) discard;
    }else if(petal(uv)>1.) discard;
    vec3 c=mix(vec3(.65,.117,.207),vec3(1.35,.82,.85),clamp(.37+.37*uv.y+.39*color,0.,1.));
    c*=side*(.77+.39*color)*(.93+.07*cos((uv.x/(clamp(uv.y,-1.,1.)+2.3))*41.));
    o=vec4(mix(c,vec3(.72,.54,.57),smoothstep(17.,82.,distance(W,eye))*.56),1.)*alpha;
}"""

def seeds(s, shower):
    r=np.random.default_rng(9907)
    n=80000 if shower else 14200
    start=np.empty((n,3))
    kind=np.zeros(n)
    start[:,0]=r.uniform(-15,42,n)
    start[:,1]=.002
    start[:,2]=r.uniform(-7.79,11.55,n)
    norm=np.zeros_like(start)
    norm[:,1]=1.
    # A sinuous, denser bank of drift against the steps.
    j=n//3
    start[:j,0]=r.uniform(-5.2,24,j)
    start[:j,2]=-6.94+r.uniform(-.65,.80,j)+1.08*np.sin(start[:j,0]*.48)**2
    if shower:
        kind[-14560:]=1.
        # Barycentric sampling of the actual roof triangles. Each flake
        # rests 2 mm above its own face until the wind catches it.
        def stick(sl,mesh,boat=False):
            tri=mesh[:,:3].reshape(-1,3,3)
            count=len(start[sl])
            extra=count*9 if boat else count
            i=r.integers(0,len(tri),extra)
            A,B,C=tri[i].transpose(1,0,2)
            N=nz(np.cross(B-A,C-A))
            N*=np.sign(N[:,1:2])
            u,v=r.random((2,extra,1))
            P=A+(B-A)*np.sqrt(u)*(1.-v)+(C-A)*np.sqrt(u)*v
            if boat:
                # Clear the six raised bamboo hoops on gong's awning.
                hoops=np.array([-2.063,-1.955,-1.69,-1.28,-.99,-.877])
                j=(np.abs(P[:,0,None]-hoops).min(1)>.036)&(np.abs(P[:,2])<.583)
                # A few pockets on the lee side rather than even coverage.
                a=.34+.27*np.sin(11*P[:,0]+P[:,2]*5.)+.25*np.cos(15*P[:,2])
                j&=r.random(extra)<np.maximum(.11,a)
                P,N=P[j][:count],N[j][:count]
            start[sl]=P+.002*N
            norm[sl]=N
        stick(slice(-14560,-960),walk_roof())
        kind[-960:]=2.
        def awning(u,v):
            return np.stack([-2.08+1.22*u,1.18+.50*np.sin(pi*v),.64*np.cos(pi*v)],-1)
        stick(slice(-960,None),grid(awning,7,57),True)
    ends=grove_data(s)[2]
    ids=r.integers(0,len(ends),n)
    for _ in range(6):
        new=r.integers(0,len(ends),n)
        def cost(i):
            return abs(ends[i,0]-start[:,0])+.5*abs(ends[i,2]-start[:,2])
        ids=np.where(cost(new)<cost(ids),new,ids)
    tg=ends[ids]+r.normal(0,.034,(n,3))
    buf=np.column_stack([start,tg,norm,r.random((n,4)),kind]).astype('f4')
    pr=s.c.program(vertex_shader=PETV,fragment_shader=PETF)
    vao=s.c.vertex_array(pr,[(s.c.buffer(buf.tobytes()),'3f 3f 3f 4f 1f/i','src','twig','norm','r','kind')])
    return pr,vao,n

def drift(p,tau,age=-1.,k=1.,sweep=None):
    def draw(s,cm,VP,eye,t,q):
        if eye[1]<0.:
            return
        if not hasattr(s,'_fseed'):
            s._fseed={}
        shower=age>=0.
        if shower not in s._fseed:
            s._fseed[shower]=seeds(s,shower)
        pr,vao,n=s._fseed[shower]
        s.put(pr,**cm,**q['_wake'],age=float(age),tau=float(tau),ship=tuple(p),tide=float(k),
              sweep=tuple(sweep) if sweep is not None else (0.,0.,0.))
        if sweep is not None:
            s.c.enable(mg.BLEND)
            s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
            s.main[1].depth_mask=False
        vao.render(mg.TRIANGLE_STRIP,vertices=4,instances=n)
        if sweep is not None:
            s.main[1].depth_mask=True
            s.c.disable(mg.BLEND)
    return draw

def craft(s,t):
    ret=[]
    for a,b,k in ((-8.5,4.5,.81),(-17.,-2.,.75),(4.,8.1,.68),(29.,-5.,.81)):
        x=a+(t-213.)*.42
        mat=place((x,0,b),k=k)
        ret+=[(v,m,mat,False) for v,m in zip(s.boat,(9,12))]
    return ret

def close_blossom(winter):
    # A continuous sweeping branch with fruiting spurs. It sits just inside
    # the lens at the far end of the dolly, never on the gangway.
    R=np.random.default_rng(806)
    wood, caps, spray=[],[],[]
    def bough(pts,radius,k):
        pt=np.array(pts)
        # Curve the larger limbs through the joints.
        chain=np.concatenate([2*pt[:1]-pt[1:2],pt,2*pt[-1:]-pt[-2:-1]])
        z=np.linspace(0,len(pt)-1.00001,1+5*(len(pt)-1))
        j=z.astype(int)
        a,b,c,d=[chain[j+k] for k in range(4)]
        u=(z-j)[:,None]
        sweep=b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a)))
        n=len(pt)
        rad=radius*np.linspace(1.,.13,n)**.72
        smooth=np.interp(z,np.arange(n),rad)
        wood.append(tube(sweep,smooth,9 if k==0 else 5))
        if winter:
            caps.append(tube(sweep+smooth[:,None]*[0,.77,0],smooth*.71,7))
        for j in range(1,n):
            if k<2:
                angle=j*2.39+R.uniform(-.42,.42)
                start=pt[j]
                d=nz(pt[j]-pt[j-1])*.81+V3(.26,sin(angle),cos(angle))
                L=R.uniform(.66,1.23)*(.41 if k else 1.)
                u=np.linspace(0,1,6)[:,None]
                mid=start+u*d*L+u*u*V3(0,.21,-.1)*L+u*R.normal(0,.038,(6,3))
                bough(mid,rad[j]*.28+.002,k+1)
            if k and not winter:
                count=R.integers(4,11)
                p=pt[j]+R.normal(0,.031,(count,3))
                spray.append(p)
    bough([(-12,5.95,.2),(-10,5.5,.1),(-8,5.6,.1),(-6.1,5.87,.18),(-5.26,5.78,0.),
           (-4.61,6.,.13),(-3.68,5.93,0.),(-3.42,5.83,.1),(-2.92,6.22,.17),
           (-2.6,6.38,.08),(-1.9,6.33,.17),(-1.4,6.09,.04),(-.83,6.23,.13),
           (-.42,6.11,.14),(.18,6.22,.15),(.64,6.15,.1)],.125,0)
    m=[(np.concatenate(wood),22)]
    if winter:
        return m+[(np.concatenate(caps),26)],[]
    o=np.concatenate(spray)
    k=R.uniform(.020,.039,(len(o),1))
    x=nz(R.normal(size=o.shape))
    y=nz(np.cross(x,R.normal(size=o.shape)))
    inst=np.column_stack([o,x*k,y*k,np.cross(x,y)*k,R.random((len(o),4))])
    return m,[(kit.trees.flower(),inst,21)]

def branch(s,q,winter=False):
    def make():
        M,I=close_blossom(winter)
        offset=V3(2.65,-3.16,13.53) if winter else V3(10.86,2.97,7.04)
        for v,m in M:
            v[:,:3]+=offset
        for v,o,m in I:
            o[:,:3]+=offset
        return M,I
    m,i=batch(s,'spray'+str(winter),make,shadows=False)
    q['things']+=m
    q['inst']=q['inst']+i

def trace(s,q,t):
    """Landed flowers on dry surfaces are real bent meshes. Do not pass
    them through Stage's instanced foliage path, which adds branch sway."""
    def make():
        r=np.random.default_rng(3117)
        out=[]
        for j in range(6):
            n=184 if j else 118
            x=(1.-r.uniform(0.,1.,n)**1.77)*r.choice([-1.,1.],n)*2.228
            y=.055+.18*j
            z=-8.01-.34*j-r.uniform(0,.28,n)
            if j==0:
                x[(x<-.984)&(x> -1.97)]+=.996
            else:
                x[np.abs(x)<.96]+=1.19
            out.extend(zip(x,y+z*0,z))
        for j in [-1,1]:
            n=880
            x=j*r.uniform(2.70,23.,n)
            z=r.uniform(-12.55,-10.34,n)
            out.extend(zip(x,np.where((x>5.25)&(x<21.75)&(z> -11.675),.967,.942),z))
        p=np.asarray(out)
        # Grouped triangle soup, no sway, stable surface normals.
        v=kit.H0_petal(5,4)
        m=len(p)
        a=r.random(m)*2*pi
        c=np.cos(a)[:,None]
        u=np.sin(a)[:,None]
        scale=r.uniform(.012,.023,m)[:,None]
        x,y,z,j,k,l=v.T
        data=np.stack([p[:,0,None]+scale*(x*c-z*u),p[:,1,None]+y*scale,
                       p[:,2,None]+scale*(x*u+z*c),c*j-u*l,k+c*0,u*j+c*l],-1)
        return [(data.reshape(-1,6),89)],[]
    q['things']+=[(v,m,I4,False,dict(clp=(0.,0.,0.,1.25)))
                  for v,m in s.set('f:stuck',make)[0]]

def spring_edge(s,q):
    def make():
        v,i=close_blossom(False)
        for V,m in v:
            V[:,:3]=V[:,:3]*.75+(3.,-2.29,9.74)
        for V,O,m in i:
            O[:,:3]=O[:,:3]*.75+(3.,-2.29,9.74)
            O[:,3:12]*=.9
        return v,i
    m,i=batch(s,'underbranch',make,shadows=False)
    q['things']+=m
    q['inst']=q['inst']+i

# The second shore is seen through a thin depth of moving water. The optical
# axis is already upright here. Refract the entire image, including the sky.
SKIN="""#version 430
in vec2 u;out vec4 o;
uniform sampler2D shot;
uniform float moment,power;
"""+kit.NZ2+"""
void main(){
    vec2 p=(u-.5)*vec2(1.777,1.);
    float t=moment*.37;
    float l=vn(p*vec2(3.4,24.)+t*1.5);
    float g=vn(p*vec2(7.66,69.)+t);
    float z=sin(p.y*128.+l*4.5+t*14.1);
    float lens=power*(.08+.92*smoothstep(.12,.75,length(p)));
    vec2 norm=vec2(g-.5,l-.5+z*.24);
    vec2 uv=u+norm*vec2(.0016,.0034)*lens;
    vec3 c=textureLod(shot,clamp(uv,0.,1.),0.).rgb;
    float silver=max(.0,z)*smoothstep(.38,.89,l*g+.23*g);
    c+=vec3(1.,.86,.76)*silver*lens*.03;
    c*=1.-lens*(.02+.12*dot(p,p));
    o=vec4(c,1.);
}"""
def skin(s,cm,VP,eye,t,q):
    if eye[1]<0 or t<233.75 or t>247.55:
        return
    c=s.c
    if not hasattr(s,'_fskin'):
        sh=c.program(vertex_shader=kit.VQ,fragment_shader=SKIN)
        tex=c.texture((s.W,s.H),4,dtype='f2')
        tex.repeat_x=tex.repeat_y=False
        s._fskin=sh,c.vertex_array(sh,[]),tex,c.framebuffer([tex])
    sh,va,tex,fb=s._fskin
    c.copy_framebuffer(fb,s.main[1])
    s.main[1].use()
    c.enable_only(mg.NOTHING)
    c.disable_direct(0x3000)
    tex.use(9)
    s.put(sh,shot=9,moment=float(t),power=sm(233.82,234.5,t)*(1.-sm(245.47,247.5,t)))
    va.render(vertices=3)
    c.enable_only(mg.DEPTH_TEST)
    c.enable_direct(0x3000)

# The prow reaches the axis. Lift the petals to either side of the hull;
# they turn upright with the spring reflection and point out of the tunnel.
def plume():
    r=np.random.default_rng(19366)
    n=11300
    side=r.choice([1.,-1.],n)
    b=r.uniform(265.76,269.84,n)
    x=1.2+1.2*(b-248.-.75)+2.48+r.uniform(-.59,.66,n)
    z=CENTER+side*r.uniform(.65,1.76,n)
    origin=np.stack([x,r.uniform(.004,.18,n),z],1)
    v=r.uniform(1.9,4.83,n)
    vel=np.stack([r.normal(3.,1.83,n),v,side*r.uniform(.39,2.66,n)],1)
    return np.column_stack([origin,vel,r.random((n,4)),b])

def flutter(q,t):
    if t>265.7:
        q['bursts']=[('f:petalwake',plume,'haitang',.74)]

# A repeated key gives zero velocity on release. The two shot ranges at
# 220.70 also keep Stage.steady's symmetric look-ahead out of the hold.
CAM16=rail(
    (219.,*E.LOCK),(E.WIDEN,*E.LOCK),
    (222.4,3.94,4.64,4.29, 10.08,1.15,-4.52,.744,0.,.009),
    (224.6,1.75,5.52,6.08, 7.38,1.66,-4.66,.839,0.,.010),
    (226.5,.03,5.32,5.32, 4.54,1.55,-5.47,.831,0.,.010),
    (228.3,-1.52,4.76,2.93, 2.17,1.32,-6.45,.791,0.,.009),
    (229.55,-2.05,4.24,-.24, .28,1.57,-7.32,.766,0.,.008),
    (230.5,-2.01,3.92,-4.18, -1.0,2.44,-9.80,.69,0.,.006),
    (231.32,-1.71,3.03,-7.85, -1.97,2.59,-12.88,.563,0.,.004),
    (232.,-1.34,2.30,-9.85, -2.06,2.18,-13.15,.50,0.,.003),
    (232.4,-1.39,2.21,-10.07, -2.055,2.08,-13.15,.49,0.,.003))

POINT=V3(-1.717,.0552,-8.071)
def dot(s,q,t):
    # A cupped, notched blossom on a precisely stationary, unswayed mesh.
    def make():
        def petal(u,v):
            z=-np.cos(pi*u)
            w=.0128+.0029*z+.00029*np.sin(9.*z+v)
            x=(v*2.-1.)*np.sin(pi*u)*w+.0008*(1.-z*z)
            cup=.0022*(x/.012)**2+.0011*z*z+.00044*np.sin(280.*x+z)*(z+.65)
            return np.stack([x,cup,.022*z-.003*smear(x,z)+.00029*np.sin(480.*x)*z**2],-1)
        def smear(x,z):
            return np.exp(-(x/.0024)**2)*np.clip(3*z-2,0.,1.)
        # The stage's ordinary vertex array omits the rest coordinates
        # required by high-numbered materials. Supply them for this close-up.
        v=grid(petal,86,57)
        b=s.c.buffer(np.column_stack([v,v[:,:3]]).astype('f4').tobytes())
        return (s.c.vertex_array(s.p[0],[(b,'3f 3f 3f','p','n','r')]),
                s.c.vertex_array(s.d[0],[(b,'3f 24x','p')]))
    u=min(1.,max(0.,(t-232.)/.62))
    a=sm(232.,232.62,t)
    loc=POINT+V3(.007*a,.073*4.*u*(1.-u)-.051*a,.19*a)
    loc+=sm(232.62,233.2,t)*V3(.18,0,.041)
    M=place(loc,1.10-.63*a,rz=sin(pi*u)*.29,rx=-.24*sin(2*pi*u),k=1.26)
    if not hasattr(s,'_f_dot'):
        s._f_dot=make()
    q['things'].append((s._f_dot,89,M,True))
    def inked():
        return [(box((0,.05285,-8.159),(4.536,.00078,.357)),89)],[]
    G.ink(s,'人面桃花',rows=4,px=280).use(10)
    q['things'] += [(v,m,I4,False,dict(CV=10,clp=(0.,0.,0.,2.))) for v,m in s.set('f:inked',inked)[0]]
    return loc

def subs():
    # Ink stays on the open water to the left of the inscription and
    # below the bough. Leave the right-hand gallery and lamp unobscured.
    return E.words(215.72,219.)+[dict(a=a,x=x,y=y,h=h,tone='spring',light=light,bed=bed)
            for a,x,y,h,light,bed in [
                (219.23,.853,.334,.39,1,1.32),
                (225.47,.052,.279,.41,1,2.45),
                (231.87,.048,.110,.39,0,2.14),
                (236.43,.052,.136,.42,0,1.53),
                (240.91,.052,.334,.37,0,1.32)]]

def s16(s,t):
    return E.departure(s,E.clock(t),lens(CAM16,t),subs())

# Passing over the splash the aim swings by almost 160 degrees. Interpolate
# that turn in angles: a chord between the two targets would point almost
# vertically down at mid-swing and spin the horizon in a single frame.
PAN=rail((232.66,-40.,-52.),(232.75,-32.,-52.6),(232.86,-10.,-55.),
         (233.02,56.,-48.),(233.16,111.,-24.),
         (233.255,126.,4.7),(233.36,120.,5.))
def pivot(d,t):
    yaw,pitch=PAN(t)*(pi/180.)
    r=d['at']-d['eye']
    direction=V3(sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch))
    k=sm(232.66,232.78,t)*(1.-sm(233.22,233.36,t))
    return d['eye']+lerp(r,direction*sqrt(r@r),k)

# A cut in, close on the second line, sinking slowly to its last word 愁; then an ordinary cut to the lamp. No turn of the lens.
CAM17=rail(
(231.6,-1.30,2.36,-9.7,-2.06,2.24,-13.15,.50,0.,.003),
(232.,-1.34,2.30,-9.85,-2.06,2.18,-13.15,.50,0.,.003),
(232.9,-1.46,2.08,-10.35,-2.05,1.94,-13.15,.48,0.,.003),
(233.875,-1.58,1.86,-10.8,-2.03,1.72,-13.15,.45,0.,.003))
# The second lantern is a quarter turn around a 12-rib cage. Match
# radius, rib phase, focus and height on both sides of the cut.
CAM17B=rail(
(233.875,6.340,4.817,10.111,6.241,4.816,9.923,.676,-.04,.00023),
(233.918,6.342,4.818,10.114,6.241,4.816,9.923,.676,-.04,.00024),
(234.12,6.53,5.017,10.48,6.29,4.871,9.969,.72,-.063,.0026),
(234.41,7.40,5.49,11.63,5.1,4.61,7.58,.971,-.058,.009),
(234.95,8.52,5.96,12.04,1.41,1.38,-7.61,.978,-.047,.027),
(235.64,9.58,6.36,11.71,.50,1.33,-7.83,.927,-.021,.032),
(236.66,12.2,6.5,12.6,.9,1.45,-7.6,.86,-.010,.018),
(238.6,17.0,5.3,10.6,1.6,1.60,-7.4,.82,-.016,.012),
(240.6,18.6,4.8,6.2,2.2,1.50,-7.2,.80,-.010,.011),
(242.6,15.4,6.6,2.9,2.3,1.15,-7.0,.79,.010,.011),
(244.3,9.4,8.5,1.2,2.3,1.0,-6.9,.80,.000,.011),
(245.33,5.7,8.2,-.6,2.36,1.35,-6.88,.80,-.05,.010),
(245.86,4.6,7.5,-1.3,2.38,1.75,-6.85,.77,-.09,.009),
(246.5,3.71,6.36,-1.77,2.44,2.14,-6.7,.726,-.117,.0075),
(247.3,2.93,3.24,-4.67,2.47,1.98,-6.46,.57,-.037,.004),
(247.86,2.67,2.24,-5.15,2.49,1.53,-5.87,.364,.045,.0012),
(248.,2.61,2.14,-5.25,2.53,1.275,-5.836,.349,.071,.0012))

# Moored continuation of the same rows (3d's river convention).
@lru_cache(None)
def moored():
    # Keep absolutely every wet or already airborne seed. Do not replay
    # a departure that never happens: keep most future launches on the trees
    # and cancel only impulses of the outbound hull, never its old wake.
    a = floats.seeds().copy()
    hold = (a[:,7]>206.5) & (a[:,15]>(.16 if E.PETALS=='half' else .32))
    a[hold,2] += 32.
    a[hold,7] += 32.
    a[a[:,8]>=206.5,8] = 500.
    a[a[:,10]>=206.5,10] = 500.
    a.setflags(write=False)
    return a


def river(s,cm,VP,eye,t,q):
    if not hasattr(s,'ed_river'):
        vs = Path(floats.__file__).with_name('floats.glsl').read_text(encoding='utf8')
        pr = s.c.program(vertex_shader=vs,fragment_shader=E.PETF)
        a = moored()
        buf = s.c.buffer(a.tobytes())
        va = s.c.vertex_array(pr,[(buf,'4f 4f 4f 4f/i','rest','source','eventData','pigment')])
        s.ed_river = pr,va,len(a)
    pr,va,count = s.ed_river
    s.put(pr,**cm,SM=3,sceneTime=float(q['ed_time']))
    va.render(kit.mg.TRIANGLE_STRIP,vertices=4,instances=count)


def on_deck(s,t):
    # The preceding inscription faces away from both sets of marks.
    # The gallery shot opens with both people fixed on deck.
    hull,lamp,light=E.boat_pose(t,DOCK,berth=True)
    things=[(v,m,(lamp if m==52 else hull)@M,*extra)
            for v,m,M,*extra in G.boat(s,DOCK,0.,t)]
    papers=E.umbrellas(t,DOCK,I4)
    for i,(who,feet,yaw,grip) in enumerate((
            ('he',V3(2.18,.225,-6.48),.94,V3(.23,1.28,.20)),
            ('she',V3(3.49,.225,-7.01),1.85,V3(.24,.98,-.08)))):
        things.extend((v,m,hull@M,*extra) for v,m,M,*extra in tiny(s,who,feet,yaw,t))
        M=papers[i]['M']
        M[:3,3]=feet+grip+M[:3,1]*1.08+V3(0.,.004*sin(1.95*t+i),0.)
        papers[i]['M']=hull@M
    return things,papers,light


def s17(s,t):
    close=t<233.875
    d=lens(CAM17 if close else CAM17B,t)
    clock=E.P15+(t-232.)
    if close:
        q=E.departure(s,clock,d,subs(),berth=True)
        q['ed_time']=clock
        q['draw']=[river if f is floats.draw else f for f in q['draw']]
        q['expo']=lerp(q['expo'],1.,sm(232.,233.25,t))*(1.-.532*sm(233.43,233.79,t))
        return q
    q=base(s,False,t)
    # The same silk lantern on the gallery, seen from its water side.
    off=V3(6.23,4.818,9.933)-G.lamp_at(DOCK,0.)
    for item in G.boat(s,DOCK,0.,t):
        v,m,M,on=item[:4]
        if m==52:
            q['things'].append((v,m,place(off)@M,False,dict(burn=1.)))
    def hook():
        return [(tube([(6.23,5.,9.933),(6.23,5.44,9.933),(6.23,9.5,9.933)],.007,7),9),
                (tube([(6.23,4.64,9.933),(6.23,4.41,9.933)],[.009,.033],9),9)],[]
    q['things']+=batch(s,'silk',hook)[0]
    branch(s,q)
    q.update(d)
    people,papers,light=on_deck(s,clock)
    q['things']+=people
    q.update(umbs=papers,ed_time=clock)
    u=papers[0]
    q['expo']=1.-.532*sm(233.43,233.79,t)*(1.-sm(233.97,234.41,t))
    if t<234.95:
        f=V3(6.23,4.818,9.933)
        front=q['eye']-f
        q['focus']=lerp(f+nz(front)*.15,q['at'],sm(234.1,234.73,t))
    if t>246.:
        q['focus']=lerp(q['at'],u['M'][:3,3],.14*(1.-sm(247.,247.75,t)))
    q.update(sub=subs())
    q['draw']+=[mist(),river]
    trace(s,q,t)
    water(q,clock,DOCK,fan=0.,yaw=floats.yaw(clock))
    q['_surf']['lamp']=tuple(light[[0,2]])
    q['draw'].append(skin)
    return q


import ep_d, ep_f
SHOTS = [(219.,s16), *ep_f.SHOTS, (232.,ep_d.s17),(ep_d.CUT,ep_d.s17),(248.,s18),(258.5,s19)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
