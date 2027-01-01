"""合成.py OUT.mp4 : joins the 29 pieces (video only, untouched) and lays the song under them once; checks the number of frames."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__));D=H+'/../片/段二';O=sys.argv[1]

P=[f'{D}/{i:02d}.mp4' for i in range(29)];miss=[p[-6:] for p in P if not os.path.exists(p)]
if miss:sys.exit('missing '+' '.join(miss))
open(D+'/list.txt','w',encoding='utf-8').write('\n'.join("file '%s'"%os.path.abspath(p).replace('\\','/') for p in P))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/list.txt','-map','0:v','-c','copy',D+'/all.mkv'],check=True)
SONG=os.path.abspath(os.path.join(H,'..','素材','song.mp3'))
subprocess.run(['ffmpeg','-v','error','-y','-r','24','-i',D+'/all.mkv','-i',SONG,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-t','255.875','-movflags','+faststart',O],check=True)
print(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_read_packets','-of','csv=p=0',O],capture_output=True,text=True).stdout,os.path.getsize(O)//2**20,'MB')
