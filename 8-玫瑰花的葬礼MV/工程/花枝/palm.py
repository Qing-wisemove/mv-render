"""A hand as one smooth living surface, dressed in long petals. Solved per pixel from its own bones, so the back runs into the fingers without a seam.
s.palms holds dicts: J (4x5x3 finger joints from the wrist end to the tip), T (4x3 thumb), M (U,F,B columns), W wrist, A forearm direction, scale, k, bright, seed, ref."""
import numpy as np, moderngl as mg
V='''#version 430
in vec3 q;uniform vec3 lo,hi;uniform mat4 vp;uniform float flip;out vec3 X;
void main(){X=mix(lo,hi,q);gl_Position=vp*vec4(X*vec3(1.,flip,1.),1.);}'''
F='''#version 430
in vec3 X;out vec4 col;
uniform vec3 eye,sun,keyC,W,A,U,Fw,B;uniform vec3 J[24];uniform mat4 vp,lightVP;uniform float flip,scale,k,bright,seed,lightness,velour,time,fill,numb,gone,warm;uniform vec3 lamp;
uniform sampler2DShadow shade;uniform sampler2D noiseTex;
const float R[5]=float[5](.0205,.0228,.0184,.0157,.0118);
const float RT[4]=float[4](.0270,.0232,.0196,.0130);
const float FAT[4]=float[4](.98,1.03,1.,.87);
float n(vec2 x){return texture(noiseTex,x/512.).r;}
float smin(float a,float b,float h){float e=max(h-abs(a-b),0.)/h;return min(a,b)-e*e*h*.25;}
// a bone with flesh on it: slimmer in the middle, round at the joints
float seg(vec3 p,vec3 a,vec3 b,float r0,float r1,float waist){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-mix(r0,r1,h)+waist*sin(3.14159*h);}
float cut(vec3 p){
    // the forearm ends in the points of its petals
    float s=dot(p-W,A);vec3 q=p-W-A*s;float an=atan(dot(q,cross(A,U)),dot(q,U));
    return s-(.105+.050*abs(sin(an*2.5+seed))-.035*abs(sin(an*1.5+1.7)));
}
float hand(vec3 p){
    float palm=1e3;
    for(int i=0;i<4;i++)palm=smin(palm,seg(p,J[i*5],J[i*5+1],R[0],R[1]*FAT[i],.0010),.030);
    palm=smin(palm,seg(p,W+U*.012-B*.006,J[21]-B*.004,.0265,.0215,0.),.034);                         // ball of the thumb... the side follows U
    palm=smin(palm,seg(p,W-U*0.-B*.014,.5*(J[15]+J[16])-B*.012,.0240,.0200,0.),.030);                // heel of the hand
    vec3 e=W+A*.20;
    float arm=smin(seg(p,W+U*.0145,e+U*.0170,.0235,.0265,0.),seg(p,W-U*.0145,e-U*.0170,.0235,.0265,0.),.030);
    palm=smin(palm,arm,.040);
    float d=1e3;
    for(int i=0;i<4;i++){
        float f=FAT[i];int o=i*5;
        float a=seg(p,J[o+1],J[o+2],R[1]*f*.93,R[2]*f,.0012);
        a=smin(a,seg(p,J[o+2],J[o+3],R[2]*f,R[3]*f,.0011),.010);
        a=smin(a,seg(p,J[o+3],J[o+4],R[3]*f,R[4]*f,.0004),.009);
        d=min(d,smin(palm,a,.022));
    }
    float th=seg(p,J[20],J[21],RT[0],RT[1],0.);th=smin(th,seg(p,J[21],J[22],RT[1],RT[2],.0014),.014);th=smin(th,seg(p,J[22],J[23],RT[2],RT[3],.0010),.008);
    d=min(d,smin(palm,th,.034));
    return max(d,cut(p)*.6);
}
vec3 grad(vec3 p){vec2 e=vec2(.0011,-.0011);return normalize(e.xyy*hand(p+e.xyy)+e.yyx*hand(p+e.yyx)+e.yxy*hand(p+e.yxy)+e.xxx*hand(p+e.xxx));}
float lit(vec3 P,vec3 N){vec3 p=(lightVP*vec4(P+N*.004,1.)).xyz*.5+.5;if(max(abs(p.x-.5),abs(p.y-.5))>.497||p.z>.998||p.z<.002)return 1.;p.z-=.0009;vec2 du=vec2(.0007,0.);
    return .25*(texture(shade,p+du.xyy)+texture(shade,p-du.xyy)+texture(shade,p+du.yxy)+texture(shade,p-du.yxy));}
// where on which petal: x along it 0..1, y angle round the bone from its back, z how close the neighbouring petal is, w a number of its own
vec4 chart(vec3 p){
    float best=1e3,next=1e3;vec4 c=vec4(0.);int own=-1;
    for(int i=0;i<5;i++){int m=i<4?4:3,o=i<4?i*5:20;float mine=1e3;vec4 cc=vec4(0.);
        for(int j=0;j<m;j++){
            vec3 a=J[o+j],b=J[o+j+1];if(i==4&&j==3)break;
            vec3 ba=b-a,pa=p-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);float r=i<4?mix(R[j],R[j+1],h)*FAT[i]:mix(RT[j],RT[j+1],h);
            float d=length(pa-ba*h)-r;if(d<mine){mine=d;
                vec3 t=normalize(ba),sd=normalize((i<4?U:B)-t*dot(i<4?U:B,t)),dn=cross(t,sd);if(i<4){dn*=sign(dot(cross(Fw,U),B));}else dn*=-sign(dot(dn,U)+1e-4);
                vec3 q=pa-ba*h;float an=atan(dot(q,sd),dot(q,dn));
                float x;float base;
                if(i<4&&j==0){x=h*.62;base=0.;}else if(i<4&&j==1){x=.62+.38*h;base=0.;}else if(i==4&&j<2){x=j==0?.5*h:.5+.5*h;base=0.;}else{x=h;base=float(j);}
                bool last=(i<4&&j==3)||(i==4&&j==2);
                float bend=(i<4&&j==0)?0.:.105*an*an*((i<4&&j==1)?.38*h+.0:1.);
                float u=x+bend;if(!last&&u>1.){u-=1.;base+=1.;}
                cc=vec4(last?min(u,1.):u,an,0.,float(i)*3.7+base*1.9+(last&&u<1.?0.:0.));
            }
        }
        if(mine<best){next=best;best=mine;c=cc;}else next=min(next,mine);
    }
    c.z=next-best;return c;
}
void main(){
    vec3 m=vec3(1.,flip,1.),o=eye*m,dir=X-o;float far=length(dir);dir/=far;
    float t=max(0.,far-length(vec3(1.4*scale)));vec3 oo=o/scale;float T=t/scale,end=far/scale;float d=1.;bool hit=false;
    // enter the box
    for(int i=0;i<72;i++){d=hand(oo+dir*T);if(d<.00035){hit=true;break;}T+=d*.86;if(T>end)break;}
    if(!hit&&d>.0016)discard;
    vec3 p=oo+dir*T,P=p*scale,N=grad(p),Vv=-dir;
    float reach=dot(p-W,Fw)/.50,no=n(p.xy*260.+seed*31.)*.5+n(p.zy*170.)*.5;
    float edge_=reach+.22+.42*(no-.5);if(edge_>k*1.45)discard;
    float gon=1.-gone*1.55+.42*(no-.5)-.10;if(gone>.001&&reach>gon)discard;                      // it goes from the finger ends towards the wrist
    vec4 c=chart(p);float v=c.x,id=fract(c.w*.37+seed*.13);
    // light veins, few and long, following the petal
    float fan=c.y*(1.15-.35*v),vein=pow(.5+.5*sin(fan*9.+1.4*sin(v*3.+id*6.)),5.),mid=exp(-abs(c.y)*9.)*(1.-v*.7);
    float lip=smoothstep(.93,.985,v)*smoothstep(1.02,.99,v),under=exp(-v*13.);
    bool inner=cut(p)>-.0012;
    float ao=clamp(.35+.65*(hand(p+N*.020)/.020),0.,1.)*clamp(.45+.55*(hand(p+N*.055)/.055),0.,1.);
    vec3 L=sun;float l=dot(N,L);
    float self=1.;{float s=.012;for(int i=0;i<9;i++){float q=hand(p+L*s+N*.003);self=min(self,9.*q/s);s+=clamp(q,.006,.03);}self=clamp(self,0.,1.);self=self*self*(3.-2.*self);}
    float seen=lit(P,N)*self;
    float thick=clamp(hand(p+L*.034)/.034+.55,0.,1.);                                                // light comes through the edges of the fingers
    float turn=.58+.42*N.y,rim=pow(1.-clamp(dot(Vv,N),0.,1.),2.6),spec=max(0.,dot(reflect(-L,N),Vv));
    float soft=n(p.xy*60.+id*80.);
    vec3 sky=mix(vec3(.003,.040,.270),vec3(.02,.198,.625),.35+.4*id);
    vec3 base=mix(sky,vec3(.26,.53,1.),(.06+.50*smoothstep(.0,1.,v))*.62);
    base*=.86+.16*soft+.26*vein*smoothstep(.0,.4,v)+.10*mid;base*=1.-.16*under;
    vec3 cream=vec3(.45,.84,1.);vec3 key=mix(vec3(1.,.94,.9),min(vec3(1.35),keyC),.52);
    float wrap=smoothstep(-.35,1.,l);
    vec3 C=base*(.09+.22*turn+.16*max(0.,dot(N,normalize(vec3(-1.,1.,.25)))))*ao;
    C+=key*base*(1.05*wrap*wrap*wrap*(.12+.88*seen)+.26*thick*(1.-wrap)*ao);
    C+=base*(.30*fill*(.4+.6*ao));
    C+=cream*(.16*rim*(.35+.65*ao)+.13*lip*(.3+.7*wrap)+.020*mid);
    C+=key*(.075*pow(spec,9.)+.10*pow(spec,38.))*(.25+.75*seen);
    C*=mix(vec3(1.),vec3(.69,1.11,1.28),velour);
    C+=vec3(.033,.51,1.6)*velour*(.10*lip+.05*rim)*(.3+.7*seen);
    float seam=smoothstep(.010,.0,c.z);C*=1.-.20*seam*step(.02,c.z+.02);
    if(warm>.001){vec3 q=lamp-P;float d2=dot(q,q);vec3 ld=q/sqrt(d2);float w=max(0.,dot(N,ld)*.75+.25),thru=exp(-7.*max(0.,hand(p+ld*.030)/.030+1.))*.5;C+=warm*vec3(1.9,.72,.20)*(w+thru)*(.10+.9*base.zzz)*.075/(.025+d2)*(.35+.65*ao);}
    // the feeling leaves the hand from the finger ends inwards: the blue turns to ash
    float pale=smoothstep(1.12-numb*1.5,1.42-numb*1.5,reach+.10*(no-.5));float lum=dot(C,vec3(.25,.45,.30));C=mix(C,vec3(.66,.78,1.)*lum*.80,pale*.84);
    if(inner)C=vec3(.004,.022,.095)*(.6+.8*turn);
    C*=bright*lightness;
    float pk=max(C.r,max(C.g,C.b));C*=mix(1.,.50,smoothstep(.30,1.20,pk));
    if(flip<0.)C*=.91;if(any(isnan(C)))C=vec3(0.);
    vec4 z=vp*vec4(P*m,1.);gl_FragDepth=clamp(.5+.5*z.z/z.w,0.,1.);col=vec4(C,1.);
}'''
class Palm:
    def __init__(s,c):
        s.c=c;s.p=c.program(vertex_shader=V,fragment_shader=F)
        q=np.array([[x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)],'f4');f=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
        s.v=c.vertex_array(s.p,[(c.buffer(q.tobytes()),'3f','q')],c.buffer(np.array(f,'i4').tobytes()))
    def draw(s,put,palms,flip=1.,**u):
        c=s.c;c.enable(mg.DEPTH_TEST|mg.CULL_FACE);c.disable(mg.BLEND);put(s.p,flip=flip,**{k:v for k,v in u.items() if k in s.p})
        for h in palms:
            k,lu,R,c0,c1=state(h);at=lambda q:c1+(np.asarray(q)-c0)@R.T
            if k<=.01:continue
            sc=h['scale'];P=at(np.concatenate([h['J'].reshape(-1,3),h['T']]));W=at(h['W']);A=R@h['A'];e=W+A*sc*.22;box=np.vstack([P,W,e]);lo,hi=box.min(0)-.055*sc,box.max(0)+.055*sc
            s.p['J'].write((P/sc).astype('f4').tobytes());M=R@h['M']
            put(s.p,lo=tuple(lo),hi=tuple(hi),W=tuple(W/sc),A=tuple(A),U=tuple(M[:,0]),Fw=tuple(M[:,1]),B=tuple(M[:,2]),scale=float(sc),k=float(min(1.,k)*1.06),numb=float(h.get('numb',0.)),gone=float(h.get('gone',0.)),warm=float(h.get('warm',0.)),lamp=tuple(np.asarray(h.get('lamp',(0.,0.,0.)),float)),bright=float(h['bright'])*lu,seed=float(h['seed']))
            c.cull_face='front' if flip>0 else 'back';s.v.render(mg.TRIANGLES)
        c.disable(mg.CULL_FACE)
def state(h):
    """Scenes move, turn, dim and fade the old silk limbs directly; the surface follows them. Returns k, light, rotation, centre, new centre."""
    if h.get('ref') is None:return h['k'],1.,np.eye(3),np.zeros(3),np.zeros(3)
    L=h['ref'];P=np.concatenate([l[0][::6] for l in L]);P0=h['p0'];c0,c1=P0.mean(0),P.mean(0);k=h['k']*float(np.mean([np.clip(l[3].max()/a,0,1) for l,a in zip(L,h['a0'])]));lu=float(np.mean([l[4].mean()/b for l,b in zip(L,h['l0'])]))
    if np.allclose(P-c1,P0-c0,atol=1e-6):return k,lu,np.eye(3),c0,c1
    A,_,B=np.linalg.svd((P0-c0).T@(P-c1));D=np.diag([1,1,np.sign(np.linalg.det(B.T@A.T))]);return k,lu,B.T@D@A.T,c0,c1
