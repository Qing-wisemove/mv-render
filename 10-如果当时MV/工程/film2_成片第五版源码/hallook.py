# hallook.py : single places of the common town from all sides, for checking the model only. t = number of the view
import sys; sys.path.insert(0, 'film2'); import kit; from kit import *; import gong, zhen
V=[('spring',(-8,3.2,12),(-24,1.6,2)),('spring',(-10,1.7,-4),(-24,1.7,2)),('spring',(-24,2.2,-6.5),(-24,1.8,2)),('spring',(-38,3.0,-5),(-24,1.7,2)),('winter',(-13,1.2,2.2),(-24,1.9,2)),('winter',(-20,7.5,-6),(-24,1.5,2)),('spring',(-24,2.0,13),(-24,1.8,2)),('summer',(-17,1.5,-1.5),(-22,2.6,2)),
   ('summer',(30,1.7,-5),(60,2.5,4)),('summer',(32,1.7,-3),(60,2.5,20)),('summer',(34,9,-6),(62,1.,8)),('summer',(-2,1.7,-3),(-20,2.5,24)),('summer',(40,14,10),(40,0,30)),('summer',(75,5,-2),(45,2.,8))]
def shot(s,t):
    w,e,a=V[int(t+1e-6)%len(V)]; M,I=gong.du(s,w)
    return dict(pal=w,eye=V3(*e),at=V3(*a),fov=.8,ap=.002,things=list(M)+gong.far(s,w,t,.6),inst=I,umbs=[],sc=V3(*a),sr=14.,water=dict(rk=.2,wl=(-9.9,80.)))
SHOTS=[(0.,shot)]
if __name__=='__main__': run(SHOTS,sys.argv[1:])
