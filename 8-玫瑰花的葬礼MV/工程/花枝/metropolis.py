"""悬城 · 两岸卷起，金线翻涌。Immutable geometry in metres.
draw(vp,eye,q,t) after env and before petals. Pass mirror=True into the
reflection framebuffer as well. No textures or framebuffer changes.
"""
from pathlib import Path
from math import pi,cos,sin,tau
import numpy as np

TOWERS=((-10.5,0.,-21.),(10.5,0.,-21.))
# Wall, parapet, crown light, carriageway, navigation light, stone, sky fin.
GLASS,BAND,GLOW,ROAD,BEACON,STONE,FIN,RAIL,FOUND=range(9)


def _city():
    rng=np.random.default_rng(41272)
    U=rng.uniform
    panels=[]
    tags=[]
    def push(p,k,seed,tone=0.,power=1.):
        panels.extend(p)
        tags.extend([(k,seed,tone,power)]*len(p))
    def quad(a,b,c,d,k,seed,tone=0,power=1.):
        push([(a,b,c,d)],k,seed,tone,power)
    def wall(lo,hi,k,s,hue=0,power=1.):
        push(list(zip(lo,lo[1:]+lo[:1],hi[1:]+hi[:1],hi)),k,s,hue,power)
    def cap(P,k,s):
        # Convex polygon, packed in pairs of triangles.
        for i in range(1,len(P)-1,2):
            quad(P[0],P[i],P[i+1],P[min(i+2,len(P)-1)],k,s)
    def section(x,z,y,w,d,r=.13,yaw=0.,n=8):
        if n>8:
            points=[(.5*cos(tau*j/n),.5*sin(tau*j/n)) for j in range(n)]
        else:
            e=.5-r
            points=[(-e,-.5),(e,-.5),(.5,-e),(.5,e),
                    (e,.5),(-e,.5),(-.5,e),(-.5,-e)]
        C,S=cos(yaw),sin(yaw)
        return [(x+a*w*C-b*d*S,y,z+a*w*S+b*d*C) for a,b in points]
    def pin(x,z,base,H,r,s,light=True):
        lo=section(x,z,base,2*r,2*r,.272)
        hi=section(x,z,base+H,r*.33,r*.33,.272)
        wall(lo,hi,BAND,s)
        if light:
            wall(section(x,z,base+H-.083,.116,.116),
                 section(x,z,base+H+.06,.112,.112),BEACON,s,1.,4.5)
    def tower(x,z,w,d,H,s,hue,close=False):
        r=U(.042,.19)
        steps=1+(H>8.2)+(H>14 and s>.33)
        sides=12 if s<.17 else 8
        y0=.04
        for j in range(steps):
            y1=H if j==steps-1 else H*(.69 if j==0 else .884)
            def ring(y,k=1.):
                return section(x,z,y,w*k,d*k,r,0.,sides)
            a=ring(y0)
            b=ring(y1,.965 if s<.26 else 1.)
            wall(a,b,GLASS,s,hue,H)
            cap(b,BAND,s)
            if j==steps-1 or close:
                width=.093 if H>7. else .063
                wall(ring(y1,1.016),ring(y1+.128,1.016),BAND,s)
                if (s>.615 or (s>.32 and j==steps-1)):
                    wall(ring(y1+.022,1.022),ring(y1+width,1.022),GLOW,s,hue,.57+.85*s)
            if s>.57 and close:
                for idx in (0,2,4,6):
                    A,B=a[idx],b[idx]
                    x0,_,z0=A
                    x1,_,z1=B
                    xx=(x0-x)*.024
                    zz=(z0-z)*.024
                    quad(A,(x0+xx,y0,z0+zz),(x1+xx,y1,z1+zz),B,FIN,s,hue)
            w*=U(.73,.89)
            d*=U(.72,.93)
            y0=y1
        if H>6.1:
            k=H+min(.73,H*.045)
            L=section(x,z,H,w*.72,d*.62,.07)
            T=section(x,z,k,w*.65,d*.57,.08)
            wall(L,T,BAND,s)
            cap(T,BAND,s)
            if H>10. and s<.43:pin(x,z,k,U(.84,2.2),.079,s)
    def landmark(side):
        # The two tapered, rotating fans carry real gilded vertical ribs.
        # Crown petals are cut to different heights, not a flat luminous lid.
        x,z=side*10.5,-21.
        hue=.88 if side<0 else .13
        s=.096 if side<0 else .198
        def ring(y,pad=1.):
            u=y/21.15
            k=(1.-.39*u+.078*sin(tau*u))*pad
            return section(x-side*(.83*u**3),z+.23*u,y,4.85*k,5.7*k,.20,
                           side*(.05+.88*u**1.8),16)
        levels=(.15,2.26,4.21,6.37,8.51,10.71,12.72,14.75,16.53,18.15,19.34,20.20,21.15)
        for j,(h0,h1) in enumerate(zip(levels,levels[1:])):
            a=ring(h0)
            b=ring(h1)
            wall(a,b,GLASS,s,hue,22.)
            base=ring(h0,1.036)
            neck=ring(h1,1.036)
            for i in range(len(a)):
                A,B=np.array(base[i]),np.array(neck[i])
                C,D=np.array(base[(i+1)%16]),np.array(neck[(i+1)%16])
                X,Y=A+(C-A)*.123,B+(D-B)*.123
                quad(A,X,Y,B,GLOW if i%4==1 or j>=10 else FIN,s,
                     0. if i%4!=1 else hue,1.43 if j>8 else .58)
                quad(a[i],A,B,b[i],BAND,s)
            if j in (1,4,7,9,10,11):
                wall(ring(h1-.13,1.031),ring(h1+.03,1.031),BAND,s)
                wall(ring(h1-.088,1.053),ring(h1+.005,1.053),GLOW,s,0. if j!=10 else hue,2.4)
        cap(ring(21.15),BAND,s)
        base=ring(21.13,1.047)
        for i,A in enumerate(base):
            B=base[(i+1)%16]
            def edge(p,f):
                h=21.55+1.66*(.5+.5*cos(f*tau/16))**2
                return (x-side*.85+(p[0]-x+side*.85)*.69,h,z+(p[2]-z)*.70)
            C,D=edge(B,i+1),edge(A,i)
            quad(A,B,C,D,FIN,s,hue)
            quad(C,D,tuple(np.array(D)+[0,.098,0]),tuple(np.array(C)+[0,.098,0]),GLOW,s,0.,3.41)
        pin(x-side*.8,z,21.1,2.83,.106,s)
        for d in (-1,1):
            pin(x-side*.8,z+d*.48,21.17,1.36,.039,s,False)

    for side in (-1,1):
        landmark(side)
        for row,(cx,dx) in enumerate(((9.35,3.6),(14.57,4.44),(20.2,5.11),
                                       (26.4,5.56),(33.1,6.2),(40.48,6.8),(49.,7.3))):
            z=-75.-U(.1,4.)
            while z<47:
                depth=U(2.8,5.46) if row<3 else U(3.7,7.43)
                mid=z+depth*.5
                z+=depth+U(.26,1.3)
                if row==0 and abs(mid+21)<3.83+depth*.5:continue
                if row==1 and abs(mid+21)<3.8+depth*.5:continue
                h=U(3.1,8.3) if row==0 else U(5.2,10.+min(row,4)*2.05)
                if mid> -10.: h*=.76
                if row==0 and -19.<mid<-8.:h*=.64
                if row>3 and U(0.,1.)<.12:h=U(17.5,21.4)
                xx=side*(cx+U(-.32,.32))
                tone=U(0.,1.)
                if tone<.71:tone=0.
                elif tone<.885:tone=.13
                else:tone=.88
                tower(xx,mid,dx*U(.74,1.0),depth,h,U(.01,.998),tone,row<3)
        # Quays, elevated expressways and distant lanes. Ramps have a slight
        # camber; the paired lanes carry independent moving headlights.
        for lane,x in enumerate((6.18,12.18,23.21,36.57)):
            half=.92 if lane==0 else .44
            for j in range(27):
                z0=-77.+5.*j
                z1=z0+5.
                def coord(z,dx,dy):
                    return (side*(x+dx+.12*sin(.26*z+side)),.35+.15*lane+.135*sin(z*.13)+dy,z)
                def strip(a,b,c,d,kind,intensity=1.):
                    quad(coord(z0,a,b),coord(z0,c,d),coord(z1,c,d),coord(z1,a,b),kind,float(side),float(lane),intensity)
                strip(-half,0.,half,0.,ROAD)
                for k in (-1,1):
                    strip(k*half,-.8,k*half,.08,STONE)
                    strip(k*half,.083,k*(half-.046),.083,RAIL,.24)
                    strip(k*(half-.085),.135,k*(half-.085),.159,RAIL,.13)
                if lane==0:
                    strip(-.981,-.39,-.981,.24,BAND)
                    strip(-.981,.24,-.905,.24,STONE)
                    strip(-.982,-.06,-.982,.013,RAIL,.60)
        # A rolling apron between the fixed canal and the rising platforms.
        for j in range(22):
            a=5.+j/22.
            b=5.+(j+1)/22.
            quad((side*a,.02,-77.),(side*b,.02,-77.),(side*b,.02,52.),
                 (side*a,.02,52.),9,.22,0.,0.)
        for j in range(10):
            a=5.+j*4.60
            b=a+4.60
            quad((side*a,.02,-77.),(side*b,.02,-77.),(side*b,.02,52.),
                 (side*a,.02,52.),FOUND,.71,0.,0.)
        quad((side*5.,-.18,-77.),(side*5.,.02,-77.),(side*5.,.02,52.),
             (side*5.,-.18,52.),STONE,.18,0.,0.)
    P=np.asarray(panels,'f4')
    tag=np.asarray(tags,'f4')
    d=P[:,1]-P[:,0]
    e=P[:,3]-P[:,0]
    norm=np.cross(d,e)
    norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1.e-8)
    # U is measured in metres, with no dependence on camera position.
    uv=np.zeros((len(P),4,2),'f4')
    uv[:,1:3,0]=np.linalg.norm(d,axis=1)[:,None]
    uv[:,:,1]=P[:,:,1]
    A=np.empty((len(P),4,12),'f4')
    A[:,:,:3]=P
    A[:,:,3:6]=norm[:,None,:]
    A[:,:,6:8]=uv
    A[:,:,8:12]=tag[:,None,:]
    return np.ascontiguousarray(A[:,[0,1,2,0,2,3]].reshape(-1,12))


class Metropolis:
    def __init__(self,ctx):
        from moderngl import TRIANGLES
        self.mode=TRIANGLES
        self.ctx=ctx
        base=Path(__file__).resolve().parent
        self.p=ctx.program(vertex_shader=(base/'metro.vert').read_text(encoding='utf-8-sig'),
                           fragment_shader=(base/'metro.frag').read_text(encoding='utf-8-sig'))
        self.buffer=ctx.buffer(_city().tobytes())
        self.vao=ctx.vertex_array(self.p,[(self.buffer,'3f 3f 2f 4f','pos','normal0','facade','meta')])

    def draw(self,vp,eye,q,t,mirror=False):
        amount=float(getattr(q,'metro',0.))
        if amount<=.00001:return
        import moderngl as gl
        p=self.p
        p['vp'].write(np.ascontiguousarray(np.asarray(vp,'f4').T).tobytes())
        p['eye'].value=tuple(map(float,eye))
        p['clockM'].value=float(t)
        p['foldM'].value=float(getattr(q,'fold',0.))
        p['gorge'].value=float(getattr(q,'gorge',0.))
        p['pulseM'].value=float(getattr(q,'pulse',0.))
        p['flipM'].value=-1. if mirror else 1.
        crown=float(getattr(q,'crown',0.))
        blend=amount<.9999 or (.00001<crown<.9999)
        c=self.ctx
        if blend:
            c.enable(gl.BLEND)
            c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
        try:
            for inverted,alpha in ((0,amount),(1,amount*crown)):
                if alpha<=.00001:continue
                p['inverted'].value=inverted
                p['opacityM'].value=alpha
                self.vao.render(self.mode)
        finally:
            if blend:
                c.disable(gl.BLEND)
                c.blend_func=(gl.ONE,gl.ZERO)

    def release(self):
        self.vao.release()
        self.buffer.release()
        self.p.release()

