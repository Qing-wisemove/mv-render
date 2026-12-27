"""lianlook.py : the couplet by the round gate in the four seasons, one lens. t = 0 spring, 1 summer, 2 autumn, 3 winter; +.5 = closer"""
import sys, numpy as np, kit
for m in ('mat_g.glsl',):
    if m not in kit.EXTRA: kit.EXTRA.append(m)
import gong, film3_c, film3_f, film3_h
from kit import V3, run, PAL, umb
SE = ('spring', 'summer', 'autumn', 'winter')
def look(s, t):
    k = int(t+1e-6); near = (t-k) > .3; one = (t-k) > .7; w = SE[k]; M, I = gong.du(s, w); M = list(M)+list(gong.far(s, 'spring' if w == 'spring' else w, 210.+k, lights=.6)); boat = V3(3.4, .012, -5.6)
    M += list(gong.boat(s, boat, .05, 210., lamp=1.)); he = V3(0., .22, -8.52); M += [] if near else list(gong.tiny(s, 'he', he, .3, 210.)); pal = dict(film3_c.DUSK) if w == 'autumn' else dict(film3_f.BLOOM) if w == 'spring' else dict(film3_f.FROST) if w == 'winter' else PAL['summer']
    eye, at, fov = ((-.55, 2.55, -5.2), (-.10, 2.30, -13.2), .66) if near else ((-2.6, 2.9, 1.6), (.35, 2.05, -11.), .62)
    if one: eye, at, fov = (1.80, 2.52, -9.7), (1.91, 2.48, -13.2), .56
    q = dict(eye=V3(*eye), at=V3(*at), fov=fov, roll=0., ap=.004, focus=V3(0, 2.4, -13.1), pal=pal, things=M, inst=I, umbs=[] if near else [umb((.17, 2.32, -8.43), .18, .67, spin=.31)], water=dict(wl=(-10.1, 60.), rk=.88, per=1.42 if w == 'autumn' else 2.6, zr=-8.5, deep=(.02, .032, .04)), sc=(0, 1., -9.), sr=9., draw=[], sub=[], expo=1.)
    if w == 'winter': q.update(snow=.5, wind=(.62, -2.3, 0.))
    if w == 'spring': q['falls'] = [('peach', .22, .6)]
    if w == 'autumn': q.update(draw=[film3_c.clouds, lambda s_, cm, VP, e, t_, q_: film3_c.rain(s_, cm, VP, e, 72., q_)], lfA=(.028, .035, .025), lfB=(.136, .093, .037)); s.lian_wet = 1
    if near: q['things'] = [x for x in M]
    return q
SHOTS = [(-9., look)]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
