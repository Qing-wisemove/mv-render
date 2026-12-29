"""回信 · 三场焰火。GL 3.3, HDR linear RGB, precomputed immutable attributes.

Show(ctx).draw(vp, eye, t, which, mirror=False), using the active framebuffer.
Depth test stays on. The caller supplies the camera, exposure and water shader.
The second chorus leaves the centre free for the duet from t=3 to t=9.55.
"""
from math import cos, sin, pi, exp, sqrt
import numpy as np

BEAT = .73175
FIRST = 1.55

# (beat, x, y, z, nominal radius, kind, family, light). For the second
# chorus the two outer groups open away from the pair's joined hands.
# Neutral platinum at ignition, then small separate gold and peach embers.
CUES = {
    1: (
        (0, -4.9, 4.12, -20., 5.15, 'willow', 0, 1.00),
        (2,  7.2, 3.45, -22., 2.70, 'peony',  1, .78),
        (3,  4.1, 6.39, -28., 3.32, 'peony',  2, .65),
        (5,  5.5, 4.57, -18., 5.42, 'willow', 0, 1.08),
        (6, -9.5, 3.54, -24., 3.05, 'ring',   1, .84),
        (7, -6.4, 5.97, -27., 4.43, 'peony',  0, .88),
        (8,  1.3, 6.40, -27., 2.39, 'ring',   2, .64),
        (9, -4.3, 4.22, -17., 5.56, 'willow', 0, 1.03),
        (10, 9.9, 4.48, -26., 3.26, 'peony',  1, .83),
        (11, 5.1, 4.86, -22., 4.30, 'peony',  0, .79),
        (12,-9.9, 3.39, -23., 2.43, 'peony',  2, .69),
        (13, 2.5, 6.65, -26., 3.29, 'ring',   1, .80),
    ),
    2: (
        (0, -7.2, 4.65, -21., 4.51, 'willow', 1, .91),
        (1,  7.3, 4.88, -22., 4.46, 'willow', 0, .92),
        (3,-12.8, 3.90, -24., 2.45, 'ring',   2, .44),
        (5, 12.0, 5.70, -24., 3.22, 'peony',  1, .52),
        (7,-11.3, 5.30, -24., 3.49, 'peony',  0, .50),
        (9, 12.6, 3.55, -22., 2.65, 'ring',   0, .43),
        (11,-6.0, 4.39, -19., 5.44, 'willow', 0, 1.00),
        (11, 6.9, 4.78, -22., 4.62, 'peony',  1, .92),
        (12, 2.2, 6.26, -26., 3.97, 'ring',   2, .68),
        (13, 7.1, 3.80, -18., 3.35, 'peony',  0, .88),
    ),
    3: (
        (0, -2.8, 4.39, -18., 6.35, 'willow', 0, 1.15),
        (1,  8.6, 4.80, -24., 4.53, 'peony',  1, .87),
        (2, -8.6, 4.26, -23., 3.20, 'ring',   2, .84),
        (3,  4.9, 5.17, -20., 5.56, 'willow', 0, 1.04),
        (4, -6.6, 5.17, -17., 4.96, 'willow', 1, .86),
        (6,  1.1, 6.02, -22., 6.52, 'willow', 0, 1.03),
        (7,-11.4, 4.11, -25., 3.34, 'peony',  2, .77),
        (8,  9.5, 5.51, -23., 4.69, 'peony',  1, .81),
        (9, -5.4, 4.91, -16., 5.66, 'willow', 0, .99),
        (10, 5.2, 4.88, -16., 5.37, 'willow', 0, 1.00),
        (11, -.6, 6.80, -28., 5.43, 'peony',  2, .82),
        (12,-9.4, 4.90, -24., 4.10, 'ring',   1, .69),
        (13, 7.9, 5.70, -21., 3.34, 'peony',  0, .70),
    ),
}

PALETTE = np.array(((1.,.640,.234), (1.,.394,.369), (1.,.803,.553)))
# Encoded only in the last component of the immutable particle record.
WILLOW, PEONY, ROCKET, RAIN, TWIG = range(5)


def _travel(drag, age):
    return -np.expm1(-drag*age)/drag


def _build(which):
    """Each row gives origin/time, velocity/lifetime, physics and light.
    One stochastic realization is shared by the direct image and the reflection.
    """
    rng = np.random.default_rng(30861+which)
    U = rng.uniform
    rows, mist = [], []

    def star(p, start, v, life, drag, g, trail, rgb, kind):
        rows.append((*p, start, *v, life, drag, g, trail, U(.001,.999), *rgb, kind))

    def cloud(p, start, radius, duration, rgb, flash=False):
        mist.append((*p, start, radius, duration, U(.001,.999), float(flash),
                     *rgb, U(.42,1.18)))

    for beat,x,y,z,r,shape,fam,energy in CUES[which]:
        birth = FIRST + beat*BEAT
        origin = np.array((x,y,z))
        tint = PALETTE[fam]
        willow = shape == 'willow'
        ring = shape == 'ring'
        # Lift charges use the same drag equation as the crown so the tip
        # meets the centre at the exact frame of the shell break.
        delay = 1.53 if beat==0 else U(.88,1.42)
        d, g = .50, 2.40
        foot = np.array([x+U(-1.9,1.9), .07, z+U(-2.,2.)])
        travel = _travel(d,delay)
        velocity = (origin-foot+[0,g*(delay-travel)/d,0])/travel
        star(foot,birth-delay,velocity,delay,d,g,.53,
             PALETTE[0]*energy*1.22, ROCKET)

        cloud(origin,birth, .48*r,.31, (tint*.65+.35)*energy,True)
        cloud(origin,birth, .52*r,3.18, (tint*.45+.55)*energy*.020)
        count = (238 if willow else 128 if not ring else 98)
        count = int(count*(.72+.28*energy))
        phase = U(0.,2*pi)
        for i in range(count):
            # Quasi-uniform shell with imperfect packing, flattened in depth
            # only for the tilted double rings. Drop the lower, colder stars first.
            a = phase + i*2.39996323 + U(-.065,.065)
            h = np.clip(1.-2*(i+U(.06,.94))/count, -.999,.999)
            k = sqrt(1.-h*h)
            direction = np.array([k*cos(a),h,k*sin(a)])
            if ring:
                a = phase + 2*pi*(i//2+U(-.13,.13))/((count+1)//2)
                tilt = .46 if i%2 else -.82
                direction = np.array([cos(a),sin(a)*cos(tilt),sin(a)*sin(tilt)])
                direction *= (1. if i%2 else .78)
                h = direction[1]
            inner = (not ring and rng.random() < .15)
            d = U(1.08,1.32) if willow else U(1.32,1.64)
            speed = r*d*U(.91,1.10)*(1.07 if willow else 1.20)
            if inner:speed *= U(.48,.73)
            velocity = direction*speed
            gravity = U(2.53,3.04) if willow else U(1.89,2.55)
            life = U(2.68,4.08) if willow else U(1.24,2.07)
            life *= 1.+(.21 if willow else .13)*h
            if inner:life *= .69
            trail = U(1.10,1.76) if willow else U(.39,.77)
            time = birth + U(0.,.019) + (.035 if inner else 0.)
            dye = (PALETTE[2] if inner else PALETTE[0] if U(0,1)<.19 else tint)
            dye = dye * (1.,U(.87,1.09),U(.79,1.17))
            amount = U(.64,1.16)*energy*(1. if not inner else .88)
            star(origin,time,velocity,life,d,gravity,trail,dye*amount,
                 WILLOW if willow and not inner else PEONY)

            # A few split tips. Birth locations are real points of their parent
            # curve and carry part of its remaining momentum into the fork.
            if not inner and U(0,1)<(.125 if willow else .058):
                split = life*U(.35,.73)
                span = _travel(d,split)
                base = origin+velocity*span+[0.,-gravity*(split-span)/d,0.]
                base[0] += .058*split*split
                vin = velocity*exp(-d*split)-[0.,gravity*span,0.]
                for j in range(3):
                    v = vin*.77+rng.normal(size=3)*U(.62,1.20)
                    star(base,time+split,v,U(.33,.79),1.38,gravity,U(.19,.43),
                         (.25+.75*dye)*amount*U(.42,.85),TWIG)
            if i%14 == 0:
                q=U(.24,1.12)
                span=_travel(d,q)
                p=origin+velocity*span+[0.,-gravity*(q-span)/d,0.]
                cloud(p,time+q,r*U(.15,.34),U(1.75,3.85),
                      (dye*.41+.59)*energy*U(.007,.018))

    if which == 3:
        # A loose canopy travelling towards the viewer. Space is sampled in
        # perspective at the window where the drops cross eye level, rather
        # than in a flat, evenly illuminated plane over the image.
        for i in range(1930):
            near = i < 375
            crossing = 5.04 + (12.68-5.04)*sqrt(U(0.,1.))
            z_window = U(-.75,2.97) if near else U(-13.5,-1.65)
            depth = 4.-z_window
            u = U(-1.27,1.27)
            if near and abs(u)<.39 and U(0.,1.)<.69:
                u = (-1 if u<0 else 1)*U(.39,1.11)
            p_window=np.array([depth*.584*u,1.+depth*U(-.14,.24),z_window])
            v = np.array((U(-.72,.38)+.28*u,U(-1.85,-.3),U(2.4,6.45)))
            d,g = U(.31,.58),U(2.85,4.42)
            age = U(.85,1.55)
            span = _travel(d,age)
            p0 = p_window-v*span+[0.,g*(age-span)/d,0.]
            rgb = PALETTE[rng.choice(3,p=(.78,.06,.16))]*U(.23,.93)
            if near:rgb *= .64
            star(p0,crossing-age,v,age+U(.23,.89),d,g,
                 U(.07,.18) if near else U(.16,.42), rgb,RAIN)
    return np.array(rows,'f4'), np.array(mist,'f4')


# Uniforms are shared by all three passes. px is the NDC size of one
# framebuffer pixel. A smaller reflection target still gets a sampled core.
_VIEW = """#version 330 core
uniform mat4 viewProj;
uniform vec3 observer;
uniform vec2 px;
uniform float clockS;
uniform float waterS;
uniform float actS;
in vec4 P0;
in vec4 V0;
in vec4 A0;
vec4 projectS(vec3 p){
    p.y *= waterS;
    return viewProj*vec4(p,1.);
}
vec2 coordsS(vec4 c){return c.xy / max(c.w,.04);}
float visibilityS(vec3 p,vec4 clip){
    vec2 q=coordsS(clip);
    float reflectivity=waterS<0. ? .29 : 1.;
    float dim = smoothstep(.025,.30,p.y)*smoothstep(.35,1.37,clip.w);
    dim *= 1.-smoothstep(11.62,12.,clockS);
    if(actS==2.){
        float space=smoothstep(2.67,3.15,clockS)*(1.-smoothstep(9.10,9.60,clockS));
        dim *= 1.-.85*space*(1.-smoothstep(.25,.53,abs(q.x)));
    }
    return reflectivity*dim;
}
vec2 cornerS(int n){
    float x=(n==0||n==3||n==5)?-1.:1.;
    float y=(n==0||n==1||n==3)?-1.:1.;
    return vec2(x,y);
}
float hashS(float x){
    vec3 a = fract(vec3(x)*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
"""

_MOTION = _VIEW + """
in vec4 K0;
float spreadS(float t){
    return (1.-exp(-A0.x*t))/A0.x;
}
vec3 movingS(float t){
    float f=spreadS(t);
    vec3 p=P0.xyz+V0.xyz*f;
    p.y-=A0.y*(t-f)/A0.x;
    // Slow drift across the river. The lift charge and the rain already
    // have independently calibrated arrival points.
    if(K0.a<1.5 || K0.a>3.5){
        p.x+=.058*t*t;
        p.xz+=.018*min(1.,t)*sin(vec2(3.4,4.2)*t+vec2(68.,38.)*A0.w);
    }
    return p;
}
vec3 tailS(float age,float emitted){
    float lag=age-emitted;
    vec3 p=movingS(emitted);
    if(K0.a!=3.){
        p.x+=lag*(.16+.12*sin(5.2*emitted+82.*A0.w));
        p.y-=.18*lag*lag;
    }
    return p;
}
float shineS(vec3 p,vec4 clip){
    float v=visibilityS(p,clip);
    if(K0.a==3.){
        float away=smoothstep(.07,.48,abs(coordsS(clip).x));
        v*=mix(.31,.86,away)*smoothstep(3.03,6.75,clockS);
    }
    return v;
}
float sizeS(vec3 p){
    float res=2./(1080.*px.y);
    float d=length(p-observer);
    float lens=clamp(sqrt(21./max(d,.2)),.79,1.64);
    if(K0.a==3.) lens*=.75+.90*(1.-smoothstep(.35,3.30,d));
    return max(.83,lens*res);
}
"""

# Twenty-four curved segments in a narrow strip. Each emitted point keeps
# falling after its source has burned out, so the cut ends retreat naturally.
_STEPS = 24
_TRAIL_VS = _MOTION + """
out vec3 colorS;
out vec3 inkS;
void main(){
    float age = clockS-P0.w;
    float life=V0.w;
    float span=A0.z;
    if(age<=.001 || age>=life+span){
        gl_Position=vec4(3.,3.,2.,1.); colorS=vec3(0.); inkS=vec3(0.); return;
    }
    float side = (gl_VertexID%2==0) ? -1. : 1.;
    float f=float(gl_VertexID/2)/24.;
    float emitted=mix(min(age,life),max(0.,age-span),f);
    float old=(age-emitted)/span;
    vec3 p=tailS(age,emitted);
    vec4 c=projectS(p);
    vec2 a=coordsS(projectS(tailS(age,max(0.,emitted-.016))));
    vec2 b=coordsS(projectS(tailS(age,emitted+.016)));
    vec2 dir=(b-a)/px;
    vec2 n=vec2(-dir.y,dir.x)*inversesqrt(max(.001,dot(dir,dir)));
    float width = (K0.a==2. ? 2.65 : 2.04)*sizeS(p);
    width*=mix(1.,.73,old);
    gl_Position=c;
    gl_Position.xy+=side*n*width*px*c.w;
    float start=K0.a==2. ? .02 : .19;
    float fadeAt=K0.a==2. ? .981 : .76;
    float alive=smoothstep(.002,start,emitted)*(1.-smoothstep(life*fadeAt,life,emitted));
    float decay=exp(-3.0*old)*(1.-smoothstep(.7,1.,old));
    float power=K0.a==0.? 1.16 : K0.a==3.? .53 : K0.a==4.? .65 : .90;
    vec3 heat=mix(K0.rgb,K0.rgb*vec3(1.,.61,.27),smoothstep(.04,.94,old));
    colorS=heat*alive*decay*power*shineS(p,c);
    inkS=vec3(side,emitted*49.+A0.w*57.,old);
}
"""

_TRAIL_FS = """#version 330 core
in vec3 colorS;
in vec3 inkS;
out vec4 frag;
void main(){
    float x2=inkS.x*inkS.x;
    float grain=sin(inkS.y*2.32)*sin(inkS.y*.85);
    float trace=.84*exp(-10.2*x2)+.16*exp(-2.8*x2);
    frag=vec4(colorS*trace*(1.+grain*(.20+.38*inkS.z)),0.);
}
"""

_EMBERS = 8
_EMBER_VS = _MOTION + """
out vec3 colorS;
out vec3 shapeS;
void main(){
    float age=clockS-P0.w;
    int n=gl_VertexID/6;
    float life=V0.w;
    gl_Position=vec4(3.,3.,2.,1.);
    colorS=vec3(0.); shapeS=vec3(0.);
    if(age<=0. || age>life+1.40 || (K0.a==3. && n>1) || (K0.a==4. && n>3))return;
    float seed=A0.w*546.+float(n)*33.7;
    float r=hashS(seed);
    float s=hashS(seed+17.);
    float h=hashS(seed+27.);
    vec3 p,from;
    float radius,energy;
    vec3 rgb=K0.rgb;
    if(n==0){
        if(age>=life)return;
        p=movingS(age);
        from=movingS(max(age-(K0.a==3.? .011 : .016),0.));
        float blink=.5+.5*sin(18.*age+94.*A0.w);
        float fadeAt=K0.a==2. ? .993 : .73;
        energy=(2.55+.84*blink+3.38*pow(blink,12.))*smoothstep(0.,.061,age)
               *(1.-smoothstep(life*fadeAt,life,age));
        radius=mix(2.05,3.44,h);
        if(K0.a==4.)radius*=.78;
        if(K0.a==3.){radius*=1.21;energy*=.70;}
        rgb=mix(rgb,vec3(1.,.90,.74)*rgb.r,.42+.40*blink);
    }else{
        // Spark birth is attached to the moving point. The same hot grains
        // remain visible from frame to frame, including a reflected draw.
        float granted=K0.a==3.?1.:K0.a==4.?3.:8.;
        float born=life*(float(n-1)+.06+.92*r)/granted;
        float t=age-born;
        float burn=(.29+.89*h)*(K0.a==3.?.46:1.);
        if(t<=0. || t>=burn || born<.031)return;
        vec3 drift=vec3(.42*s-.085,.32*r-.14,.53*h-.26);
        float lag=(1.-exp(-2.45*t))/2.45;
        p=movingS(born)+drift*t+vec3(0.,-.43*t*t,0.);
        p+=(V0.xyz*exp(-A0.x*born)-vec3(0.,A0.y*spreadS(born),0.))*lag*.064;
        from=p-vec3(drift.x,drift.y-.86*t,drift.z)*.014;
        float glint=.5+.5*sin(27.*t+59.7*s);
        energy=(.42+2.70*pow(glint,5.))*smoothstep(0.,.06,t)*(1.-smoothstep(.22*burn,burn,t));
        radius=(1.60+1.14*s);
        rgb*=mix(vec3(1.,.89,.62),vec3(1.,.44,.16),t/burn);
    }
    vec4 c=projectS(p);
    if(c.w<.26 || p.y<=.018)return;
    vec2 d=(coordsS(c)-coordsS(projectS(from)))/px;
    float speed=length(d);
    vec2 tangent=speed>.01 ? d/speed : vec2(1.,0.);
    vec2 normal=vec2(-tangent.y,tangent.x);
    radius*=sizeS(p);
    float halfLen=.5*min(speed,32.*max(.75,sizeS(p)));
    vec2 uv=cornerS(gl_VertexID%6);
    vec2 q=uv*vec2(radius+halfLen,radius);
    gl_Position=c;
    gl_Position.xy+=((q.x-halfLen)*tangent+q.y*normal)*px*c.w;
    shapeS=vec3(q,halfLen)/radius;
    colorS=rgb*energy*shineS(p,c);
}
"""

_EMBER_FS = """#version 330 core
in vec3 colorS;
in vec3 shapeS;
out vec4 frag;
void main(){
    vec2 q=vec2(max(abs(shapeS.x)-shapeS.z,0.),shapeS.y);
    float d=dot(q,q);
    float core=exp(-12.*d)+.157*exp(-3.4*d);
    frag=vec4(core*colorS,0.);
}
"""


_MIST_VS = _VIEW + """
out vec3 colorS;
out vec4 cloudS;
void main(){
    gl_Position=vec4(3.,3.,2.,1.);colorS=vec3(0.);cloudS=vec4(0.);
    float age=clockS-P0.w;
    if(age<0. || age>=V0.y)return;
    float u=age/V0.y;
    bool flash=V0.w>.5;
    vec3 p=P0.xyz;
    float radius=V0.x;
    float weight;
    if(flash){
        radius*=.60+1.15*sqrt(u);
        weight=(1.-smoothstep(.014,1.,u))*exp(-3.4*u);
    }else{
        p+=vec3(.33+.13*V0.z,.12+A0.w*.11,.035)*age;
        radius*=.58+1.03*sqrt(u);
        weight=smoothstep(0.,.19,u)*(1.-smoothstep(.14,1.,u));
    }
    vec2 uv=cornerS(gl_VertexID);
    vec3 right=normalize(vec3(viewProj[0][0],viewProj[1][0],viewProj[2][0]));
    vec3 up=normalize(vec3(viewProj[0][1],viewProj[1][1],viewProj[2][1]));
    vec3 q=p+(right*uv.x+up*uv.y*(flash?1.:.83))*radius;
    gl_Position=projectS(q);
    colorS=A0.rgb*weight*visibilityS(q,gl_Position);
    cloudS=vec4(uv,flash?-1.:V0.z*52.4,age);
}
"""

_MIST_FS = """#version 330 core
in vec3 colorS;
in vec4 cloudS;
out vec4 frag;
float nh(vec2 x){
    vec3 z=fract(x.xyx*vec3(.1031,.1030,.0973));
    z+=dot(z,z.yzx+33.33);
    return fract((z.x+z.y)*z.z);
}
float noiseS(vec2 p){
    vec2 k=floor(p),s=fract(p);
    s=s*s*(3.-2.*s);
    return mix(mix(nh(k),nh(k+vec2(1.,0.)),s.x),
               mix(nh(k+vec2(0.,1.)),nh(k+vec2(1.)),s.x),s.y);
}
void main(){
    vec2 p=cloudS.xy;
    float d=dot(p,p);
    float w;
    if(cloudS.z<0.){
        w=6.8*exp(-177.*d)+.83*exp(-32.*d)+.165*exp(-4.2*d);
    }else{
        vec2 a=p*2.85+cloudS.z-vec2(.18,.25)*cloudS.w;
        float n=noiseS(a)*.58+noiseS(2.65*a+3.7)*.28+noiseS(7.3*a-1.1)*.14;
        w=(1.-smoothstep(.023,.98,d))*(.15+.94*smoothstep(.19,.87,n));
    }
    frag=vec4(colorS*w,0.);
}
"""


class Show:
    """Immutable vertex buffers. No texture units, clears or depth writes."""
    def __init__(self,ctx):
        import moderngl as gl
        self.gl=gl
        self.ctx=ctx
        self.programs=(
            ctx.program(vertex_shader=_MIST_VS, fragment_shader=_MIST_FS),
            ctx.program(vertex_shader=_TRAIL_VS,fragment_shader=_TRAIL_FS),
            ctx.program(vertex_shader=_EMBER_VS,fragment_shader=_EMBER_FS))
        self.buffers=[]
        self.batches={}
        for which in (1,2,3):
            stars,smoke=_build(which)
            particles=ctx.buffer(stars.tobytes())
            haze=ctx.buffer(smoke.tobytes())
            self.buffers.extend((particles,haze))
            start=(particles,'4f 4f 4f 4f /i','P0','V0','A0','K0')
            vapor=(haze,'4f 4f 4f /i','P0','V0','A0')
            fog,tail,tip=self.programs
            self.batches[which]=(
                (fog,ctx.vertex_array(fog,[vapor]),gl.TRIANGLES,6,len(smoke)),
                (tail,ctx.vertex_array(tail,[start]),gl.TRIANGLE_STRIP,2*(_STEPS+1),len(stars)),
                (tip,ctx.vertex_array(tip,[start]),gl.TRIANGLES,6*(_EMBERS+1),len(stars)))

    def draw(self,vp,eye,t,which,mirror=False):
        if t<0. or t>=12.:return
        ctx,gl=self.ctx,self.gl
        target=ctx.fbo
        _,_,w,h=ctx.viewport
        if w<=0 or h<=0:return
        old_depth=target.depth_mask
        matrix=np.asarray(vp,dtype='f4').T.copy().tobytes()
        observer=tuple(float(x) for x in eye)
        try:
            target.depth_mask=False
            ctx.enable(gl.BLEND)
            # Add radiance while keeping the pre-existing alpha channel.
            ctx.blend_func=(gl.ONE,gl.ONE,gl.ZERO,gl.ONE)
            for p,vao,mode,count,n in self.batches[which]:
                p['viewProj'].write(matrix)
                p['clockS'].value=float(t)
                p['waterS'].value=-1. if mirror else 1.
                p['actS'].value=float(which)
                if 'px' in p:p['px'].value=(2./w,2./h)
                if 'observer' in p:p['observer'].value=observer
                vao.render(mode=mode,vertices=count,instances=n)
        finally:
            ctx.blend_func=(gl.ONE,gl.ZERO)
            ctx.disable(gl.BLEND)
            target.depth_mask=old_depth

    def release(self):
        for group in self.batches.values():
            for _,vao,_,_,_ in group:vao.release()
        for obj in (*self.buffers,*self.programs):obj.release()
        self.batches.clear()
        self.buffers.clear()
        self.programs=()

