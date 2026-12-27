"""measure scene brightness per shot -> expo.json (one constant exposure for each shot)"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, human, meshes, shots
D = os.path.dirname(os.path.abspath(__file__)); E = engine.Engine(640, 360, 'egl' if os.name != 'nt' else None); hu = human.Human(D+'/human.npz'); hu.outfits(E); meshes.library(E, np.load(D+'/glyphs.npz')); meshes.props(E, np.load(D+'/props.npz'), np.load(D+'/glyphs.npz')); C = shots.CUT+[(274.4, None)]; o = {}
shots.EX.clear()
for (a, f), (b, _) in zip(C, C[1:]):
    q = []
    for u in (.12, .3, .5, .7, .88):
        t = a+(b-a)*u; E.frame(shots.scene(E, hu, t)); h = np.frombuffer(E.view['main']['hf'].read(components=4, dtype='f2'), np.float16).reshape(-1, 4)[:, :3].astype(np.float32)@np.array([.25, .65, .1], np.float32); q.append(np.percentile(h, [50, 90, 98]))
    q = np.array(q); o[f.__name__] = q.round(3).tolist(); print(f.__name__, 'p50', q[:, 0].round(2), 'p90', q[:, 1].round(2), 'p98', q[:, 2].round(2), flush=True)
json.dump(o, open('lum.json', 'w'))
