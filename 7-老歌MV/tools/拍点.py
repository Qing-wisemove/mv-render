import numpy as np, subprocess
from scipy.signal import stft
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout,np.float32)
for s in ('drums','bass','other'):
    x=load(f'工程/stems/htdemucs/song/{s}.wav'); f,t,Z=stft(x,22050,nperseg=1024,noverlap=1024-220); m=np.log1p(50*np.abs(Z)); on=np.maximum(0,np.diff(m,axis=1)).sum(0); on-=on.mean(); fr=22050/220
    rms=[float(np.sqrt((x[int(a*22050):int((a+4)*22050)]**2).mean())) for a in range(0,220,4)]; print(s,'rms/4s',' '.join(f'{r*1000:.0f}' for r in rms))
    seg=on[int(17*fr):int(180*fr)]; ac=np.correlate(seg,seg,'full')[len(seg)-1:]; c=[(ac[int(round(60/b*fr))],b) for b in np.arange(55,150,.25)]; print(' bpm',[(b,round(float(v/ac[0]),3)) for v,b in sorted(c,reverse=True)[:8]])
    g=on[int(37*fr):int(47*fr)]; pk=[i for i in range(3,len(g)-3) if g[i]==g[i-3:i+4].max() and g[i]>g.std()*1.2]; print(' onsets 37-47',' '.join(f'{37+i/fr:.2f}' for i in pk))
