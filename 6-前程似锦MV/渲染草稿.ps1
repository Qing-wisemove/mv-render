# 540p / 30 帧草稿 + 自动审片，约 2 分钟。结果：工程\out\mv_草稿.mp4、工程\out\审片_草稿.md
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& python -X utf8 tools\卡点表.py
& python -X utf8 -I tools\mv-director\scripts\render.py 工程 video --draft --workers 6
& python -X utf8 -I tools\mv-director\scripts\check.py 工程 --draft
