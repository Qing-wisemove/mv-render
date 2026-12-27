"""umblook.py : the umbrella from above and from below, for checking the poem"""
import sys; sys.path.insert(0,'film2'); from kit import *
def s(g,t):
    e=[(.2,4.0,1.5),(.1,3.3,1.0),(0.,1.6,.9)][int(t)%3]; return dict(pal='spring',eye=V3(*e),at=V3(0,2.8,.35),fov=.62,ap=.002,things=[],inst=[],umbs=[umb((0,3,0),.10,0,spin=.2,grey=2. if int(t)>=3 else 0.)],sc=V3(0,3,0),sr=3.)
SHOTS=[(0.,s)]
if __name__=='__main__': run(SHOTS,sys.argv[1:])
