"""Rain on the iron footbridge. Coordinates run uphill towards negative Z."""
from functools import lru_cache
from math import pi, sin, cos, tau
import numpy as np
import moderngl as mg
from wind import seeds

RUN, RISE, COUNT = .46, .18, 24
TOP, EDGE, END = 4.68, 1.72, 20.
LAMP_Z = (10.12, 6.44, 2.76, -1., -5., -9., -13., -17., -21.)
SOFFIT_Z = (-2., -6., -10., -14., -18.)
FLOOR = 2.64


def tread(i):
    return TOP - RISE*(COUNT-1-i), RUN*(COUNT-.5-i)


def grade(z):
    return TOP - RISE*max(0., z/RUN-.5, (-END-z)/RUN-.5)


def norm(a):
    return a / np.maximum(1.e-10, np.linalg.norm(a, axis=-1, keepdims=True))


@lru_cache(None)
def geometry():
    metal, air = [], []

    def surface(p, n, kind=0, seed=0., uv=None):
        h,w = p.shape[:2]
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),2)
        a = np.empty((h,w,10),'f4')
        a[:,:,:3],a[:,:,3:6],a[:,:,6:8],a[:,:,8],a[:,:,9] = p,n,uv,kind,seed
        dest = air if kind >= 8 else metal
        dest.append(np.stack((a[:-1,:-1],a[1:,:-1],a[1:,1:],a[1:,1:],
                              a[:-1,1:],a[:-1,:-1]),2).reshape(-1,10))

    def box(x,y,z,w,h,d,kind=0,seed=0.):
        axes = np.diag([w,h,d])*.5
        for j in range(3):
            a,b = axes[(j+1)%3],axes[(j+2)%3]
            for sign in (-1,1):
                c = np.array([x,y,z])+axes[j]*sign
                surface(np.array([[c-a-b,c+a-b],[c-a+b,c+a+b]]),
                        np.eye(3)[j]*sign,kind,seed)

    def tube(path,r,kind=0,sides=7):
        path = np.asarray(path,float)
        tangent = norm(np.gradient(path,axis=0))
        ref = [1,0,0] if abs(tangent[:,0]).max()<.95 else [0,0,1]
        a = norm(np.cross(tangent,ref))
        b = np.cross(tangent,a)
        u = np.linspace(0,tau,sides+1)[None,:,None]
        n = np.cos(u)*a[:,None]+np.sin(u)*b[:,None]
        surface(path[:,None]+np.broadcast_to(r,(len(path),))[:,None,None]*n,n,kind)

    def lathe(x,y,z,profile,kind=0):
        h,r = np.array(profile).T
        a = np.linspace(0,tau,13)
        circle = np.stack([np.cos(a),0*a,np.sin(a)],1)
        p = [x,y,z]+r[:,None,None]*circle+np.outer(h,[0,1,0])[:,None]
        n = norm(np.gradient(h)[:,None,None]*circle-np.outer(np.gradient(r),[0,1,0])[:,None])
        surface(p,n,kind)

    # Paired boards, nosings and risers. The two flights face one another.
    for i in range(COUNT):
        y,z = tread(i)
        for sign in (1,-1):
            mid = z if sign==1 else -END-z
            for j in (-1,1):
                box(0,y-.036,mid+j*RUN/4,3.58,.072,RUN/2-.004,1,i*2+j)
            box(0,y-.118,mid+sign*.193,3.5,.115,.036,1,i)
            box(0,y-.023,mid+sign*.227,3.57,.034,.012,0)
    for j in range(100):
        box(0,TOP-.05,-.1-.20*j,3.58,.1,.196,1,j)
    for z in (11.04+3,-END-11.04-3):
        box(0,.24,z,8,.48,6,2)
    # Cast stringers and the shallow spandrels under the deck.
    for x in (-EDGE,EDGE):
        for z1,z2 in [(RUN*COUNT,0),(0,-END),(-END,-END-COUNT*RUN)]:
            low,high = grade(z1)-.22,grade(z2)-.22
            for off,r in [(-.089,.048),(.089,.048),(0,.103)]:
                tube([(x,low+off,z1),(x,high+off,z2)],r)
            for dy,r in [(.14,.021),(.84,.016),(1.04,.039)]:
                tube([(x,low+.22+dy,z1),(x,high+.22+dy,z2)],r,sides=10)
            count = round(abs(z2-z1)/.46)
            for j in range(count+1):
                z = z1+(z2-z1)*j/count
                y = low+.22+(high-low)*j/count
                main = j%4==0
                tube([(x,y-.21,z),(x,y+1.04,z)],.035 if main else .014)
                if main:
                    lathe(x,y,z,[(0,.078),(.095,.078),(.12,.046),(.20,.035),
                                 (.24,.056),(.27,.032),(.91,.032),(.95,.057),(1,.035)])
                if j==count: continue
                # A pair of curved iron leaves between adjacent pickets.
                u = np.linspace(0,1,12)
                for s in (-1,1):
                    dz = (z2-z1)/count*(.5+s*.47*np.sin(pi*u)**1.35)
                    tube(np.stack([0*u+x,y+.15+.69*u+dz*(high-low)/(z2-z1),z+dz],1),.009,sides=5)
        for z0,z1 in [(0,-12),(-12,-20)]:
            u = np.linspace(0,1,61)
            z = z0+(z1-z0)*u
            y = 1.14+2.94*(4*u*(1-u))**.73
            for offset,r in [(0,.12),(-.21,.048)]:
                tube(np.stack([0*z+x,y+offset,z],1),r)
            for j in range(3,60,3):
                tube([(x,y[j],z[j]),(x,TOP-.25,z[j])],.032)
        for z in [0,-12,-20,5.52,-25.52]:
            h = grade(z)-.13
            box(x,.45,z,.82,.9,.86,2)
            box(x,h*.5,z,.28,h,.31)
            box(x,h-.16,z,.43,.26,.59)
        for z in LAMP_Z:
            y = grade(z)
            lathe(x,y,z,[(0,.085),(1.08,.06),(1.14,.088),(1.20,.04),
                          (2.12,.035),(2.22,.11),(2.26,.09)])
            lathe(x,y,z,[(2.25,.085),(2.31,.14),(2.52,.177),(2.65,.16)],3)
            lathe(x,y,z,[(2.65,.21),(2.69,.21),(2.79,.056),(2.88,0)])
            for a in np.arange(6)*tau/6:
                tube([(x+r*cos(a),y+h,z+r*sin(a)) for r,h in
                      [(.09,2.24),(.151,2.31),(.184,2.52),(.17,2.67)]],.009,sides=5)
            surface(np.broadcast_to([x,y+2.46,z],(2,2,3)),[0,0,1],8,1.05)
        # Low, hooded lamps on the crossbeams light the arch from within.
        for z in SOFFIT_Z:
            xx = x*.86
            lathe(xx,3.85,z,[(.16,.03),(.20,.03),(.26,.03),(.64,.03)])
            lathe(xx,3.85,z,[(.085,.175),(.126,.174),(.20,.045)])
            lathe(xx,3.85,z,[(-.118,.024),(-.09,.075),(.04,.113),(.09,.091)],3)
            surface(np.broadcast_to([xx,3.85,z],(2,2,3)),[0,0,1],8,.91)
    for z in np.arange(0,-END-.1,-1.):
        box(0,TOP-.21,z,3.5,.22,.085)
    def facade(side,x,z,w,depth,floors,seed,near):
        # Bay centres share their pitch with the window shader.
        face = x-side*w*.5
        top = 1+floors*FLOOR
        bays = 3 if depth<5.75 else 4
        pitch = depth/bays
        box(x,top-.13,z,w+.29,.19,depth+.35,6,seed)
        box(x,top+.035,z,w+.51,.105,depth+.54,6,seed)
        box(x,1.34,z,w+.18,.44,depth+.16,2)
        if not near:return
        for floor in range(floors):
            y = 1+FLOOR*(floor+.5)
            box(face-side*.054,y-1.19,z,.16,.098,depth+.075,6)
            for bay in range(bays):
                center = z+(bay+.5-.5*bays)*pitch
                # Recessed sash between paired jambs, lintel and projecting sill.
                for sign in (-1,1):
                    box(face-side*.036,y,center+sign*.365*pitch,.105,1.72,.07,6)
                box(face-side*.066,y+.86,center,.17,.106,pitch*.83,6)
                box(face-side*.097,y-.86,center,.23,.105,pitch*.82,6)
                if floor==0 or (bay+int(seed)+floor//3)%3:continue
                width = 1.07*pitch
                box(face-side*.45,y-1.,center,1.04,.135,width,6)
                for off in (-.8,-.27):
                    box(face-side*.94,y+off,center,.045,.048,width)
                    for sign in (-1,1):
                        box(face-side*.47,y+off,center+sign*.5*width,.94,.044,.044)
                for j in range(8):
                    box(face-side*.94,y-.6,center+width*(j/7-.5),.027,.70,.027)
                for sign in (-1,1):
                    box(face-side*.24,y-1.15,center+sign*.38*width,.51,.22,.11,6)

    # Quays, warehouses, recessed towers, mechanical penthouses, aerials.
    (a,b,c,d,e,f,g,h,k,l),_ = seeds(168,3160)
    for side in (-1,1):
        box(side*39,.56,-8,46,1.12,158,2)
        box(side*16.25,1.2,-8,.6,.36,158,2)
        for row in range(4):
            for j in range(21):
                i = (side>0)*84+21*row+j
                x = side*(21+11*row+1.8*a[i])
                z = -81+j*7.45+.65*b[i]+row*1.14
                w,depth = 6+2*c[i],4.6+2.4*d[i]
                y = 4.8+3*row+(9+12*row)*e[i]**2
                # An avenue between blocks opens a sightline down the eastern quay.
                if side>0 and abs(z+5.6+x/.53)<6.+row*2.:
                    continue
                seed = f[i]*89
                floors = max(2,round(y/FLOOR))
                # Low boathouses beside the avenue, stepped back towards the skyline.
                quayside = side>0 and z<-20 and .16 < x/(-5.-z) < 1.18
                if quayside:
                    floors = min(floors,1+row+int(abs(z+5+x/.53)>22.))
                y = FLOOR*floors
                box(x,1+y/2,z,w,y,depth,4,seed+(100 if depth<5.75 else 0))
                if row<2:facade(side,x,z,w,depth,floors,seed,row==0)
                top = 1+y
                if g[i]>.39 and not quayside:
                    h1 = 1.7+.19*y
                    box(x,top+h1*.5,z,w*.72,h1,depth*.75,4,seed)
                    top += h1
                box(x+.42,top+.42,z-.27,w*.36,.84,depth*.37,2)
                if not quayside and k[i]>.73: tube([(x,top,z),(x,top+2+4*l[i],z)],.047)
                if row==0 and h[i]>.68 and floors>1:
                    box(x-side*(w/2+.24),y*.6,z+depth*.28,.25,3.2,.57,5,seed)
    # Rain is fixed in world space, including during the barrel roll.
    a,b,c,d,e,*_ = seeds(13500,3161)[0]
    drops = np.stack([32*a-16,18*b,58*c-33],1)
    quad = np.array([[-1,-1],[-1,1],[1,1],[1,1],[1,-1],[-1,-1]])
    rain = np.empty((len(a),6,10),'f4')
    rain[:,:,:3],rain[:,:,3:6] = drops[:,None],np.stack([d,e,a],1)[:,None]
    rain[:,:,6:8],rain[:,:,8],rain[:,:,9] = quad,9,b[:,None]
    air.append(rain.reshape(-1,10))
    return np.vstack(metal),np.vstack(air)

_VERTEX = """#version 430
in vec3 pos,nor;
in vec2 uv,tag;
uniform mat4 vp;
uniform float flip,t;
uniform vec3 eye;
out vec3 P,N;
out vec2 U;
flat out vec2 T;
void main(){
    P=pos; N=nor; U=uv; T=tag;
    vec3 right=normalize(vec3(vp[0][0],vp[1][0],vp[2][0]));
    vec3 up=normalize(vec3(vp[0][1],vp[1][1],vp[2][1]));
    vec3 F=vec3(1.,flip,1.);
    if(tag.x>8.5){
        float clock=t*(5.6+nor.x*2.9);
        P.y=mod(pos.y-clock,18.);
        P.x+=.073*(pos.y-P.y);
        P.z+=.028*(pos.y-P.y);
        vec3 down=vec3(.073,-1.,.028);
        vec3 side=cross(down,eye*F-P);
        P+=side/max(.001,length(side))*uv.x*(.0015+.003*nor.y)
            +uv.y*down*(.042+.063*nor.x);
    }else if(tag.x>7.5){
        U=2.*uv-1.;
        P+=F*(right*U.x+up*U.y)*tag.y;
    }
    gl_Position=vp*vec4(P*F,1.);
}"""

_SHARED = """#version 430
in vec3 P,N;
in vec2 U;
flat in vec2 T;
out vec4 col;
uniform sampler2D noiseTex;
uniform vec3 eye,handPos,rosePos;
uniform vec4 guide;
uniform float flip,t,dye,storm,turn;
uniform float street[9];
const vec3 amber=vec3(1.,.545,.208);
const vec3 flame=vec3(1.,.684,.326);
float n(vec2 p){return texture(noiseTex,p/512.).r;}
float hash(vec2 v){
    vec3 p=fract(v.xyx*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float grade(float z){return 4.68-.18*max(0.,max(z,-20.-z)/.46-.5);}
vec3 lamp(vec3 p,bool low){
    float z=low?clamp(-2.+4.*floor((p.z+4.)*.25),-18.,-2.):
        (p.z>0.88?2.76+3.68*clamp(floor((p.z-.92)/3.68),0.,2.):
         clamp(-1.+4.*floor((p.z+3.)*.25),-21.,-1.));
    return vec3((p.x<0.?-1.:1.)*(low?1.4792:1.72),low?3.85:grade(z)+2.46,z);
}
vec3 mist(vec3 c,float d){
    float h=exp(-max(0.,P.y-1.)*.14);
    vec3 fog=mix(vec3(.009,.023,.066),vec3(.037,.086,.139),h);
    fog+=turn*vec3(.033,.019,.014)*h;
    return mix(c,fog,1.-exp(-d*(.010+.010*h)));
}
"""
_OPAQUE = _SHARED + """
vec3 rooms(vec2 uv,float key,float blur){
    vec2 grid=vec2(uv.x,(uv.y-1.)/2.64);
    vec2 cell=floor(grid),f=abs(fract(grid)-.5);
    float r=hash(cell+key),floorLight=hash(vec2(cell.y,key));
    float aa=clamp(blur+.5*length(fwidth(grid)),.01,.31);
    vec2 win=1.-smoothstep(vec2(.344,.305)-aa,vec2(.344,.305)+aa,f);
    float sash=min(f.x,abs(fract(grid.y)-.664)*1.35);
    float mullion=mix(.16,1.,smoothstep(.007,.025+aa,sash));
    float reveal=min(.344-f.x,.305-f.y);
    float moulding=1.-smoothstep(.014,.038+aa,abs(reveal+.021));
    float blinds=1.-.62*smoothstep(.08,.12,f.y)*step(.76,hash(cell+key+16.));
    float on=step(r,.42+.24*step(.53,floorLight)+.14*fract(key*31.));
    float hue=hash(cell+41.+key);
    vec3 tint=mix(amber,flame,hash(cell+27.));
    if(hue>.925)tint=vec3(.16,.79,1.);
    else if(hue<.062)tint=vec3(1.,.126,.345);
    vec3 wall=mix(vec3(.012,.019,.035),vec3(.042,.062,.09),floorLight*.4+.6*fract(key*71.));
    wall*=.74+.37*n(grid*vec2(24.,12.));
    wall+=moulding*vec3(.024,.029,.034);
    float curtain=.72+.28*smoothstep(.14,.46,fract(grid.x)+.16*r);
    float intensity=on*(.29+1.28*pow(hash(cell+key+3.),3.))*(1.+.22*turn);
    vec3 room=vec3(.006,.019,.035)+tint*intensity*blinds*curtain*mullion;
    return mix(wall,room,win.x*win.y)+tint*intensity*.048*exp(-19.*abs(reveal));
}
vec3 wet(vec3 V,vec3 Nw){
    vec2 p=P.xz;
    float knot=n(p*vec2(1.3,11.)+T.y);
    float grain=n(p*vec2(3.8,174.)+knot*2.2);
    float pool=smoothstep(.32,.66,n(p*3.)*.72+.28*knot);
    vec2 m=p*3.6,cell=floor(m);
    float seed=hash(cell);
    float age=fract(t*1.27+seed*18.);
    vec2 off=fract(m)-.24-.51*vec2(seed,hash(cell+12.));
    float wave=length(off)-.36*age;
    float ring=sin(100.*wave)*exp(-abs(wave)*37.)*(1.-age);
    vec2 slope=(vec2(grain,knot)-.5)*vec2(.033,.073)*(1.-.76*pool)
              +.044*off/max(.01,length(off))*ring;
    vec3 R=reflect(-V,normalize(Nw+vec3(slope.x,0.,slope.y)));
    float side=R.x<0.?-1.:1.;
    float ray=(side*18.-P.x)/(side*max(.05,abs(R.x)));
    vec3 q=P+ray*R;
    vec3 sky=mix(vec3(.025,.081,.153),vec3(.005,.013,.044),smoothstep(.0,.55,R.y));
    vec3 windows=rooms(vec2(q.z*.61,q.y),3.+floor(q.z/8.),.14);
    vec3 reflectedLight=mix(sky,windows,(1.-smoothstep(8.,18.,q.y))*(1.-smoothstep(45.,95.,ray)));
    float railZ=P.z+R.z*(side*1.72-P.x)/(side*max(.03,abs(R.x)));
    float railH=P.y+R.y*abs(1.72*side-P.x)/max(.03,abs(R.x))-grade(railZ);
    float rail=1.-smoothstep(.01,.055,abs(fract(railZ/.46+.5)-.5)*.46);
    reflectedLight*=1.-.77*max(rail,1.-smoothstep(.02,.07,abs(railH-1.04)))*step(railH,1.10);
    for(int j=0;j<2;j++){
        vec3 d=(j==0?handPos:rosePos)-P;
        float hit=max(0.,dot(d,R));
        vec3 delta=(d-R*hit)*(j==0?vec3(1.,1.5,.53):vec3(1.));
        float mask=exp(-dot(delta,delta)/(j==0?.028:.050))*step(.005,d.y);
        reflectedLight=mix(reflectedLight,mix(vec3(.045,.25,.71),vec3(.74,.019,.062),j==0?dye:1.),mask*.85);
    }
    // A moving red reflection leads the hand across the boards.
    vec3 toLeaf=guide.xyz-P;
    float path=dot(toLeaf,R);
    vec3 miss=toLeaf-path*R;
    float radius=guide.w+.033*max(0.,path);
    float echo=exp(-dot(miss,miss)/(radius*radius))*smoothstep(.01,.13,path);
    reflectedLight=mix(reflectedLight,vec3(.78,.014,.038),.88*echo*step(0.,toLeaf.y));
    // Stretch each mirrored lamp along the viewing ray in the wet film.
    float wash=0.;
    for(int j=0;j<9;j++){
        float z=street[j],h=grade(z)+2.46-P.y;
        if(h<0.)continue;
        for(int k=0;k<2;k++){
            vec2 L=vec2(k==0?1.72:-1.72,z);
            float height=max(.02,eye.y-P.y);
            vec2 specPoint=mix(eye.xz,L,height/(height+h));
            vec2 dp=p-specPoint;
            float farD=length(L-eye.xz);
            vec2 viewAxis=(L-eye.xz)/max(.001,farD);
            vec2 crossAxis=vec2(-viewAxis.y,viewAxis.x);
            float dx=dot(dp,crossAxis)+(.013+.044*pool)*(grain-.5)+.026*ring;
            float dz=dot(dp,viewAxis);
            float spread=.04+.0055*farD;
            float along=.68+.245*farD;
            float stripe=exp(-abs(dx)/spread-abs(dz)/along);
            float core=exp(-2.6*abs(dx)/spread-3.*abs(dz)/along);
            wash+=(.36*stripe+.97*core)/(1.+.013*farD*farD);
        }
    }
    reflectedLight+=flame*(wash/(1.+.34*wash))*(.65+1.12*pool+.48*grain)*(1.+.36*turn);
    float edge=min(U.x,1.-U.x);
    float nail=length(vec2(abs(P.x)-1.565,(U.x-.5)*.21));
    float occlusion=.47+.53*smoothstep(.0,.06,edge);
    vec3 wood=mix(vec3(.025,.018,.017),vec3(.095,.072,.068),grain*.63+.37*knot);
    float fres=.09+.83*pow(1.-clamp(dot(Nw,V),0.,1.),3.);
    float castZ=P.z-.48*(1.72-P.x);
    float shadow=1.-smoothstep(.014,.052,abs(fract(castZ/.46+.5)-.5)*.46);
    vec3 c=wood*vec3(.44,.63,.79)*(.46+.75*knot)*(1.-.64*shadow);
    c+=reflectedLight*(.44+.56*pool)*fres+vec3(.09,.20,.29)*ring*ring*pool;
    c+=vec3(.18,.29,.36)*(1.-smoothstep(.007,.013,nail));
    return c*occlusion;
}
void main(){
    vec3 delta=eye*vec3(1.,flip,1.)-P;
    float dist=length(delta);
    vec3 V=normalize(delta),v=normalize(N);
    if(dot(v,V)<0.)v=-v;
    vec3 light=normalize(vec3(.82,.53,-.394)),ice=vec3(.41,.70,1.);
    float diff=max(0.,dot(light,v)),rim=pow(1.-clamp(dot(V,v),0.,1.),3.);
    float m=n(P.xz*23.+P.y*15.);
    vec3 c;
    if(T.x>5.5){
        c=vec3(.048,.063,.085)*(.65+.65*diff+.26*m);
        c+=flame*.069*max(0.,-v.y)+ice*.052*rim;
    }else if(T.x>4.5){
        float slot=smoothstep(.18,.29,abs(fract(P.y*2.6)-.5));
        c=mix(vec3(.075,1.03,1.50),vec3(1.16,.104,.39),step(.5,fract(T.y)))*(.12+.88*slot);
    }else if(T.x>3.5){
        float bays=mod(T.y,1.)<.5?4.:5.;
        float faceCoord=abs(v.x)>.5?U.y*(T.y>=100.?3.:4.):U.x*bays;
        vec2 wall=vec2(faceCoord,P.y);
        c=rooms(wall,mod(T.y,100.),.0)*(.79+.21*abs(v.x));
        if(abs(v.y)>.5)c=vec3(.018,.029,.048)*(.62+m);
    }else if(T.x>2.5){
        float milk=.76+.22*n(P.zy*24.+P.x*46.);
        float mantle=pow(max(0.,dot(V,v)),3.)*(1.-.48*abs(U.y-.54));
        float fleck=.88+.12*cos(U.x*37.699);
        c=mix(amber,flame,mantle)*(.85+1.62*mantle)*milk*fleck*(1.+.14*turn);
    }else{
        float base=.18+1.26*diff;
        vec3 patina=mix(vec3(.016,.028,.038),vec3(.036,.069,.067),m);
        if(T.x>1.5)patina=vec3(.065,.079,.093)*(.35+.65*m);
        if(T.x>.5 && T.x<1.5)patina=vec3(.076,.048,.037)*(.43+.57*m);
        c=patina*ice*base+ice*(.043*rim+.18*pow(max(0.,dot(reflect(-V,v),light)),37.));
        if(T.x>.5 && T.x<1.5 && N.y>.9)c=wet(V,v);
        bool low=P.z<0. && P.z>-20. && P.y<4.51;
        vec3 source=lamp(P,low);
        for(int j=0;j<2;j++){
            vec3 L=source-P;
            source.x*=-1.;
            float r=dot(L,L);
            vec3 dir=L/max(.001,length(L));
            float spec=pow(max(0.,dot(dir,reflect(-V,v))),48.);
            float wrap=.021+.117*max(0.,dot(v,dir))+.094*rim;
            c+=flame*(wrap+1.12*spec)*(1.+.38*turn)/(1.+(low?.72:.33)*r);
        }
        if(low)c+=vec3(.018,.038,.069)*(.52+turn)*(.75+.25*m);
        c*=.34+.66*smoothstep(.0,.73,P.y);
    }
    col=vec4(mist(c,dist),1.);
}"""

_AIR = _SHARED + """
void main(){
    float dist=length(eye*vec3(1.,flip,1.)-P);
    if(T.x>8.5){
        if(P.y<.015 || (abs(P.x)<1.80 && P.z<11.04 && P.z>-31.04 && P.y<grade(P.z)))discard;
        float a=(1.-abs(U.x))*(1.-U.y*U.y)*smoothstep(.56,2.8,dist);
        bool low=abs(P.x)>1.8 && P.y<4.5 && P.z<0. && P.z>-20.;
        vec3 d=lamp(P,low)-P;
        float width=.51+.36*clamp(d.y,0.,3.);
        float pool=exp(-dot(d.xz,d.xz)/(width*width)-.19*d.y*d.y)*smoothstep(-.6,.1,d.y);
        float edge=smoothstep(.05,.82,abs(U.x));
        float glint=clamp(pool*(1.28+1.65*edge),0.,1.);
        vec3 rain=mix(vec3(.34,.53,.78),flame*(1.16+.91*edge),glint);
        col=vec4(rain,min(.87,a*(.22+.36*N.y+.46*pool)*storm*exp(-.038*dist)));
    }else{
        float r=length(U);
        float glow=(.42*exp(-8.*r)+.105*exp(-3.4*r))*(1.-smoothstep(.64,1.,r));
        col=vec4(1.15,.605,.218,glow*(1.16+.35*turn)*smoothstep(.35,1.45,dist));
    }
}"""


class Span:
    def __init__(self,c):
        self.ctx = c
        self.programs = [c.program(vertex_shader=_VERTEX,fragment_shader=f)
                         for f in (_OPAQUE,_AIR)]
        self.vaos = [c.vertex_array(p,[(c.buffer(g.tobytes()),'3f 3f 2f 2f',
                                         'pos','nor','uv','tag')])
                     for p,g in zip(self.programs,geometry())]

    def draw(self,vp,eye,q,t,part,flip=1.):
        from camera import put
        put(self.programs[part],vp=np.asarray(vp),eye=tuple(eye),flip=float(flip),
            t=float(t),noiseTex=4,handPos=tuple(q.palm),rosePos=tuple(q.flower),
            dye=float(q.dye),storm=float(q.storminess),turn=float(q.turnLight),
            street=LAMP_Z,guide=(*q.guide,q.guideRadius))
        if part:
            self.ctx.enable(mg.BLEND | mg.DEPTH_TEST)
            self.ctx.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        self.vaos[part].render(mg.TRIANGLES)
        if part:
            self.ctx.disable(mg.BLEND)
