"""Camera moves in metre space. Keys carry the focus distance separately."""
from wind import *
def path(t,points):
    K=np.asarray(points,dtype=float)
    i=max(0,min(len(points)-2,int(K[:,0].searchsorted(t))-1))
    x0=K[i];x1=K[i+1];left=K[max(0,i-1)];right=K[min(i+2,len(K)-1)]
    span=x1[0]-x0[0];u=min(1.,max(.0,(t-x0[0])/span))
    a=x0[1:];b=x1[1:]
    d0=(b-left[1:])*(span/(x1[0]-left[0]))
    d1=(right[1:]-a)*(span/(right[0]-x0[0]))
    return mix(a,b,u*u*(3.-2.*u))+u*(1.-u)*((1.-u)*d0-u*d1)
def ride(s,t,*k):
    q=path(t,k)
    s.look(q[:3],q[3:6],q[6],q[7],q[8],q[9])
    if len(q)>10:s.focus=float(q[10])
def signed(s,p,col,r,angles,bright=1.34):
    s.hero(p,col,r,angles,bright=bright,key=48 if col else 47,metal=-1.0)
def hearts(s):
    # There are only two mementoes. They carry a narrow golden margin and a vein.
    if 20.929<=s.t<26.783:
        for g in s.groups[0]:
            if len(g)==1:g[0,11]=-1.
    elif (26.783<=s.t<97.031 and not 62.19<=s.t<73.615) or (189.65<=s.t<202.555):
        for g in s.groups[0]:
            if len(g)==1 and g[0,7]==1 and g[0,10]>0:g[0,11]=-1.
    elif 231.673<=s.t:
        for g in s.groups[0]:
            if len(g)==1 and g[0,10]>0:g[0,11]=-1.
    return s
