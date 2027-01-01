"""分段.py [final] : assembles the 1080p film in pieces, each as soon as its shots are there in 1080p; with `final` it takes 720p for what is missing. Pieces -> 片/段二/NN.mp4 ; a piece is made again when a shot of it has become newer."""
import os,sys,subprocess,time
H=os.path.dirname(os.path.abspath(__file__));P=H+'/../片';D=P+'/段二';os.makedirs(D,exist_ok=True);FIN='final' in sys.argv
C=[(0,17.5,'c00 s01h c01c'),(17.5,27,'c00 s01h c01c c02'),(27,35,'c02 c03 c04'),(35,39.25,'c04 c05 bimao'),(39.25,47,'c05 c06e c07'),(47,54.5,'c07 c08 c09'),(54.5,61,'c09 c10 c11'),(61,67.25,'c11 c12'),(67.25,73.5,'c12 c13'),(73.5,79,'c13 c15'),(79,86.5,'c15 c16 c17'),(86.5,95,'c17 c18 c19'),(95,99,'c19 c20'),(99,114.25,'c20 c25s'),(114.25,123,'c25s c26 c27'),(123,130.25,'c27 c28 c28m c29'),(130.25,141.5,'c29 c30 c31'),(141.5,151,'c31 c33 c34'),(151,162.5,'c34 c36 c35'),(162.5,171.5,'c35 c37 c39'),(171.5,181.25,'c39'),(181.25,192.25,'c39 c40 c42'),(192.25,202.5,'c40 c42 c43'),(202.5,210,'c43 c44 c45'),(210,217.5,'c45 c46'),(217.5,228.5,'c46 c47 c48'),(228.5,239.5,'c48 c49'),(239.5,246.25,'c49 c50 c51'),(246.25,255.875,'c50 c51')]
LOW={'c26','bimao','c28m','s01h','c01c'}|set(os.environ.get('QUAN_LOW','').split(','))                 # these may stay as they are
def hd(k):return P+f'/hd/{k}.mkv'
def newest(ks):
    L=[os.path.getmtime(hd(k)) for k in ks if os.path.exists(hd(k))]+[os.path.getmtime(H+'/quanpian.py')]*0;return max(L) if L else 0
def one(i,force=False):
    a,b,ks=C[i];ks=ks.split();o=f'{D}/{i:02d}.mp4';ready=all(k in LOW or os.path.exists(hd(k)) for k in ks)
    if not(ready or force):return False
    if os.path.exists(o) and os.path.getmtime(o)>newest(ks):return False
    t=time.time();e=dict(os.environ,QUAN_ONLY=','.join(ks),QUAN_N=os.environ.get('QUAN_N','9'));e.pop('QUANPIAN',None);r=subprocess.run([sys.executable,H+'/quanpian.py','1920',o+'.part.mp4',str(a),str(b)],env=e,capture_output=True,text=True,encoding='utf-8',errors='replace')
    ok=r.returncode==0 and os.path.exists(o+'.part.mp4');n=0
    if ok:n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o+'.part.mp4'],capture_output=True,text=True).stdout.strip().strip(',') or 0);ok=n==round(b*24)-round(a*24)
    if ok:os.replace(o+'.part.mp4',o)
    print(time.strftime('%H:%M:%S'),f'{i:02d}',ks,'ok' if ok else 'FAILED '+ascii(r.stderr[-260:]),n,'%.0f s'%(time.time()-t),'' if ready else 'with 720p',flush=True);return True
if __name__=='__main__':
    if FIN:
        for i in range(len(C)):one(i,True)
    else:
        while len([1 for i in range(len(C)) if os.path.exists(f'{D}/{i:02d}.mp4')])<len(C) or True:
            if not any([one(i) for i in range(len(C))]):time.sleep(20)
            if os.path.exists(D+'/stop.txt'):break
