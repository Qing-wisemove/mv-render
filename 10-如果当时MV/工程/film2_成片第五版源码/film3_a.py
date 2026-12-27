"""《如果当时》01–03. The water under the eaves, a shared umbrella, two petals."""
import os
import sys
import math
from math import sin, cos, pi, atan2, tan, exp
from functools import lru_cache
import numpy as np
import kit
from pathlib import Path
kit.EXTRA.append('mat_a.glsl')
from kit import (mg, V3, nz, rot, lerp, sm, grid, tube, box, beam, lathe, I4,
                 place, axis_umb, key, look2, persp, run, PAL, mixpal, trees)
import sets as G
import gong

CUT2, CUT3, END = 317/24, 617/24, 919/24
UP = V3(0, 1, 0)


def pal(season, **changes):
    p = dict(PAL[season])
    p.update({k: np.array(v, float) if isinstance(v, tuple) else v for k, v in changes.items()})
    return p


ICE = pal('winter', skA=(.76,.82,.91), skB=(.32,.425,.58), fogK=.009,
          sun=(-.54,.28,-.81), glow=(.84,.65,.49), fr=.32,
          sunE=(2.4,2.34,2.21), skyE=(1.38,1.55,1.78), sprd=.066)
PINK = pal('spring', skA=(.89,.82,.784), skB=(.39,.55,.66), upC=(.77,.765,.78),
           dnC=(.16,.18,.19), m1=(.24,.34,.396), m2=(.49,.565,.62), fogK=.0056,
           sun=(.35,.24,-.91), sunE=(4.2,3.01,2.0), glow=(1.08,.76,.51),
           skyE=(1.16,1.17,1.31), sprd=.047, expo=.90, fogM=.65)


def scalar(t, *k):
    return float(key(t, *k)[0])


def part(v, p, k=1., ry=0., rx=0., rz=0.):
    M = rot(rx,ry,rz)
    return np.column_stack([(v[:,:3]*k)@M.T+p, (v[:,3:]/k)@M.T])


def merge(layers):
    batches = {}
    for v, m in layers:
        batches.setdefault(m, []).append(v)
    return [(np.concatenate(b), m) for m,b in batches.items()]


def layer(s, q, name, make, shadow=True):
    m, i = s.set('a.'+name, make)
    q['things'].extend((v,mat,I4,shadow) for v,mat in m)
    q['inst'].extend(i)


def shot(pal_, eye, at, fov, **kw):
    return dict(pal=pal_, eye=eye, at=at, fov=fov, things=[], inst=[], umbs=[], draw=[], **kw)


# Kit versions in circulation have a catch-all for clothing from 40 upwards.
# Use a separate program for the optical surfaces, with the same lights and depth.
def special(s, name, make, mat, M=I4, tex=None, stretch=0., wet=1.):
    if not hasattr(s, 'a_program'):
        with open(os.path.join(os.path.dirname(__file__), 'mat_a.glsl'), encoding='utf8') as f:
            src = f.read()
        fs = kit.FS.replace(' else if(mat==11){', src+' else if(mat==11){', 1)
        # The cut between 02 and 03 is in a small shaft of unbroken light.
        fs = fs.replace('float V=shade(w,g0,.010);', '''
        float sunlit=mat==64?smoothstep(23.5,25.45,T)*(1.-smoothstep(25.98,26.86,T)):0.;
        float V=mix(shade(w,g0,.010),1.,sunlit);''')
        fs = fs.replace('c+=tr*Le*max(-dot(g0,Ls),0.)*Vb*',
                        'c+=tr*Le*max(-dot(g0,Ls),0.)*mix(Vb,1.,sunlit)*')
        vs = kit.VS.replace('L=mat>=40?r:p;', 'L=p;')
        vs = vs.replace('void main(){', 'uniform float stretch; void main(){')
        vs = vs.replace('q=(M*vec4(q,1)).xyz;', '''
        if(mat==60 && stretch>0.){
            float u=smoothstep(.32,1.,q.y);
            q.xz*=1.-min(stretch*.80,.90)*u;
            q.y+=u*stretch;
            L=q;
            float x=6.*clamp((p.y-.32)/.68,0.,1.)*(1.-clamp((p.y-.32)/.68,0.,1.))/.68;
            float m1=min(stretch*.80,.90);
            m=normalize(vec3(p.x,(p.y*(1.-m1*u)+m1*x*(1.-p.y*p.y))/(1.+x*stretch),p.z));
        }
        q=(M*vec4(q,1)).xyz;''').replace('m=mat3(M)*n;', 'm=normalize(transpose(inverse(mat3(M)))*m);')
        s.a_program = s.c.program(vertex_shader=vs,fragment_shader=fs)
        s.a_geom = {}
    p = s.a_program
    if name not in s.a_geom:
        b = s.c.buffer(make().astype('f4').tobytes())
        s.a_geom[name] = s.c.vertex_array(p, [(b,'3f 3f','p','n')])
    vao = s.a_geom[name]

    def draw(s, cm, VP, eye, t, q):
        if tex is not None:
            tex.use(4)
        elif mat==60:
            # Refract the freshly rendered pavilion in the thin splash sheet.
            if eye[1]>0.:
                s.rf[0].filter=mg.LINEAR,mg.LINEAR
                s.rf[0].use(4)
            else:
                s.white.use(4)
        s.put(p, **cm, M=M.T, mat=mat, stretch=float(stretch), wet=float(wet),
              nU=0, clp=(0.,0.,0.,1.), TX=4, SM=3, CV=6)
        vao.render()
    return draw


def sphere(rings=97,sides=129):
    a = grid(lambda u,v: np.stack([np.sin(pi*u)*np.cos(2*pi*v),-np.cos(pi*u),
                                   np.sin(pi*u)*np.sin(2*pi*v)],-1), rings,sides)
    a[:,3:] = a[:,:3]
    return a


# Pavilion. The four flared hips run all the way out to the finials.
@lru_cache(None)
def pavilion():
    w, frost, tile, granite = [], [], [], []
    for x in (-1.68,1.68):
        for z in (-1.68,1.68):
            w.append(tube([(x,0,z),(x,3.42,z)],.119,16))
            granite.append(tube([(x,0,z),(x,.14,z),(x,.25,z)],[.21,.225,.13],12))
    for j in range(4):
        R = rot(0,j*pi/2,0)
        def rail(a,b,width,height):
            w.append(beam(R@a,R@b,width,height))
        for y, width, height in ((3.15,.19,.26),(2.8,.10,.08),(3.4,.30,.08),
                                 (.91,.095,.08),(.70,.08,.08),(.27,.09,.065),(.18,.10,.05)):
            rail((-1.73,y,1.68),(1.73,y,1.68),width,height)
        for i,x in enumerate(np.linspace(-1.45,1.45,23)):
            rail((x,.28,1.68),(x,.90 if i%3==0 else .7,1.68),.029,.03)
            rail((x,2.79,1.68),(x,3.,1.68),.033,.033)
        for k in (-1,1):
            rail((1.77*k,3.2,1.68),(1.11*k,2.5,1.68),.08,.07)
            rail((1.12*k,2.5,1.68),(1.68*k,2.5,1.68),.08,.06)
            for i in range(4):
                x = (1.74+.18*i)*k
                rail((x-.25*k,3.06+.09*i,1.68),(x+.25*k,3.06+.09*i,1.68),.23,.084)
        def eave(u,v):
            x=2*u-1
            f=1.-v
            a=2.78*f
            return np.stack([x*a,3.33+2.47*v**2.15+.66*x**4*f**2,a],-1)@R.T
        tile.append(grid(eave,53,23))
        frost.append(grid(lambda u,v: eave(u,v)+[0,.063,0],55,24))
        for i,u in enumerate(np.linspace(0,1,37)):
            t=np.linspace(0,1,22)
            p=eave(u+0*t,t)
            if i==36:
                p=np.vstack([p[0]+R@[.16,.29,.16],p[0]+R@[.09,.09,.09],p])
                tile.append(tube(p+[0,.078,0],.098,10))
                frost.append(tube(p+[0,.15,0],.068,8))
            else:
                tile.append(tube(p+[0,.012,0],.053,7))
                frost.append(tube(p+[0,.066,0],.049,6))
            rail(R.T@p[0]-[0,.083,0],R.T@p[3]-[0,.083,0],.078,.092)
        u=np.linspace(0,1,49)
        p=eave(u,0*u)
        w.extend([tube(p-[0,y,0],r,8) for y,r in ((.064,.07),(.145,.047))])
    tile.append(lathe([(.25,5.52),(.18,5.82),(.245,5.98),(.12,6.12),(.05,6.2),(0,6.52)],k=14))
    granite.append(box((0,-.19,0),(4.75,.38,4.75)))
    return tuple(map(np.concatenate,(w,tile,granite,frost)))


def hall(pos, k=1., turn=.42, ice=False):
    return [(part(v,pos,k,turn),m) for v,m in zip(pavilion(),(9,36,3,26) if ice else (9,36,3))]


# The meeting place is the pavilion at the end of the water (zhen.py). What lies round it is the same town as in every other shot, seen from there.
def town(s,q,t,pavilion,lights,name):
    import zhen
    off=np.array(pavilion,float)-zhen.TING
    off[1]=0.
    layer(s,q,'town'+name,lambda:zhen.north(off),False)
    W,L=zhen.willows(s,'spring',off,[w for w in zhen.WILLOWS if w[1]<0],'n')
    if name=='2':
        A,B=zhen.willows(s,'spring',None,[(-14.3,-9.7,1.40,41,.225),(3.9,-14.2,1.15,43,.225)],'t')          # one at the end of the terrace, one behind the two
        W,L=W+A,L+B
    q['things']+=W
    q['inst']+=L
    q['things']+=[(v,m,place(off)@M,on,*o) for v,m,M,on,*o in gong.far(s,'spring',t,lights,(2,))]


def garden(ice=True):
    m=hall((1.5,.54,-14.2),1.18,.49,ice)
    m.append((box((0,.085,-17.1),(46,.78,12.)),3))
    if not ice:
        import zhen
        bank,_=zhen.low(-23.,23.,-11.1,.475,113,steps=(-1.,))
        m.extend((v[:,:6],3) for _,v in bank)
    if ice:
        m.append((G.lumpy(-22.,22.,-22.,-11.,.475,.12,19,.20),26))
    wood, cap, flow = G.grove([(-4,.47,-12.2,1.54,5,.95),(6.3,.47,-11.64,1.32,8,.1)])
    m.append((wood,22))
    if ice:
        m.append((cap,26))
    return merge(m), [] if ice else [(trees.flower_far(),flow,21)]


def winter_image(s):
    """A lens needs a much wider field than the film gate. Integrate the garden once."""
    if hasattr(s,'a_winter'):
        return s.a_winter
    eye, at=V3(0,1.88,0),V3(-.6,3.08,-12.6)
    q=shot(ICE,eye,at,1.25,sc=(0,2.,-9.),sr=10.)
    layer(s,q,'miniature',garden)
    # Only the top of the paper enters this optical insert. The foreground is out of gate.
    q['umbs']=[axis_umb((-1.02,2.12,-5.12),(-.16,1.,.20),.5)]
    q['things']+=gong.tiny(s,'he',(-1.16,.055,-5.34),.35,.42)
    q['things']+=gong.far(s,'winter',.42,.9)
    q['things']+=gong.boat(s,(-4.9,.02,-7.4),.32,.42,lamp=1.3)
    layer(s,q,'ice',lambda:([(G.lumpy(-34.,34.,-13.5,-1.,-.02,.10,31,.16),26)],[]))
    c=s.c
    W,H=3120,1980
    tx=c.texture((W,H),4,dtype='f2')
    dep=c.depth_renderbuffer((W,H))
    fb=c.framebuffer([tx],dep)
    im=c.texture((W,H),4,dtype='f2')
    dst=c.framebuffer([im])
    dst.use()
    dst.clear(0,0,0,0)
    count=20
    for i,(light,energy) in enumerate(kit.rays(count,ICE)):
        lens=persp(q['fov'],W/H,.03,140.)
        lens[0,2]+=(kit.hal(i+1,2)-.5)*2./W
        lens[1,2]+=(kit.hal(i+1,3)-.5)*2./H
        vp=lens@look2(eye,at,UP)
        lv=s.cast(0,q,light,0.)
        s.world((tx,fb),vp,eye,.42,q,ICE,light,energy,lv,0)
        c.enable_only(mg.BLEND)
        c.blend_func=mg.ONE,mg.ONE
        dst.use()
        tx.use(0)
        s.put(s.pcp,S=0,k=1./count,on=0.,mist=0.,SM=3,DZ=13)
        s.vq['pcp'].render(vertices=3)
    dst.release()
    fb.release()
    tx.release()
    dep.release()
    im.repeat_x=im.repeat_y=False
    im.build_mipmaps()
    im.filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
    s.a_winter=im
    return im


EAVE=3.075
def tile_end():
    """A row of eave tiles: pointed drip tiles with a carved face between round
    end tiles, each on its own roll. The drop hangs from the tip of the middle one."""
    B=[]
    def ogee(v):              # half width from the tip (0) to the shoulder (1)
        return .0030+.0690*np.sin(.5*pi*np.clip(v,0,1)**.84)**.74*(1-.05*np.sin(pi*2*v))
    def plate(cx,y0,k=1.):
        H=.082*k
        def face(z,flip):
            def f(u,v):
                a=2*(1-u if flip else u)-1
                d=1-np.abs(a)**6
                rim=.0020*np.exp(-((np.abs(a)-.90)/.055)**2)+.0020*np.exp(-((v-.03)/.05)**2)
                return np.stack([cx+ogee(v)*k*a,y0+H*v,z+(rim if not flip else 0)*1.+.0026*np.sqrt(np.clip(d,0,1))*(0 if flip else 1)],-1)
            return f
        B.append(grid(face(.0,False),90,70)); B.append(grid(face(-.0095,True),40,30))
        v=np.linspace(0,1,60)
        for s_ in (-1,1): B.append(tube(np.stack([cx+s_*ogee(v)*k,y0+H*v,0*v-.0042],1),.0052*k,12))
        q=np.linspace(-1,1,40)          # the concave roll that runs back up the roof
        def roll(u,v):
            a=2*u-1
            return np.stack([cx+.073*k*a,y0+H+.004+.030*np.abs(a)**1.7*k+.30*v,-.004-.62*v],-1)
        B.append(grid(roll,40,12))
        B.append(tube(np.stack([cx+.073*k*q,y0+H+.004+.030*np.abs(q)**1.7*k,0*q-.002],1),.0050,10))
    def disc(cx,y0):
        R=.043
        def f(u,v):
            r=np.clip(v,1e-4,1)*R
            h=.0032*np.exp(-((v-.88)/.07)**2)+.0024*np.exp(-((v-.30)/.12)**2)+.0012*np.cos(2*pi*u*8)*np.exp(-((v-.60)/.14)**2)
            return np.stack([cx+r*np.sin(2*pi*u),y0+r*np.cos(2*pi*u),.012+h],-1)
        B.append(grid(f,97,40))
        def body(u,v): return np.stack([cx+R*np.sin(2*pi*u),y0+R*np.cos(2*pi*u)+.30*v,.013-.62*v],-1)
        B.append(grid(body,65,10)); 
        a=np.linspace(0,2*pi,65); B.append(tube(np.stack([cx+R*np.sin(a),y0+R*np.cos(a),0*a+.012],1),.0040,9))
    for i in range(-6,7):
        plate(i*.158,EAVE+(.0015*((i*37)%5-2) if i else 0.))
        disc((i+.5)*.158,EAVE+.133+.001*((i*13)%3))
    V=np.concatenate(B)
    V[:,:3]=(V[:,:3]-[0,EAVE,0])*.5+[0,EAVE,0]
    return V


def rime():
    """Snow along the top of the rolls, thinning towards the lip."""
    B=[]
    r=np.random.default_rng(12)
    for i in range(-6,7):
        for cx,y0,R in ((i*.158,EAVE+.118,.050),((i+.5)*.158,EAVE+.178,.040)):
            p=r.uniform(0,6.28,6)
            def crust(u,v,cx=cx,y0=y0,R=R,p=p):
                a=(u-.5)*pi*.96
                t=np.clip(v*4.2,0,1)
                edge=.014*np.sin(9*u+p[0])+.009*np.sin(23*u+p[1])+.004*np.sin(61*u+p[2])
                h=(.013+.005*np.sin(7*u+p[3])+.003*np.sin(31*v+p[4]))*np.sqrt(np.clip(1-(1-t)**2,0,1))*np.cos(a)**.35
                y=y0-R*(1-np.cos(a))*.9+h+.30*v
                return np.stack([cx+(R+h*.5)*np.sin(a),y,-.012+edge*(1-v)-.60*v],-1)
            B.append(grid(crust,60,60))
    V=np.concatenate(B)
    V[:,:3]=(V[:,:3]-[0,EAVE,0])*.5+[0,EAVE,0]
    return V


# A drop as it really hangs: the pendant-drop equation, from the apex up to the
# lip it clings to, and light traced in through one face and out through the other.
@lru_cache(4096)
def hanging(beta,cling,n=64):
    x=z=phi=0.
    ds=.012
    P=[(0.,0.)]
    past=False
    for i in range(900):
        k=2-beta*z-(sin(phi)/x if x>1e-6 else 1.)
        phi+=k*ds
        x+=cos(phi)*ds
        z+=sin(phi)*ds
        past=past or phi>pi/2
        P.append((x,z))
        if past and (x<=cling or phi<pi/2): break
    P=np.array(P)
    a=np.r_[0.,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    q=np.linspace(0,a[-1],n)
    R,Z=np.interp(q,a,P[:,0]),np.interp(q,a,P[:,1])
    k=np.clip((q/a[-1]-.80)/.20,0,1)
    return np.stack([R*(1-.36*k**1.5)+.30*k**6,Z+.42*k**2],1)

DROP_VS="""#version 430
in vec3 p;uniform vec2 prof[64];uniform mat4 VP;uniform vec3 C;uniform float r;uniform float T,shake;
out vec3 w,N,L;
vec2 at(float u){float k=clamp(u,0.,1.)*62.999;int i=int(k);return mix(prof[i],prof[i+1],k-float(i));}
void main(){
    vec2 a=at(p.x),b=at(p.x+.012),c=at(p.x-.012);
    vec2 t=normalize(b-c+vec2(1e-6,0.));
    float sh=1.+shake*.010*sin(2.*atan(p.z,p.y)+T*9.)*sin(3.14159*p.x);
    L=vec3(a.x*p.y*sh,a.y,a.x*p.z*sh);
    N=normalize(vec3(t.y*p.y,-t.x,t.y*p.z));
    if(p.x<.004)N=vec3(0,-1,0);
    w=C+L*r;gl_Position=VP*vec4(w,1.);gl_ClipDistance[0]=1.;
}"""
DROP_FS="""#version 430
in vec3 w,N,L;out vec4 o;uniform vec3 eye;uniform float T,edge;uniform sampler2D TX;uniform vec3 iF,iR,iU;
"""+kit.NZ2+"""
// What stands round the eave, for a ray that leaves the drop in direction d.
vec3 around(vec3 d,float lod){
    float f=dot(d,iF);
    vec3 far_=sky(normalize(vec3(d.x,abs(d.y),d.z)));
    vec3 lake=mix(vec3(.50,.55,.62),vec3(.30,.35,.42),smoothstep(-.05,-.75,d.y));
    vec3 c=d.y>0.?far_*mix(1.,.80,smoothstep(.2,.7,d.y)):mix(far_,lake,smoothstep(0.,-.10,d.y));
    float line=exp(-pow((d.y-.035-.02*fbm(d.xz*4.))*24.,2.));       // far shore all the way round
    c*=1.-.42*line;
    c*=1.-.80*smoothstep(.62,.86,d.y+.10*d.z);                       // the tile the drop hangs from
    if(f>.05){
        vec2 q=vec2(dot(d,iR)/1.5758,dot(d,iU))/(f*.72166)*.5+.5;
        vec2 e=min(q,1.-q);
        float k=smoothstep(.0,.10,min(e.x,e.y));
        if(k>0.)c=mix(c,textureLod(TX,q,lod).rgb,k);
    }
    return c;
}
vec3 through(vec3 I,vec3 n,float ior){
    vec3 a=refract(I,n,1./ior);
    vec3 P=L-vec3(0.,1.,0.);                    // the belly is a ball of radius one
    float b=dot(P,a),h=b*b-dot(P,P)+1.;
    if(h<0.)return a;
    vec3 Q=P+a*(-b+sqrt(h));
    vec3 m=normalize(Q);
    // the neck is narrower than the ball: soften the second face there
    m=normalize(mix(m,vec3(m.x,0.,m.z),smoothstep(1.7,2.6,L.y)*.8));
    vec3 e=refract(a,-m,ior);
    return dot(e,e)<.5?reflect(a,-m):e;
}
void main(){
    vec3 n=normalize(N),v=normalize(eye-w);
    if(dot(n,v)<0.)n=normalize(n-v*dot(n,v)*1.02);
    {float a0=vn(L.xz*9.+L.y*7.+T*.25)-.5,b0=vn(L.zy*11.-T*.2)-.5;n=normalize(n+.018*vec3(a0,b0,-a0));}
    vec3 I=-v;
    float mu=clamp(dot(n,v),0.,1.);
    float lod=1.2+4.5*pow(1.-mu,2.);
    vec3 c=vec3(around(through(I,n,1.3315),lod).r,around(through(I,n,1.3335),lod).g,around(through(I,n,1.3375),lod).b);
    float F=.0204+.9796*pow(1.-mu,5.);
    vec3 R=reflect(I,n);
    vec3 mir=around(R,5.);
    // light has a longer way through the rim, and part of it leaves sideways
    c*=mix(.30,1.,smoothstep(.0,.44,mu));
    vec3 inner=reflect(refract(I,n,1./1.3335),-normalize(vec3(L.x,(L.y-1.)*1.,L.z)+1e-4));
    c+=.055*around(normalize(vec3(-inner.x,inner.y,-inner.z)),5.)*(1.-F);           // light thrown back once inside
    c*=1.-.42*exp(-pow((mu-.16)*13.,2.));                                          // the dark line just inside the limb
    c+=vec3(.80,.88,1.)*.34*exp(-pow((mu-.055)*30.,2.));
    for(int i=0;i<6;i++){                                                          // air caught in the water
        float k=float(i);vec2 p=L.xy-vec2(.52*sin(k*2.4+.6),.62+.24*k+.04*sin(T*.6+k));
        float R0=.012+.012*hs(vec2(k,4.)),d=length(p)/R0;
        c=mix(c,c*(.55+.45*d*d)+.9*pow(max(1.-length(p/R0-vec2(-.35,.4)),0.),3.),(1.-smoothstep(.85,1.,d))*.75);
    }
    c=mix(c,mir,F);
    c+=vec3(1.,.96,.90)*(3.2*pow(max(dot(R,normalize(sun)),0.),900.)+.16*pow(max(dot(R,normalize(sun)),0.),40.));
    // the bright spot the drop gathers low on the far side
    vec3 g=normalize(vec3(-sun.x,-abs(sun.y)-.55,-sun.z)*1.);
    c+=vec3(.95,.98,1.)*.30*pow(max(dot(n,g),0.),14.)*(1.-F);
    o=vec4(c,1.);
}"""
def pendant(s,rows,centre,r,tex,shake=1.):
    def draw(s,cm,VP,eye,t,q):
        if not hasattr(s,'a_drop'):
            pr=s.c.program(vertex_shader=DROP_VS,fragment_shader=DROP_FS)
            V=grid(lambda u,v:np.stack([u,np.cos(2*pi*v),np.sin(2*pi*v)],-1),150,161)[:,:3]
            s.a_drop=pr,s.c.vertex_array(pr,[(s.c.buffer(V.astype('f4').tobytes()),'3f','p')])
        pr,va=s.a_drop
        F_=nz(V3(-.6,1.20,-12.6))
        R_=nz(np.cross(F_,UP))
        tex.use(4)
        pr['prof'].write(np.asarray(rows,'f4').tobytes())
        s.put(pr,**cm,C=tuple(map(float,centre)),r=float(r),TX=4,shake=float(shake),
              iF=tuple(F_),iR=tuple(R_),iU=tuple(np.cross(R_,F_)))
        va.render()
    return draw

RELEASE=9.62
def drop_at(t):
    """rows of the profile, height of its apex, size; what stays on the lip"""
    grow=sm(0.,RELEASE-.35,t)
    r=.0058+.0009*grow
    beta=round(.150+.185*grow+.004*sin(t*3.1),4)
    rows=hanging(beta,.50).copy()
    pull=sm(RELEASE-.62,RELEASE,t)
    if pull>0:
        # the neck gives way: longer, then thinner, then nothing
        z=rows[:,1]
        top=z[-1]
        k=np.clip((z-1.55)/(top-1.55),0,1)
        rows[:,1]=z+pull**2*1.15*k**1.6
        rows[:,0]*=1-.965*pull**1.5*np.exp(-((k-.50)/.27)**2)
    apex=EAVE-rows[-1,1]*r
    return rows,apex,r

def macro(s,t):
    release=RELEASE
    grow=sm(0.,release,t)
    dt=max(t-release,0.)
    rows,apex,r=drop_at(min(t,release))
    rest=None
    if t>=release:
        cut=int(np.argmin(rows[34:58,0]))+34
        # the cap left on the lip draws back up; the drop rounds itself, ringing
        cap=rows[cut:].copy()
        cap[:,1]=rows[-1,1]-(rows[-1,1]-cap[:,1])*(.18+.82*exp(-dt*26.))
        cap[:,0]*=1.
        q=np.linspace(0,1,64)
        rest=np.stack([np.interp(q,np.linspace(0,1,len(cap)),cap[:,0]),np.interp(q,np.linspace(0,1,len(cap)),cap[:,1])],1)
        rest[0,0]=0.
        th=q*pi
        ring=.20*exp(-dt*5.)*cos(dt*46.)
        ball=np.stack([np.sin(th)*(1-.5*ring),1-np.cos(th)*(1+ring)],1)*1.06
        old=rows[:cut+1]
        old=np.stack([np.interp(q,np.linspace(0,1,cut+1),old[:,0]),np.interp(q,np.linspace(0,1,cut+1),old[:,1])],1)
        old[-1,0]=0.
        rows=lerp(ball,old,exp(-dt*38.))
        rows[-1,0]=0.
    pos=V3(.00088*sin(t*1.43)*grow+.029*dt,apex+r,.0006*cos(2.4*t))
    u=dt/(10.5-release)
    # Speed ramp into high-speed photography in the last few centimetres.
    y0=pos[1]
    pos[1]-=(y0-.030)*(u*u+1.75*u**6*(1.-u))
    near=lerp(.62,1.,sm(9.15,10.35,t))
    D=scalar(t,(-1,.064),(0,.073),(1.65,.089),(4.35,.16),(6.9,.24),(8.7,.288),
             (9.48,.316),(9.86,.41),(10.25,.56),(10.6,.80))*near
    h=scalar(t,(0,.142),(1.8,.182),(4.2,.247),(7.8,.335),(9.58,.337),(10.24,.52),(10.6,.69))
    yaw=-.28+.044*t
    face=V3(sin(yaw),0,cos(yaw))
    right=V3(cos(yaw),0,-sin(yaw))
    offset=scalar(t,(0,-.032),(2.1,-.11),(6.35,-.291),(8.85,-.315),(9.68,-.23),(10.6,.04))
    y=scalar(t,(0,-.012),(1.7,.0),(4.8,.073),(6.75,.067),(9.44,.032),(10.6,0.))
    at=pos+(offset*right+y*UP)*D*h
    eye=at+D*face+UP*D*scalar(t,(0,-.042),(6.,-.098),(9.5,-.072),(10.25,.18),(10.58,.492))
    q=shot(ICE,eye,at,h,focus=pos+face*r*.55,ap=(.00016+.00046*grow)*near,
           roll=.064*sin(t*.52+.33),sr=.29,sc=(0,EAVE,0),snow=.48,wind=(.28,-.59,0.))
    if t<10.19:
        q['draw'].extend((special(s,'tile',tile_end,61),special(s,'ice',rime,62)))
        if rest is not None:
            q['draw'].append(pendant(s,rest,(0.,EAVE-rest[-1,1]*r,.0006*cos(2.4*t)),r,winter_image(s),0.))
    if t<10.5:
        q['draw'].append(pendant(s,rows,pos-[0,r,0],r,winter_image(s)))
    q['drop']=pos
    q['sub']=credits(s) if 6.1<t<10.47 else []
    if t<10.28:
        q['draw'].append(flurries)
        layer(s,q,'twig',twigs,False)
    return q


def credits(s):
    # The kit resolves one sub texture per frame. Keep both original timing channels
    # on that one plate, so the last stroke of the title stays while the name appears.
    tag='a.title'
    if tag not in s.txt_:
        a, ta, _, _=s.text(6.3)
        b, tb, _, _=s.text(8.6)
        def read(tx):
            return np.frombuffer(tx.read(),np.float16).reshape(tx.height,tx.width,2)
        plate=np.zeros((a.height,a.width+128,2),np.float16)
        plate[:,128:]=read(a)
        name=kit.cv2.resize(read(b).astype('f4'), (94,189), interpolation=kit.cv2.INTER_AREA)
        name[:,:,1]+=(tb-ta)/12
        plate[14:203,:94]=name
        tx=s.c.texture((plate.shape[1],plate.shape[0]),2,plate.tobytes(),dtype='f2')
        tx.repeat_x=tx.repeat_y=False
        tx.build_mipmaps()
        tx.filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
        s.txt_[tag]=(tx,ta,9.94,tx.width/tx.height)
    return [dict(a=tag,x=.114,y=.234,h=.555,bed=.14,tone='winter')]


def twigs():
    wood, snow, _ = G.grove([(1.81,.89,-4.1,1.13,8,1.2)])
    return [(wood,22),(snow,26)],[]


def flurries(s,cm,VP,eye,t,q):
    if eye[1]<0.:
        return
    if not hasattr(s,'a_flakes'):
        vs="""#version 430
        uniform float T,amount;
        uniform mat4 VP;
        in vec4 origin;
        out vec2 uv;out float power;
        void main(){
            vec4 a=origin;
            float time=T*(.23+.14*a.w);
            vec3 P=vec3(a.x+.09*sin(a.z+time*2.)+time*.47,mod(a.y-time,4.),a.z);
            vec4 p=VP*vec4(P,1.);
            float focus=smoothstep(.5,2.,-a.z);
            float r=(.003+.0038*a.w*a.w)*mix(1.6,4.9,focus);
            uv=2.*vec2(gl_VertexID&1,gl_VertexID>>1)-1.;
            p.xy+=uv*r;
            gl_Position=p;
            gl_ClipDistance[0]=1.;
            power=amount*(.20+.41*a.w*a.w)*smoothstep(.42,.82,p.w);
        }"""
        fs="""#version 430
        in vec2 uv;in float power;out vec4 o;
        void main(){
            float d=length(uv);
            float k=power*(.64*(1.-smoothstep(.46,1.,d))+.36*exp(-d*d*6.));
            o=vec4(vec3(1.94,2.05,2.24)*k,k);
        }"""
        p=s.c.program(vertex_shader=vs,fragment_shader=fs)
        b=s.c.buffer(np.random.default_rng(72).uniform((-5,0,-4,0),(4,4,-.2,1),(3800,4)).astype('f4').tobytes())
        s.a_flakes=p,s.c.vertex_array(p,[(b,'4f/i','origin')])
    p,va=s.a_flakes
    s.put(p,**cm,amount=sm(10.24,9.79,t))
    s.c.enable(mg.BLEND)
    s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.main[1].depth_mask=False
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=3800)
    s.main[1].depth_mask=True
    s.c.disable(mg.BLEND)


# The two reflections are separated by the sloping faces of one crest.
# Draw at the actual y=0 depth, from the same jittered projection as the mirror.
WATER_FS = """#version 430
in vec2 u;
out vec4 o;
uniform mat4 iVP,VP;
uniform sampler2D pool;
uniform vec3 eye;
uniform float T;
uniform int take;
uniform vec4 wake,pet;
""" + kit.NZ2 + kit.zhi.SOFT + """
float sq(float x){return x*x;}
float gauss(float x){return exp(-x*x);}
vec2 flow(vec2 p){
    vec2 w=vec2(0.);
    float a=.008, k=3.8;
    for(int i=0;i<7;i++){
        float t=2.39996*float(i)+.41;
        vec2 v=vec2(cos(t),sin(t));
        w+=a*v*cos(dot(v,p)*k+sqrt(k*9.8)*T*.68+float(i));
        a*=.78;
        k*=1.73;
    }
    return w;
}
vec2 rings(vec2 p,float f,float period){
    vec2 g=floor(p*f);
    vec2 z=vec2(0.);
    for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){
        vec2 b=g+vec2(i,j);
        float h=hs(b);
        float ph=T/period+h;
        vec2 d=p-(b+vec2(hs(b*3.+floor(ph)),hs(b.yx*7.1+floor(ph))))/f;
        float r=length(d);
        float t=fract(ph)*period;
        float x=r-t*.34;
        float a=sin(x*103.)*gauss(x*28.)*exp(-t*2.3)*(1.-smoothstep(.6,1.,r*f));
        z+=d/max(.003,r)*a;
    }
    return z;
}
""" + Path(__file__).with_name('wake.glsl').read_text(encoding='utf8') + """
void main(){
    // VP contains the aperture offset for this ray. A central ray here would
    // raise the water depth by up to one aperture radius over the floating petal.
    vec4 pin=iVP*vec4(0.,0.,1.,0.);
    vec3 origin=pin.xyz/pin.w;
    vec4 h=iVP*vec4(u*2.-1.,1.,1.);
    vec3 d=normalize(h.xyz/h.w-origin);
    if(d.y>=-.00018)discard;
    float t=-origin.y/d.y;
    if(t>82.)discard;
    vec3 p=origin+t*d;
    vec4 clip=VP*vec4(p,1.);
    gl_FragDepth=.5+.5*clip.z/clip.w;
    float lod=1./(1.+t*.095);
    vec2 a=p.xz;
    float gold=0.,foam=0.,bloom=1.,split=0.,edge=0.,shadow=0.;
    vec2 slope=flow(a)*(.25+.75*lod);
    float glass=.72;
    float seam=smoothstep(23.32,25.52,T)*(1.-smoothstep(25.83,26.98,T));
    float spec=1.;
    if(take==1){
        vec2 b=a-vec2(.025,0.);
        float r=length(b);
        float dt=max(T-10.5,0.);
        float front=dt*(.70+.32*dt);
        float x=r-front;
        float y=r-front*.84;
        float u1=smoothstep(0.,.046,dt)/(1.+dt*.66);
        float echo=sin(x*86.)*gauss(x/(.037+.072*dt))+.47*sin(110.*y)*gauss(y/(.05+.09*dt));
        slope*=.64;
        slope+=b/max(.002,r)*echo*u1*.29;
        gold=.47*u1*(gauss((x+.019)*127.)+.36*gauss(y*147.))*(.5+vn(b*79.));
        bloom=smoothstep(-.038,.038,-x)*smoothstep(0.,.07,dt);
        glass=.92;
    }else if(take==2){
        // Both boats translate along +x, with a fixed yaw at the waterline.
        vec2 h1=vec2(-14.+.66*(T-14.),-4.45),h2=vec2(8.1+1.17*(T-19.),6.62);
        h1.y-=clamp((a.x-h1.x)*tan(.07),-3.12*sin(.07),3.12*sin(.07));
        h2.y-=clamp((a.x-h2.x)*tan(.19),-3.12*sin(.19),3.12*sin(.19));
        slope+=scull(a,h1,.66,T,0,.45,fwidth(a))+scull(a,h2,1.17,T,0,.45,fwidth(a));
        slope+=1e-9*(wake.xy+wake.zw);
        slope+=.092*rings(a,1.68,1.74)*lod;
        glass=.73;
    }else{
        slope+=.0018*flow(a*33.)+.023*rings(a,2.65,2.3);
        float dist=min(length(a-pet.xy),length(a-pet.zw));
        float rim=dist-.016;
        float fine=fbm(a*38.+vec2(.21,.42)*T);
        slope+=vec2(.002,.004)*sin(a.x*250.+a.y*185.+fine*9.+T*5.);
        slope+=.005*vec2(cos(371.*a.x+T*3.6),sin(a.y*286.+T*2.8))*fine;
        slope+=.009*normalize(a-(length(a-pet.xy)<length(a-pet.zw)?pet.xy:pet.zw)+1e-6)
              *gauss(rim*124.)*sin(330.*rim+T*1.65);
        float reach=length(a-vec2(0.,4.55));
        float age=T-27.98;
        float splash=length(a-vec2(.0,4.665))-.165*age;
        float surge=gauss(78.*splash)*sin(splash*314.)*smoothstep(.0,.2,age)*(1.-smoothstep(.3,1.8,age));
        slope+=.022*normalize(a-vec2(0.,4.665)+1e-6)*surge;
        float turn=gauss((T-32.31)*5.35);
        vec2 swirl=a-pet.zw;
        float tide=length(swirl)-.016-.024*abs(T-32.31);
        slope+=turn*.032*normalize(swirl+1e-6)*gauss(tide*94.)*sin(tide*251.);
        shadow=.78*gauss(dist*53.)+.22*gauss(reach*7.4);
        glass=.67;
        spec=.30*(1.-smoothstep(.15,.65,reach))+.21;
    }
    slope=mix(slope,.36*flow(a*3.+T*.23),seam);
    vec3 N=normalize(vec3(-slope.x,1.,-slope.y));
    vec3 R=reflect(d,N);
    float run=take==2?clamp((p.z+8.5)/max(.14,-R.z),.3,30.):(take==1?9.:4.);
    vec3 B=p+R*run;
    B.y*=-1.;
    vec4 e=VP*vec4(B,1.);
    vec2 uv=.5+.5*e.xy/max(.01,e.w);
    uv.x-=split*.012;
    if(take==3)uv=mix(u,uv,.43+.49*smoothstep(.16,1.3,t));
    float bd=max(abs(uv.x-.5),abs(uv.y-.5));
    uv=mix(uv,u,smoothstep(.455,.565,bd));
    // Pull focus through the reflected houses toward the three drops of dew.
    // Blur in sensor space, independent of resolution, on the last twelve frames.
    float rack=take==3?smoothstep(37.77,38.28,T):0.;
    if(take!=3)uv=soft(uv,max(R.y*run,0.));
    vec3 c=textureLod(pool,clamp(uv,0.,1.),0.).rgb;
    if(rack>0.){
        vec2 px=vec2(textureSize(pool,0));
        float radius=.083*rack*px.y;
        float level=max(log2(max(1.,.54*radius)),0.);
        vec3 garden=textureLod(pool,uv,level).rgb*2.;
        for(int j=0;j<12;j++){
            float a=float(j)*2.399963;
            vec2 disk=vec2(cos(a),sin(a))*sqrt((float(j)+.5)/12.);
            garden+=textureLod(pool,uv+disk*radius/px,level).rgb;
        }
        c=mix(c,garden/14.,smoothstep(.0,.10,rack));
    }
    float fr=pow(1.-max(0.,dot(-d,N)),5.);
    vec3 deep=mix(vec3(.009,.024,.037),vec3(.023,.076,.077),vn(a*2.+slope));
    c=mix(deep,c*vec3(.90,.958,.99),mix(glass,.96,fr));
    c*=max(.08,1.-shadow);
    if(seam>.0){
        vec2 rel=a-.5*(pet.xy+pet.zw);
        float graze=.35+.55*fbm(rel*8.+vec2(4.,.03*T));
        float swirl=length(rel*vec2(1.,1.3));
        float reflected=smoothstep(.012,.13,c.r-max(c.b,c.g));
        float k=mix(1.,.72,reflected*(1.-smoothstep(.018,.046,swirl)));
        vec3 surface=mix(vec3(.022,.047,.072),vec3(.43,.535,.58),graze);
        float curl=fbm(rel*25.+.39*flow(rel*2.)+.032*T);
        float caustic=gauss((curl-.555)*22.);
        surface+=.052*vec3(.97,.89,.85)*sin(rel.x*173.+.44*T+curl*16.);
        surface+=vec3(.07,.075,.079)*caustic*(.12+.8*vn(rel*161.));
        c=mix(c,surface*(1.-.46*gauss(swirl*30.)),seam*k);
    }
    if(take==1){
        float l=dot(c,vec3(.33,.47,.2));
        c=mix(vec3(.74,.86,1.07)*(l*.81+.055),c,bloom);
    }
    float h1=max(dot(N,normalize(sun-d)),0.);
    float speckle=.11+1.45*smoothstep(.51,.73,vn(a*vec2(48.,102.)+T*.87));
    c+=spec*vec3(1.,.81,.58)*(.12*pow(h1,290.)+2.75*pow(h1,4800.))*speckle*(1.-seam);
    c+=vec3(1.,.82,.67)*gold;
    c=mix(c,vec3(.97,.962,.9),clamp(foam,0.,.95));
    o=vec4(air(c,p,eye),1.);
}"""


def lake(s,q,take,wake=(0.,0.,0.,0.),pet=(0.,)*4):
    # Use the kit reflection pass and draw the lake once, with our displacement.
    q['water']=dict(wl=(500.,501.),rk=0.,per=2.6)
    if not hasattr(s,'a_lake'):
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader=WATER_FS)
        s.a_lake=p,s.c.vertex_array(p,[])
    def render(s,cm,VP,eye,t,q):
        if eye[1]<0.:
            return
        p,quad=s.a_lake
        s.c.disable_direct(0x3000)
        tex=s.rf[0]
        tex.use(2)
        if take==3 and t>37.77:
            tex.build_mipmaps()
            tex.filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
        else:
            tex.filter=mg.LINEAR,mg.LINEAR
        s.put(p,**cm,take=take,iVP=np.linalg.inv(VP).T, pool=2,
              wake=tuple(map(float,wake)),pet=tuple(map(float,pet)))
        quad.render(vertices=3)
        s.c.enable_direct(0x3000)
    q['draw'].append(render)


def mist(s,cm,VP,eye,t,q):
    if eye[1]<0. or t>=10.45:
        return
    if not hasattr(s,'a_mist'):
        fs="""#version 430
        in vec2 u;
        uniform mat4 VP,iVP;
        uniform vec3 eye;
        uniform float T;
        out vec4 o;
        """+kit.NZ2+"""
        void main(){
            vec4 h=iVP*vec4(u*2.-1.,1.,1.);
            vec3 d=normalize(h.xyz/h.w-eye);
            vec4 b=VP*vec4(eye+d*4.75,1.);
            gl_FragDepth=.5+.5*b.z/b.w;
            float progress=1.-smoothstep(9.83,10.31,T-.14*(1.-u.x));
            o=vec4(heaven(d)*progress,progress);
        }"""
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader=fs)
        s.a_mist=p,s.c.vertex_array(p,[])
    p,v=s.a_mist
    s.put(p,**cm,iVP=np.linalg.inv(VP).T)
    s.c.disable_direct(0x3000)
    s.c.enable(mg.BLEND)
    s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.main[1].depth_mask=False
    v.render(vertices=3)
    s.main[1].depth_mask=True
    s.c.disable(mg.BLEND)
    s.c.enable_direct(0x3000)


def coronet():
    def f(u,v):
        a=2*pi*v
        peak=(.5+.5*np.sin(13*a+1.28*np.sin(4*a)))**3
        r=.74+.30*u**2+.085*np.sin(7*a)*u+.10*peak*u**3
        r+=.023*u*np.cos(29*a+3*u)+.016*np.sin(37*a-5*u)+.012*np.sin(8.*u+6.*a)
        y=u*(.43+.49*peak+.13*np.sin(5*a)+.047*np.cos(22*a+.4))
        return np.stack([r*np.cos(a),y,r*np.sin(a)],-1)
    v=np.linspace(0.,1.,336)
    lip=f(np.ones_like(v),v)
    return np.concatenate([grid(f,23,336),tube(lip,.012+.019*lip[:,1]**3,9)])


def spray(s,t,q):
    dt=t-10.5
    if not 0<dt<.69:
        return
    depth=sm(0.,.054,dt)*(1.-sm(.21,.54,dt))
    for i in range(22):
        a=2.4*i
        h=.81+.34*sin(13*i)+.226*sin(2*i+1)
        x=.025+(.017+dt*(.32+.12*cos(7*i)))*sin(a)
        z=(.017+dt*(.32+.12*cos(7*i)))*cos(a)
        y=h*dt-2.3*dt**2
        if y>0. and depth>.003:
            q['draw'].append(special(s,'bead',lambda:sphere(21,25),60,
                                     place((x,y,z),a,k=(.00236+.00118*sin(i*4))*depth),wet=0.))
    r=.016+.365*dt
    h=.068*sm(.0,.118,dt)*(1.-sm(.15,.325,dt))
    if h>.0001:
        q['draw'].append(special(s,'crown',coronet,60,place((.025,0.,0.),k=(r,h,r)),wet=-1.))


def afterdrop(s,t):
    eye=key(t,(10.48,(.153,.313,.76)),(10.76,(.072,.244,.844)),(11.32,(-.26,.196,1.1)),
            (11.96,(-.79,.27,1.73)),(12.61,(-1.43,.349,2.24)),(13.4,(-2.5,.911,2.58)))
    at=key(t,(10.42,(.012,.002,-.06)),(10.94,(.046,-.026,-.10)),
           (11.68,(-.23,-.084,.37)),(12.12,(-.37,.038,.27)),(12.68,(-.52,.12,-1.67)),
           (13.35,(.34,1.37,-6.07)))
    return shot(PINK,eye,at,scalar(t,(10.5,.667),(11.7,.825),(12.55,.735),(13.28,.542)),
                ap=.002,roll=scalar(t,(10.5,-.05),(11.56,.081),(12.64,-.09),(13.3,-.038)))


def crossing(s,q,t):
    """A close petal from the bough wipes across the gate, right to left.
    Keep it in the same lens plane and orientation on the two sides of the cut."""
    u=t-CUT2
    if abs(u)>.36:
        return q
    z=nz(q['at']-q['eye'])
    right=nz(np.cross(z,UP))
    up=np.cross(right,z)
    c,b=cos(q['roll']),sin(q['roll'])
    x,y=right*c-up*b,up*c+right*b
    d=.064+.026*u
    x0=-.292*u
    f=d*tan(q['fov']*.5)/.28
    M=I4.copy()
    M[:3,:3]=np.stack([x,-z,-y],1)@rot(.055*sin(8.*u),1.44-2.1*u,.05*cos(u*11.))*f*.79
    M[:3,3]=q['eye']+z*d+x*x0+y*(.002+.031*u)
    q['draw'].append(special(s,'petal',corolla,64,M,wet=.31))
    q['ap']+=sm(.36,.12,abs(u))*(.00089-q['ap'])
    return q


def s01(s,t):
    if t<9.82:
        return macro(s,t)
    q=afterdrop(s,t)
    if t<10.5:
        a=macro(s,t)
        u=sm(9.99,10.5,t)
        for field in ('eye','at','fov','ap','roll'):
            q[field]=lerp(a[field],q[field],u)
        q['at']+=u*a['drop'][1]*UP
        q['eye']+=u*a['drop'][1]*UP
        q['focus']=a['focus']
        q['draw']=a['draw']
        q['sub']=a['sub']
        q['things'].extend(a['things'])
        q['snow']=a['snow']*(1.-u)
        q['wind']=a['wind']
    q.update(sc=(.0,1.4,-11.2),sr=11.,tint=(1.,.46,.54),tintk=.4)
    q['pal']=mixpal(ICE,PINK,sm(10.37,11.7,t))
    layer(s,q,'thaw',lambda:garden(False))
    town(s,q,t,(1.5,0.,-14.2),.5,'1')
    q['falls']=[('peach',.31*sm(10.77,11.96,t),.60)]
    spray(s,t,q)
    if t>10.85:
        rafts(s,q,1)
    lake(s,q,1)
    q['draw'].append(mist)
    return crossing(s,q,t)


# 02. The pavilion is on a spur. Nothing stands between the two figures
# and the lake. The other side of the garden is in long, low morning light.
def terrace():
    layers=hall((-5.63,.31,-11.97),1.30,.32)
    layers+=[(box((-3.5,.002,-11.6),(23.6,.44,6.85)),3),
             (box((-16.,.05,-17.),(15.,.58,14.8)),3)]
    import zhen,jia
    B,O=zhen.low(-15.2,8.25,-8.17,.225,31,steps=(3.6,),gap=((-1.3,1.6),))
    for a,b,x,q in ((-3.45,3.4,8.30,1),(-3.4,3.4,-15.3,-1)):
        B+=jia.turned(zhen.low(a,b,0.,.225,40+q)[0],q*pi/2,np.array([x,0.,-11.6]))
    B+=[(m,np.asarray(V)+np.r_[4.6,0,-13.3,0,0,0][None]) for m,V in zhen._tai((0.,.20,0.),1.35,5)+zhen._tai((1.0,.20,.5),.75,9)]
    r=np.random.default_rng(71)
    for i in range(46):                      # paving of uneven slabs, a few sunk at the corners
        x,z=r.uniform(-14.,7.6),r.uniform(-14.,-9.1)
        B.append((99,box((x,.212+r.uniform(0,.012),z),(r.uniform(.7,1.4),.05,r.uniform(.5,.95)),0.,r.normal(0,.05),0.)))
    layers+=[(np.asarray(V,float)[:,:6],3) for m,V in B]
    w=[]
    for i in range(5):
        x=-12.+i*1.75
        w.extend([box((x,.74,-8.44),(.19,1.04,.19)),box((x,1.24,-8.44),(.26,.088,.26))])
    for y in (.5,.91):
        w.append(beam((-12.1,y,-8.44),(-5.,y,-8.44),.119,.092))
    layers.append((np.concatenate(w),3))
    return merge(layers),[(kit.Sn.LEAF,O,2)]


def blossom_grove(items, fine=False):
    w,_,f=G.grove(items,near=fine)
    f[:,3:12]*=1.26 if fine else 1.32
    return [(w,22)],[(trees.flower() if fine else trees.flower_far(),f,21)]


def orchard():
    return blossom_grove([(-10.42,.2,-9.15,2.24,13,.44),(-11.3,.22,-13.4,1.87,5,4.84),
                           (6.19,.18,-11.22,2.04,8,1.24),(8.1,.14,-13.9,1.84,13,3.2)])


def fore():
    return blossom_grove([(-12.52,1.31,20.4,1.26,8,.18),(-6.5,.14,14.7,1.21,13,.94)],True)


def balusters():
    v=[box((-10.45,.038,17.05),(15.7,1.36,2.56)),
       box((-6.46,-.04,15.09),(2.17,.44,1.92))]
    for x in np.arange(-17.5,-2.4,1.43):
        v.extend([box((x,1.04,15.88),(.175,1.20,.175)),box((x,1.66,15.88),(.232,.064,.232)),
                  part(lathe([(.103,0.),(.076,.022),(.052,.053),(.077,.1),(.04,.168),(0,.197)],k=11),(x,1.69,15.88))])
    for y in (.95,1.31):
        v.append(box((-10.35,y,15.88),(14.30,.118,.098)))
    # Root of the high foreground peach, behind the balustrade.
    v.extend([box((-12.56,.21,19.74),(4.1,1.01,3.1)),
              box((-12.52,.95,20.4),(1.85,.69,1.72))])
    return [(np.concatenate(v),3)],[]


def rafts(s,q,take):
    # Scatter where the current stalls. Use a tangent frame of our own here,
    # since the usual instanced blossom shader also applies branch sway.
    name='a.drift.'+str(take)
    if name not in s.set_:
        rng=np.random.default_rng(163+take)
        data=[]
        def row(x,z,y,vx=0.,vz=0.,scale=1.):
            n=len(x)
            data.append(np.column_stack((x,x*0+y,z,x*0+vx,x*0+vz,
                         rng.uniform(.009,.019,n)*scale,rng.uniform(0,6.28,n),rng.random(n))))
        def stream(n,x,z,dx,dz,wid,vx,vz):
            j=rng.random(n)
            x=x+j*dx
            z=z+j*dz
            f=wid*(.32+.78*np.sin(j*16.+3.)**2)
            row(x+rng.normal(size=n)*f+.33*np.sin(j*14.),
                z+rng.normal(size=n)*f+.23*np.cos(j*8.),.00035,vx,vz,1.14)
        if take==1:
            x=rng.uniform(-12.,12.,4200)
            row(x,-11.13-rng.random(len(x))**2*2.,.477)
            stream(1700,-10.,-6.9,21.,-2.2,.46,.038,.0)
            stream(320,-4.,-1.6,7.,-1.1,.21,.046,.02)
        elif take==2:
            x=rng.uniform(-14.,8.,6500)
            row(x,-8.414-rng.random(len(x))**2*5.84,.224)
            stream(3600,-13.,-7.01,21.,.7,.27,.046,.0)
            stream(2450,-9.,3.2,17.,-3.9,.38,.12,-.023)
            stream(1450,-4.,8.6,12.,-2.7,.26,.07,-.051)
            stream(1700,3.2,13.6,11.9,-8.2,.42,.18,.014)
        else:
            for side in (-1,1):
                z=rng.uniform(-15.,11.,2400)
                row(side*(2.01+1.08*rng.random(len(z))**1.9),z,.467)
                stream(1350,1.44*side,9.,.04,-20.,.144,.0,-.19)
                # Two banks of blossom, with a clear vault and a quiet lane down
                # the middle. Keep lighting stable over the macro lens samples.
                for sign,n in ((1,240),(-1,630)):
                    x=side*rng.uniform(.57,1.585,n)
                    row(x,sign*rng.uniform(1.94,9.2 if sign>0 else 16.,n),
                        rng.uniform(0.,4.6,n),-1.,rng.uniform(.44,1.25,n),.84)
        vs="""#version 430
        in vec3 p;
        in vec4 pos,drift;
        uniform mat4 VP;
        uniform vec3 eye;
        uniform float T;
        uniform int river;
        out vec3 w;out vec2 tone;
        void main(){
            float t=T-(river==1?11.0:river==2?19.0:31.0);
            vec3 c=pos.xyz;
            bool lake=c.y<.01;
            bool falling=pos.w<-.5;
            float angle=drift.z;
            float size=drift.y;
            float tilt=0.,light=1.;
            if(river==1)size*=smoothstep(10.88,12.58,T-.5*drift.w);
            if(falling){
                float phase=drift.z+t*(.67+drift.w);
                c.y=mod(c.y-t*drift.x,4.6);
                c.x+=.225*sin(phase)+.085*sin(2.4*phase+pos.y);
                c.z+=.34*cos(.75*phase)+.109*sin(.84*t+pos.z);
                angle+=t*(1.6+1.25*drift.w);
                tilt=phase*1.7+sin(angle);
                size*=smoothstep(0.,.18,c.y)*(1.-smoothstep(3.9,4.6,c.y));
                size*=smoothstep(26.08,27.42,T)*smoothstep(.54,1.34,length(c-eye));
                light=.47+.21*cos(tilt)+.12*sin(phase);
            }else if(lake){
                angle+=t*(.18+.28*drift.w);
                c.xz+=t*vec2(pos.w,drift.x)+.018*vec2(sin(angle),cos(angle));
                if(river==2){
                    float k=c.x-(.72+1.365*(T-19.18))-.08*c.z;
                    c.x+=.11*exp(-k*k*3.)*smoothstep(18.2,19.5,T);
                    size*=1.-smoothstep(23.4,25.3,T);
                }
                if(river==3)size*=smoothstep(.67,1.04,abs(c.x))*(1.-smoothstep(1.74,1.91,abs(c.x)));
            }
            vec3 U=vec3(cos(angle),0.,sin(angle));
            vec3 V=vec3(-U.z*cos(tilt),sin(tilt),U.x*cos(tilt));
            w=c+size*(U*p.x+V*p.z+cross(V,U)*p.y*.58);
            tone=vec2(p.z*.5+.5,light*(.55+.78*drift.w));
            gl_ClipDistance[0]=w.y;
            gl_Position=VP*vec4(w,1.);
        }"""
        fs="""#version 430
        in vec3 w;in vec2 tone;out vec4 o;uniform vec3 eye;
        """+kit.NZ2+"""
        void main(){
            vec3 c=mix(vec3(.54,.126,.186),vec3(1.1,.704,.66),tone.x);
            c*=tone.y;
            c*=1.-.63*(1.-smoothstep(.95,2.34,abs(w.z)))*(1.-smoothstep(1.7,2.22,abs(w.x)));
            o=vec4(air(c,w,eye),1.);
        }"""
        p=s.c.program(vertex_shader=vs,fragment_shader=fs)
        f=s.c.buffer(kit.H0_petal(5,4)[:,:3].astype('f4').tobytes())
        a=np.concatenate(data).astype('f4')
        b=s.c.buffer(a.tobytes())
        va=s.c.vertex_array(p,[(f,'3f','p'),(b,'4f 4f/i','pos','drift')])
        s.set_[name]=(p,va,len(a))
    def draw(s,cm,VP,eye,t,q):
        p,va,n=s.set_[name]
        s.put(p,**cm,river=take)
        va.render(instances=n)
    q['draw'].append(draw)


# An individual cupped, cleft petal, narrower at the claw; the lowest
# point stays in the tangent plane when the edges lift.
def corolla():
    def surface(u,v):
        c=2*v-1
        width=(.42+.49*u)*np.power(np.maximum(0.,4*u*(1.-u)),.58)
        x=c*width*(.97+.06*np.sin(u*5.7))+.058*np.sin(pi*u)
        z=2*u-1-.123*u**8*np.exp(-((x+.04)/.115)**2)
        y=.35*c*c*width+.19*z*z+.036*np.sin(6.*x+u*4.)**2
        y+=.047*np.sin(21*x+2.*z)**2*c**4*width
        return np.stack([x,y,z],-1)
    return grid(surface,79,65)


def petal(s,q,index,p,angle,lift=0.,bank=0.,size=1.):
    r=(.0191 if index==0 else .0176)*size
    M=place(p,angle,bank,lift,k=r)
    q['draw'].append(special(s,'petal',corolla,64,M,wet=float(index)))


PAIR2=V3(9.51,.00055,1.45)
PAIR3=V3(0.,.00055,5.26)
def together(t,origin):
    dt=t-CUT3
    c=origin+V3(.031*dt,0.,-.28*dt)
    a=-.21+.25*dt+.036*sin(8.*dt)
    u=.0143+.002*(1.-cos(2.5*dt))
    h=V3(cos(a)*u,0.,-sin(a)*u)
    return c-h,c+h,.54+a,-.14+a


def close_pair(t):
    return (key(t,(23.05,(.28,.93,1.62)),(24.27,(.064,.47,.49)),
                   (25.30,(-.054,.173,.146)),(CUT3,(-.073,.113,.081)),
                   (26.52,(-.115,.068,.047)),(27.2,(-.126,.044,.063))),
            scalar(t,(23.05,.81),(24.4,.724),(CUT3,.492),(26.80,.59)))


def couple(s,q,t):
    # She comes slowly, four small steps, the umbrella over her from first to last. Both planted intervals and hem phase are in metres.
    walk=1.8*sm(12.2,18.2,t)
    a=V3(0,.225,-8.62)
    b=a+V3(2.35-walk,0,.025)
    # He has been looking out over the water; he hears her, turns, and goes half a step to stand under it.
    near=.45*sm(15.7,17.8,t)
    q['things']+=gong.tiny(s,'he',a+V3(near-.45,0,0),.35+1.10*sm(13.9,15.6,t)-.73*sm(17.6,19.2,t),t,near)
    yaw=-pi/2+.89*sm(17.3,19.1,t)
    # Nothing changes hands. She only bends the paper towards him; he is on her other side.
    k=sm(16.4,18.6,t)
    q['things']+=gong.tiny(s,'she',b,yaw,t,walk)
    q['umbs']=[gong.held('she',b,yaw,t,q['eye'],walk,(-.05*k,.09*k),1.10,.17+.115*sin(t*.87))]


def s02(s,t):
    eye=key(t,(12.77,(-12.1,5.76,26.1)),(14.78,(-8.36,4.54,23.69)),
             (17.,(-3.82,3.56,20.94)),(19.18,(1.68,2.39,18.96)),
             (20.75,(4.73,2.45,17.83)),(22.,(6.61,4.52,13.21)),
             (23.10,(9.30,2.1,4.71)),(24.6,(9.53,.34,1.98)))
    at=key(t,(13.,(-1.36,1.64,-8.)),(15.85,(-1.84,.91,-8.28)),
            (18.64,(-.84,.12,-8.44)),(19.67,(.054,-.32,-8.39)),
            (20.94,(2.72,-1.18,-.49)),(22.,(5.5,-.61,6.18)),
            (22.97,(9.28,.0,2.22)),(24.,(9.4,.0,1.92)))
    P,Q,ap,aq=together(t,PAIR2)
    mid=.5*(P+Q)
    off,lens=close_pair(t)
    j=sm(22.26,23.69,t)
    eye=lerp(eye,mid+off,j)
    at=lerp(at,mid,j)
    # Bank down to the foam while the taller figure is still under 1/11 of gate.
    w=sm(20.3,21.5,t)*(1.-sm(23.63,24.31,t))
    yaw=scalar(t,(20.34,-.14),(21.72,-.13),(22.43,.20),(23.2,.06),(24.16,-.05))
    pitch=scalar(t,(20.17,.12),(20.84,.25),(21.58,.677),(22.33,1.086),
                 (22.8,1.045),(23.66,.776),(24.32,.76))
    forward=V3(sin(yaw)*cos(pitch),-sin(pitch),-cos(yaw)*cos(pitch))
    at=lerp(at,eye+forward*np.linalg.norm(at-eye),w)
    fov=scalar(t,(13.,.56),(15.92,.622),(18.93,.728),(20.32,.81),(21.96,1.19),(22.47,1.11),(24.,.75))
    fov=fov*(1-j)+lens*j
    q=shot(PINK,eye,at,fov,ap=scalar(t,(13.,.029),(17.,.016),(21.,.012),(23.,.006),
                  (24.7,.0022),(25.8,.00076)),roll=scalar(t,(13.,-.07),(15.2,.007),
                  (18.9,-.008),(20.8,.045),(22.83,.137),(24.45,-.033),(25.85,.012)),
           sc=(-.9,1.,-8.41),sr=10.35,wet=.97,tint=(1.,.59,.63),tintk=.3)
    layer(s,q,'terrace',terrace)
    layer(s,q,'orchard',orchard)
    if t<21.5:
        layer(s,q,'front',fore,False)
        layer(s,q,'rail',balusters,False)
    town(s,q,t,(-5.63,0.,-11.97),.44,'2')
    q['things']+=gong.birds(s,t,14.1,(-17.,7.1,-28.),(23.,9.7,-23.),6)
    couple(s,q,t)
    q['things']+=gong.boat(s,(-14.+.66*(t-14.),.009*sin(t*2.1),-4.45),.07,t,lamp=.48)
    q['things']+=gong.boat(s,(8.1+1.17*(t-19.),.012*sin(t*1.3),6.62),.19,t,lamp=.64)
    rafts(s,q,2)
    q['falls']=[('peach',(.09+.06*sm(16.,19.6,t))*(1.-sm(23.61,25.45,t)),.76)]
    q.update(snow=.162*(1.-sm(13.1,14.0,t)),wind=(1.15,-6.62,.14),
             dry=(-.69,2.97,-8.98,-7.97),dryY=1.99)
    q['sub']=[dict(a=13.33,x=.866,y=.697,h=.250,bed=1.5,light=0,tone='spring'),
              dict(a=19.17,x=.076,y=.07,h=.405,bed=1.,light=0,tone='spring')]
    petal(s,q,0,P,ap)
    petal(s,q,1,Q,aq)
    track=.275+(eye[0]-.275)*8.47/(eye[2]+8.47)
    trail=track+.47*(t-19.24)
    line=sm(19.68,22.78,t)
    x=trail*(1.-line)+line*(.72+1.365*(t-19.18))
    lake(s,q,2,(x,(eye[0]-.275)/(eye[2]+8.47)*(1.-line)+.08*line,0.,1.),
         pet=(P[0],P[2],Q[0],Q[2]))
    return crossing(s,q,t)


# 03. A smaller arch on the side stream. The bed rises to meet the track
# of the first petal at a known slope, with a patch of smooth wet slate.
ROCK=V3(0.,0.,4.55)
def rock():
    def surface(u,v):
        a=v*2*pi
        r=u*(1.+.06*np.sin(a*6.+.11)+.03*np.sin(11.*a))
        x=r*.132*np.cos(a)
        z=r*.163*np.sin(a)
        flat=np.minimum(1.,np.maximum(0.,(np.abs(x)-.046)*19.))
        flat=np.maximum(flat,np.clip((.026-z)*31.,0.,1.))
        flat=flat*flat*(3.-2.*flat)
        rugged=.004*np.sin(x*86.-z*55.)+.0027*np.sin(x*153.+z*62.)
        rounded=.048-.87*x*x-1.9*z*z+.013*np.sin(x*39.+z*23.)
        gritty=.0016*u*np.cos(47.*a+6.*np.sin(113.*z))+.001*np.sin(214*x+229*z)
        rugged+=.0062*np.abs(np.sin(x*97.+z*48.+.24*u*np.sin(9*a)))+gritty
        y=(.037-.385*z)*(1.-flat)+flat*(rounded+rugged)
        y-=.183*np.maximum(0.,(u-.61)/.39)**1.59
        return np.stack([x,y,z],-1)
    a=grid(surface,100,144)
    return a


def brook():
    m=[]
    # Alternating voussoirs and a dark, wet barrel vault.
    for j in range(39):
        def arch(u,v):
            a=(j+v)*pi/39
            return np.stack([1.96*np.cos(a),1.46*np.sin(a)-.012,u*2.4-1.2],-1)
        m.append(grid(arch,3,5))
        for sign in (-1,1):
            def front(u,v):
                a=(j+.012+v*.976)*pi/39
                return np.stack([(1.96+.306*u)*np.cos(a),(1.46+.306*u)*np.sin(a)-.012,
                                 sign*(1.214+(.013+.006*cos(17*j))*np.sin(pi*u))],-1)
            m.append(grid(front,5,5))
    # Close the space between the two spandrels. zhen.stream also takes
    # these short sections, leaving the long banks to the main map.
    for x in np.linspace(-4.55,4.55,52):
        m.append(box((x,1.99-.018*x*x,0),(.183,.205,2.40),0.,0.,-.036*x))
    for sign in (-1,1):
        for j in range(7):
            h=1.70-.179*j
            m.append(box((sign*(4.79+.30*j),h/2,0),(.32,h,2.39)))
        def face(u,v):
            x=(u-.5)*9.28
            y=1.455*np.sqrt(np.clip(1.-(x/1.957)**2,0.,1.))-.03
            return np.stack([x,y*(1.-v)+(2.09-.018*x*x)*v,0*x+1.2*sign],-1)
        m.append(grid(face,227,5))
        x=np.linspace(-4.7,4.7,67)
        for y,r in ((2.03,.069),(2.59,.062),(2.24,.043)):
            m.append(tube(np.column_stack([x,y-.018*x*x,sign*1.21+0*x]),r,9))
        for x in np.linspace(-4.6,4.6,13):
            m.append(box((x,2.31-.018*x*x,sign*1.19),(.115,.81,.132)))
        m.append(box((sign*4.37,.036,0),(4.74,.745,55.3)))
        m.append(box((sign*4.37,.43,0),(4.85,.07,55.3)))
    w,inst=blossom_grove([(-3.55,.45,3.82,1.24,8,2.26),(3.01,.45,2.68,1.48,5,4.12),
                           (-3.08,.45,-3.3,1.19,13,.9),(3.38,.45,-6.,1.4,8,.04),
                           (-3.62,.45,-9.,1.47,5,1.94)])
    m=np.concatenate(m)
    return [(m,3)]+w+hall((-.9,.5,-19.),1.17,.11)+[(box((0,.05,-20.),(22.,.89,8.)),3)],inst


def brookside():
    """What stands on both banks of the side stream: split stone and boulders at the water, then a lane with houses and a garden wall."""
    import zhen,jia
    B,O=[],[]
    for sign in (-1,1):
        for a,b,sd in ((-27.,-1.75,3),(1.75,27.,7)):
            A,_=zhen.low(a,b,0.,.462,sd+sign)
            B+=jia.turned(A,-sign*pi/2,np.array([sign*1.985,0.,0.]))
        for z,w,h,sd in ((-13.5,5.2,3.6,3),(-7.3,4.8,5.4,8),(7.4,5.0,3.5,5),(13.6,5.4,5.3,11)):
            B+=jia.house(sign*9.6,.46,z,w,h,4.4,-sign*pi/2,seed=sd+sign)
        B.append((3,box((sign*9.7,.02,0.),(6.2,.86,55.))))
        W=jia.garden_wall(-3.6,4.2,0.,4+sign,.0)
        B+=jia.turned(W,-sign*pi/2,np.array([sign*7.2,.46,0.]))
    return jia.merge(B),[]


def eddy(t):
    a,b,aa,ab=together(t,PAIR3)
    j=sm(25.83,27.68,t)
    # First one lies against the facet. The second one returns on the outside
    # of the eddy, rolls towards it once, then goes under the bridge.
    z=scalar(t,(25.6,.73),(26.74,.41),(27.72,.154),(28.21,.083),(28.54,.076),(29.2,.076))
    if t>28.53:
        z=.076
    g=sm(27.84,28.29,t)
    h=max(.00055,.037-.385*z+.00013)+.0065*sin(g*pi)
    A=lerp(a,ROCK+[scalar(t,(25.7,-.014),(27.2,.013),(27.68,-.022),(28.38,-.001)),h,z],j)
    B=key(t,(25.66,(.012,.73)),(26.78,(.034,.417)),(27.53,(.052,.222)),
           (28.16,(.086,.141)),(28.92,(.138,.089)),(29.92,(.178,.108)),
           (30.91,(.118,.177)),(31.82,(.044,.144)),(32.3,(.010,.1061)),
           (32.64,(.046,.121)),(33.21,(.152,.072)),(33.8,(.234,-.284)),
           (34.8,(.14,-1.95)),(36.1,(-.31,-4.51)),(37.28,(-.13,-6.4)),(38.52,(.37,-7.94)))
    hop=sm(37.83,38.36,t)
    swell=.0018*sm(32.08,32.306,t)*sm(32.56,32.306,t)
    B=lerp(b,ROCK+[B[0],.00055+.00016*sin(t*5.)+swell+.023*hop,B[1]],j)
    aa=aa*(1.-j)+j*scalar(t,(25.71,.38),(27.24,-.47),(27.83,.28),(28.56,-.19))
    ab=ab*(1.-j)+j*scalar(t,(25.71,-.31),(27.71,-.88),(29.68,1.84),(31.38,4.81),
                            (32.27,6.08),(33.1,4.65),(34.61,3.21),(36.38,1.45),(37.4,.12),(38.4,-.88))
    return A,B,aa,ab,g,hop


def driftcam(t,a,b):
    off,h=close_pair(t)
    mid=.5*(a+b)
    # On the return the look-ahead is short enough to hold both tips in focus.
    w=scalar(t,(25.7,.5),(28.12,.42),(29.45,.48),(30.8,.44),(32.3,.53),(33.62,1.),(34.,1.))
    subject=lerp(a,b,min(w,1.))
    yaw=scalar(t,(26.2,-1.32),(27.36,-1.07),(28.7,-.61),(30.24,.28),
               (31.55,.96),(32.88,1.44),(33.78,.89),(34.9,.23),(36.41,-.16),(37.7,-.045),(38.42,.43))
    radius=scalar(t,(26.1,.134),(27.6,.172),(29.41,.252),(30.64,.232),(32.3,.131),
                  (33.68,.181),(34.92,.156),(36.5,.134),(37.63,.103),(38.3,.056),(38.55,.053))
    height=scalar(t,(26.38,.065),(27.43,.032),(28.83,.034),(30.1,.067),
                  (31.67,.035),(32.37,.031),(33.75,.032),(35.12,.033),(36.57,.034),
                  (37.72,.0315),(38.4,.032))
    rise=scalar(t,(26.5,.0),(28.31,.006),(30.07,.013),(32.38,.003),
                (33.46,.036),(34.54,.061),(35.47,.041),(36.56,.027),(37.44,.016),(38.31,.001))
    target=subject+UP*rise
    lens=scalar(t,(26.4,.6),(28.08,.68),(29.95,.71),(32.28,.518),
                (33.84,.965),(34.8,1.05),(36.41,.85),(37.68,.64),(38.28,.208))
    eye=V3(subject[0]+sin(yaw)*radius,height,subject[2]+cos(yaw)*radius)
    f=sm(26.23,27.34,t)
    return lerp(mid+off,eye,f),lerp(mid,target,f),h*(1.-f)+lens*f,subject


def edge_light(s,cm,VP,eye,t,q):
    """Soften the bright side of the arch behind the two columns of ink."""
    if eye[1]<0.:
        return
    if not hasattr(s,'a_edge'):
        fs="""#version 430
        in vec2 u;out vec4 o;uniform float reach;
        void main(){
            float side=1.-smoothstep(.102,.263,u.x);
            float a=reach*side*(.48+.52*(1.-smoothstep(.17,.58,abs(u.y-.54))));
            o=vec4(vec3(.012,.016,.023)*a,a);
        }"""
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader=fs)
        s.a_edge=p,s.c.vertex_array(p,[])
    p,va=s.a_edge
    pulse=.61+.18*sm(32.48,33.33,t)
    s.put(p,reach=float(pulse*sm(25.71,26.42,t)*(1.-sm(37.25,37.98,t))))
    s.c.disable_direct(0x3000)
    s.c.enable_only(mg.BLEND)
    s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    va.render(vertices=3)
    s.c.enable_only(mg.DEPTH_TEST)
    s.c.enable_direct(0x3000)


def s03(s,t):
    A,B,aa,ab,stick,hop=eddy(t)
    eye,at,fov,focus=driftcam(t,A,B)
    iris=scalar(t,(25.7,.0008),(27.24,.0013),(28.61,.0025),(30.08,.0021),(31.9,.0008),
                (32.44,.00097),(33.6,.0031),(34.67,.00126),(36.64,.00155),(37.75,.001),(38.3,.00019))
    roll=scalar(t,(25.7,.015),(27.18,-.042),(28.42,.048),(30.07,-.073),(32.26,-.017),
                (33.96,.09),(35.6,-.066),(37.04,.066),(38.35,.275))
    # Preserve petal 2's silhouette and the three dew glints for the opening of 04.
    tilt,bank=hop*1.06,-.28*hop
    q=shot(PINK,eye,at,fov,focus=focus,ap=iris,sc=at,sr=3.5,roll=roll)
    layer(s,q,'brook',brook)
    town(s,q,t,(-.9,0.,-19.),.49,'3')
    layer(s,q,'banks',brookside,False)
    # In this shot the airborne petals and the floating drifts are one mesh pass.
    q['sub']=[dict(a=25.89,x=.068,y=.31,h=.425,bed=.93,light=1,tone='spring'),
              dict(a=32.45,x=.077,y=.32,h=.461,bed=.96,light=1,tone='spring')]
    rafts(s,q,3)
    q['draw'].append(special(s,'slate',rock,63,place(ROCK)))
    M=place(A,rx=math.atan(.385)*stick)@place((0,0,0),aa,k=.0191)
    q['draw'].append(special(s,'petal',corolla,64,M,wet=0.))
    petal(s,q,1,B,ab,tilt,bank)
    lake(s,q,3,pet=(A[0],A[2],B[0],B[2]))
    q['draw'].append(edge_light)
    return q


SHOTS = [(0., s01), (CUT2, s02), (CUT3, s03)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
