"""tren.py OUT.jpg|OUT.mkv ... : looks at baked people on the spring terrace"""
from film import *
def tt(s, t):
    a = t; A, ua = s.ren('t_he', a); B, ub = s.ren('t_she', a); k = t/6; eye = V3(-3.4+.6*k, 1.95, 1.2+1.2*k) if t < 3 else V3(4.2, 1.9, 1.5+1.0*(k-.5)); at = V3(.7, 1.75, -3.2+2.9*max(k-.12, 0)*1.6); mv = lambda T: [(v, m, place((0, .9, 0)), on) for v, m, _, on in T]
    for u, g in ((ua, 1.), (ub, 0.)): u['M'][1, 3] += .9; u['grey'] = g
    return spring(s, t, eye, at, fov=.56, focus=at, ap=.004, add=mv(A)+mv(B), umbs=[ub, ua])
SHOTS = [(0., tt), (3., tt)]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
