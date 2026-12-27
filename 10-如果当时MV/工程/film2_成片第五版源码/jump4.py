"""frame differences on a 192x108 copy: single-frame pops and stand-stills, times in the song"""
import subprocess, numpy as np, sys
r=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=192:108','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout; F=np.frombuffer(r,'u1').reshape(-1,108,192).astype('f4'); d=np.abs(np.diff(F,axis=0)).mean((1,2)); T=lambda i:round(float(sys.argv[2])+i/24,2)
m=np.array([np.median(d[max(0,i-5):i+6]) for i in range(len(d))]); print(len(F),'frames; pops',[(T(i+1),round(float(d[i]),1),round(float(m[i]),1)) for i in np.where(d>2.4*m+2)[0]]); print('still',[T(i) for i in np.where(d<.12)[0]]); print('motion per second',[round(float(d[a:a+24].mean()),1) for a in range(0,len(d),24)])
