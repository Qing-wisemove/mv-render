from film2b import *
def L(f): return lambda s, t: (lambda q: (q.update(sub=[dict(w, light=0) for w in q.get('sub', [])]), q)[1])(f(s, t))
SHOTS = [(a, L(f) if f else None) for a, f in SHOTS]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
