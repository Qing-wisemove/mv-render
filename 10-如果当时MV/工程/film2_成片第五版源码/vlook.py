"""vlook.py OUT.jpg W H COLS  who:az:h:dist:aim[:morph=v,..] ... : the raw anime models, textures only, for judging the base"""
import sys, os, math, numpy as np, moderngl as mg; from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from eng import look, persp, D
W, H, C = map(int, sys.argv[2:5]); c = mg.create_standalone_context(require=430, backend='egl'); S = 3
pr = c.program(vertex_shader='#version 430\nin vec3 p;in vec3 n;in vec2 t;uniform mat4 M;out vec2 u;out vec3 m;void main(){u=t;m=n;gl_Position=M*vec4(p,1);}', fragment_shader='#version 430\nin vec2 u;in vec3 m;out vec4 o;uniform sampler2D x;uniform vec3 L;void main(){vec4 k=texture(x,u);if(k.a<.5)discard;float d=dot(normalize(m),L);o=vec4(k.rgb*(.80+.20*smoothstep(-.05,.05,d)),1);}')
fb = c.framebuffer([c.texture((W*S, H*S), 4)], c.depth_renderbuffer((W*S, H*S))); O = []; Z = {}
for a in sys.argv[5:]:
    q = a.split(':'); w = q[0]; az, h, d, aim = map(float, q[1:5])
    if w not in Z:
        z = np.load(f'{D}{w}.npz', allow_pickle=True); Z[w] = (z, {i: c.texture(z[f'tex_{i}'].shape[1::-1], 4, z[f'tex_{i}'].tobytes()) for i in range(len(z['mats'])) if f'tex_{i}' in z.files})
        for t in Z[w][1].values(): t.build_mipmaps(); t.anisotropy = 8
    z, T = Z[w]; V = z['V'].copy()
    for k in (q[5].split(',') if len(q) > 5 else []): n, x = k.split('='); i = list(z['mnames']).index(n); m = z['mo_'+n]; o = z['mo0'][i]; V[o:o+len(m)] += m*float(x)
    F = z['F']; n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], n) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9
    r = math.radians(az); e = np.array([math.sin(r)*d, h, math.cos(r)*d]); M = persp(.5, W/H, .05, 30)@look(e, (0, aim, 0)); fb.use(); fb.clear(.80, .72, .56, 1); c.enable(mg.DEPTH_TEST); vb = c.buffer(np.concatenate([V, N, z['uv']], 1).astype('f4').tobytes()); pr['M'].write(M.T.astype('f4').tobytes()); pr['L'].value = tuple(np.array([math.sin(r-.8), .6, math.cos(r-.8)])/1.17)
    order = sorted(range(len(z['mats'])), key=lambda i: any(s in str(z['mats'][i]) for s in ('Eye', 'Brow', 'Mouth')))
    for i in order:
        f = F[z['fm'] == i]
        if not len(f) or i not in T or 'Extra' in str(z['mats'][i]): continue
        T[i].use(0); c.vertex_array(pr, [(vb, '3f 3f 2f', 'p', 'n', 't')], c.buffer(f.astype('i4').tobytes()), index_element_size=4).render()
    O.append(Image.frombytes('RGBA', (W*S, H*S), fb.read(components=4)).transpose(1).convert('RGB').resize((W, H), Image.LANCZOS))
G = Image.new('RGB', (W*C, H*-(-len(O)//C))); [G.paste(o, (i % C*W, i//C*H)) for i, o in enumerate(O)]; G.save(sys.argv[1], quality=92); print(G.size)
