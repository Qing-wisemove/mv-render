"""云开 and 留白, 67.2-75.7 s, one take. Black water; real cloud (a computed flow) opens over the moon, the light runs along the water to the bridge.
The red of the bridge comes back post by post from the left and stops in the middle: there stands a figure of bare silk. Beyond her the bridge has no colour."""
import os,sys
A_=sys.argv[sys.argv.index('--')+1:];fr=A_[3] if ':' not in A_[3] else ','.join(str(i) for i in range(*map(int,A_[3].split(':'))));sys.argv=sys.argv[:sys.argv.index('--')+1]+[A_[0],A_[1],A_[2],'0','1','1','frames='+fr]+([] if 'CPU' in A_ else ['GPU']);os.makedirs(A_[0],exist_ok=True)
MODE='night';HERE=os.path.dirname(os.path.abspath(__file__))
KIT=os.path.join(HERE,'lake')
src0=open(os.path.join(KIT,'kit_lake.py'),encoding='utf-8').read().replace("here=os.path.dirname(os.path.abspath(__file__))","here=KIT");exec(compile(src0,'kit','exec'))
L_=open(os.path.join(HERE,'lib.py'),encoding='utf-8').read();Y_=open(os.path.join(HERE,'ye.py'),encoding='utf-8').read()
ns=dict(bpy=bpy,np=np,math=math,os=os,S=S,Vector=Vector,here=HERE,R=np.random.default_rng(7),FPS=24);exec(L_[L_.index('def e(a,b,t)'):L_.index('# ---------------------------------------------------------------- camera')],ns);ns.update(FOG=(.150,.215,.240),FK=.0021,FLOW=2.6,FH=9.);exec(Y_,ns)
for o in S.collection.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hill'):o.hide_render=True
hm=ns['hillmat']('mt',(.016,.030,.038),(.050,.074,.086))
for a in((-150,330,170,100,70,1),(-40,430,190,110,52,2),(150,360,150,90,46,3),(270,420,190,110,64,4),(-330,430,200,110,74,6)):ns['hill'](*a,hm)
# ---- the cloud: one great sheet far behind the hills, its opening placed on the moon
E1=Vector((4.6,-12.3,3.7));md=(MOON-E1).normalized();DY=318.;C0=E1+md*(DY/md.y);WD=860.;HT=WD*9/16
m=ns['M']('cloudsheet');g=m.img('yunkai/f0000.jpg',cs='Non-Color',ext='EXTEND');CIMG=g.image
d=g.outputs[0];u,v,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;ru=m.sub(u,.615);rv=m.mul(m.sub(v,.705),9/16);rr=m.mt('SQRT',m.add(m.mul(ru,ru),m.mul(rv,rv)));near=m.mt('EXPONENT',m.mul(rr,-9.));edge=m.mul(m.step(d,.0,.30),m.sub(1.,m.step(d,.30,.80)))
al=m.sub(1.,m.mt('EXPONENT',m.mul(d,-3.4)));fade=m.mul(m.mul(m.step(u,.0,.10),m.step(u,1.,.90)),m.step(v,.40,.60));al=m.mul(m.mul(al,fade),m.val('CL',1.))
col=m.mix(m.mul(near,m.add(.20,m.mul(edge,.75))),m.mix(d,(.105,.160,.185),(.042,.074,.094)),(.56,.65,.66));CS=m.out(m.mixsh(al,m.n('BsdfTransparent').outputs[0],m.n('Emission',{0:col,1:1.}).outputs[0]))
x0=C0.x-.615*WD;z0=C0.z-.705*HT;cs_=ns['mesh']([(x0,DY,z0),(x0+WD,DY,z0),(x0+WD,DY,z0+HT),(x0,DY,z0+HT)],[(0,1,2,3)],CS,uv=[(0,0),(1,0),(1,1),(0,1)],name='cloudsheet');cs_.visible_shadow=False;cs_.visible_diffuse=False
# ---- she is silk that was never painted: a flat place in the picture, not a body. No light of her own, no fold, no face, no picture in the water.
for q in bpy.data.materials:
    if q.name.split('.')[0] in('gown','hair_her','pipa'):
        N,L=q.node_tree.nodes,q.node_tree.links;L.new(N.new('ShaderNodeBsdfTransparent').outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0])
exec(open(os.path.join(HERE,'renying.py'),encoding='utf-8').read())
g=ns['M']('bare');n1=g.noise(26.,(1,1,.18),4);n2=g.noise(26.,(.18,1,1),4);c=g.mix(g.add(g.mul(n1,.5),g.mul(n2,.5)),*(((.200,.212,.196),(.262,.272,.246)) if 'V2' not in A_ else ((.255,.262,.236),(.325,.330,.290))));BARE=g.out(g.mixsh(g.val('SEEN',0.),g.n('Emission',{0:(.185,.255,.275),1:1.}).outputs[0],g.n('Emission',{0:c,1:1.}).outputs[0]))
PX,PY,PZ=1.08,float(by(1.08))-.45,float(deck(1.08));HB=1.62
for poly in renying():
    o=ns['mesh']([(PX+x*HB,PY+k*.0004,PZ+z*HB) for k,(x,z) in enumerate(poly)],[tuple(range(len(poly)))],BARE,name='bare');o.visible_glossy=o.visible_shadow=o.visible_diffuse=False
for q in bpy.data.materials:                                  # the vermilion has to be seen coming back
    if q.name.split('.')[0]=='lacquer':
        for n in q.node_tree.nodes:
            if n.type=='VALTORGB':
                for el in n.color_ramp.elements:
                    c=el.color
                    if c[0]>2*c[1]:el.color=(min(1,c[0]*2.1),c[1]*1.25,c[2]*1.15,1)
K=[(0.,-1.6,-9.2,.62, 5.0,30.,3.3, 27.6,24.),(2.2,-.9,-10.0,.95, 4.4,28.,3.6, 27.6,26.),(4.4,1.6,-11.6,2.6, 2.6,18.,3.95, 28,27.5),(6.4,3.9,-12.3,3.62, 1.5,15.,3.78, 28.4,28.),(8.6,4.7,-12.0,3.75, 1.35,15.,3.80, 29,28.)]
def setup(f):
    t=f/24;op=e(.2,3.2,t);look(t,K,2.6,0.);lake(t+15.,F=-34.+35.2*e(1.3,5.3,t)+.0*t,g=.62+.36*op,her=0.,dim=0.,hl=0.,petals=e(3.,4.5,t),bloom_=60.,ring=0.,boat=(0,900.,0,0.))
    CIMG.filepath=os.path.join(HERE,'yunkai','f%04d.jpg'%min(215,int(t*24*1.05)));CIMG.reload();V=e(4.6,5.6,t)
    HL.energy=0.;BARE.node_tree.nodes['SEEN'].outputs[0].default_value=e(3.2,5.6,t)
if 'HUA' in A_:                                                 # the finished painting: no moon, no cloud, the whole bridge in colour, nobody
    setup0=setup
    def setup(f):
        setup0(f);t=f/24;lake(t+15.,F=60.,g=.86,her=0.,dim=0.,hl=0.,petals=0.,bloom_=60.,ring=0.,boat=(0,900.,0,0.));cs_.hide_render=True;HL.energy=0.;HALO.outputs[0].default_value=0.
        for o in S.collection.objects:
            if o.type=='MESH' and o.data.materials and o.data.materials[0] and (o.data.materials[0].name=='moon' or o.name.startswith('bare')):o.hide_render=True
run(setup)
