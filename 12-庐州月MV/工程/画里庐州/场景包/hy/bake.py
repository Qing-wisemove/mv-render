"""Rebuild the local crossing, yarn and silhouette assets. Run with Python
and NumPy, SciPy, Pillow and opencv-python installed. No Blender, network or
other shot folders are needed. Output is local to this file."""
from pathlib import Path
import time,sys
import numpy as np
from PIL import Image
import cv2
from silk_motion import *
from silk_solve import Fabric
cv2.setNumThreads(1)
ROOT=Path(__file__).resolve().parent
def raster(q,faces,yarn=None,radii=None,scale=2):
    """Silhouette in the coordinates of an.py. Pixel zero is top left."""
    w=1024*scale
    def px(p):
        return np.rint((p[...,[0,2]]*[1,-1]/RECT+.5)*w-.5).astype('i')
    canvas=np.full((w,w),255,dtype='uint8')
    vert=px(q.reshape(-1,3))
    for tri in vert[faces]:
        cv2.fillConvexPoly(canvas,tri,0)
    if yarn is not None:
        for poly,r in zip(px(yarn),radii):
            if r<.006:continue
            cv2.polylines(canvas,[poly],False,0,max(1,int(round(2*r*w/RECT))),lineType=cv2.LINE_AA)
    return cv2.resize(canvas,(1024,1024),interpolation=cv2.INTER_AREA)
def stats(name,ar):
    n,l,st,c=cv2.connectedComponentsWithStats(np.uint8(ar>=128))
    k=np.argmax(st[1:,4])+1
    x,z,w,h,_=st[k];size=np.array([w,h])*(RECT/1024)
    center=(c[k]-511.5)*np.array([1,-1])*RECT/1024.
    print(name,'size',size.round(2),'centroid',center.round(2),
        'area %.1f'%(st[k,4]*(RECT/1024)**2),flush=True)
def main():
    ti=time.time()
    fabric=Fabric()
    QQ=[];LL=[]
    for f in range(80):
        q,live=fabric.solve(f)
        QQ.append(q);LL.append(live)
        if f in (0,15,25,27,28,29,30,32,35,40,45,50,55,57,62,79):
            print(f,'S %.2f'%(time.time()-ti),'y %.2f'%q[...,1].max(),
                  'failed',len(live)-live.sum(),flush=True)
    Q=np.array(QQ);active=np.array(LL)
    np.savez_compressed(ROOT/'work'/'surface.npz',q=np.int16(np.rint(Q*200)),
                        live=np.packbits(active,axis=1))
    return fabric,Q,active
def build():
    if '--reuse' in sys.argv:
        a=np.load(ROOT/'work'/'surface.npz')
        fabric=Fabric()
        Q=a['q'].astype(float)/200.
        active=np.unpackbits(a['live'],axis=1,count=len(fabric.tr)).astype(bool)
    else:
        (ROOT/'work').mkdir(exist_ok=True)
        fabric,Q,active=main()
    tr=fabric.tr
    if '--surface' in sys.argv:
        from PIL import ImageDraw
        canvas=Image.new('L',(4*350,3*350),57)
        for k,f in enumerate([27,28,29,30,31,33,36,40,45,50,54,64]):
            a=raster(Q[f],tr[active[f]],scale=1)
            if a.max():stats(str(f),a)
            canvas.paste(Image.fromarray(a).resize((350,350)),(k%4*350,k//4*350))
        canvas.save(ROOT/'work'/'shapes.png')
        return
    from silk_yarn import filaments
    Y,r=filaments(fabric,Q,active)
    # Keep positions to 5 microns in a range of +/-164 mm.
    quant=lambda x:np.rint(x*200.).astype('<i2')
    Qq=quant(Q);Yq=quant(Y)
    assert np.max(np.abs(Qq*.005-Q))<.00252 and np.max(np.abs(Yq*.005-Y))<.00252
    np.savez_compressed(ROOT/'silk.npz',xyz=Qq,alive=np.packbits(active,axis=1),
            threads=Yq,width=np.float32(r),tip=np.float32(fabric.tip),
            axis=np.float32(fabric.ax),pitch=np.float32(PITCH),rect=np.float32(RECT))
    print('baked bytes',(ROOT/'silk.npz').stat().st_size)
    assert (ROOT/'silk.npz').stat().st_size<25_000_000
    mask=raster(Qq[-1]*.005,tr[active[-1]],Yq[-1]*.005,r[-1],3)
    stats('final',mask)
    Image.fromarray(mask).save(ROOT/'hole.png')
    if not (ROOT/'weave.png').exists() or '--maps' in sys.argv:
        from weave import weave
        weave(ROOT)
if __name__=='__main__':build()
