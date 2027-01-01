"""合段.py : makes every 1080p piece of the film as soon as all its shots are final (WAIT lists the shots still in the render queue); remakes a piece whose shots became newer. Ends when all 29 are there or 停段.txt exists."""
import os,sys,time,importlib.util
H=os.path.dirname(os.path.abspath(__file__));s=importlib.util.spec_from_file_location('fd',H+'/分段.py');m=importlib.util.module_from_spec(s);sys.argv=['x'];s.loader.exec_module(m);K=H+'/../片/块/'
FIN={'c00':'v2','c06e':'v2','c07':'v1','c08':'v1','c09':'v1','c18':'v1','c19':'v1','c33':'v1','c34':'v1','c37':'v1','c39':'v1','c40':'v1','c40p':'v1','c42':'v3','c43':'v3','c44':'v1','c45':'v3','c46':'v2','c47':'v3','c48':'v4','c49':'v1','c51':'v2','c25s':'v2','c02':'v1','c04':'v2','c15':'v1'}
def final(k):
    k={'s01h':'c00'}.get(k,k)
    if k=='c40' and not os.path.exists(H+'/../片/hd/c40.spliced'):return False
    return k not in FIN or os.path.exists(f'{K}{k}-{FIN[k]}.done')
BAD={};SKIP=set(map(int,os.environ.get('SKIP','').split())) if os.environ.get('SKIP') else set();ONLY=set(map(int,os.environ.get('ONLY','').split()))
while not os.path.exists(H+'/停段.txt'):
    did=False
    for i,(a,b,ks) in enumerate(m.C):
        if i in SKIP or (ONLY and i not in ONLY):continue
        if all(final(k) for k in ks.split()) and BAD.get(i,0)<3:
            r=m.one(i,True);did|=r
            if r and not os.path.exists(f'{m.D}/{i:02d}.mp4'):BAD[i]=BAD.get(i,0)+1
    if ONLY and not did:break
    n=len([1 for i in range(len(m.C)) if os.path.exists(f'{m.D}/{i:02d}.mp4')])
    if n==len(m.C) and not did and all(final(k) for c in m.C for k in c[2].split()):print('ALL PIECES',flush=True);break
    if not did:time.sleep(30)
