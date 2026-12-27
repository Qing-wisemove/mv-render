"""which ink reads better on what stands behind every line: measured on the low-res film"""
import os, subprocess, numpy as np, json, collections
S=dict(a=0,b=38.2917,c=64.2917,d=117.2083,e=168.5,f=219.,h=269.7083); P={}
def lum(c): c=np.asarray(c)/255.; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); return c@[.2126,.7152,.0722]
for l,t0 in S.items():
    if not os.path.exists(f'q{l}.mp4'): print('no',l); continue
    F=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'q{l}.mp4','-fps_mode','passthrough','-vf','scale=320:180','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,'u1').reshape(-1,180,320,3); G=collections.defaultdict(list); U={}
    for r in open(f'rect_{l}.csv').read().split():
        t,a,x,y,w,h,li,k=map(float,r.split(',')); i=min(round((t-t0)*24),len(F)-1); x0,x1=int(x*320),int((x+w)*320)+1; y0,y1=int((1-y-h)*180),int((1-y)*180)+1; q=lum(F[max(i,0),max(y0,0):y1,x0:x1]).reshape(-1); G[a].append((np.percentile(q,20),np.median(q),np.percentile(q,80))); U[a]=li
    for a,v in sorted(G.items()):
        v=np.array(v); lo,md,hi=np.percentile(v[:,0],15),np.median(v[:,1]),np.percentile(v[:,2],85); cd=(lo+.05)/(.03+.05); cl=(.80+.05)/(hi+.05); pick=int(cl>cd); P[str(round(a,1))]=[pick,round(float(np.clip(1.25-(max(cl,cd)-1)/3,.35,1)),2)]; print(l,a,'was',int(U[a]),'pick',pick,'dark %.1f light %.1f'%(cd,cl),'behind %.2f %.2f %.2f'%(lo,md,hi))
json.dump(P,open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ink_pick.json'),'w'))
