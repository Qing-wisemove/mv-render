# 用法: .\渲染静帧.ps1 16 35.9 line8@选 bar29+0.2s   → 工程\out\stills\t_*.jpg + 静帧.jpg
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
foreach ($f in Get-ChildItem 工程\*.js) { node --check $f.FullName; if ($LASTEXITCODE -ne 0) { throw "syntax error in $($f.Name)" } }
& python -X utf8 -I tools\mv-director\scripts\render.py 工程 stills @args
