OD=AR[0];W_,SP_=int(AR[1]),int(AR[2])                       # read again here: a shot may have used these names
Q=S.render;Q.engine='CYCLES';C=S.cycles;GPU='GPU' in AR
if GPU:
    pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.get_devices()
    for d_ in pf.devices:d_.use=d_.type=='OPTIX'
    print('GPU',[d_.name for d_ in pf.devices if d_.use],flush=True);assert any(d_.use for d_ in pf.devices)
C.device='GPU' if GPU else 'CPU';C.samples=SP_;C.use_adaptive_sampling=False;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=4;C.transparent_max_bounces=10;C.sample_clamp_indirect=2;C.seed=3;Q.use_persistent_data=True;Q.resolution_x,Q.resolution_y=W_,W_*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75+dict(night=0.,day=-.95,dusk=-.10,dawn=-.55)[MODE]+globals().get('EXPO',0.)
if GPU:C.denoising_use_gpu=True
if bpy.app.version>=(5,0,0):
    T_=bpy.data.node_groups.new('comp','CompositorNodeTree');T_.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');S.compositing_node_group=T_;rl=T_.nodes.new('CompositorNodeRLayers');co=T_.nodes.new('NodeGroupOutput')
else:S.use_nodes=True;T_=S.node_tree;rl=next(n for n in T_.nodes if n.type=='R_LAYERS');co=next(n for n in T_.nodes if n.type=='COMPOSITE')
gg=T_.nodes.new('CompositorNodeGlare')
if 'Type' in gg.inputs:gg.inputs['Type'].default_value='Fog Glow'
else:gg.glare_type='FOG_GLOW'
for k,v in(('Threshold',1.),('Strength',.45),('Size',.6)):
    if k in gg.inputs:gg.inputs[k].default_value=v
T_.links.new(rl.outputs['Image'],gg.inputs['Image']);T_.links.new(gg.outputs['Image'],co.inputs[0])
if 'optixdn' in AR:C.denoiser='OPTIX'
if 'noglare' in AR:T_.links.new(rl.outputs['Image'],co.inputs[0])
if 'gpucomp' in AR and hasattr(Q,'compositor_device'):Q.compositor_device='GPU'
if 'nodn' in AR:C.use_denoising=False
if 'b3' in AR:C.max_bounces=3;C.transparent_max_bounces=8
Q.image_settings.compression=8
if BOUGH and BOUGH[0].hide_render or not BOUGH:                # thousands of blossoms nobody sees: gone, so that nothing has to be told about them every frame
    if BL:bpy.data.batch_remove([o for o,*_ in BL]);BL.clear()
    BOUGH.clear()
for m_ in bpy.data.materials:m_.cycles.emission_sampling='NONE'   # the haze in every surface glows, but none of it is a lamp: the lamps are lamps
print('OBJECTS',len(S.collection.objects),'shown',sum(not o.hide_render for o in S.collection.objects),'meshes',len({o.data.name for o in S.collection.objects if o.type=='MESH' and not o.hide_render}),'verts M',round(sum(len(m.vertices) for m in {o.data for o in S.collection.objects if o.type=='MESH' and not o.hide_render})/1e6,2),'BL',len(BL),flush=True)
for f in LIST_ or range(int(AR[3]),int(AR[4]),int(AR[5])):
    p=f'{OD}/f{f:04d}.png'
    if os.path.exists(p):continue
    a=time.time()
    if f>=48 or globals().get('INK_LAKE',False):S.frame_set(f)
    start_setup=time.perf_counter();cpu_start=time.thread_time()
    setup(f)
    elapsed_cpu=time.thread_time()-cpu_start;b_=time.perf_counter()-start_setup
    Q.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p+'.tmp.png',p);print('FRAME',f,'%.1fs'%(time.time()-a),'set %.4f'%b_,'cpu %.4f'%elapsed_cpu,flush=True)
print('DONE')
