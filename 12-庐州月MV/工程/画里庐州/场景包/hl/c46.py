"""梨花一夜 · 03:30.8 · 185 frames, 24 fps.
blender -b -t 2 --python-exit-code 9 -P c46.py -- OUT WIDTH SAMPLES 0:185:1 CPU
Omit CPU to use Cycles OptiX. The last index in a range is excluded.
The two cameras meet at the projection centre of muhua.py. This file drives
both of them, including the short wet overlap. Each index is independent.
"""
import os,sys,time,gc
from pathlib import Path
ROOT46=Path(__file__).resolve().parent
def read46(key):
    fp=ROOT46/(key+'.py')
    return compile(fp.read_text(encoding='utf-8-sig'),str(fp),'exec')
def reset46(scene):
    if scene is not None:
        scene.render.use_persistent_data=False
    gc.collect()
def main():
    a=sys.argv[sys.argv.index('--')+1:]
    root=Path(a[0]).resolve()
    req=(list(range(*map(int,a[3].split(':')))) if ':' in a[3] else list(map(int,a[3].split(','))))
    if any(not 0<=f<185 for f in req):raise ValueError('c46 range: 0..184')
    root.mkdir(parents=True,exist_ok=True)
    def filename(folder,f):return str(folder/('f%04d.png'%f))
    todo=list(dict.fromkeys(f for f in req if not os.path.isfile(filename(root,f))))
    if not todo:
        print('C46 all present',flush=True)
        return
    overlap=[f for f in todo if 96<=f<119]
    # Only these frames need two independent exposures, computed here.
    # New jobs can start at any frame. No join plate from a previous job.
    tmp=root/'.c46'
    water=tmp/'lake'
    paper=tmp/'silk'
    if overlap:
        water.mkdir(parents=True,exist_ok=True)
    if overlap or any(f>170 for f in todo):
        paper.mkdir(parents=True,exist_ok=True)
    def build(part,frames):
        if not frames:return
        env={'__file__':str(ROOT46/'c46.py'),'__name__':'scene46','DEFER':True}
        if part=='silk':
            exec(read46('tang'),env)
        else:
            exec(read46('chun'),env)
        # Keep all the original routines that load a scene in their own
        # namespace, with the same sampling seed and object names.
        env.update(FR=frames,OUT=str(root),MACRO_ONLY=(part=='bud'))
        env['_common_run']=env['run']
        def routed(setup,**kw):
            # One persistent Cycles session for the set. The callback assigns
            # each completed exposure to its own directory before it is used.
            return drive46(env,frames,part,setup,root,paper,water,filename,**kw)
        if part=='silk':
            exec(read46('yinmo'),env)
            exec(read46('xuan'),env)
            routed(env['stage'],expo=.90,glare=.19,bounces=3,clamp=4.)
        else:
            exec(read46('li'),env);exec(read46('he'),env)
            env['run']=routed
            env['exterior']()
        reset46(env['S'])
        env.clear()
    build('bud',[f for f in todo if f<13])
    build('lake',[f for f in todo if 13<=f<119])
    build('silk',[f for f in todo if 96<=f])
    missing=[i for i in req if not os.path.isfile(filename(root,i))]
    if missing:raise RuntimeError('C46 missing '+str(missing))
    print('DONE C46',len(todo),'frames',flush=True)

def drive46(env,frames,part,setup,root,paper,water,filename,**kw):
    """Use the common lib.run setup and the same Blender 4/5 compositor.
    Its empty frame list configures Cycles once. Output is committed by rename.
    """
    import bpy
    env['FR']=[]
    env['_common_run'](setup,**kw)
    env['FR']=frames
    scene=env['S']
    for f in frames:
        transfer=(96<=f<119)
        dest=(paper if transfer or f>170 else root) if part=='silk' else (water if transfer else root)
        path=filename(dest,f)
        if not os.path.isfile(path):
            st=time.perf_counter()
            scene.frame_set(f)
            t0=time.perf_counter()
            setup(f)
            update=time.perf_counter()-t0
            bpy.context.view_layer.update()
            scene.render.filepath=path+'.tmp.png'
            bpy.ops.render.render(write_still=True)
            os.replace(scene.render.filepath,path)
            print('FRAME',f,'%.2fs'%(time.perf_counter()-st),part,'setup %.4fs'%update,flush=True)
        if part=='silk' and dest==paper:
            st=time.perf_counter()
            mat=env['load_rgb'](path)
            if transfer:
                live=env['load_rgb'](filename(water,f))
                img=env['print_on_silk'](live,mat,f)
            else:
                img=env['into_ink'](mat,f)
            env['save_rgb'](filename(root,f),img)
            print('DRY',f,'%.2fs'%(time.perf_counter()-st),flush=True)
            del mat,img
            if transfer:del live

if __name__=='__main__':
    main()

