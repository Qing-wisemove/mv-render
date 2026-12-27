"""boatlook.py : the boat alone at the quay, for checking"""
import sys; sys.path.insert(0,'film2'); from kit import *; import gong
C=[((2.2,1.1,4.6),(-.3,.55,-4.55),.62),((-5.6,1.3,-.6),(-1.2,.6,-4.55),.55),((4.6,2.6,-1.2),(-.4,.4,-4.55),.55),((-1.0,1.05,-2.3),(-1.5,.85,-4.55),.62)]
def s(g,t):
    e,a,f=C[int(t)%4]; M,I=gong.du(g,'spring'); p=V3(0,0,-4.55)
    return dict(pal='spring',eye=V3(*e),at=V3(*a),fov=f,ap=.004,focus=V3(-1.,.7,-4.2),things=M+gong.far(g,'spring',t,.5)+gong.boat(g,p,0.,t,she=1.),inst=I,umbs=[],sc=p,sr=7.,water=dict(rk=.5,wl=(-9.9,80.)),draw=[gong.water_light(gong.lamp_at(p,0.),1.)])
SHOTS=[(0.,s)]
if __name__=='__main__': run(SHOTS,sys.argv[1:])
