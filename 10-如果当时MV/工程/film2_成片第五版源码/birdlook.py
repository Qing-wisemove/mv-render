"""birdlook.py : one swallow close by, for checking"""
import sys; sys.path.insert(0,'film2'); from kit import *; import gong, film3_d as D
def s(g,t):
    T=100+t; q=dict(pal='summer',eye=V3(.55,3.35,.75) if int(t*4)%2 else V3(-.1,3.9,-.2),at=V3(0,3,0),fov=.62,ap=.001,things=D.swallow(g,V3(0,3,0),V3(.2,0,-1),T,.25*math.sin(t*3),0,0.)+gong.far(g,'summer',t,.3),inst=[],umbs=[],sc=V3(0,3,0),sr=3.)
    return q
SHOTS=[(0.,s)]
if __name__=='__main__': run(SHOTS,sys.argv[1:])
