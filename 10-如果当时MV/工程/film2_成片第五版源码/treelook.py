"""treelook.py OUT.jpg : the tree alone, winter and spring, whole and close"""
import sys, numpy as np, cv2, time; sys.path.insert(0, 'film2'); import trees, ferry2 as F, moderngl as mg, math
from snow import persp, look
t0 = time.time(); W, S, B = trees.tree((0, 0, 0), int(sys.argv[2]) if len(sys.argv) > 2 else 5, 3.1, .13); print('grown', round(time.time()-t0, 1), len(W), len(S), len(B)); w, h = 960, 960; c = mg.create_standalone_context(require=430, backend='egl')
ins = F.VS.replace('#version 430\n', '#version 430\n#define I\n'); fs = F.FS.replace("else if(mat==11)", open('film2/petal.glsl').read()+"else if(mat==11)"); p0, p1 = c.program(vertex_shader=F.VS, fragment_shader=fs), c.program(vertex_shader=ins, fragment_shader=fs); vb = lambda V: c.buffer(V.astype('f4').tobytes()); vw, vs = [c.vertex_array(p0, [(vb(V), '3f 3f', 'p', 'n')]) for V in (W, S)]; vf = c.vertex_array(p1, [(vb(trees.flower()), '3f 3f' if 'n' in p1 else '3f 12x', *(('p', 'n') if 'n' in p1 else ('p',))), (vb(B), '3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e')])
tx = c.texture((w*2, h*2), 4, dtype='f2'); fb = c.framebuffer([tx], c.depth_renderbuffer((w*2, h*2))); O = []
for sp in (0, 1):
    for eye, at, fov in (((0, 1.5, 6.2), (0, 1.55, 0), .62), ((.6, 1.9, 1.9), (0, 1.75, 0), .55)):
        VP = persp(fov, 1., .05, 60)@look(np.array(eye, float), np.array(at, float)); fb.use(); fb.clear(*((.60, .60, .62, 1) if not sp else (.93, .87, .86, 1)), depth=1.); c.enable_only(mg.DEPTH_TEST)
        def put(p, **k):
            for n, v in k.items():
                if n in p: p[n].write(v.astype('f4').tobytes()) if isinstance(v, np.ndarray) else setattr(p[n], 'value', v)
        cm = dict(VP=VP.T, eye=eye, T=1., spring=sp, M=np.eye(4)); put(p0, **cm, mat=9); vw.render()
        if sp: put(p1, **cm, mat=21); vf.render(instances=len(B))
        else: put(p0, mat=1); vs.render()
        im = np.frombuffer(tx.read(), 'f2').reshape(h*2, w*2, 4)[::-1, :, :3].astype('f4'); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); im = np.clip(im, 0, 4)**(1/1.55); im = im*im*(3-2*np.clip(im, 0, 1))*.45+im*.55; O.append((np.clip(im, 0, 1)*255).astype('u1'))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[:2]), np.hstack(O[2:])])[..., ::-1], [1, 92]); print('done', round(time.time()-t0, 1))
