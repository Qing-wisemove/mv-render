#!/bin/bash
# 合成.sh 无声画面.mp4 : 配原曲，在项目最外层出成片。1080p 直接封装，不再压一遍；720p 另压
cd "$(dirname "$0")"; O=..; V=$1
ffmpeg -v error -y -i "$V" -i 素材/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$O/出雨林记MV-1080p.mp4"
ffmpeg -v error -y -i "$V" -i 素材/audio.wav -map 0:v -map 1:a -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$O/出雨林记MV-720p.mp4"; ls -la "$O"/*.mp4
