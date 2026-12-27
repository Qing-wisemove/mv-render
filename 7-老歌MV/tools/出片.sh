#!/bin/bash
# joins the rendered segments (工程/成片段/f*.mkv), adds lyrics, title and the song, writes 1080p and 720p, then checks frame count and jumps
cd "$(dirname "$0")/.."; D=工程/成片段; J=$D/全片.mkv; L=$D/list.txt; : > $L; T=0
for x in fa:2208 fb:776 fc:549 fd:547 fe1:535 ff1:401 fe2:192 ff2:182; do n=${x#*:}; f=${x%:*}; c=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $D/$f.mkv | tr -d ',\r'); [ "$c" = "$n" ] || { echo "WRONG $f: $c frames, expected $n"; exit 1; }; echo "file '$f.mkv'" >> $L; T=$((T+n)); done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy $J && echo "joined $T frames, file has $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $J)"
python -X utf8 tools/样片后期.py --in $J --t0 0 --h 1080 --crf 15 --out 老歌-成片-1080p.mp4 && ffmpeg -v error -y -i 老歌-成片-1080p.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart 老歌-成片-720p.mp4
for f in 老歌-成片-1080p.mp4 老歌-成片-720p.mp4; do echo "$f $(ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $f | tr '\n' ' ') $(du -m $f | cut -f1) MB"; done
ffmpeg -v error -i 老歌-成片-720p.mp4 -vf scale=160:90,format=gray -f rawvideo - | python -c "
import sys,numpy as np
I=np.frombuffer(sys.stdin.buffer.read(),np.uint8).reshape(-1,90,160).astype(float);d=np.array([abs(I[i+1]-I[i]).mean() for i in range(len(I)-1)])
print(len(I),'jumps',[(round((i+1)/24,2),round(float(d[i]),1)) for i in range(4,len(d)-4) if d[i]>2 and d[i]>2.2*np.median(d[i-4:i+5])])"
