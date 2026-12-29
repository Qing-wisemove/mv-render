"""3D macro-photography stage for 回信, in a dedicated Colab session."""
import os,sys,math
import steady
from pathlib import Path
base=Path(__file__).resolve().parent
if not str(base).startswith('/content/mv27/'):
    raise SystemExit('Only use Colab GPU.')
os.environ.update(__EGL_VENDOR_LIBRARY_FILENAMES='/content/mv27/nvidia.json',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import numpy as np
import moderngl as mg
from math import sin,cos,radians,tan
from PIL import Image
def norm(x):
    return x/max(1e-9,np.linalg.norm(x))
def basis(E,D,roll=0):
    f=norm(np.subtract(D,E))
    s=norm(np.cross(f,[0,1,0]))
    r=s*cos(roll)+np.cross(s,f)*sin(roll)
    return f,r,np.cross(r,f)
def view(eye,f,r,u):
    v=np.eye(4)
    v[:3,:3]=[r,u,-f]
    v[:3,3]=-v[:3,:3]@eye
    return v
def ortho(p,light,extent):
    pos=p+light*11.
    f,r,u=basis(pos,p)
    mat=np.eye(4)
    mat[0,0]=mat[1,1]=1/extent
    mat[2,2],mat[2,3]=-2./22.,-1.
    return mat@view(pos,f,r,u)
def projection(tf):
    return np.array([[.5625/tf,0,0,0],[0,1./tf,0,0],[0,0,-1.000100005,-.020001],[0,0,-1.,0.]])
def put(p,**kw):
    for k,v in kw.items():
        if k not in p:continue
        u=p[k]
        if isinstance(v,np.ndarray) and v.ndim>1:
            u.write(np.ascontiguousarray(v.T if v.shape==(4,4) else v,'f4').tobytes())
        elif isinstance(v,(list,tuple,np.ndarray)):u.value=tuple(v)
        else:u.value=v
def txt(n):return (base/n).read_text()
FV='#version 430\nout vec2 v;void main(){v=vec2((gl_VertexID&1)*4-1,(gl_VertexID&2)*2-1);gl_Position=vec4(v,0.,1.);}'
def mesh(c,n,m):
    uv=np.array([(i*math.tau/n,max(.003,j/m)) for j in range(m+1) for i in range(n)],'f')
    ix=[]
    for j in range(m):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n
            ix.extend([a,b,b+n,a,b+n,a+n])
    return c.buffer(uv.tobytes()),c.buffer(np.array(ix,'i').tobytes())
def split(tiny,close):
    m=close[:,10]<0
    far=np.linalg.norm(close[:,:3]-split.eye,axis=1);f=m&(close[:,3]<.17)&(close[:,3]<.085*far)&(m.sum()>900)      # coarse only when small on the screen
    return [tiny,close[~m],close[m&~f],close[f]]
split.eye=np.zeros(3)
def guard(fs):
    """No invalid value may leave a fragment shader: one bad pixel would spread through the blur."""
    import re
    m=re.search(r'\bout\s+vec4\s+(\w+)\s*;',fs or '')
    if not m or fs.count('void main()')!=1:return fs
    n=m.group(1);return fs.replace('void main()','void main_()')+'\nvoid main(){main_();if(any(isnan(%s))||any(isinf(%s)))%s=vec4(0.);else %s=clamp(%s,vec4(0.),vec4(400.));}\n'%(n,n,n,n,n)
_program=mg.Context.program
def _safe(self,*a,**k):
    if k.get('fragment_shader'):k['fragment_shader']=guard(k['fragment_shader'])
    return _program(self,*a,**k)
mg.Context.program=_safe
def limbs_(o):
    own={i for h in getattr(o,'palms',None) or [] for i in h['ids']};return [l for l in o.silk if id(l[0]) not in own]
class Camera:
    def __init__(s,W,H):
        s.W,s.H=W,H
        c=s.ctx=mg.create_standalone_context(require=430,backend='egl')
        assert 'Tesla T4' in c.info['GL_RENDERER'],c.info['GL_RENDERER']
        print('GPU',c.info['GL_RENDERER'],W,H,flush=True)
        def tex(w=W,h=H,typ='f2'):
            a=c.texture((w,h),4,dtype=typ);a.repeat_x=a.repeat_y=False
            return a
        def screen(fs):
            p=c.program(vertex_shader=FV,fragment_shader=fs)
            return p,c.vertex_array(p,[])
        s.env=screen(txt('water.glsl').replace('// LAND',txt('tideland.glsl')).replace('// HEAVEN',txt('heaven.glsl')))
        s.lens=screen(txt('lens.frag'))
        s.post=screen(txt('finish.frag'))
        s.ot=tex(typ='f1');s.of=c.framebuffer([s.ot])
        s.raw=tex();s.z=c.depth_texture((W,H));s.z.compare_func=''
        s.z.repeat_x=s.z.repeat_y=False
        s.z.filter=(mg.NEAREST,mg.NEAREST)
        s.main=c.framebuffer([s.raw],s.z)
        s.rtex=tex(W*2//3,H*2//3)
        s.rmap=c.framebuffer([s.rtex],c.depth_renderbuffer(s.rtex.size))
        s.accum=tex();s.mix=c.framebuffer([s.accum])
        s.sm=c.depth_texture((1536,1536))
        s.sm.compare_func='<='
        s.sm.repeat_x=s.sm.repeat_y=False
        s.shadows=c.framebuffer(depth_attachment=s.sm)
        s.noise=c.texture((512,512),1,np.random.default_rng(361).integers(0,256,size=(512,512),dtype='u1').tobytes())
        s.noise.filter=(mg.LINEAR,mg.LINEAR)
        s.dry=c.program(vertex_shader=txt('petal.vert'),fragment_shader='#version 430\nvoid main(){}')
        s.petal=c.program(vertex_shader=txt('petal.vert'),fragment_shader=txt('petal.frag'))
        s.ibo=[c.buffer(reserve=12*4*44000,dynamic=True) for _ in range(4)]
        s.mesh=[]
        for k in (0,1,2,3):
            vbo,ibo=mesh(c,*((20,4),(96,20),(112,26),(34,9))[k])
            draw=[]
            for p in [s.dry,s.petal]:
                draw.append(c.vertex_array(p,[(vbo,'2f','param'),(s.ibo[k],'4f 4f 4f /i','ps','spin','seed')],ibo))
            s.mesh.append(draw)
        s.deep=c.buffer(reserve=48*30000,dynamic=True);vbo,ibo=mesh(c,34,9)          # petals which exist only in the reflection
        s.air_=c.buffer(reserve=48*8000,dynamic=True);s.airva=c.vertex_array(s.petal,[(vbo,'2f','param'),(s.air_,'4f 4f 4f /i','ps','spin','seed')],ibo)      # and those which have no reflection
        s.deepva=c.vertex_array(s.petal,[(vbo,'2f','param'),(s.deep,'4f 4f 4f /i','ps','spin','seed')],ibo)
        vbo,ibo=mesh(c,240,36)          # a few large petals: no corner may show
        s.fine=[c.vertex_array(p,[(vbo,'2f','param'),(s.ibo[2],'4f 4f 4f /i','ps','spin','seed')],ibo) for p in [s.dry,s.petal]]
        vbo,ibo=mesh(c,28,6)
        s.mini=[c.vertex_array(p,[(vbo,'2f','param'),(s.ibo[1],'4f 4f 4f /i','ps','spin','seed')],ibo) for p in [s.dry,s.petal]]
        s.vault=s.bridge=s.show=s.glass=s.ribbons=s.metro=s.spray=s.haze=s.silk=s.house=s.span=s.swarm=s.palm=None
        s.sceneCopy=tex()
        s.copy=c.framebuffer([s.sceneCopy])
        s.air=c.program(vertex_shader=txt('weather.vert'),fragment_shader=txt('weather.frag'))
        s.va=c.vertex_array(s.air,[])
        s.drops=c.program(vertex_shader=txt('updraft.vert'),fragment_shader=txt('updraft.frag'))
        s.vd=c.vertex_array(s.drops,[])
    def frame(s,shot,t,count=4,still=False):
        c=s.ctx;W,H=s.W,s.H
        c.disable(mg.CULL_FACE|mg.BLEND);c.enable(mg.DEPTH_TEST)
        c.depth_func='<='
        s.mix.use();s.mix.clear()
        q=shot(t)
        if q.metro>0. and s.metro is None:
            from metropolis import Metropolis
            s.metro=Metropolis(c)
        if q.trails and s.ribbons is None:
            from ecliptic import Ribbon
            s.ribbons=Ribbon(c)
        if (hasattr(q,'crystal') or hasattr(q,'splash')) and s.glass is None:
            from iridescent import Iris
            s.glass=Iris(c)
        if getattr(q,'span',False) and s.span is None:
            from span import Span
            s.span=Span(c)
        if hasattr(q,'house') and s.house is None:
            from house import House
            s.house=House(c)
        if getattr(q,'clouds',None):
            if s.swarm is None:
                from swarm import Swarm
                s.swarm=Swarm(c,txt,mesh)
            s.swarm.load(q.clouds)
        elif s.swarm:s.swarm.jobs=[]
        E=np.array(q.eye,float);A=np.array(q.at,float)
        tf=tan(radians(q.fov)*.5)
        fw,rt,up=basis(E,A,radians(q.roll))
        focal=q.focus or np.linalg.norm(A-E)
        penv=dict(fw=fw,rt=rt,up=up,tf=tf,zenith=q.sky,horizon=q.horizon,keyC=q.key,
            city=q.city,below=q.below,moon=q.moon,rain=q.rain,night=q.night,floorOn=q.water,envFocus=1.,
            noiseTex=4,mirrorMap=5,eclipse=q.eclipse,galaxy=q.galaxy,
            vista=float(getattr(q,'vista',0.)),squall=float(getattr(q,'squall',0.)),latitude=float(getattr(q,'latitude',0.)),chill=float(getattr(q,'chill',0.)),dawn=float(getattr(q,'dawn',0.)),mirage=float(getattr(q,'mirage',0.)),aurora=.74*float(getattr(q,'aurora',0.)),aurA=tuple(getattr(q,'aurA',(.02,.20,.80))),aurB=tuple(getattr(q,'aurB',(.72,.018,.105))),mood=tuple(getattr(q,'mood',(0.,0.,0.,0.))),halo=tuple(getattr(q,'halo',(0.,0.,0.,0.))))
        sun=norm(np.asarray(q.sun,float))
        L=norm(np.asarray(q.light,float)) if hasattr(q,'light') else norm(sun+np.array([-.21,.45,.22]))
        if q.bridge and s.bridge is None:
            import bridge
            s.bridge=bridge.Bridge(c)
        vault=getattr(q,'vault',0)
        if vault and s.vault is None:
            from cloister import Vault
            s.vault=Vault(c)
        if q.fw and s.show is None:
            import sparklers
            s.show=sparklers.Show(c)
        v0=projection(tf)@view(E,fw,rt,up)
        dr=np.zeros(4)
        if q.drop is not None:
            point,r,ar=q.drop
            a=v0@np.array([*point,1.]);z=a[3]
            if z>.001:
                dr[:2]=a[:2]*.5/z+.5
                dr[2:]=r*.5/tf/z,ar
        light=ortho(A,L,max(.125,min(6.,tf*focal*2.65)))
        lensRadius=q.lens
        split.eye=E.copy()
        close,tiny=q.batches()
        start=tiny.copy()
        tiny=steady.solid(q,close,tiny,5) if still else steady.exposure(q,close,tiny)
        shift=tiny[:,:3]-start[:,:3]
        meshes=split(tiny,close)
        for i,p in enumerate(meshes):
            if len(p):
                assert len(p)<=s.ibo[i].size//48
                s.ibo[i].write(np.ascontiguousarray(p,dtype='f4').tobytes())
        def draw(shadow=False):
            for k,group in enumerate(meshes):
                if len(group):
                    va=s.mini if k==1 and len(group)>1250 else s.fine if k==2 and len(group)<=420 else s.mesh[k]
                    va[0 if shadow else 1].render(mg.TRIANGLES,instances=len(group))
        s.shadows.use();s.shadows.clear(depth=1.)
        put(s.dry,vp=light,refl=0)
        draw(True)
        if s.swarm:s.swarm.draw(put,True,vp=light,refl=0,time=t,eye=E,sun=L)
        clock=[t]
        if getattr(q,'palms',None) and s.palm is None:
            from palm import Palm
            s.palm=Palm(c)
        def palms(o,vp,eye,flip=1.):
            if getattr(o,'palms',None) and s.palm is None:
                from palm import Palm
                s.palm=Palm(c)
            if getattr(o,'palms',None):s.palm.draw(put,o.palms,flip,vp=vp,eye=tuple(eye),lightVP=light,shade=3,noiseTex=4,lightness=q.power*(1.+.75*float(getattr(o,'dawn',0.))),fill=float(getattr(o,'dawn',0.)),keyC=q.key,sun=L,velour=q.velvet,time=clock[0])
        def env(ref,eye):
            put(s.env[0],**penv,t=t,sun=sun,eye=eye,reflected=ref,rings=q.rings)
            s.env[1].render(vertices=3)
        def petals(vp,eye,flip=0):
            s.sm.use(3);s.noise.use(4)
            put(s.petal,vp=vp,eye=eye,lightVP=light,shade=3,noiseTex=4,refl=flip,lightness=q.power,gold=q.gilt,keyC=q.key,sun=L,velour=q.velvet)
            draw()
            if s.swarm:s.swarm.draw(put,False,vp=vp,eye=eye,lightVP=light,shade=3,noiseTex=4,refl=flip,lightness=q.power,gold=q.gilt,keyC=q.key,sun=L,velour=q.velvet,time=clock[0])
        if q.water:
            s.rmap.use();s.rmap.clear(depth=1.)
            s.noise.use(4);s.raw.use(5)
            env(1,E)
            if q.metro>0:s.metro.draw(v0,E,q,t,True)
            if vault:s.vault.draw(v0,E,q,True)
            house_=hasattr(q,'house') and float(getattr(q,'mirage',1.))>.03
            if house_:s.house.draw(v0,E,q,t,0,-1.)
            if getattr(q,'span',False):s.span.draw(v0,E,q,t,0,-1.)
            petals(v0,E,1);palms(q,v0,E,-1.)
            if getattr(q,'under',None) and float(getattr(q,'mirage',1.))>.03:
                g=np.concatenate(q.under).astype('f4');g=g[g[:,3]>1e-5][:30000]
                if len(g):s.deep.write(np.ascontiguousarray(g).tobytes());put(s.petal,refl=1);s.deepva.render(mg.TRIANGLES,instances=len(g))
            if getattr(q,'span',False):s.rmap.depth_mask=False;s.span.draw(v0,E,q,t,1,-1.);s.rmap.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if house_:s.rmap.depth_mask=False;s.house.draw(v0,E,q,t,1,-1.);s.rmap.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if q.fw:s.show.draw(v0,E,q.ft,q.fw,True)
            if any(len(g) and np.max(g[:,4])>1.5 for g in getattr(q,'fog',None) or []):
                if s.haze is None:
                    from haze import Haze
                    s.haze=Haze(c)
                s.rmap.depth_mask=False;s.haze.draw(v0,rt,up,q.fog,E,-1.);s.rmap.depth_mask=True;c.enable(mg.DEPTH_TEST)
            s.rtex.build_mipmaps()
        if not still:
            from story import CUTS
            import bisect
            ix=bisect.bisect_right(CUTS,t)-1
            lo,hi=CUTS[ix],CUTS[ix+1]
        for j in range(count):
            moving=q;jt=t
            if not still and count>1:
                # A half-open shutter. No motion samples from the adjacent shot.
                jt=min(hi-1e-5,max(lo,t+((j+.5)/count-.5)*.0165))
                moving=shot(jt);clock[0]=jt
                if s.swarm and getattr(moving,'clouds',None):s.swarm.load(moving.clouds)
                c1,t1=moving.batches()
                if len(t1)==len(start):
                    t1[:,:3]+=shift
                    t1[:,3]=tiny[:,3]
                    t1=steady.solid(moving,c1,t1,0)
                else:t1=steady.solid(moving,c1,t1,2)
                meshes=split(t1,c1)
                for k,points in enumerate(meshes):
                    if len(points):s.ibo[k].write(np.ascontiguousarray(points,dtype='f4').tobytes())
                E,A=np.array(moving.eye),np.array(moving.at)
                fw,rt,up=basis(E,A,radians(moving.roll))
                tf=tan(radians(moving.fov)*.5)
                focal=moving.focus or np.linalg.norm(A-E)
                penv.update(fw=fw,rt=rt,up=up,tf=tf)
            if count==1:rad=0.
            else:rad=lensRadius*math.sqrt((j+.55)/count)
            angle=j*2.39996+.06
            off=rt*(rad*cos(angle))+up*(rad*sin(angle))
            eye=E+off
            f1=norm(fw*focal-off)
            r1=norm(np.cross(f1,up));u1=np.cross(r1,f1)
            P=projection(tf)
            if count>1:P[0,2]=2.*(((j*.7548+.162)%1)-.5)/W;P[1,2]=2.*(((j*.56984+.303)%1)-.5)/H
            vp=P@view(eye,f1,r1,u1)
            s.main.use();c.disable(mg.BLEND);c.enable(mg.DEPTH_TEST)
            s.main.clear(depth=1.)
            s.noise.use(4);s.rtex.use(5)
            env(0,eye)
            if q.metro>0:s.metro.draw(vp,eye,moving,jt,False)
            if vault:s.vault.draw(vp,eye,moving)
            if q.bridge:s.bridge.draw(vp,eye,t,q.citywarm)
            solid_house=hasattr(q,'house') and not hasattr(q,'mirage')
            if solid_house:s.house.draw(vp,eye,moving,jt,0)
            if getattr(q,'span',False):s.span.draw(vp,eye,moving,jt,0)
            petals(vp,eye);palms(moving,vp,eye)
            if getattr(moving,'over',None):
                g=np.concatenate(moving.over).astype('f4');g=g[g[:,3]>1e-5][:8000]
                if len(g):s.air_.write(np.ascontiguousarray(g).tobytes());put(s.petal,refl=0);s.airva.render(mg.TRIANGLES,instances=len(g))
            if getattr(q,'span',False):s.main.depth_mask=False;s.span.draw(vp,eye,moving,jt,1);s.main.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if solid_house:s.main.depth_mask=False;s.house.draw(vp,eye,moving,jt,1);s.main.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if q.fw and not getattr(q,'fw_under',False):s.show.draw(vp,eye,q.ft,q.fw)
            if q.trails:
                c.enable(mg.DEPTH_TEST)
                s.ribbons.key=(round(float(t),5),(j*2)//count);s.ribbons.draw(vp,eye,moving,jt)
            if hasattr(q,'crystal') or hasattr(q,'splash'):
                c.copy_framebuffer(s.copy,s.main)
                s.main.use();s.sceneCopy.use(7)
                c.disable(mg.BLEND);c.enable(mg.DEPTH_TEST)
                s.glass.draw(vp,eye,moving,jt)
            if getattr(moving,'silk',None):
                if s.silk is None:
                    from silk import Silk
                    s.silk=Silk(c)
                s.main.depth_mask=False;s.silk.draw(vp,limbs_(moving),eye,L,q.key);s.main.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if getattr(moving,'fog',None):
                if s.haze is None:
                    from haze import Haze
                    s.haze=Haze(c)
                s.main.depth_mask=False;s.haze.draw(vp,r1,u1,moving.fog,eye);s.main.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if getattr(q,'sprays',None) and getattr(moving,'sprays',None):
                if s.spray is None:
                    from spray import Spray
                    s.spray=Spray(c)
                c.copy_framebuffer(s.copy,s.main);s.sceneCopy.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR);s.sceneCopy.build_mipmaps(max_level=7)
                s.main.use();s.sceneCopy.use(7);s.noise.use(4);s.main.depth_mask=False
                s.spray.draw(vp,eye,moving,sun)
                s.main.depth_mask=True;c.enable(mg.DEPTH_TEST)
            if q.rain+q.dust>.001:
                c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE;s.main.depth_mask=False
                put(s.air,vp=vp,t=t+((j+.5)/count-.5)*.0165,rt=r1,up=u1,fw=f1,rain=q.rain,dust=q.dust,
                    shield=float(getattr(q,'shield',0.)),ceiling=float(getattr(q,'ceiling',1.e5)),invert=float(getattr(q,'invert',0.)),
                    below=q.below,focus=focal,eye=eye,tf=tf,center=E,glitter=q.gilt)
                s.va.render(vertices=6,instances=3200)
                if hasattr(q,'storm'):
                    put(s.drops,vp=vp,rt=r1,up=u1,eye=eye,age=float(q.storm))
                    s.vd.render(vertices=6,instances=2290)
                s.main.depth_mask=True
            c.disable(mg.DEPTH_TEST)
            s.raw.build_mipmaps(max_level=4)
            s.mix.use();c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE
            s.raw.use(0);s.z.use(1)
            put(s.lens[0],raw=0,dep=1,resolution=(W,H),focus=focal,fstop=q.dof,
                seed=2.39*j,drop0=dr,droplight=q.dropglow,dropwarm=float(getattr(q,'dropwarm',0.)),murk=tuple(getattr(moving,'murk',(0.,1.,0.))),murkC=tuple(getattr(moving,'murkC',(.004,.007,.014))))
            s.lens[1].render(vertices=3)
            c.disable(mg.BLEND)
        s.accum.build_mipmaps()
        s.of.use();s.accum.use(0)
        put(s.post[0],tex=0,weight=1./count,ex=q.ex,cold=q.cold,tm=t,dims=(W,H),fade=q.fade,flash=q.flash)
        s.post[1].render(vertices=3)
        return np.frombuffer(s.of.read(components=3,alignment=1),dtype='u1').reshape(H,W,3)[::-1]