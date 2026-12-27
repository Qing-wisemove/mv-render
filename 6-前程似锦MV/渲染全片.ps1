# 1080p / 60 帧成片 + 自动审片 + 720p 小体积版
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& python -X utf8 tools\卡点表.py
& python -X utf8 -I tools\mv-director\scripts\render.py 工程 video --workers 5
if ($LASTEXITCODE -ne 0) { throw 'render failed' }
& python -X utf8 -I tools\mv-director\scripts\check.py 工程
Copy-Item 工程\out\mv.mp4 前程似锦MV-最终版-1080p60.mp4 -Force
Copy-Item 工程\out\审片.md 审片报告.md -Force
ffmpeg -y -v error -i 前程似锦MV-最终版-1080p60.mp4 -vf "scale=1280:720:flags=lanczos,fps=30" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart 前程似锦MV-最终版-720p.mp4
