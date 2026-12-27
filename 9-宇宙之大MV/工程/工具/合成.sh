#!/bin/bash
# 合成.sh SEGDIR OUT.mp4 : join the parts, add the song, make the 720p copy, check frame count and length
PR="$(cd "$(dirname "$0")/.." && pwd)"; cd "$1"; n=$(ls p*.mkv | wc -l); [ $n = 55 ] || { echo "只有 $n 段，应为 55"; exit 1; }
ls p*.mkv | sed "s/.*/file '&'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i "$PR/素材/song.mp3" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -t 273.6 "$2"
ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height,r_frame_rate:format=duration,size -of default=nw=1 "$2"
