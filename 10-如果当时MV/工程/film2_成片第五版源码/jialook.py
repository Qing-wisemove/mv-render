"""jialook.py : houses, bridge and trees close by, for checking"""
import sys; sys.path.insert(0,'film2'); from kit import *; import gong
C=[('spring',(20.,2.2,4.),(27.,2.6,-5.),.75),('spring',(2.,3.2,6.),(-12.,3.4,15.6),.62),('winter',(14.,3.,6.),(26.,2.6,-4.),.8),('autumn',(40.,2.6,3.),(48.,3.,-13.),.6)]
def s(g,t):
    n,e,a,f=C[int(t)%4]; M,I=gong.du(g,n)
    return dict(pal=n,eye=V3(*e),at=V3(*a),fov=f,ap=.004,things=M+gong.far(g,n,t,.6),inst=I,umbs=[],sc=V3(*a),sr=11.,water=dict(rk=.2,wl=(-9.9,80.)),burn=1.)
SHOTS=[(0.,s)]
if __name__=='__main__': run(SHOTS,sys.argv[1:])
