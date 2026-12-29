"""Local finishing step. Run after rendering the segments and caption layers."""
import json, subprocess, sys, os
from pathlib import Path

project = Path(__file__).resolve().parents[1]
if len(sys.argv) not in (5, 6):
    raise SystemExit("python join4.py OUTPUT.mp4 WIDTH HEIGHT CRF [SEGMENT_DIR]")
out, W, H, crf = sys.argv[1:5]
if Path(out).exists():
    raise SystemExit("请为成片指定未占用的输出文件名")
work = project / 'out'
segments = Path(sys.argv[5]) if len(sys.argv) == 6 else project / '花枝分段-第八稿-1080p'
S = str(work) + os.sep
D = str(segments) + os.sep
C = str(work / 'captions') + os.sep
R = str(project.parent) + os.sep
parts = json.loads(Path(__file__).with_name('pieces.json').read_text(encoding='utf-8'))
f = [f's{k}.mp4' for k in sorted(parts)]
for item in [*(segments / name for name in f), work / 'captions' / 'inputs.txt',
             work / 'captions' / 'graph.txt', project / '素材' / 'song.mp3']:
    if not item.is_file():
        raise SystemExit(f'缺少合成输入 {item}')
# pieces come from two different encoders: carry the parameter sets inside the stream, one raw stream for all
with open(S+'body.hevc','wb') as o:
    for x in f:o.write(subprocess.run(['ffmpeg','-v','error','-i',D+x,'-c','copy','-bsf:v','hevc_mp4toannexb','-f','hevc','-'],capture_output=True,check=True).stdout)
subprocess.run(['ffmpeg','-v','error','-y','-r','48','-i',S+'body.hevc','-c','copy','-tag:v','hev1',S+'body.mp4'],check=True)
n=int(subprocess.run(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',S+'body.mp4'],capture_output=True,text=True).stdout.strip().strip(','));print(len(f),'pieces',n,'frames');assert n==12432,n
I=[l.strip().split('|') for l in open(C+'inputs.txt',encoding='utf8') if l.strip()];cmd=['ffmpeg','-v','error','-y','-i',S+'body.mp4']
for a,d in I:cmd+=['-loop','1','-framerate','48','-t',d,'-i',C+a]
g='[0:v]scale=1920:1080:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=bicubic,format=yuv444p,setsar=1[v0];\n'+open(C+'graph.txt',encoding='utf8').read().replace('format=yuv420p[vout]',f'scale={W}:{H}:flags=lanczos,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]')
open(S+'full4.txt','w',encoding='utf8').write(g)
cmd+=['-i',R+'工程/素材/song.mp3','-/filter_complex',S+'full4.txt','-map','[vout]','-map',f'{len(I)+1}:a','-af','afade=t=out:st=256.2:d=2.7','-t','259','-c:v','libx264','-preset','veryfast' if int(H)<1000 else 'medium','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out]
subprocess.run(cmd,check=True);print('done')
