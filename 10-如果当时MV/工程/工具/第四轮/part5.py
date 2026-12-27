# part.py BASE.mp4 OUT.mp4 start:PART.mp4 ... : puts re-rendered pieces into a segment at frame numbers counted from its first frame; the picture outside them is only recoded once, very lightly. Prints how the seams sit
import subprocess,sys,numpy as np
def n(f): return int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
base,out,*P=sys.argv[1:];
import os,time
for _ in range(720):
    if all(os.path.exists(f'x{z}w.ok') for z in ('z1','z2')): break
    time.sleep(10)
assert all(os.path.exists(f'x{z}w.ok') for z in ('z1','z2')); P+=['4544:xz1w.mp4','4790:xz2w.mp4']
N=n(base); L=[]; I=[base]; k=0
for q in sorted(P,key=lambda s:int(s.split(':')[0])):
    a,f=q.split(':',1); a=int(a); m=n(f); assert k<=a and a+m<=N,(k,a,m,N)
    if a>k: L.append((0,k,a))
    I.append(f); L.append((len(I)-1,0,m)); k=a+m
if k<N: L.append((0,k,N))
F=''; nb=sum(1 for i,_,_ in L if i==0); F+='[0:v]split=%d'%nb+''.join('[b%d]'%j for j in range(nb))+';' if nb>1 else ''; j=0; C=''
for z,(i,a,b) in enumerate(L):
    s='[b%d]'%j if i==0 and nb>1 else '[%d:v]'%i; j+=i==0; F+=f'{s}trim=start_frame={a}:end_frame={b},setpts=N/48/TB,format=yuv420p,setsar=1[c{z}];'; C+=f'[c{z}]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*sum((['-i',f] for f in I),[]),'-filter_complex',F+C+f'concat=n={len(L)}:v=1:a=0,setpts=N/48/TB[v]','-map','[v]','-c:v','libx264','-preset','fast','-crf','16','-maxrate','48M','-bufsize','60M','-aq-mode','3','-fps_mode','passthrough','-video_track_timescale','24000',out],check=True)
r=subprocess.run(['ffmpeg','-v','error','-i',out,'-vf','scale=192:108','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout; V=np.frombuffer(r,'u1').reshape(-1,108,192).astype('f4'); d=np.abs(np.diff(V,axis=0)).mean((1,2)); print(out,len(V),'of',N)
s=0
for i,a,b in L[:-1]: s+=b-a; print('seam at frame',s,'step %.2f neighbours %.2f'%(d[s-1],np.median(np.r_[d[max(s-7,0):s-1],d[s:s+6]])))
