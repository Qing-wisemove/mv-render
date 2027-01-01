"""the picture on the hanging scroll, alive: the long bridge by moonlight, nobody on it, no boat. 17.6-19.43 s. The lens stands still, then goes up to the moon."""
import os,sys
A_=sys.argv[sys.argv.index('--')+1:];fr=A_[3] if ':' not in A_[3] else ','.join(str(i) for i in range(*map(int,A_[3].split(':'))));sys.argv=sys.argv[:sys.argv.index('--')+1]+[A_[0],A_[1],A_[2],'0','1','1','frames='+fr]+([] if 'CPU' in A_ else ['GPU']);os.makedirs(A_[0],exist_ok=True)
MODE='night'
KIT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lake');src0=open(os.path.join(KIT,'kit_lake.py'),encoding='utf-8').read().replace("here=os.path.dirname(os.path.abspath(__file__))","here=KIT");exec(compile(src0,'kit','exec'))
L_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read();Y_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ye.py'),encoding='utf-8').read()
ns=dict(bpy=bpy,np=np,math=math,os=os,S=S,Vector=Vector,here='.',R=np.random.default_rng(7),FPS=24);exec(L_[L_.index('def e(a,b,t)'):L_.index('# ---------------------------------------------------------------- camera')],ns);ns.update(FOG=(.150,.215,.240),FK=.0021,FLOW=2.6,FH=9.);exec(Y_,ns)
for o in S.collection.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hill'):o.hide_render=True
hm=ns['hillmat']('mt',(.016,.030,.038),(.050,.074,.086))
for a in((-150,330,170,100,70,1),(-40,430,190,110,52,2),(150,360,150,90,46,3),(270,420,190,110,64,4),(-330,430,200,110,74,6)):ns['hill'](*a,hm)
E0=(3.95,-12.3,3.62);md=(MOON-Vector(E0)).normalized();mt=Vector(E0)+md*27.
K=[(0.,*E0,1.4,15.,3.78,28,28.),(1.0,*E0,1.4,15.,3.78,28,28.),(2.4,E0[0],E0[1]+.8,E0[2]+.3,mt.x,mt.y,mt.z,46,40.),(3.4,E0[0],E0[1]+1.2,E0[2]+.4,mt.x,mt.y,mt.z,60,40.)]
def setup(f):
    t=f/24;look(t,K,2.6,0.);lake(t+15.,F=60.,g=1.,cloud=(370.,1.),her=0.,dim=.0,hl=0.,petals=1.,bloom_=60.,ring=0.,boat=FAR)
run(setup)
