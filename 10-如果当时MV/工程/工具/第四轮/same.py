"""same.py FINAL.mp4 FRAME0 DRAFT.mp4 DRAFT0 : correlation of a final piece with the approved draft at five frames (both 48 a second)"""
import subprocess, sys, numpy as np
f,a,d,b=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])
def g(p,n): r=subprocess.run(['ffmpeg','-v','error','-ss',"%.6f"%((n+.25)/48),'-i',p,'-frames:v','1','-vf','scale=160:90','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout; return np.frombuffer(r,'u1').astype(float)
n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
c=[float(np.corrcoef(g(f,k),g(d,a+k-b))[0,1]) for k in np.linspace(1,n-3,5).astype(int)]; print(f.split('/')[-1],' '.join('%.3f'%x for x in c),'OK' if min(c)>.93 else 'LOOK')
