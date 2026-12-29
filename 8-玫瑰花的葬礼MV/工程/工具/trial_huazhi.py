"""Colab only. Stills or a short clip of one named trial scene from 花枝."""
import sys,types,os,time,subprocess
from pathlib import Path
base=Path('/content/mv27');src=base/'h';os.chdir(src);sys.path.insert(0,str(src))
if not (src/'contact.so').exists():subprocess.run('g++ -std=c++17 -O3 -fPIC -shared contact.cpp -o contact.so',shell=True,check=True)
import trials
m=types.ModuleType('story');m.shot=getattr(trials,sys.argv[1]);m.CUTS=getattr(trials,sys.argv[1]+'_CUTS',[0.,999.]);sys.modules['story']=m
from wind import Shot;import corolla;Shot.rose=corolla.flower
import camera
from PIL import Image
# some machines have no video encoder: then the processor does it, at least as fine
ENC=['-c:v','hevc_nvenc','-tag:v','hvc1','-preset','p6','-cq','20','-b:v','0'] if subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=size=256x256:rate=1:duration=1','-c:v','hevc_nvenc','-f','null','-'],capture_output=True).returncode==0 else ['-c:v','libx265','-tag:v','hvc1','-preset','veryfast','-crf','15','-x265-params','log-level=error:pools=2:repeat-headers=1']
mode,name=sys.argv[2:4];W,H=map(int,sys.argv[4].split('x'))
g=camera.Camera(W,H);g.c=g.ctx;out=base/name
if mode=='sheet':
    ts=list(map(float,sys.argv[5].split(',')));cols=int(sys.argv[6])
    pic=Image.new('RGB',(W*cols,H*((len(ts)+cols-1)//cols)))
    for j,t in enumerate(ts):
        a=time.time();pic.paste(Image.fromarray(g.frame(m.shot,t,6,True)),(j%cols*W,j//cols*H));print(t,round(time.time()-a,2),flush=True)
    pic.save(str(out)+'.jpg',quality=93)
else:
    import numpy as np
    def need(t,n):
        # the faster the picture moves, the more moments are laid into one frame: no stepping in fast shots
        A,B=m.shot(t),m.shot(t+.004);e0,e1=np.asarray(A.eye,float),np.asarray(B.eye,float);f0,f1=np.asarray(A.at,float)-e0,np.asarray(B.at,float)-e1;d=max(.3,min(np.linalg.norm(f0),A.focus or 1e9));f0/=np.linalg.norm(f0);f1/=np.linalg.norm(f1)
        v=np.degrees(np.linalg.norm(f1-f0))/.004+np.degrees(np.linalg.norm(e1-e0)/d)/.004
        return n if v<14 or v>4000 else n+2 if v<32 else n+5
    a,b=map(float,sys.argv[5].split(','));n=int(sys.argv[6])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','48','-i','-',*ENC,'-pix_fmt','yuv420p',str(out)+'.mp4'],stdin=subprocess.PIPE)
    b0=time.time()
    for i in range(round(a*48),round(b*48)):p.stdin.write(g.frame(m.shot,i/48,need(i/48,n)).tobytes())
    p.stdin.close();assert p.wait()==0;print('clip',round(time.time()-b0,1),flush=True)
print('OK',flush=True)
