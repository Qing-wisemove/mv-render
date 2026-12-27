# 540p / 30 帧草稿 + 自动审片，约 1 分钟。结果：工程\out\mv_草稿.mp4、工程\out\审片_草稿.md
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
foreach ($f in Get-ChildItem 工程\*.js) { node --check $f.FullName; if ($LASTEXITCODE -ne 0) { throw "syntax error in $($f.Name)" } }
& python -X utf8 tools\补卡点表.py
& python -X utf8 -I tools\mv-director\scripts\render.py 工程 video --draft --workers 5
& python -X utf8 -I tools\mv-director\scripts\check.py 工程 --draft
