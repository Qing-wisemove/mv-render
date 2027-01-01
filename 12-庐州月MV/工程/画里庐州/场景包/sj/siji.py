"""一笔四季. Portable runner for the original zhang.grow three-pass composite.
python3 siji.py 0 1 1920 Hc25pen Hc25new --colour Hc25
Names are relative to out/ beside this file. Any existing result is skipped.
"""
import argparse
import os
import subprocess
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
from PIL import Image
from zhang import grow

HERE = Path(__file__).resolve().parent

def layer(path, size, mode):
    with Image.open(path) as picture:
        return np.asarray(picture.convert(mode).resize(size,Image.Resampling.LANCZOS),'f4')/255

def age_layer(path, size):
    w,h=size
    # No 8-bit conversion of the AGE pass. At native resolution, read the
    # samples directly when OpenCV is installed. This is identical to rgb48le.
    try:
        import cv2
    except ImportError:
        cv2=None
    if cv2 is not None:
        g=cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
        if g is None or g.dtype!=np.uint16 or g.ndim!=3 or g.shape[2]<3:
            raise ValueError('Expected 16-bit AGE RGB(A) at '+str(path))
        if g.shape[:2]==(h,w):
            return g[:,:,2::-1].astype('f4')/65535
    b=subprocess.run([os.environ.get('FFMPEG','ffmpeg'),'-v','error','-i',str(path),
                      '-vf',f'scale={w}:{h}:flags=bilinear','-f','rawvideo',
                      '-pix_fmt','rgb48le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,'<u2').reshape(h,w,3).astype('f4')/65535

def composite(root,colour,age,brush,f,width):
    name=f'f{f:04d}.png'
    size=(width,width*9//16)
    a=layer(root/colour/name,size,'RGB')
    g=age_layer(root/age/name,size)
    b=layer(root/brush/name,size,'RGBA')
    return grow(a,g,f/24,b)

def main():
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument('start',type=int)
    par.add_argument('stride',type=int)
    par.add_argument('width',type=int)
    par.add_argument('brush',nargs='?',default='c25b')
    par.add_argument('output',nargs='?',default='c25s')
    par.add_argument('--colour',default='c25')
    par.add_argument('--age',default='c25g')
    par.add_argument('--root',default='out')
    par.add_argument('--end',type=int,default=372)
    args=par.parse_args()
    if args.stride<1 or not (0<=args.start<args.end<=372):
        par.error('Use zero-based frames in [0,372) and a positive stride.')
    if args.output in (args.colour,args.age,args.brush):
        par.error('Choose a separate output directory.')
    root=HERE/args.root
    od=root/args.output
    od.mkdir(exist_ok=True,parents=True)
    for f in range(args.start,args.end,args.stride):
        out=od/f'f{f:04d}.png'
        if out.is_file():
            continue
        x=composite(root,args.colour,args.age,args.brush,f,args.width)
        part=out.with_suffix('.tmp.png')
        Image.fromarray((x*255+.5).astype('u1')).save(part,compress_level=2)
        os.replace(part,out)
        if f%24==0:print(out.name,flush=True)

if __name__=='__main__':
    main()
