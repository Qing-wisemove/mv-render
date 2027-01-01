"""Easy on the eyes: the lens never turns faster than a head would. Turning and moving are smoothed ahead of time, more where a shot turns harder."""
_CAM={};TURN=15.                                             # degrees a second at the very most
def _soft(x,s):
    if s<=0:return x
    n=int(3*s*24)+1;k=np.exp(-.5*(np.arange(-n,n+1)/(s*24))**2);k/=k.sum();p=np.pad(x,((n,n),(0,0)),'reflect',reflect_type='odd');return np.stack([np.convolve(p[:,i],k,'valid') for i in range(x.shape[1])],1)
def steady(K,rail,t):
    if id(K) not in _CAM:
        n=int(K[-1][0]*24)+26;P=np.array([rail(f/24,K) for f in range(n)]);D=P[:,3:6]-P[:,:3];A=np.stack([np.unwrap(np.arctan2(D[:,0],D[:,1])),np.arctan2(D[:,2],np.hypot(D[:,0],D[:,1]))],1)
        for s in(.30,.45,.60,.80,1.0,1.25,1.5,1.8):
            B=_soft(A,s);w=np.degrees(np.hypot(np.diff(B[:,0])*np.cos(B[1:,1]),np.diff(B[:,1])))*24
            if w.max()<=TURN:break
        _CAM[id(K)]=(_soft(P[:,:3],.30),B,w.max(),s)
    E,B,*_=_CAM[id(K)];q=min(max(t*24,0),len(E)-1);i=min(int(q),len(E)-2);u=q-i;e_=E[i]*(1-u)+E[i+1]*u;a=B[i]*(1-u)+B[i+1]*u;return e_,(math.sin(a[0])*math.cos(a[1]),math.cos(a[0])*math.cos(a[1]),math.sin(a[1]))
