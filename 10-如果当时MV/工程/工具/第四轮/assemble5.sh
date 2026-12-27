P="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$P/工程/工具/第四轮/final"; Q="a1:634 a2:834 a3:1034 b1:1838 b2:2042 b3:2246 c1:3984 z1:4544 z2:4790 d1:5626 d2:5822 d3:6018 d4:6216 d5:6400 d6:6580 e1:8088 e2:8290 e3:8494 e4:8698 e5:8898 e6:9098 p1:9298 p2:9354 p3:9460 p4:9564 p5:9740 n4:9912 n5:10130 n6:10344 n7:10512 n8:10730 n9:10940 n10:11136 n11:11380 n12:11640 f1:11904 f2:12155 f3:12408 f4:12676 h1:12946 h2:13140 h3:13340 h4:13536 h5:13752 h6:13960"
for i in $(seq 1 1000); do m=""; for q in $Q; do [ -f x${q%:*}w.ok ] || m="$m ${q%:*}"; done; [ -z "$m" ] && break; sleep 4; done; [ -n "$m" ] && { echo "MISSING$m"; exit 1; }; date +%T
L=""; for q in $Q; do n=${q%:*}; case $n in z1|z2) ;; *) L="$L ${q#*:}:x${n}w.mp4";; esac; done; J="$(cygpath -m "$P")/草稿2-3分14秒至4分08秒-合片-720p.mp4"
(for n in p1:9298 p4:9564 p5:9740 n4:9912 n5:10130 n6:10344 n7:10512 n8:10730 n9:10940 n10:11136 n11:11380 n12:11640; do python ../same.py x${n%:*}w.mp4 ${n#*:} "$J" 9298; done) &
V4="$(cygpath -m "$P")/如果当时MV-成片第四版-1080p-48帧.mp4"; O="$(cygpath -m "$P")/如果当时MV-成片第五版-1080p-48帧.mp4"; python ../part5.py "$V4" v5.mp4 $L || exit 1; wait
[ -e "$O" ] && { echo "exists already"; exit 1; }
ffmpeg -v error -i v5.mp4 -i "$V4" -map 0:v -map 1:a -c copy -video_track_timescale 24000 -movflags +faststart "$O"
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -of csv=p=0 "$O"; ls -la "$O"; date +%T; cmd.exe //c start "" "$(cygpath -w "$O")"
