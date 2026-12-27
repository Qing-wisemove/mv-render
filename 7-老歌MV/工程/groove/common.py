import bpy, sys, math
def setup(w=1280, h=720, spp=48, gpu=True, fps=24, exposure=0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; kind = 'HIP'
    for k in ('OPTIX', 'HIP'):                 # laptop: OptiX, desktop: HIP
        try: p.compute_device_type = k
        except TypeError: continue
        p.refresh_devices() if hasattr(p, 'refresh_devices') else p.get_devices()
        if any(d.type == k for d in p.devices): kind = k; break
    for d in p.devices: d.use = d.type == kind
    print('DEVICE', kind, [d.name for d in p.devices if d.use])
    c = s.cycles; c.device = 'GPU' if gpu else 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = True
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.fps = fps; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.use_motion_blur = False
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = exposure
    return s
def camera(loc, target, lens=35, fstop=2.8, focus=None):
    from mathutils import Vector
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; c.lens = lens; c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.clip_start = .0005
    aim(o, loc, target, focus); return o
def aim(o, loc, target, focus=None, roll=0):
    from mathutils import Vector, Matrix
    loc, target = Vector(loc), Vector(target); q = (target-loc).to_track_quat('-Z', 'Y'); o.location = loc; o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); o.data.dof.focus_distance = (Vector(focus)-loc).length if focus is not None else (target-loc).length
