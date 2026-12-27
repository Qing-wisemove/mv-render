"""04 漏窗 · 05 问雨.  Standalone draw passes for the relief, oiled paper and water optics."""
import sys
from math import sin, cos, pi, sqrt, exp, asin, atan2
import numpy as np
import cv2
import kit
import gong
from kit import V3, nz, box, tube, beam, grid, I4, sm, key, run, mg

START, HINGE, OUT = 919/24, 1224/24, 1543/24
STONE, PAPER, LOTUS, WATER, MIST = range(65, 70)
# Paths in a 100-unit writing square. Third ordinate is the brush pressure.
# The long returning stroke of 月 is the same piece of writing in both shots.
PENS = {
'明': [
 [(8,20,1),(13,29,8),(12,55,7),(14,75,4),(15,65,1)],
 [(12,25,3),(25,21,5),(34,18,9),(36,24,6),(33,53,6),(32,70,7),(28,62,1)],
 [(14,45,1),(25,41,5),(31,42,2)],[(12,66,3),(23,63,5),(31,63,4)],
 [(52,11,1),(55,19,9),(52,48,7),(47,67,6),(38,83,4),(25,93,.2)],
 [(53,16,3),(69,11,6),(82,9,10),(83,18,7),(79,53,7),(80,81,9),(76,89,9),(70,85,5),(58,76,.2)],
 [(54,37,1),(66,32,6),(74,33,1)],[(50,57,1),(62,52,5),(71,53,3),(65,56,.2)]],
'月': [
 [(29,10,.3),(33,21,9),(29,46,9),(24,67,6),(16,82,4),(5,92,.1)],
 [(31,16,3),(47,13,6),(71,6,8),(81,11,11),(79,25,6),(77,53,7),(80,76,9),(78,88,11),(73,92,7),(63,82,4),(49,73,.2)],
 [(31,39,1),(47,34,7),(62,33,4),(56,37,.3)],[(27,60,.4),(48,54,6),(63,54,4),(51,58,.1)]],
'何': [
 [(34,3,.5),(36,10,9),(25,29,7),(12,44,4),(1,53,.1)],
 [(23,34,2),(26,42,7),(23,77,9),(22,93,.4)],
 [(39,21,.3),(47,22,7),(75,15,6),(91,14,9),(95,17,.1)],
 [(35,41,2),(40,50,7),(42,69,3)],[(39,43,2),(58,36,8),(61,40,6),(54,59,4)],
 [(41,62,4),(59,56,6),(65,57,.4)],[(75,19,4),(78,26,8),(75,66,6),(75,85,10),(71,92,7),(53,78,.1)]],
'时': [
 [(7,26,.4),(11,37,7),(11,66,6),(13,76,.1)],[(11,32,3),(30,24,9),(34,29,7),(30,69,6),(28,63,.2)],
 [(12,49,1),(24,45,5),(28,45,.1)],[(12,68,4),(28,63,5),(34,63,.3)],
 [(34,36,.3),(42,38,7),(84,27,6),(96,29,8),(86,32,.3)],
 [(65,4,.2),(74,10,9),(72,34,7),(72,80,8),(69,91,10),(49,77,.1)],
 [(42,48,.1),(50,53,6),(54,63,9),(49,61,.4)]],
'照': [
 [(10,14,.1),(14,29,7),(14,59,5),(16,54,.3)],[(14,19,2),(32,11,8),(35,17,6),(32,54,6),(30,50,.2)],
 [(15,36,1),(28,30,5),(32,31,1)],[(15,54,4),(32,49,6),(34,48,.2)],
 [(40,15,.2),(47,16,6),(81,7,6),(88,12,9),(78,29,6),(72,32,5),(65,25,.1)],
 [(61,14,4),(59,20,8),(52,29,5),(37,38,.1)],
 [(43,39,2),(49,51,7),(51,63,3)],[(48,43,2),(76,36,7),(82,40,8),(74,56,5)],
 [(50,59,4),(75,54,6),(82,56,1)],
 [(22,67,.1),(19,79,6),(10,88,9),(8,82,.2)],[(34,70,.1),(40,79,8),(38,87,4)],
 [(54,68,.1),(62,76,8),(62,85,4)],[(72,64,.1),(85,73,7),(92,86,10),(79,79,.1)]],
'我': [
 [(46,7,1),(42,15,9),(28,21,5),(9,25,.1)],[(5,40,1),(15,42,8),(70,30,6),(88,29,9),(93,32,.1)],
 [(31,21,3),(35,31,8),(32,74,7),(30,87,10),(26,89,6),(13,77,.1)],
 [(6,68,.3),(12,71,9),(33,57,7),(51,45,.1)],
 [(52,2,1),(57,11,9),(60,39,6),(67,65,8),(80,82,8),(93,89,10),(91,67,.2)],
 [(82,41,.1),(80,49,9),(64,66,6),(41,80,.1)],[(71,6,.3),(81,12,8),(82,19,3)]],
'还': [
 [(36,18,.1),(44,19,6),(81,10,7),(91,12,8),(83,15,.1)],
 [(68,17,3),(65,24,8),(50,43,6),(30,56,.3)],[(61,34,1),(64,39,8),(61,68,7),(60,75,.1)],
 [(70,33,.3),(81,39,6),(89,50,9),(77,45,.1)],[(12,9,.2),(24,16,10),(21,24,3)],
 [(4,46,.1),(10,47,6),(24,38,9),(18,54,5),(23,62,7),(13,79,2)],
 [(3,84,1),(19,75,7),(39,77,6),(76,85,11),(99,81,.2)]],
}

# The first half of the couplet occupies the neighbouring panel of the paper.
PENS.update({
'春':[
 [(21,23,1),(28,25,6),(70,17,6),(79,17,2)],[(25,37,1),(40,36,6),(69,31,5),(66,34,.1)],
 [(7,52,.5),(17,53,6),(74,43,5),(91,45,8),(83,47,.1)],
 [(53,3,1),(55,13,9),(43,40,7),(29,60,6),(15,72,4),(3,77,.2)],
 [(57,43,.2),(71,54,7),(84,60,9),(97,62,.2)],
 [(32,57,1),(37,68,7),(37,93,5)],[(34,62,2),(63,56,8),(68,60,7),(64,92,8),(60,87,.3)],
 [(36,75,.5),(55,71,5),(52,74,.1)],[(36,89,4),(65,84,6)]],
'风':[
 [(22,11,.1),(24,22,9),(20,52,7),(13,76,4),(4,88,.1)],
 [(24,18,3),(61,11,6),(71,10,9),(74,14,7),(70,50,8),(74,71,7),(85,84,10),(93,87,7),(94,66,.1)],
 [(57,25,.3),(60,31,9),(44,57,6),(22,79,.1)],[(30,35,.3),(47,49,6),(60,64,9),(60,69,.1)]],
'又':[
 [(14,22,.2),(21,25,7),(61,14,6),(73,15,10),(69,26,7),(50,57,7),(27,79,4),(4,91,.1)],
 [(19,38,.1),(35,50,5),(59,70,8),(76,79,12),(98,82,.1)]],
'绿':[
 [(29,5,.1),(32,12,7),(10,40,7),(12,42,4),(30,35,.5)],
 [(35,27,.1),(33,36,8),(12,63,7),(15,64,4),(35,55,1)],[(7,82,1),(14,84,8),(36,69,.2)],
 [(46,17,1),(52,17,5),(76,11,7),(81,15,7),(73,41,6)],
 [(46,31,3),(70,26,5),(75,27,1)],[(35,47,.3),(47,46,6),(89,39,7),(94,41,2)],
 [(62,44,3),(65,52,7),(65,84,7),(62,92,9),(48,83,.1)],
 [(41,53,.3),(50,58,7),(49,63,2)],[(35,78,.3),(39,80,7),(59,64,.2)],
 [(83,47,1),(84,53,8),(69,62,.3)],[(65,60,3),(77,68,4),(93,77,10),(97,77,1)]],
'江':[
 [(19,10,1),(30,17,9),(26,22,2)],[(5,37,.1),(17,41,8),(21,45,.2)],
 [(8,69,.1),(16,74,9),(20,89,6),(21,72,5),(35,31,.1)],
 [(41,25,.1),(48,28,7),(75,21,6),(87,21,7),(75,25,.1)],
 [(61,25,3),(65,31,8),(60,77,6)],[(30,84,.1),(40,85,8),(81,77,7),(94,80,9),(84,81,.1)]],
'南':[
 [(10,24,1),(18,27,7),(82,17,6),(88,21,.2)],[(48,3,.2),(52,9,9),(44,36,5)],
 [(14,36,.1),(19,45,7),(16,85,6),(15,93,1)],
 [(17,42,2),(77,32,6),(85,36,10),(83,65,6),(82,88,9),(76,93,6),(65,82,.1)],
 [(31,44,1),(38,50,7),(38,54,1)],[(60,38,.3),(60,43,7),(49,54,.3)],
 [(28,57,1),(62,51,6),(67,53,.2)],[(25,71,1),(64,64,6),(68,66,.1)],
 [(45,55,2),(49,62,7),(47,90,.1)]],
'岸':[
 [(20,10,1),(23,18,7),(20,28,6),(32,26,4),(76,20,5)],
 [(46,2,.2),(51,7,9),(48,23,6)],[(76,4,.2),(80,11,8),(76,25,4)],
 [(20,33,1),(25,43,8),(19,67,6),(6,89,.2)],[(25,39,3),(80,30,6),(92,32,8),(83,34,.1)],
 [(37,52,1),(44,53,7),(76,46,6),(81,49,.2)],[(27,69,.1),(34,71,7),(85,62,7),(93,65,2)],
 [(56,52,.1),(61,60,9),(59,90,7),(58,98,.2)]]
})

# On the wall: the whole of Cui Hu's poem, as he left it on the gate, title first, name last. On the paper: Du Mu, right column first.
# The 春 of 笑春风 and the 春 of 铜雀春深 are the same character, and the lens goes from one to the other in it.
VERSES='去年今日此门中'+'铜雀春深锁二乔'+'东风不与周郎便'+'人面桃花相映红'+'人面不知何处去'+'桃花依旧笑春风'+'题都城南庄崔护'

def _brush():
    px=512
    a=np.zeros((7*px,7*px),np.uint8)
    for j,ch in enumerate(VERSES):
        y,x=j//7*px,j%7*px
        # Running hand. The two 春 the lens passes through are one and the same writing; every other character has a turn and a width of its own.
        r=np.random.default_rng(5101+ord(ch)+(0 if ch=='春' else 7919*j))
        k,w=(0.,1.) if ch=='春' else (r.normal(0,1.7),r.uniform(.93,1.05))
        a[y:y+px,x:x+px]=gong._stroke_mask(ch,px,r,'xing',1.0*(1. if ch=='春' else r.uniform(.92,1.02)),k,w)
    return a

def _shadows():
    # Two profiles painted into the light mask, no figures in the gallery.
    a = np.zeros((512,1024),np.uint8)
    for k in (0,1):
        def xy(x,y): return (int(512*k+256+(1-2*k)*x*4.5),int(y*4.7+19))
        def oval(x,y,w,h,angle=0):
            cv2.ellipse(a,xy(x,y),(int(4.5*w),int(4.7*h)),angle,0,360,255,-1,cv2.LINE_AA)
        def poly(*p): cv2.fillPoly(a,[np.int32([xy(*i) for i in p])],255,cv2.LINE_AA)
        def pen(*p,w=4): cv2.polylines(a,[np.int32([xy(*i) for i in p])],False,255,w,cv2.LINE_AA)
        oval(-.1,13,6.3,7.3)
        oval(2.1,15,4.4,6.1)
        poly((4,13),(7.7,17),(4,18),(2,23),(-3,24),(-3,14))
        poly((-3,18),(3,19),(5,23),(10,26),(13,37),(19,51),(16,67),(9,66),
             (11,88),(15,98),(8,99),(2,98),(-4,99),(-16,98),(-10,81),(-9,65),(-15,63),
             (-12,40),(-10,28),(-4,24))
        poly((6,31),(9,36),(18,42),(20,50),(17,63),(11,55))
        if k:
            oval(-3,5,4.5,4.6)
            pen((-11,6),(7,4),w=5)
            pen((-6,7),(-12,15),(-15,25),(-24,31),w=7)
            poly((-8,26),(-13,31),(-16,52),(-19,68),(-12,69),(0,34))
        else:
            oval(-6,7,4.8,4.9)
            oval(2,5,4.3,4.7)
            pen((-13,5),(-1,9),w=6)
            pen((-11,5),(-10,18),(-12,23),w=3)
            poly((-6,10),(-9,18),(-10,26),(-18,39),(-20,56),(-10,44),(0,21))
            pen((-5,14),(-11,27),(-21,38),(-23,52),(-30,59),w=6)
            pen((9,51),(6,59),(20,72),(22,76),(16,84),w=6)
    return cv2.GaussianBlur(a,(0,0),4)

def _tex(s,data):
    v = s.c.texture(data.shape[1::-1],1,data.tobytes())
    v.repeat_x = v.repeat_y = False
    v.build_mipmaps()
    v.filter = mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
    v.anisotropy = 8.
    return v

def _ink(s):
    if not hasattr(s,'b_brush'):
        s.b_brush = _tex(s,_brush())
    s.b_brush.use(9)

# Local programs keep the optical passes independent of the main material switch.
_V = """#version 430
uniform mat4 VP; in vec3 p; in vec3 n; out vec3 w; out vec3 N;
void main(){w=p; N=n; gl_Position=VP*vec4(w,1.); gl_ClipDistance[0]=w.y;}
"""
_F = """#version 430
in vec3 w,N;
uniform vec3 eye;
uniform float T;
uniform sampler2D calligraphy;
out vec4 o;
""" + kit.NOISE.split('vec3 fogc')[0] + """
float sq(float x){return x*x;}
float ink(int i,vec2 p,vec2 sheet){
    vec2 uv=(clamp(p,0.,1.)+vec2(i%7,i/7))/7.;
    // Measure the footprint before wrapping to a character cell. Otherwise
    // the discontinuity at the join selects a blurred mip in a two-pixel strip.
    float x=textureGrad(calligraphy,uv,dFdx(sheet)/7.,dFdy(sheet)/7.).r;
    return i<0||i>=49||any(greaterThan(abs(p-.5),vec2(.5)))?0.:x;
}
float relief(vec2 q){
    // Four columns from right to left, the title small in front of them, the name small and low behind.
    const float C=.268;
    float k=(.78-q.x)/.52+.5,y=(1.62-q.y)/C+3.5;
    int c=int(floor(k)),j=y<0.||y>=7.?-1:int(floor(y));
    if(c>=0&&c<4&&j>=0){
        int row=c==0?0:c+2;
        float sway=.012*sin(float(j*5+c*3))+.05*(hs(vec2(j,c))-.5);           // a hand does not write on rails
        return ink(row*7+j,vec2((.5-fract(k))*.52/C+.5+sway,fract(y)),vec2(q.x,-q.y)/C);
    }
    const float D=.150;
    float u=(q.x-1.285)/D+.5,h=(2.40-q.y)/D+.5;
    if(abs(u-.5)<.5&&h>=0.&&h<5.)return ink(42+int(floor(h)),vec2(u,fract(h)),vec2(q.x,-q.y)/D);
    u=(q.x+1.24)/D+.5;h=(1.10-q.y)/D+.5;
    if(abs(u-.5)<.5&&h>=0.&&h<2.)return ink(47+int(floor(h)),vec2(u,fract(h)),vec2(q.x,-q.y)/D);
    return 0.;
}
"""
_SLAB = _F+"""
uniform sampler2D shades;
float line(float x,float a,float b){return 1.-smoothstep(a,b,abs(x));}
// The sun of MORNING stands low in front on the left: (-.47,.315,.84). What it throws on the slab (z = 0) is what really stands
// before it: the eave, the posts with their struts and the edge of the round lattice at z = 1.51. Same measures as _gallery().
float seg(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
float bar(float d,float w,float k){return 1.-smoothstep(w-k,w+k,d);}
float sunlight(vec2 p){
    float dark=smoothstep(2.225,2.315,p.y+.375*.035*abs(sin(20.53*(p.x-1.158))));      // the caps of the tiles
    vec2 q=p+vec2(-.845,.566);
    for(int i=-2;i<3;i++){
        if(i==0) continue;
        float x=3.25*float(i);
        dark=max(dark,bar(abs(q.x-x),.099,.017)*step(.28,q.y));
        for(int j=0;j<3;j++){
            float h=float(j);
            vec2 a=vec2(abs(q.x-x),q.y);
            dark=max(dark,bar(seg(a,vec2(.065,2.24+.23*h),vec2(.57-.11*h,2.92)),.033,.013));
        }
    }
    vec2 c=q-vec2(-4.08,1.66);
    float ring=min(abs(length(c)-.665),abs(length(c)-.723));
    dark=max(dark,bar(ring,.023,.012));
    dark=max(dark,bar(abs(abs(c.x)-.795),.029,.012)*step(abs(c.y),1.08));
    float mun=abs(fract(c.x/.105+.5)-.5)*.105;
    dark=max(dark,.85*bar(mun,.0095,.011)*step(.72,length(c))*step(abs(c.x),.79)*step(abs(c.y),1.08));
    dark=max(dark,bar(abs(q.y-2.805),.018,.012));
    return 1.-dark;
}
float shimmer(vec2 p){
    vec2 q=p*vec2(2.3,11.);
    float h=vn(q+T*vec2(1.,-.84))+.8*vn(q*1.51+T*vec2(-1.1,.42));
    return pow(1.-smoothstep(.0,.28,abs(h-.94)),2.);
}
void main(){
    vec2 p=w.xy;
    float grain=vn(p*590.), fine=vn(p*139.), veins=fbm(p*vec2(5.,7.));
    float pits=smoothstep(.63,.83,.57*grain+.43*fine);
    float m=relief(p+vec2(grain-.5,fine-.5)*.00050);
    vec2 k=vec2(.0015,.0020);
    float u=relief(p+k),l=relief(p-k);
    float d=length(w-eye);
    float sunny=sunlight(p);
    float chips=fbm(p*1.5+19.);
    float crack=line(fbm(p*vec2(1.1,1.9)+chips*.65)-.42,.0004,.003)*smoothstep(.36,.7,veins);
    float stone=( .62+.33*veins+.17*fine+.145*grain-.52*pits-.68*crack);
    stone*=1.-smoothstep(.58,.8,chips+.12*veins)*.29;
    vec3 al=mix(vec3(.48,.42,.335),vec3(.28,.30,.285),.55*chips+.23*veins);
    float rim=max(abs(p.x)/2.95,abs(p.y-1.58)/1.14);
    al*=1.-.61*smoothstep(.86,1.,rim);
    al*=1.-.52*line(rim-.914,.001,.005);
    al*=1.-.41*line(rim-.935,.001,.004);
    float crust=fbm(p*vec2(9.,4.)+3.)+.24*fbm(p*33.)+.11*grain;
    float oxide=smoothstep(.83,1.01,crust+.26*smoothstep(.77,1.,rim)+.21*crack);
    al=mix(al,vec3(.056,.073,.037)*(.5+grain),oxide*.78);
    al*=1.-.34*line(veins+.16*grain-.69,.01,.04)*smoothstep(.45,.75,chips);
    // A twig traverses the projected light, with leaf penumbrae at several depths.
    vec2 branch=p*vec2(.86,1.)+vec2(.04*sin(T+.3*p.x),.028*sin(T*1.86+p.x));
    float limb=branch.y-.78+.39*branch.x+.1*sin(4.*branch.x);
    float leafShadow=line(limb,.0,.052)*(1.-smoothstep(-1.12,.23,p.x));
    vec2 se=mat2(.76,.65,-.65,.76)*branch;
    vec2 buds=fract(se*vec2(5.,2.6)+.12*sin(se.yx*12.))-.5;
    float petals=1.-smoothstep(.17,.49,length(buds*vec2(1.,1.8)));
    leafShadow+=petals*(1.-smoothstep(.19,.6,abs(limb)))*smoothstep(.3,.53,veins);
    // Daylight: the open sky over the pond everywhere, the sun where nothing stands in its way; twigs take only the sun.
    // The sky under the roof is weaker towards the top, the pond throws a little light up from below.
    vec3 lamp=vec3(.50,.51,.55)*(1.-.30*smoothstep(1.2,2.7,p.y))+vec3(.045,.050,.046)*(1.-smoothstep(.5,2.,p.y));
    lamp+=vec3(1.02,.70,.40)*sunny*(1.-.62*min(leafShadow,1.));
    lamp*=.77+.19*veins+.20*fbm(p*.9+T*.08);
    float water=shimmer(p);
    lamp+=vec3(.20,.17,.12)*water*(1.-.75*smoothstep(.6,2.7,p.y));      // ripples of the pond, thrown up by the sun
    vec3 c=al*lamp*stone;
    vec3 body=vec3(.007,.009,.011)*(.26+stone*veins+.4*grain)*(.50+lamp);
    c=mix(c,body,clamp(m*(1.02-.09*pits),0.,1.));
    c*=1.-.58*max(0.,u-m);
    c+=vec3(.39,.28,.16)*max(0.,l-u)*sunny*stone;
    // Let the last petal colour the raking light during the pull-back.
    float near=1.-smoothstep(.13,.82,d);
    float crystal=.43*vn(mat2(.87,.49,-.49,.87)*p*2780.)+.35*vn(p*4120.)+.22*vn(p*8400.);
    float edgeWear=abs(u-l)*(.37+.63*grain);
    c*=1.+near*((crystal-.50)*.42-.12*pits);
    c+=near*vec3(.22,.15,.089)*pow(crystal,3.)*(1.-m+.4*edgeWear);
    c+=near*vec3(.26,.195,.12)*edgeWear*smoothstep(.63,.84,crystal);
    float rose=1.-smoothstep(38.33,38.89,T);
    c*=mix(vec3(1.),vec3(1.29,.81,1.19),rose);
    c+=rose*vec3(.072,.024,.025)*(1.-m+.25*edgeWear);
    // On the shaded face the sky and blossom glints from the brook last
    // a little longer than the petal itself. Project them on the stone.
    if(T<38.49){
        vec2 g=mat2(.93,.357,.336,-.921)*(p-vec2(1.089,1.695))/vec2(.066,.037)+.5;
        g+=vec2(.75,-.43)*(T-38.292);
        vec3 cool=mix(vec3(.134,.123,.114),vec3(.073,.089,.091),smoothstep(.23,.57,g.y));
        vec3 glint=vec3(.071,.082,.090);
        glint+=vec3(.254,.271,.28)*exp(-sq((g.x-.796)/.114)-sq((g.y-.436)/.274));
        glint+=vec3(.105,.110,.118)*exp(-sq((g.x-.967)/.027)-sq((g.y-.46)/.31));
        vec2 fleck=g+.012*sin(g.yx*65.+fbm(g*20.));
        glint+=vec3(.27,.116,.133)*(.32+.9*fbm(g*42.))*
               (exp(-sq((fleck.x-.805)/.061)-sq((fleck.y-.55)/.156))+
                exp(-sq((fleck.x-.937)/.092)-sq((fleck.y-.86)/.115)));
        vec3 wet=mix(cool,glint,smoothstep(.27,.69,g.x));
        c=mix(wet*(.91+.18*fine)+c*.009,c,smoothstep(38.3,38.49,T));
    }
    c=mix(c,vec3(.30,.32,.35),1.-exp(-d*.009));
    o=vec4(c,1.);
}
"""

def _stone(s,cm,VP,eye,t,q):
    if not hasattr(s,'b_wall'):
        p=s.c.program(vertex_shader=_V,fragment_shader=_SLAB)
        plane=grid(lambda u,v:np.stack([(u-.5)*5.9,.44+v*2.28,0*u],-1),2,2)
        s.b_wall=p,s.c.vertex_array(p,[(s.c.buffer(plane[:,:3].astype('f4').tobytes()),'3f','p')]),_tex(s,_shadows())
    p,vao,mask=s.b_wall
    mask.use(10)
    _ink(s)
    s.put(p,**cm,calligraphy=9,shades=10)
    vao.render()

# Carry the second blossom from 03 into the colonnade. The basis in this
# space is the change of view (including both rolls) applied to its last
# tumble. Its wet surface keeps the same veins and five attached beads.
_OPEN=V3(1.09977785,1.717956,.11820161)
_TUMBLE=np.array([[.63492735,-.76406419,.11433786],
                  [.24447947,.05831862,-.96789911],
                  [.73286903,.64249889,.22382610]])

def _wet_petal():
    def petal(u,v):
        a=2.*v-1.
        r=(.42+.49*u)*np.maximum(0.,4.*u*(1.-u))**.58
        x=a*r*(.97+.06*np.sin(5.7*u))+.058*np.sin(pi*u)
        z=2.*u-1.-.123*u**8*np.exp(-((x+.04)/.115)**2)
        y=.35*a*a*r+.19*z*z+.036*np.sin(6.*x+4.*u)**2+.047*r*a**4*np.sin(21.*x+2.*z)**2
        return np.stack([x,y,z],-1)
    return grid(petal,79,65)

_PETAL_VERT="""#version 430
in vec3 p,n;uniform mat4 VP,M;
out vec3 P,N;
void main(){
    P=p;N=mat3(M)*n;
    vec4 X=M*vec4(p,1.);
    gl_Position=VP*X;
    gl_ClipDistance[0]=X.y;
}"""
_PETAL_FRAG="""#version 430
in vec3 P,N;uniform float T;out vec4 o;
"""+kit.NOISE.split('vec3 fogc')[0]+"""
void main(){
    float y=.5+.5*P.z;
    float x=P.x/(.08+.88*pow(max(y,.001),.73));
    float g=fbm(vec2(x,y)*vec2(4.2,6.));
    float rib=x*6.5+.32*g+.085*sin(y*9.+x*4.);
    float veins=.095*(1.-smoothstep(.0,.115,abs(fract(rib)-.5)));
    veins+=.041*(1.-smoothstep(.0,.15,abs(fract(rib*2.11+.16*sin(23.*y+x))-.5)));
    vec3 c=mix(vec3(1.54,.20,.29),vec3(1.49,.86,.78),smoothstep(.11,.92,y+.19*(g-.5)));
    c*=(.93+.14*g)*(1.-veins);
    for(int j=0;j<5;j++){
        float k=float(j);
        vec2 p=(P.xz-vec2(.28*sin(4.28*k+3.5),-.58+.28*k))/(.0235+.0105*cos(5.76*k+1.));
        float r=length(p), h=sqrt(max(0.,1.-r*r));
        float sparkle=pow(clamp(dot(vec3(p,h),normalize(vec3(-.5,.63,.55))),0.,1.),24.);
        c=mix(c,c*(.61+.46*h)+2.75*sparkle,1.-smoothstep(.93,1.,r));
    }
    float side=abs(dot(normalize(N),normalize(vec3(-.23,.35,.92))));
    c*=mix(1.,.21+.47*side,smoothstep(38.35,38.86,T));
    o=vec4(c,1.);
}"""

def _carry(s,cm,VP,eye,t,q):
    if eye[1]<0.:return
    if not hasattr(s,'b_carry'):
        p=s.c.program(vertex_shader=_PETAL_VERT,fragment_shader=_PETAL_FRAG)
        buf=s.c.buffer(_wet_petal().astype('f4').tobytes())
        s.b_carry=p,s.c.vertex_array(p,[(buf,'3f 3f','p','n')]),cv2.Rodrigues(_TUMBLE)[0]
    p,v,axis=s.b_carry
    u=min(t,40.53)-START
    # Below the line of sight before it reaches the sill. Zero pitch at rest.
    land=sm(38.62,40.53,t)
    P=_OPEN+V3(.004*u+.66*u*u/(.66+u),.014*u+.15*u*u,.056*u+.05*u*u)
    P=kit.lerp(P,V3(2.05,.2804,.87),land)
    M=np.eye(4)
    M[:3,3]=P
    M[:3,:3]=kit.rot(.40*sin(6.*u)*(1.-land),-u*2.1,-.28*sin(4.*u)*(1.-land))@cv2.Rodrigues(axis*(1.-land))[0]*.0176
    s.put(p,**cm,M=M.T)
    v.render()

def _orchard():
    # The wall hides the entire lower storey of the trees. Build two sprays
    # once, then fan them out on the boughs that rise behind the ridge.
    rng=np.random.default_rng(335)
    twigs=[]
    u=np.linspace(0.,1.,12)
    for j in range(2):
        p=np.stack([1.32*u+.086*np.sin(9*u),1.17*u+.28*u*u+.12*np.sin(u*7+j),
                    .08*np.sin(12*u)],-1)
        p-=p[0].copy()
        wood=[tube(p,.033*(1-u)+.004,6)]
        buds=[]
        for k,h in enumerate(p[2:]):
            d=V3(rng.uniform(-.42,.52),rng.uniform(.23,.9),(-1)**k*rng.uniform(.18,.58))
            twig=h+u[:,None]*d+.043*np.sin(u*9)[:,None]
            wood.append(tube(twig,.009-.007*u,4))
            buds.append(np.repeat(twig[3:],2,0)+rng.normal(size=(18,3))*.034)
        twigs.append((np.concatenate(wood),np.concatenate(buds)))
    wood,buds=[],[]
    for x,z,h in [(-9.,-3.4,2.18),(-3.,-3.7,2.28),(5.9,-3.2,1.91),(10.5,-4.7,2.31)]:
        base=V3(x,h,z)
        wood.append(tube([[x+.24,0,z],[x-.17,h*.66,z+.18],base],[.17,.115,.058],8))
        for j in range(12):
            yaw=j*2.4+rng.random()*.61
            v=V3(cos(yaw),rng.uniform(.47,1.35),sin(yaw))
            start=base+v*rng.uniform(.34,.9)
            wood.append(tube([base,.5*(base+start)+V3(0,-.09,.08),start],[.065,.047,.032],6))
            M=kit.rot(0,-yaw,rng.uniform(-.35,.33)).T
            w,b=twigs[j%2]
            scale=rng.uniform(.6,1.24)
            wood.append(np.column_stack([start+(w[:,:3]@M)*scale,w[:,3:]@M]))
            buds.append(start+(b@M)*scale)
    return np.concatenate(wood),kit.petals_at(np.concatenate(buds),seed=82,size=1.88)

def _gallery():
    A={}
    def add(m,v): A.setdefault(m,[]).append(v)
    # The hundreds of muntins share a single unit box. Scale the positions
    # only; rotate the face normals with the same frame as kit.beam.
    cube=box((0,0,0),(1,1,1))
    def bar(p,q,w,m=9,h=None):
        p=np.asarray(p,float)
        d=np.asarray(q,float)-p
        L=sqrt(d@d)
        R=kit.rot(-asin(d[1]/L),atan2(d[0],d[2]),0.).T
        add(m,np.column_stack([(cube[:,:3]*[w,h or w,L])@R+(p+d*.5),cube[:,3:]@R]))
    # Tuck the plaster under the tile bed, including the very front
    # of the coping where the roof is lower than at the ridge.
    add(5,box((0,1.778,-.215),(40,3.556,.23)))
    add(3,box((0,-.12,.66),(38,.80,1.82)))
    # The blossom sprays on both sides of the lens grow out of stone beds.
    add(3,box((0,-.30,-3.16),(40,.61,6.10)))
    for side in (-1,1):
        add(3,box((side*9.4,-.04,5.18),(3.15,.74,6.68)))
        for j in range(10):
            add(3,box((side*7.79,.215,2.21+.66*j),(.27,.24,.64)))
        for j in range(5):
            x=side*8+(.34 if j==3 else 0.)
            add(22,tube([(x,.16,4.4+j*.56),(x,.44,4.4+j*.56)],[.15,.08],9))
    add(3,box((0,1.58,-.085),(6.1,2.49,.148)))
    for h in (.355,2.805):
        for dy,w in ((0,.065),(-.046,.016),(.046,.016)):
            bar((-3.04,h+dy,.025),(3.04,h+dy,.025),w,9)
    for side in [-1,1]:
        for x in (2.974,3.033):
            bar((side*x,.39,.02),(side*x,2.77,.02),.038)
    for i in range(-5,6):
        x=i*3.25
        if i:
            add(9,tube([(x,.28,1.51),(x,3.16,1.51)],.099,24))
            for y,R in ((.28,.159),(.37,.128),(3.,.126),(3.085,.17)):
                add(3 if y<1 else 9,tube([(x,y,1.51),(x,y+.065,1.51),(x,y+.08,1.51)],[R,R,R-.018],20))
            for f in (-1,1):
                for j in range(3):
                    bar((x+.065*f,2.24+j*.23,1.51),(x+(.57-.11*j)*f,2.92,1.51),.066)
        if i not in (-1,0):
            for a in range(2):
                x0=x+.83+1.59*a
                for y in [.58,2.74]:
                    bar((x0-.794,y,1.51),(x0+.794,y,1.51),.066)
                for dx in [-.795,.795]:
                    bar((x0+dx,.58,1.51),(x0+dx,2.74,1.51),.057)
                for r in [.665,.723]:
                    theta=np.linspace(0,2*pi,67)
                    add(9,tube(np.stack([x0+r*np.cos(theta),1.66+r*np.sin(theta),theta*0+1.51],1),.023,8))
                for k in range(15):
                    dx=(k-7)*.105
                    for sign in (-1,1):
                        h=sign*sqrt(max(0,.72**2-dx**2))
                        bar((x0+dx,1.66+sign*1.08,1.51),(x0+dx,1.66+h,1.51),.019)
    # The last lattice bay projects beyond the eave, on its own end post.
    add(3,box((19.22,-.12,.66),(.49,.80,1.82)))
    add(9,box((19.46,1.57,1.51),(.13,2.62,.13)))
    for y,r in ((2.962,.16),(2.805,.035),(.425,.087)):
        bar((-17,y,1.51),(17,y,1.51),r)
        if y<2.9: bar((17,y,1.51),(19.52,y,1.51),r)
    # Identical tile and eave cap geometry, with the glaze in world space.
    v=np.linspace(0,1,9)
    P=np.stack([0*v,3.11+.60*v**1.55,2.07-2.5*v],-1)
    tile=np.vstack([tube(P,.064,9),
                    tube([P[0],P[0]+[0,0,.025],P[0]+[0,0,.029]],[.066,.074,.0003],14)])
    batten=beam((0,3.05,2.01),(0,3.24,.40),.06,.06)
    for x in np.arange(-17,17,.153):
        offset=[x,0,0,0,0,0]
        add(27,tile+offset)
        add(9,batten+offset)
    add(27,grid(lambda u,v:np.stack([-17+34*u,3.097+.60*v**1.55,2.07-2.5*v],-1),2,14))
    # Bed and cap the high ends of the tiles. The column heads finish
    # under the clay and the gap above the back wall is closed in silhouette.
    bar((-17.,3.615,-.285),(17.,3.615,-.285),.245,27,.145)
    add(27,tube([[-17.,3.706,-.395],[17.,3.706,-.395]],.098,20))
    for x in np.arange(-18,18,.77):
        add(3,box((x,.16,1.71),(.765,.30,.40)))
    W,F=_orchard()
    add(22,W)
    I=[(kit.trees.flower_far(),F,21)]
    # Willow whips and flowered twigs lean down from the two banks.
    rng=np.random.default_rng(78)
    blossom=[]
    for side in (-1,1):
        for b in range(5):
            u=np.linspace(0.,1.,26)
            root=np.array([side*8+(.34 if b==3 else 0.),.34,4.4+b*.56])
            d=np.array([-side*rng.uniform(3,5),rng.uniform(1.85,3.55),rng.uniform(-.4,1.)])
            P=root+u[:,None]*d+np.column_stack([np.sin(u*11+b)*.10,.32*np.sin(u*6+b),.1*np.sin(u*13+b)])
            add(22,tube(P,.079*(1-u)**1.8+.003,9))
            for p in P[10::2]:
                tip=p+rng.normal(size=3)*[.47,.44,.44]
                twig=p+(tip-p)*u[:,None]+.048*np.sin(u*6)[:,None]
                add(22,tube(twig,.009-.008*u,6))
                blossom.extend(twig[5:]+rng.normal(size=(21,3))*.034)
    B=kit.petals_at(np.asarray(blossom),size=1.56)
    I.append((kit.trees.flower(),B,21))
    # A shallow pocket of lotus at the foot of the gallery. The higher
    # flowers pass below the line of writing as the lens skims the pool.
    pads,fl,stems=[],[],[]
    beds=[(-6.5,3.8,.5),(-3.8,2.71,.4),(-2.21,3.86,.53),(-1.68,3.76,.19),
                  (-.84,2.56,.23),(.34,3.4,.22),(1.68,3.38,.48),
                  (2.21,2.92,.20),(3.58,3.43,.49),(5.13,3.37,.23)]
    room=[(x,z,.14) for x,z,h in beds if h>=.32]
    for x,z,h in beds:
        count=0
        for j in range(36):
            if count==6: break
            b=rng.uniform(0.,6.28)
            R=rng.uniform(.144,.35)
            dx,dz=x+rng.uniform(.54,.84)*cos(b),z+rng.uniform(.44,.71)*sin(b)
            if dz-R<2.05 or any((dx-i)**2+(dz-k)**2<(1.06*(R+r)+.041)**2 for i,k,r in room):
                continue
            room.append((dx,dz,R))
            count+=1
            floor=.04+.31*R
            o=V3(dx,rng.uniform(floor,max(floor+.018,h*.81)),dz)
            up=nz(V3(.34*sin(3.*b),1.,.35*cos(b)))
            u=nz(np.cross(up,[0.,0.,1.]))
            pads.append(np.r_[o,u*R,up*R,np.cross(u,up)*R,rng.random(4)])
            stems.append(np.r_[o,.006,0,0,0,o[1]+.032,0,0,0,.006,rng.random(4)])
        if h<.32: continue
        o=V3(x,h,z)
        stems.append(np.r_[o,.007,0,0,0,h+.032,0,0,0,.007,rng.random(4)])
        for j in range(21):
            a=j*2.4
            tilt=.25+.039*j
            v=V3(sin(a)*sin(tilt),cos(tilt),cos(a)*sin(tilt))
            u=V3(cos(a),0,-sin(a))
            fl.append(np.r_[o+v*.067,u*.049,np.cross(v,u)*.062,v*.082,rng.random(4)])
    pad=grid(lambda u,v:(_pad_grid(u,v)-POND)/29.,9,37)
    stem=tube([[0,-1.,0],[0,.003,0]],1.,8)
    I.extend([(pad,np.array(pads),31),(kit.H0_petal(),np.array(fl),35),(stem,np.array(stems),36)])
    # Resting petals must bypass the global wind on instances.
    P,Y,size=_shore()
    A_=kit.petals_at(P,seed=49,size=size,N=Y)
    frame=A_[:,3:12].reshape(-1,3,3)
    unit=kit.H0_petal(6,5)
    pts=P[:,None,:]+unit[:,:3]@frame
    normals=nz(unit[:,3:]@frame)
    add(30,np.concatenate([pts,normals],-1).reshape(-1,6))
    return [(np.concatenate(V),m) for m,V in A.items()],I

def _shore():
    r=np.random.default_rng(28)
    P=np.column_stack([r.uniform(-11,10,1200),np.full(1200,.312),r.uniform(1.53,1.87,1200)])
    P=P[~((abs(P[:,0]-3.25*np.round(P[:,0]/3.25))<.215)&(abs(P[:,0])>.3)&(P[:,2]<1.72))]
    return P,np.tile([0.,1.,0.],(len(P),1)),1.19

MORNING=dict(kit.PAL['spring'],sun=V3(-.47,.315,.84),sunE=V3(3.54,2.45,1.59),
             skyE=V3(0.85,1.01,1.25),sprd=.045,skA=V3(.91,.72,.55),fogK=.015)
# times | nodal point | centre | vertical angle | bank | pupil radius
_GCAM=[
    (START,     (1.104,1.73,.174),(1.089,1.695,0),.208,-.35,.00019),
    (38.57,     (.90,1.83,.432),(1.04,1.644,0),.55,-.31,.0031),
    (39.08,     (-.56,2.13,2.23),(.57,1.64,0),.65,-.17,.008),
    (39.85,     (-4.12,3.46,5.36),(-.71,1.59,.32),.72,-.11,.014),
    (40.87,     (-6.80,4.97,7.68),(-1.76,1.30,.77),.74,.045,.017),
    (41.86,     (-5.39,2.65,6.71),(-1.46,1.31,.46),.66,.104,.018),
    (43.28,     (-3.11,.47,6.71),(-.54,.93,.14),.75,.04,.015),
    (44.12,     (-1.48,.58,6.14),(-.34,1.29,0),.719,-.044,.011),
    (45.54,     (.72,1.10,5.05),(-.20,1.62,0),.60,-.053,.010),
    (46.48,     (1.02,1.32,4.55),(.02,1.60,0),.60,-.05,.010),
    (47.43,     (.80,1.47,3.60),(-.14,1.55,0),.61,-.020,.008),
    (48.26,     (.16,1.44,2.10),(-.44,1.35,0),.60,.05,.005),
    (49.16,     (-0.4536,1.2562,0.8),(-0.7336,1.1662,0),.60,.13,.0026),
    (50.02,     (-0.7820,1.2486,0.3),(-0.7700,1.2166,0),.59,.085,.0011),
    (50.67,     (-0.7570,1.1376,0.1715),(-0.7430,1.1356,0),.53,-.09,.00062),
    (50.925,     (-0.7480,1.0846,0.132),(-0.7480,1.0846,0),.497,-.138,.0003),
    (51.00,     (-0.7480,1.0786,0.1267),(-0.7480,1.0786,0),.49,-.13,.00025),
]
def _cam(t,A):
    return [key(t,*[(k[0],k[j]) for k in A]) for j in range(1,len(A[0]))]

# A local, soft flag under the sung column. It is outside the relief and
# never gets reflected in the pond.
def _edge(s,cm,VP,eye,t,q):
    if eye[1]<0: return
    if not hasattr(s,'b_edge'):
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader="""#version 430
in vec2 u;out vec4 o;uniform float flag;
void main(){
    float k=(1.-smoothstep(.023,.194,u.x))*smoothstep(.17,.37,u.y)*(1.-smoothstep(.80,.98,u.y));
    o=vec4(flag>0.?vec3(.012,.009,.011):vec3(.42,.315,.21),k*abs(flag));
}""")
        s.b_edge=p,s.c.vertex_array(p,[])
    p,v=s.b_edge
    w=.49*sm(38.46,39.05,t)*(1.-sm(43.28,44.18,t))
    # A soft pool of reflected light follows the left jamb into the
    # sunlit stone. The whole second line stays in the same plum ink.
    w-=(.53+.07*(1.-sm(47.18,48.05,t)))*sm(44.14,44.70,t)*(1.-sm(50.28,50.87,t))
    w+=(.39+.27*sm(61.83,62.49,t))*sm(51.03,52.04,t)*(1.-sm(62.85,63.33,t))
    if abs(w)<.001:return
    c=s.c
    s.put(p,flag=float(w))
    c.disable_direct(0x3000)
    c.enable_only(mg.BLEND)
    c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
    v.render(vertices=3)
    c.enable_only(mg.DEPTH_TEST)
    c.enable_direct(0x3000)

def _words(times,x=.054):
    return [dict(a=a,x=x,y=.318,h=.49,light=1,bed=1.4,tone='spring',
                 col=(1.,.957,.862),edge=(.066,.042,.047)) for a in times]

def s04(s,t):
    eye,at,fov,roll,ap=_cam(t,_GCAM)
    # Inside the colonnade, all four corners of the 16:9 frustum are
    # on the carved slab with >30 cm to spare, even including the shutter.
    macro=t<38.76 or t>48.86
    meshes,inst=([],[]) if macro else s.set('b/poem',_gallery)
    focus=kit.lerp(_OPEN,at,sm(38.332,38.51,t))
    return dict(pal=MORNING,eye=eye,at=at,fov=fov[0],roll=roll[0],ap=ap[0],
                focus=focus,
                sc=(0,1.3,1.2),sr=10.,things=[(v,m,I4,True) for v,m in meshes],
                inst=list(inst),umbs=[],tint=(.98,.71,.71),tintk=.44,draw=[_stone,_carry,_edge],
                water=None if macro else dict(wl=(1.81,65.),zr=.0,rk=.56,deep=(.023,.036,.048)),
                falls=[] if macro else [('haitang',.145,.41)],dry=(-40.,40.,-3.,2.14),dryY=3.14,
                sub=[_words([38.4],.037)[0],
                     dict(a=44.2,light=0,x=.034,y=.318,h=.49,tone='spring',bed=2.1)])

# 05. One model unit here is 1 cm. Integrate the same curved rib as hero.ribs().
# Vertical origin is local to the lotus bed. Camera, ink, dew and impact use
# the same two height functions, including the sag between bamboo ribs.
RADIUS=97.52/.36
EDGE=RADIUS*(cos(1.02)-cos(1.38))
HUB=126.
LEAF=40.
POND=V3(1.15,LEAF,EDGE+7.2)
HIT=60.30
LOOSE=58.35

def _canopy(x,z):
    r=np.hypot(x,z)
    dr=r/RADIUS-cos(1.02)
    k=r/EDGE
    return (HUB-RADIUS*(np.sqrt(1.-dr*dr)-sin(1.02))
            -1.4*np.abs(np.sin(14*np.arctan2(x,z)))**.8*k**1.5)

def _pad(x,z):
    r=np.hypot(x,z)/29
    a=np.arctan2(z,x)
    return LEAF+5.15*r**2+r**3*(1.22*np.sin(5*a+1)+.81*np.sin(10*a)+.29*np.sin(17*a+1.9))+.08*r*np.cos(21*a)

def _pad_grid(u,v):
    a=2*pi*v
    r=u*29*(1.+.018*np.cos(a*7+.8)+.021*np.sin(11*a))
    x=r*np.cos(a)
    z=r*np.sin(a)
    return np.stack([x+POND[0],_pad(x,z),z+POND[2]],-1)

def _para_grid(u,v):
    a=2*pi*v
    r=.9+(EDGE-.9)*u
    x=r*np.sin(a)
    z=r*np.cos(a)
    return np.stack([x,_canopy(x,z),z],-1)

def _run(t):
    # alternating runs and catches in the wax. Both converge on one knot.
    big=32.25+.66*min(7.26,t-51.)
    small=34.45+.56*min(6.85,t-51.)
    for a,b,L in ((51.24,52.21,7.),(52.69,53.82,10.),(54.25,55.50,11.),(55.98,57.92,EDGE-32.25-.66*7.26-28.)):
        big+=L*sm(a,b,t)
    for a,b,L in ((51.69,52.81,11.),(53.13,54.53,11.),(54.91,56.18,13.),(56.42,57.67,EDGE-34.45-.56*6.85-35.)):
        small+=L*sm(a,b,t)
    k=sm(56.,57.9,t)
    x=.056*big*(1.-k)+.54*k+.12*sin(big*.65)*(1.-k)
    y=-.048*small*(1.-k)-.42*k-.12*sin(small*.71)*(1.-k)
    d=.485+.111*sm(53.,57.82,t)
    z1=sqrt(big*big-x*x)
    z2=sqrt(small*small-y*y)
    b=V3(x,_canopy(x,z1)+d*.66,z1)
    a=V3(y,_canopy(y,z2)+.248,z2)
    a+=V3(-.03,-.33,.29)*sm(57.62,58.28,t)
    hold=sm(57.78,LOOSE,t)
    b+=V3(.145,-1.16,.96)*hold
    fall=max(0.,(t-LOOSE)/(HIT-LOOSE))
    if fall>0:
        b[1]+=(LEAF+.52-b[1])*(.036*fall+.964*fall**2)
        b[0]+=(POND[0]-b[0])*fall
        b[2]+=(POND[2]-b[2])*fall
    return b,a,d

# The camera follows _run. The drops themselves cling, let go, swing round in the wax and drink the beads that lie in their way.
def _bend(r,which):
    k=1.-sm(66.,84.,r)
    return k*((.62*sin(.31*r+.6)+.30*sin(.83*r+2.1)) if which==0 else (.54*sin(.36*r+3.9)+.27*sin(.91*r+.4)))
_GO=[(51.10,.74,5.),(51.98,.58,4.2),(52.72,.95,7.4),(53.80,.50,3.6),(54.42,.98,8.6),(55.52,.56,4.4),(56.16,.86,8.),(57.02,.84,None)],[(51.42,.68,4.8),(52.24,.52,3.8),(52.88,1.0,8.),(54.02,.56,4.2),(54.74,.92,8.4),(55.80,.52,4.6),(56.42,1.25,None)]
def _way(t,which):
    r0,r1=((32.25,EDGE),(34.45,EDGE))[which]
    G=_GO[which]
    creep=.34*min(max(t-51.,-.1),6.9)
    rest=r1-r0-.34*6.9-sum(L for _,_,L in G if L)
    r=r0+creep
    for a,T,L in G:
        u=min(max((t-a)/T,0.),1.)
        r+=(rest if L is None else L)*(sm(0.,.42,u)*(1.-(1.-u)**2.1)+u**3*(1.-sm(0.,.42,u)))
    return r
def _drops(t):
    """place of both drops, their speed along the paper and the radius of the large one"""
    b,a,d=_run(t)
    out=[]
    for which,p in ((0,b),(1,a)):
        c=max(0.,1.-sm(56.9,57.75,t))
        r=_way(t,which)
        k=sm(56.,57.9,t)
        x=(.056*r*(1.-k)+.54*k+.12*sin(r*.65)*(1.-k)) if which==0 else (-.048*r*(1.-k)-.42*k-.12*sin(r*.71)*(1.-k))
        x+=_bend(r,which)
        z=sqrt(r*r-x*x)
        q=V3(x,_canopy(x,z)+(d*.66 if which==0 else .248),z)
        v=(_way(t,which)-_way(t-.05,which))/.05
        out.append((kit.lerp(p,q,c),v*c))
    return out[0],out[1],d
def _meet(which,seed):
    """beads lying on the way of a drop: where, how large, and when it reaches them"""
    r=np.random.default_rng(seed)
    T=np.arange(51.,57.,1/96)
    R=np.array([_way(t,which) for t in T])
    B=[]
    for q in np.linspace(34.8 if which==0 else 37.2,62.,9)+r.uniform(-1.,1.,9):
        f=.056*q+.12*sin(q*.65) if which==0 else -.048*q-.12*sin(q*.71)
        x=f+_bend(q,which)+r.uniform(-.30,.30)
        rad=r.uniform(.085,.185)
        z=sqrt(q*q-x*x)
        i=int(np.argmax(R>q-.40))
        if R[i]>q-.40:B.append((V3(x,_canopy(x,z)+.6*rad,z),rad,float(T[i])))
    return B
_BEADS=_meet(0,5),_meet(1,6)
# runners from the side: start, radius, let go, met
_SIDE=[(0,V3(3.7,0,37.4),.19,52.55,53.30),(0,V3(.95,0,48.5),.15,54.55,55.10),(1,V3(-3.6,0,44.),.17,53.35,53.92),(0,V3(4.6,0,54.),.17,55.55,56.62)]
def _small_ones(t,b,a):
    """rows for the beads and runners, and how much each drop has just been shaken by one"""
    O=[]
    jolt=[0.,0.]
    for which,p in ((0,b),(1,a)):
        for c,rad,tm in _BEADS[which]:
            u=sm(tm,tm+.10,t)
            if u<1.:
                q=kit.lerp(c,p,.75*u)
                s=rad*(1.-.8*u**3)
                O.append([*q,s*(1.+.5*u*(1.-u)),s*.88,s*(1.+.9*u*(1.-u)),0.])
            if 0<t-tm<.8:jolt[which]+=rad*sin(30.*(t-tm))*exp(-7.*(t-tm))
    for which,c,rad,t0,tm in _SIDE:
        p=(b,a)[which]
        u=min(max((t-t0)/(tm-t0),0.),1.)
        if u<1.:
            v=u*u*(1.6-.6*u)
            x=c[0]+(p[0]-c[0])*sm(.15,1.,u)+.16*sin(9.*v+c[0])*(1.-u)*v
            z=c[2]+(p[2]-c[2])*v
            O.append([x,_canopy(x,z)+.62*rad,z,rad,rad*.88,rad*(1.+.7*sin(pi*u)),0.])
        elif t-tm<.8:jolt[which]+=rad*sin(30.*(t-tm))*exp(-7.*(t-tm))
    return O,jolt

_ENV = _F+"""
const float PI=3.14159265;
const vec3 vp=vec3(1.15,40.,%f);
const float rim=%f;
uniform vec3 large,small;
uniform float age;
vec3 clouds(vec3 d){
    vec2 q=d.xz/(.48+abs(d.y));
    q.y-=.028*(T-64.); q.x+=.011*(T-64.);
    float lo=fbm(q*2.+32.);
    float h=fbm(q*vec2(3.,4.2)+lo*2.5);
    float g=smoothstep(.26,.75,h*.74+lo*.55);
    vec3 c=mix(vec3(.043,.078,.107),vec3(.52,.67,.73),g);
    c+=vec3(.82,.78,.66)*smoothstep(.66,.82,h);
    return mix(c,vec3(.82,.84,.82),.38*exp(-abs(d.y)*5.));
}
float pen(vec2 q){
    // Two columns round the principal rib. Same 月 as in the relief.
    float x=q.x>=0.?4.45:-4.45;
    float y=(q.y-30.)/8.9+1.5;
    int i=y<.0||y>=7.?-1:int(floor(y))+(x>0.?14:7);
    return ink(i,vec2(.5+(q.x-x)/8.,.5+(fract(y)-.5)*1.1125),q/8.);
}
float edgeDist(vec2 p){
    return abs(fract(atan(p.x,p.y)*4.456338+.5)-.5)*.2243995*length(p);
}
uniform sampler2D VSS;
// the rest of the poem, in the panels on either side of the couplet
float round_(vec2 q){
    float r=length(q),a=atan(q.x,q.y)*4.456338;
    float k=floor(a);
    if(k>-1.5&&k<.5)return 0.;
    float w=(fract(a)-.5)*r*.2243995/8.,y=(r-28.)/8.9;
    if(abs(w)>.5||y<0.||y>=7.)return 0.;
    vec2 uv=vec2((mod(26.-k,28.)+.5+w*.985)/28.,y/7.);
    float d=max(length(dFdx(q)),length(dFdy(q)))/8.;
    return textureLod(VSS,uv,clamp(log2(max(d*128.,1.)),0.,5.)).r*.94;
}
vec3 lacquer(vec2 q){
    float r=length(q);
    float folds=edgeDist(q);
    float rib=1.-smoothstep(.16,.62,folds);
    float seam=1.-smoothstep(.024,.072,abs(r-rim+.45));
    float ring=abs(r-rim+4.7);
    seam+=.93*(1.-smoothstep(.07,.15,ring))+.58*(1.-smoothstep(.01,.06,abs(ring-.52)));
    float m=max(pen(q),round_(q));
    float v=fbm(q*.24);
    float j=vn(q*vec2(23.,2.6))*.5+vn(q*vec2(12.,26.))*.5;
    vec3 c=mix(vec3(.139,.003,.004),vec3(.396,.014,.009),v);
    c*=.8+.36*j;
    c*=1.-.53*rib-.17*exp(-folds*.61);
    c=mix(c,vec3(.024,.002,.003),min(1.,seam)*.77);
    return mix(c,vec3(.008,.004,.006)*(.65+.76*j),m*.97);
}
float caust(vec3 p,vec3 c,float r){
    vec2 q=(p.xz-c.xz)/r;
    float a=length(q+vec2(-.18,-.13));
    float ca=exp(-sq((a-.92)/.22))*smoothstep(-.37,.96,dot(q,vec2(1.,1.)));
    return (1.-smoothstep(.34,1.29,a))*.91-1.25*ca;
}
vec3 garden(vec3 d){
    float strands=fbm(d.xz*vec2(15.,4.)+d.y*vec2(1.,17.));
    float ripple=fbm(vec2(d.x+d.z,d.y)*vec2(9.,28.));
    float w=smoothstep(.0,.15,d.y+.36*strands-.29);
    vec3 green=mix(vec3(.008,.017,.019),vec3(.145,.224,.115),strands*ripple);
    vec3 light=vec3(.68,.86,.94)*(.75+.7*ripple);
    light+=vec3(2.1,2.,1.68)*smoothstep(.36,.68,strands)*smoothstep(.17,.8,-d.x);
    return mix(green,light,w);
}
vec3 glass(vec3 n,vec3 v,vec3 p){
    vec3 R=reflect(-v,n);
    vec3 i=refract(-v,n,.7502);
    vec3 b=normalize(n-2.*dot(i,n)*i);
    vec3 F=refract(i,-b,1.3329);
    float incidence=clamp(dot(n,v),.0,1.);
    float k=.022+.978*pow(1.-incidence,4.6);
    vec3 tr=garden(F),refl=garden(R);
    float umbrella=1.-smoothstep(86.,95.,p.z);
    float band=exp(-sq((F.y+.42+F.x*.28)/.12));
    vec3 l=vec3(.91,.98,1.);
    vec3 sunshine=normalize(vec3(-.49,.62,-.61));
    float spot=max(0.,dot(R,sunshine));
    float area=exp(-sq((R.y-.7-.18*R.z)/.24)-sq((R.x+.46)/.54));
    float sparkle=exp(-sq((R.y-.29+.36*R.z)/.095)-sq((R.x-.67)/.42));
    // The nearby sheet is imaged upside down through the drop.
    if(p.y>85.){
        vec3 red=lacquer(p.xz+.87*b.xz+.54*F.xz);
        float m=smoothstep(.0,.76,-F.y+.16*F.z);
        tr=mix(tr,red*vec3(1.09,.72,.85),m*umbrella);
        refl=mix(refl,red*1.4,umbrella*(1.-smoothstep(-.36,.02,R.y)));
    }
    // The red crescent recedes to the upper edge during free fall.
    float cone=clamp((91.-p.y)*.022,.0,.65);
    vec3 shade=vec3(.37,.014,.009)*(.3+.7*smoothstep(.05,.23,abs(sin(14.*atan(F.z,F.x)))));
    tr=mix(tr,shade,(1.-umbrella)*smoothstep(cone+.08,cone+.17,F.y-.30*F.z));
    float vis=smoothstep(.02,.21,R.y-.33*R.z-cone);
    refl=mix(refl,vec3(.44,.04,.025),vis*(1.-umbrella)*.8);
    float focus=exp(-sq((dot(F,sunshine)-.89)/.084));
    vec3 c=tr*.65+vec3(.008,.013,.015)+tr*focus*1.32;
    c=mix(c,refl*1.84,k);
    c+=l*(.21*band*max(0.,-n.y)+.38*area+.39*sparkle);
    c+=l*(3.2*pow(spot,49.)+30.*pow(spot,920.));
    c+=vec3(1.1,1.04,.92)*pow(max(dot(R,normalize(vec3(.76,.52,.37))),0.),210.)*7.;
    vec3 bottom=vec3(.44,.64,.71)*max(.0,-F.y)*(.14+.26*fbm(12.*F.xz));
    c+=bottom*(1.-umbrella);
    float canopy=fbm(R.xy*vec2(9.,36.)+R.z*3.);
    c+=vec3(.82,1.,1.09)*(.05+.95*canopy)*exp(-sq((R.y-.055+.04*sin(R.x*8.))/.092));
    c+=vec3(.9,.9,.74)*smoothstep(.73,.90,canopy)*smoothstep(.1,.44,R.y);
    return c;
}
"""%(POND[2],EDGE)

_PAPER = _ENV+"""
vec2 bead(vec2 p,float scale,float id,out float r){
    vec2 cell=floor(p*scale);
    vec2 delta=fract(p*scale)-.22-.56*vec2(hs(cell+id),hs(cell+67.4));
    float seed=hs(cell+id*.3);
    r=.017+.163*seed*seed*seed;
    return delta/r;
}
void main(){
    vec3 v=normalize(eye-w);
    vec3 n=normalize(N);
    if(dot(n,v)<0.) n=-n;
    vec2 p=w.xz;
    vec2 uv=mat2(.84,.54,-.54,.84)*p;
    float r=length(p), ed=edgeDist(p);
    float weave=vn(uv*vec2(4.,89.))*.4+vn(vec2(uv.y*7.,uv.x*112.))*.3+vn(p*152.)*.3;
    float grain=fbm(p*3.5);
    float seam=exp(-sq((ed-.35)/.036));
    vec3 c=lacquer(p)*(.65+weave*.63+grain*.3);
    float g=vn(p*vec2(11.,2.));
    c*=1.-seam*step(0.,sin(r*19.5))*.32;
    float ribs=cos(atan(p.x,p.y)*28.);
    float b=fbm(p*.31+vec2(T*.3,0.));
    float window=smoothstep(.15,.73,b*.7+.28*vn(p*.11));
    float wash=.5+.5*cos(p.x*.29+p.y*.17+T*.68);
    float a=.33+.72*window+.27*wash+.10*ribs;
    float shine=pow(max(.0,dot(reflect(-v,n),normalize(vec3(-.31,.72,-.63)))),14.);
    c=c*a+vec3(.08,.10,.115)*shine*(.24+.55*grain+.29*g);
    // Fine laid fibres and a thread of backlight along each bamboo strip.
    c+=vec3(.071,.029,.012)*exp(-sq((ed-.24)/.072))*(.42+grain);
    c+=vec3(.07,.058,.043)*pow(weave,7.);
    float bend=1.-smoothstep(66.,84.,r);
    float trailX=.056*r+.12*sin(r*.65)+bend*(.62*sin(.31*r+.6)+.30*sin(.83*r+2.1));
    float trailY=-.048*r-.12*sin(r*.71)+bend*(.54*sin(.36*r+3.9)+.27*sin(.91*r+.4));
    float edge=smoothstep(65.,90.,r);
    vec2 delta=abs(p.x-mix(vec2(trailX,trailY),vec2(.55,-.42),edge)+.026*(g-.5));
    vec2 lag=vec2(length(large.xz),length(small.xz))-r;
    vec2 wet=smoothstep(vec2(30.,33.),vec2(34.,36.),vec2(r))*smoothstep(vec2(0.),vec2(.34),lag);
    vec2 width=.026+vec2(.11,.061)*exp(-.41*max(lag,vec2(0.)));
    vec2 streak=exp(-delta*delta/(width*width));
    vec2 shineLine=exp(-abs(delta-width)*57.);
    c*=1.-.34*dot(wet,streak);
    c+=vec3(.20,.145,.137)*dot(wet,shineLine)*smoothstep(.17,.86,g);
    c*=1.-caust(w,large,.615)*.77;
    c*=1.-caust(w,small,.347)*.83;
    for(int i=0;i<2;i++){
        float rad;
        vec2 f=bead(p+float(i)*23.1,i==0?.93:2.91,21.+float(i)*21.,rad);
        if(i==1){
            float parent;
            vec2 core=bead(p-f*rad/2.91,.93,21.,parent);
            if(parent>.028&&parent<.17&&length(core)*parent<parent+rad*.34)continue;
        }
        if(dot(f,f)<1.&&rad>.028&&rad<.17&&distance(p,large.xz)>.65&&distance(p,small.xz)>.39){
            float m=length(f);
            vec3 nn=normalize(n*sqrt(max(.0,1.-dot(f,f)))+vec3(f.x,0.,f.y));
            vec3 R=reflect(-v,nn);
            float ss=pow(max(dot(R,normalize(vec3(-.38,.63,-.63))),0.),22.);
            float arc=exp(-sq((m-.78)/.12))*smoothstep(-.5,1.,f.y-f.x);
            c=c*(.51+arc*1.31)+vec3(.88,.93,1.)*(2.4*ss+.14*arc+.09*smoothstep(.26,.84,R.y));
        }
    }
    c*=.72+.28*smoothstep(.0,.3,rim-r);
    if(r>rim-.93){
        float cord=sin(atan(p.x,p.y)*640.+(r-rim)*13.);
        float tick=smoothstep(.943,.996,cos(atan(p.x,p.y)*28.));
        c=mix(c,vec3(.27,.138,.04)*(.78+.28*cord),tick*.81);
    }
    o=vec4(c,1.);
}
"""
_LOTUS = _ENV+"""
void main(){
    vec2 p=w.xz-vp.xz;
    float a=atan(p.y,p.x);
    float r=length(p);
    vec3 v=normalize(eye-w);
    vec3 n=normalize(N); if(n.y<0.)n=-n;
    float jitter=fbm(p*.52);
    float ribs=a*3.3422538+.045*sin(.94*r+a*3.)+.085*(jitter-.5);
    float vein=abs(fract(ribs+.5)-.5)*r*.2992;
    float main=exp(-vein*5.)*smoothstep(.26,.73,r);
    float second=abs(fract(r*1.12-vein*.87+.23*jitter+.085*sin(a*21.))-.5);
    float branches=exp(-second*36.)*smoothstep(.4,2.8,r)*(.5+.5*jitter);
    float cells2=abs(fract(vein*3.1+r*1.6+.58*jitter)-.5);
    float wax=pow(1.-smoothstep(.0,.21,min(cells2,second)),2.);
    float grain=vn(p*66.);
    float cells=vn(p*5.+jitter*.6);
    float q=fbm(vec2(r*.123,cos(11.*a)+sin(15.*a))+jitter*.36);
    vec3 low=vec3(.004,.022,.021),hi=vec3(.073,.154,.087);
    vec3 c=mix(low,hi,smoothstep(.15,.83,.17*jitter+.11*cells+.79*q));
    c=mix(c,vec3(.178,.252,.065),.48*main+.17*branches+.019*wax);
    c=mix(c,vec3(.218,.313,.12),1.-smoothstep(.47,1.1,r+.2*cells));
    c*=.77+.23*grain+.18*cells;
    float bounce=exp(-sq((r-age*9.)/.19))*smoothstep(.0,.3,age)*exp(-2.*age);
    c*=.76+.14*cos(.36*r+2.*a)+.17*jitter+.82*bounce;
    float sh=pow(max(dot(reflect(-v,n),normalize(vec3(.54,.82,-.21))),0.),12.);
    c+=vec3(.11,.168,.19)*(.35+grain*.44+cells*.21)*sh;
    float shadow=(1.-smoothstep(0.,15.,large.y-vp.y))*exp(-sq(length(p+.27)/1.7));
    float shade=(1.-smoothstep(.0,9.,large.y-vp.y))*smoothstep(-.32,.13,large.y-vp.y);
    c*=1.-shadow*.59*shade;
    float wave=sin(7.*length(p)-age*16.)*exp(-sq((r-5.4*age)/.74))*smoothstep(0.,.17,age)*exp(-age*1.6);
    c+=wave*vec3(.011,.036,.016);
    // The base of the rising sheet is wet, too. The light runs back
    // towards the centre as the rim separates into satellite beads.
    float impact=clamp(age/.645,.0,1.);
    float lip=.39+impact*2.86+sin(PI*impact)*(.11*sin(a*7.)+.085*cos(13.*a+.9));
    float pool=smoothstep(.0,.072,age)*(1.-smoothstep(.36,1.2,age));
    float film=smoothstep(lip+.1,lip-.18,r)*pool;
    c=mix(c,c*.67+vec3(.013,.032,.045),film);
    c+=vec3(.22,.31,.36)*exp(-sq((r-lip)/.09))*pool*(.64+.40*sin(a*3.));
    float tension=exp(-sq((r-lip*.37)/.109))*pool*(.56+.4*cos(4.*a));
    c+=tension*vec3(.33,.42,.45);
    c+=vec3(.31,.55,.51)*exp(-sq(length(p-vec2(.06,-.03))/.36))*pool;
    c+=vec3(.11,.15,.16)*(1.-smoothstep(.01,.38,dot(n,v)))*(.35+grain);
    o=vec4(c,1.);
}
"""
_GLOBES="""#version 430
uniform mat4 VP;
in vec3 p; in vec3 centre; in vec3 axes; in float kind;
uniform float T;
out vec3 w,N;
flat out float k;
void main(){
    k=kind;
    // The neck thins at the knot and recoils after separation. The
    // analytic inverse transpose preserves the moving specular highlights.
    float pull=kind==1.&&centre.x>.0 ? smoothstep(57.90,58.38,T)*(1.-smoothstep(58.4,58.86,T)) : 0.;
    float breadth=1.-pull*.25*p.y;
    vec3 q=vec3(p.x*breadth,p.y+.12*pull*p.y*p.y,p.z*breadth);
    vec3 normal=vec3(p.x/breadth,p.y,p.z/breadth);
    normal.y=(p.y+.25*pull*dot(normal.xz,p.xz))/(1.+.24*pull*p.y);
    w=centre+axes*q;
    N=normal/axes;
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}
"""
_WATER=_ENV+"""
flat in float k;

// The reflected field is continuous into the next lens at the cut.
uniform vec2 pixels;
uniform sampler2D ridge;
float curl(vec2 p){
    vec2 a=vec2(fbm(p*.52+2.1),fbm(p*.57-4.7));
    return fbm(p+a*1.65)+.28*fbm(p*4.5+a*3.);
}
vec3 gust(vec3 normal){
    float t=T-64.3;
    // Continue the tangent of the opening camera of 06 backwards by one
    // frame. Its noise uses song time, but the lens key is on frame 1543.
    float dt=(T-1543./24.)/1.03;
    vec3 e=vec3(-6.8,14.6,35.)+dt*vec3(3.7,-5.1,-12.);
    float a=.54-.953*dt, h=.25-.12*dt, roll=.114-.119*dt;
    vec3 f=vec3(cos(a)*sin(h),sin(a),-cos(a)*cos(h));
    vec3 right=normalize(cross(f,vec3(0,1,0)));
    vec2 xy=(gl_FragCoord.xy*2.-pixels)/pixels.y;
    xy=mat2(cos(roll),-sin(roll),sin(roll),cos(roll))*xy;
    float lens=tan(.42+.035*dt);
    vec3 ray=normalize(f+(right*xy.x+cross(right,f)*xy.y)*lens);
    vec3 rd=normalize(mix(normal,ray,smoothstep(63.44,64.20,T)));
    vec3 sun=normalize(vec3(-.29,.167,-.93));
    vec2 coord=rd.xz/(max(.0,rd.y)+.24)*(1.95-.026*e.y)+e.xz*.022;
    coord.x-=t*.30;
    float d=length(rd-sun);
    float n=curl(coord+9.1);
    float b=curl(coord*.84+vec2(-.215*t,.08*t));
    float mask=smoothstep(.41,.93,n*.78+b*.36);
    vec3 silver=vec3(.57,.72,.82)+vec3(1.18,.86,.49)*exp(-5.*d);
    vec3 storm=mix(vec3(.165,.235,.31),vec3(.024,.049,.08),smoothstep(.52,.97,b*.68+n*.5));
    vec3 c=mix(silver,storm,mask);
    c+=vec3(.84,.59,.31)*exp(-2.72*d)*(.64+.24*b)*(1.-mask*.65);
    c+=vec3(1.,.75,.54)*exp(-39.*d)*(1.-mask*.67)*2.7;
    float haze=exp(-max(rd.y,0.)*8.);
    c=mix(c,vec3(.42,.54,.61)+vec3(.8,.46,.21)*exp(-3.*d),.83*haze);
    // The farthest ridge first enters the very bottom of the reflected
    // view two frames before the cut. Intersect the actual polar profile.
    if(T>64.15 && rd.y<.29){
        vec2 p=e.xz-vec2(7.,-4.), v=normalize(rd.xz);
        float b=dot(v,p), radius=123., a=0., travel=0.;
        for(int i=0;i<3;i++){
            travel=sqrt(b*b+radius*radius-dot(p,p))-b;
            vec2 q=p+travel*v;
            a=atan(q.x,q.y);
            radius=123.+2.*sin(6.*a+2.);
        }
        float h=textureLod(ridge,vec2((fract(a/6.28318531)*2144.+.5)/2145.,.5),0.).r;
        float rise=h-e.y-travel*rd.y/length(rd.xz);
        c=mix(c,vec3(.313,.381,.443),smoothstep(-.17,.17,rise));
    }
    return c;
}
uniform float through;
uniform sampler2D backdrop;
uniform mat4 VP;
vec2 project(vec3 p){
    vec4 h=VP*vec4(p,1.);
    return h.xy*(.5/h.w)+.5;
}
void main(){
    vec3 n=normalize(N),v=normalize(eye-w);
    if(dot(n,v)<0.)n=-n;
    vec3 c=glass(n,v,w);
    vec2 uv=gl_FragCoord.xy/pixels;
    float view=clamp(dot(v,n),.0,1.);
    float fresnel=.03+.97*pow(1.-view,3.4);
    vec3 bend=refract(-v,n,.75);
    vec2 offset=(project(w+bend*.21)-uv);
    vec3 underlay=texture(backdrop,uv+offset).rgb;
    vec3 spark=1.46*max(c-vec3(.49),vec3(.0));
    if(k<-.5){
        float up=(w.y-vp.y);
        float edge=pow(1.-clamp(dot(v,n),0.,1.),3.);
        vec2 under=(w.xz-vp.xz)+n.xz*.25*up;
        vec3 leaf=mix(vec3(.007,.041,.021),vec3(.122,.19,.069),fbm(under+2.));
        leaf+=vec3(.043,.078,.026)*pow(.5+.5*cos(21.*atan(under.y,under.x)),16.);
        vec3 sheet=mix(underlay,leaf,.11)*(1.16+.46*n.y);
        float ridge=pow(.5+.5*sin(n.x*6.+n.z*11.),5.);
        c=mix(sheet,c,.11+.65*edge+.09*ridge)+spark*.54;
        c+=vec3(.22,.34,.37)*edge;
        float holes=fbm((w.xz-vp.xz)*3.1+w.y*2.);
        float loss=smoothstep(.31,.62,age);
        if(holes<loss*.76-.1&&up>.016)discard;
        float glint=pow(max(dot(normalize(reflect(-v,n)),normalize(vec3(-.42,.64,.46))),.0),11.);
        c+=vec3(1.12,1.36,1.46)*glint;
    }
    else if(k<1.5){
        // The magnifying interface inverts the brushwork under the moving cap.
        float d=k>.5?length(w-large)<length(w-small)?.59:.33:.15;
        float sitting=k>.5?(1.-smoothstep(57.68,58.36,T)):1.;
        vec3 origin=k>.5?(length(w-large)<length(w-small)?large:small):w-n*d;
        vec2 centre=project(origin);
        vec2 ray=centre-(uv-centre)*(.45+1.27*view);
        vec3 sheet=texture(backdrop,clamp(ray,.001,.999)).rgb;
        float arc=exp(-sq((n.y+.11*n.x+.28)/.24));
        vec3 lens=sheet*(.67+1.01*arc)+underlay*.13;
        lens+=vec3(.024,.038,.051)*(.32+arc);
        float coverage=sitting*(.72-.50*fresnel);
        c=mix(c,lens,coverage)+spark*(.46+.41*coverage);
    }
    if(k>1.5){
        vec3 r=reflect(-v,n);
        vec3 detail=gust(normalize(vec3(r.x*.77+.1,r.y*.39+.59,-.73+.34*r.z)));
        c=mix(c,detail,through);
    }
    o=vec4(c,1.);
}
"""
# Background is a hemisphere seen over the edge, below the paper.
_SKY = """#version 430
uniform mat4 iVP;
in vec2 u;
out vec3 w,N;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    vec4 a=iVP*vec4(p*2.-1.,1.,1.);
    w=a.xyz/a.w;N=vec3(0,1,0);
    gl_Position=vec4(p*2.-1.,.99999,1.);gl_ClipDistance[0]=1.;
}
"""
_MIST = _ENV+"""
void main(){
    vec3 d=normalize(w-eye);
    vec3 c=clouds(d);
    vec2 q=d.xz/(.45+abs(d.y));
    float valley=smoothstep(-.1,.14,d.y-.21*fbm(q*4.));
    vec3 land=mix(vec3(.016,.044,.037),vec3(.25,.34,.26),fbm(q*11.));
    c=mix(land*.47,c,valley);
    if(d.y<0.){
        vec2 p=eye.xz-eye.y*d.xz/min(d.y,-.036);
        float a=fbm(p*vec2(.017,.041)+T*.12);
        float b=fbm(p*vec2(.007,.018)-a*.9);
        float sh=pow(smoothstep(.689,.94,a+.26*b),6.);
        vec3 lake=vec3(.012,.027,.028)*(.57+.54*b)+vec3(.14,.21,.27)*pow(b,2.5);
        lake+=vec3(.43,.5,.51)*sh;
        for(int j=0;j<3;j++){
            vec2 g=p/(17.+float(j)*5.)+float(j)*12.;
            vec2 ij=floor(g);
            float intensity=hs(ij+31.);
            vec2 x=fract(g)-.34-.32*vec2(hs(ij),hs(ij+2.11));
            float r=length(x)*mix(9.,4.,hs(ij+5.));
            float circle=(1.-smoothstep(.57,1.14,r))*smoothstep(.73,.99,intensity);
            lake+=vec3(.31,.29,.201)*circle*(.56+.44*sin(T*2.+71.*intensity));
        }
        // Stems enter the pool through a dark meniscus and travelling rings.
        vec2 roots[5]=vec2[5](vec2(-41.,81.),vec2(44.,96.),vec2(-22.,139.),vec2(22.,126.),vec2(-68.,46.));
        for(int j=0;j<5;j++){
            vec2 d1=p-roots[j];
            float r=length(d1);
            float pulse=cos(2.8*r-6.*T+float(j));
            float rd=max(.0,dot(d1,normalize(d.xz)));
            float streak=length(d1-normalize(d.xz)*rd);
            lake*=1.-.5*exp(-sq(streak/1.2)-rd*.09);
            lake+=vec3(.081,.11,.12)*pow(.5+.5*pulse,3.)*exp(-r*.16);
        }
        c=mix(c,lake,1.-smoothstep(-.39,-.075,d.y));
    }
    o=vec4(c,1.);
}
"""

def _unit_ball(n,m):
    def f(u,v):
        y=np.cos(u*pi)
        return np.stack([np.sin(u*pi)*np.sin(v*2*pi),y,np.sin(u*pi)*np.cos(v*2*pi)],-1)
    return grid(f,n+1,m+1)[:,:3]

def _dewdrops():
    r=np.random.default_rng(16)
    base=[]
    for _ in range(280):
        x,z=r.uniform(-21,21),r.uniform(21,EDGE+2)
        if x*x+z*z>EDGE**2 or abs(x)<.055*z+1.:continue
        rad=.035+.119*r.random()**3
        base.append((x,_canopy(x,z)+.6*rad,z,rad,rad*.87,rad,0))
    for _ in range(118):
        x,z=r.uniform(-17,17,2)
        if np.hypot(x,z)<.9:continue
        rad=.042+.099*r.random()**3
        base.append((x+POND[0],_pad(x,z)+.86*rad,z+POND[2],rad,rad*.97,rad,0))
    return np.asarray(base,'f4')

# Through the last rib, the camera sees the pond on both sides of the leaf.
def _garden():
    Gd=[]
    def put(V,k):
        Gd.append(np.column_stack([V,np.full(len(V),k)]))
    # Actual hem, bundled silk and the ends of the bamboo.
    for offset,radius,m in ((.06,.116,4),(.24,.07,5),(.47,.045,4)):
        a=np.linspace(-pi*.61,pi*.61,599)
        x=(EDGE-offset)*np.sin(a)
        z=(EDGE-offset)*np.cos(a)
        put(tube(np.stack([x,_canopy(x,z)-.073,z],1),radius,9),m)
    for j in range(-8,9):
        a=j*pi/14.
        r=np.linspace(9.,EDGE+.26,33)
        x,z=r*sin(a),r*cos(a)
        y=_canopy(x,z)-.42
        put(tube(np.stack([x,y,z],1),.335,10),6)
        put(tube(np.stack([x[-3:],y[-3:],z[-3:]],1),[.342,.37,.29],12),5)
    zz=EDGE
    head=_canopy(0,zz)
    for i in range(8):
        u=np.linspace(-.78,.78,18)
        put(tube(np.stack([u-.04,head-.54*(1.-u*u)+.044*i,zz+.06+.09*np.cos(u*3)+.021*i],1),.037,7),5)
    rng=np.random.default_rng(90)
    A=[(-36,133,46,16),(-76,97,29,25),(-21,45,27,25),(34,49,34,24),
       (51,105,56,20),(61,148,36,15),(26,143,29,14)]
    for x,z,h,r in A:
        pad=grid(lambda u,v:(_pad_grid(u,v)-POND)*r/29.+[x,h,z],15,52)
        put(pad,1)
        put(tube([[x-4,0,z+2],[x+1,h*.54,z],[x,h,z]],.56,8),2)
    for x,y,z,sz in ((-38,67,81,1.15),(47,54,96,.93),(-19,77,139,.94),(25,47,126,.68),(-65,82,46,1.)):
        put(tube([[x-3,0,z],[x-1,y*.55,z+3],[x,y,z]],.58,11),2)
        for ring in range(3):
            count=6+ring*2
            for i in range(count):
                a=(i*2*pi/count)+.47*ring
                theta=.21+.37*ring+rng.uniform(-.24,.15)
                height=sz*rng.uniform(8.1,12.8)
                def petal(u,v):
                    f=(v-.5)*.67*np.sin(u*pi)**.81
                    r=.05+u*.48*np.sin(theta)+u*u*.61*np.sin(theta)+f*f*1.56
                    return np.stack([r*cos(a)-f*sin(a),u*cos(theta)-.11*u**3+r*.21,r*sin(a)+f*cos(a)],-1)*height+[x,y,z]
                pet=grid(petal,11,9)
                put(pet,10+(pet[:,1]-y)/height)
    return np.concatenate(Gd)

_GARDENV=_V.replace('out vec3 w;','in float m; out float mat; out vec3 w;').replace('w=p;','w=p; mat=m;')
_GARDENF=_ENV+"""
in float mat;
void main(){
    vec3 n=normalize(N),v=normalize(eye-w);
    if(dot(n,v)<0.)n=-n;
    float g=vn(w.xz*vec2(1.3,6.8)+w.y);
    vec3 c;
    if(mat>8.){
        float stripe=fbm(vec2(w.x*7.+w.z*8.,w.y*.14));
        float h=smoothstep(10.21,10.98,mat+.08*stripe);
        c=mix(vec3(.58,.49,.41),vec3(.49,.073,.128),h);
        c*=.26+.98*pow(abs(dot(n,normalize(vec3(-.69,.39,-.46)))),1.34)+.22*stripe;
        c*=.57+.73*smoothstep(9.92,10.63,mat);
        c+=vec3(.54,.41,.37)*pow(max(1.-dot(v,n),0.),4.);
        c+=vec3(.06,.037,.03)*max(.0,n.y);
    }else if(mat<3.){
        c=mix(vec3(.005,.026,.019),vec3(.106,.23,.073),.71*fbm(w.zx*.16)+.19*g);
        c*=.65+.44*sin(.05*w.z+.11*w.x)+.57*n.y;
    }else{
        float d=smoothstep(5.1,5.9,mat);
        c=mix(vec3(.24,.029,.009),vec3(.286,.124,.042),clamp(mat-4.,.0,1.));
        c*=.33+.56*g+.36*max(.0,n.y);
        c*=1.-d*.34;
        float twist=sin(38.*w.x+w.y*17.+w.z*2.);
        c*=.88+.12*twist;
        c+=vec3(.17,.065,.012)*pow(max(dot(v,n),0.),18.)*(.52+.48*g);
    }
    float haze=1.-exp(-length(eye-w)*.0024);
    o=vec4(mix(c,vec3(.27,.35,.36),haze),1.);
}
"""

# Thin, torn sheet of water at impact. Its lip is corrugated, then breaks up
# into the ballistic beads as the central rebound clears the rim.
_CROWNV="""#version 430
uniform mat4 VP; uniform float age;
in vec2 uv;
out vec3 w,N;
flat out float k;
vec3 pos(vec2 f){
    float a=f.x*6.283185307;
    float y=f.y;
    float t=clamp(age/.645,0.,1.);
    float u=sin(t*3.14159265);
    float tines=pow(.5+.5*sin(12.*a+.81*sin(4.*a)+t*.97),2.5);
    float h=(.50+.69*tines+.20*cos(5.*a)+.10*sin(23.*a))*u;
    h*=1.-smoothstep(.53,.97,t)*(.55+.45*cos(4.*a+2.));
    float r=.39+t*2.86+u*(.11*sin(a*7.)+.085*cos(13.*a+.9));
    r+=(.81+.19*y*y+.13*tines)*y*u;
    float k=r/29.;
    float base=40.+5.15*k*k+k*k*k*(1.22*sin(5.*a+1.)+.81*sin(10.*a)+.29*sin(17.*a+1.9))+.08*k*cos(21.*a);
    return vec3(r*cos(a)+1.15,base-.008+h*pow(y,1.61),r*sin(a)+%f);
}
void main(){
    w=pos(uv);
    N=normalize(cross(pos(uv+vec2(.0003,0.))-w,pos(uv+vec2(0.,.001))-w));
    gl_Position=VP*vec4(w,1.);
    k=-1.;gl_ClipDistance[0]=w.y;
}
"""%POND[2]

def _ridge_profile(c):
    # Same far ring as gong.far. Skip the two inner rings, which never
    # enter this reflection. Preserve the shared 1947 noise sequence.
    rng=np.random.default_rng(1947)
    u=np.linspace(0.,1.,2145)
    rough=np.zeros_like(u)
    for j in range(3):
        for i in range(9):
            n=(7+j)*2**i
            y=rng.normal(size=n)
            if j==2:
                rough+=.54**i*np.interp(u,np.linspace(0.,1.,n+1),np.r_[y,y[0]])
    h=123.*(.169+.049*np.sqrt(.26+(rough+.25)**2)+.020*rough)
    return c.texture((len(h),1),1,h.astype('f4').tobytes(),dtype='f4')

def _optics(s):
    c=s.c
    elems={}
    for m,f,mesh in ((PAPER,_PAPER,grid(_para_grid,71,449)),
                     (LOTUS,_LOTUS,grid(_pad_grid,106,337))):
        p=c.program(vertex_shader=_V,fragment_shader=f)
        va=c.vertex_array(p,[(c.buffer(mesh.astype('f4').tobytes()),'3f 3f','p','n')])
        elems[m]=p,va
    p=c.program(vertex_shader=_SKY,fragment_shader=_MIST)
    elems[MIST]=p,c.vertex_array(p,[])
    p=c.program(vertex_shader=_GLOBES,fragment_shader=_WATER)
    dew=_dewdrops()
    drop=c.buffer(reserve=7*4*64)
    buf=c.buffer(dew.tobytes())
    def balls(o,n,m):
        return c.vertex_array(p,[(c.buffer(_unit_ball(n,m).astype('f4').tobytes()),'3f','p'),
                 (o,'3f 3f 1f/i','centre','axes','kind')])
    elems[WATER]=p,balls(drop,34,48),drop,balls(buf,10,16),len(dew)
    p=c.program(vertex_shader=_GARDENV,fragment_shader=_GARDENF)
    g=_garden().astype('f4')
    elems['hem']=p,c.vertex_array(p,[(c.buffer(g.tobytes()),'3f 3f 1f','p','n','m')])
    p=c.program(vertex_shader=_CROWNV,fragment_shader=_WATER)
    uv=grid(lambda u,v:np.stack([u,v,0*u],-1),374,9)[:,:2].astype('f4')
    elems['crown']=p,c.vertex_array(p,[(c.buffer(uv.tobytes()),'2f','uv')])
    tex=c.texture((s.W,s.H),4,dtype='f2')
    tex.repeat_x=tex.repeat_y=False
    elems['plate']=c.framebuffer([tex],c.depth_renderbuffer((s.W,s.H))),tex
    elems['ridge']=_ridge_profile(c)
    return elems

def _rebound(t):
    a=max(0.,t-HIT)
    return POND+V3(.27*a,.31+6.8*a-1.08*a*a,1.2*a)

def _ballistics():
    r=np.random.default_rng(800)
    k=48
    a=2*pi*np.arange(k)/k+r.uniform(-.07,.07,k)
    v=r.uniform(2.25,8.6,k)
    return np.column_stack([np.cos(a)*v,r.uniform(.88,5.5,k),np.sin(a)*v]),r.uniform(.057,.19,k)

_DV,_DR=_ballistics()

def _moving(t):
    (b,vb),(a,va),d=_drops(t)
    on=1.-sm(57.61,57.89,t)
    more,(jb,ja)=_small_ones(t,b,a) if t<57.6 else ([],(0.,0.))
    # Fast: long and narrow. Stopped: it sags into a round bead again. A bead swallowed on the way shakes it.
    pulse=min(va/9.,1.)
    shots=[[*a,.318*(1.-.13*pulse*on)+.35*ja,.334-.061*on,.357+.19*pulse*on-.35*ja,1.]]+more
    dt=t-HIT
    if dt<.165:
        k=sm(57.72,58.30,t)-sm(58.38,59.1,t)
        crush=sm(-.005,.165,dt)
        b[1]=max(b[1],LEAF+.55-.51*crush)
        k2=(1.+.47*k)*(1.-.83*crush)
        stretch=(1.-sm(57.41,57.83,t))*(.10+.42*min(vb/10.,1.)-.9*jb)
        taper=1.-sm(.093,.165,dt)
        shots.append([*b,d*(1.-.06*stretch)*taper/sqrt(k2),d*k2*(1.-.5*stretch),d*(1.+stretch)*taper/sqrt(k2),1.])
    if dt>0:
        q=POND+_DV*(1.42*(1.-exp(-dt*.86)))
        q[:,1]-=3.5*dt*dt
        ground=_pad(q[:,0]-POND[0],q[:,2]-POND[2])+_DR*.82
        q[:,1]=np.maximum(q[:,1]+.16,ground)
        dr=_DR*max(.0001,sm(.002,.138,dt))
        shots.extend(np.column_stack([q,dr,dr,dr,np.zeros(len(dr))]))
        k=sm(.0,.28,dt)
        w=.341*k
        h=(1.+.36*sin(dt*13.)*exp(-dt))
        shots.append([*_rebound(t),w/h**.5,w*h,w/h**.5,2.])
    return np.asarray(shots,'f4')

def _draw05(s,cm,VP,eye,t,q):
    if not hasattr(s,'b_optics'): s.b_optics=_optics(s)
    M=s.b_optics
    _ink(s)
    (b,_),(a,_),d=_drops(t)
    inv=np.linalg.inv(VP)
    origin=inv[:3,2]/inv[3,2]
    B=dict(**cm,large=tuple(b),small=tuple(a),age=t-HIT,calligraphy=9,
           through=sm(62.97,63.85,t),pixels=(float(s.W),float(s.H)),iVP=inv.T)
    B['eye']=tuple(origin)
    p,v=M[MIST]
    s.put(p,**B)
    v.render(vertices=3)
    meshes=['hem',LOTUS,PAPER]
    for m in meshes:
        p,v=M[m]
        s.put(p,**B)
        v.render()
    # Freeze only this sample of the opaque scene. The splash and beads
    # read the same lens point and instant, including over moving writing.
    plate,tex=M['plate']
    s.c.copy_framebuffer(plate,s.main[1])
    s.main[1].use()
    tex.use(11)
    B['backdrop']=11
    M['ridge'].use(12)
    B['ridge']=12
    if HIT+.001<t<HIT+.645:
        p,v=M['crown']
        s.put(p,**B)
        v.render()
    p,v,buf,va,n=M[WATER]
    s.put(p,**B)
    va.render(instances=n)
    drops=_moving(t)
    buf.write(drops.tobytes())
    v.render(instances=len(drops))

# Dolly on an arc around the larger drop. Angle above horizontal and azimuth
# are animated separately so that the lens can look up at the end of the fall.
_OCAM=[
# time   distance  elevation  yaw   fov     roll    aperture
 (51.,     3.8441,   .8786, -.2069,  .49,   -.3283, .008),
 (51.36,   8.44,     .91,    .166,  .50,   -.028,   .038),
 (52.10,  18.4,      .72,    .51,   .56,    .11,   .095),
 (53.6,   21.3,      .53,   -.28,   .64,   -.086,  .149),
 (55.38,  19.3,      .59,   -.56,   .64,   -.153,  .112),
 (56.59,  22.4,      .97,   -.36,   .65,   -.034,  .104),
 (57.72,  9.6,       .72,   -.06,   .55,    .092,  .074),
 (58.34,   7.9,      .13,    .145,  .53,    .074,  .071),
 (58.98,  10.5,      .22,    .77,   .56,   -.10,   .088),
 (59.67,  17.1,      .97,   1.03,   .65,   -.22,   .105),
 (60.28,  16.,       .70,    .57,   .69,   -.12,   .083),
 (61.,    14.2,       .36,    .13,   .66,   -.037,  .079),
 (61.76,  12.4,      .15,   -.47,   .62,    .073,  .086),
 (62.72,   6.6,     -.16,   -.94,   .51,    .105,  .075),
 (63.45,   2.50,      -.54,  -1.14,   .46,   -.024,  .031),
 (64.04,    .903,   -.81,  -1.27,   .43,   -.11,   .004),
 (64.34,    .58,    -.93,  -1.29,   .42,   -.14,   .002)
]
HOOK=V3(-3.49,0,39.06)          # where the falling stroke of 春 crosses the 日 under it, the same point as on the wall
HOOK[1]=_canopy(HOOK[0],HOOK[2])

def _lens05(t):
    b,a,d=_run(t)
    d,h,ya,fov,roll,ap=key(t,*[(v[0],v[1:]) for v in _OCAM])
    p=kit.lerp(b,a,.49-.49*sm(57.63,58.88,t))
    p=kit.lerp(HOOK,p,sm(51.,52.01,t))
    p=kit.lerp(p,POND+V3(0,.42,0),sm(60.17,HIT,t))
    p=kit.lerp(p,_rebound(t),sm(60.39,62.05,t))
    f=V3(sin(ya)*cos(h),sin(h),cos(ya)*cos(h))
    e=p+d*f
    b=_drops(t)[0][0]
    fp=kit.lerp(p,b,sm(51.33,52.12,t)*(1.-sm(59.86,HIT,t)))
    fp=kit.lerp(fp,_rebound(t),sm(60.96,61.83,t))
    fp-=.34*f*sm(62.7,63.9,t)
    return e,p,fov,roll,ap,fp

def s05(s,t):
    eye,at,fov,roll,ap,focus=_lens05(t)
    return dict(pal='summer',eye=eye,at=at,fov=fov,focus=focus,roll=roll,ap=ap,
                expo=1.-.09*sm(63.02,64.20,t),
                things=[],inst=[],umbs=[],draw=[_draw05,_edge],sub=_words((51.08,57.92)))

SHOTS=[(START,s04),(HINGE,s05)]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
