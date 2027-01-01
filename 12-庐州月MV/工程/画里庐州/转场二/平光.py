"""平光.py : reads every assembled piece, finds places where the mean brightness of the picture jumps (more than 7 of 255 from one frame to the next), and writes 平光.json: a gain for each frame there, so that the light flows from the level before to the level after. quanpian.py reads it. Prints which pieces have to be made again."""
import os,sys,json,subprocess,importlib.util
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.argv=['x'];s=importlib.util.spec_from_file_location('fd',H+'/分段.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def luma(i):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{m.D}/{i:02d}.mp4','-vf','scale=240:135,format=gray','-f','rawvideo','-'],capture_output=True).stdout;return np.frombuffer(b,'u1').reshape(-1,135,240)[:,:118].astype('f4').mean((1,2))
from concurrent.futures import ThreadPoolExecutor as X
idx=[i for i in range(len(m.C)) if os.path.exists(f'{m.D}/{i:02d}.mp4')]
with X(5) as p:R=dict(zip(idx,p.map(luma,idx)))
N=6141;L=np.full(N,np.nan)
for i,l in R.items():a=round(m.C[i][0]*24);L[a:a+len(l)]=l
old={int(k):v for k,v in json.load(open(H+'/平光.json')).items()} if os.path.exists(H+'/平光.json') else {}
raw=L.copy()
for k,v in old.items():raw[k]=L[k]/v if not np.isnan(L[k]) else L[k]                   # what it was without the gains already in it
KEEP=[(0,45),(934,966),(1604,1636),(3052,3096),(6090,6141)]                         # fades at both ends, out of the dark canopy, the door that opens
st=np.abs(np.diff(raw));hot=[f for f in range(N-1) if st[f]>7 and not any(a<=f<=b for a,b in KEEP)];G={};runs=[]
for f in hot:
    if runs and f-runs[-1][1]<=8:runs[-1][1]=f
    else:runs.append([f,f])
for a,b in runs:
    A,B=max(a-5,0),min(b+6,N-1)
    if np.isnan(raw[A:B+1]).any():continue
    u=np.linspace(0,1,B-A+1);u=u*u*(3-2*u);t=raw[A]*(1-u)+raw[B]*u;g=np.clip(t/np.maximum(raw[A:B+1],8),.68,1.42)
    k=np.ones(3)/3;g[1:-1]=np.convolve(np.r_[1,g,1],k,'same')[2:-2]
    for j,f in enumerate(range(A,B+1)):G[f]=round(float(g[j]),4)
    print('%d:%05.2f  frames %d-%d  %.0f -> %.0f, biggest step %.0f -> %.0f'%(A//24//60,A/24%60,A,B,raw[A],raw[B],np.nanmax(st[A:B]),np.abs(np.diff(raw[A:B+1]*g)).max()))
json.dump({str(k):v for k,v in G.items()},open(H+'/平光.json','w'))
ch={f for f in set(G)|set(old) if abs(G.get(f,1)-old.get(f,1))>.004};print('make again:',sorted({i for i,(a,b,_) in enumerate(m.C) for f in ch if round(a*24)<=f<round(b*24)}))
