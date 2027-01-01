# 用代码做 MV

《老歌》里，对面的窗灯总要晚半拍才亮。《宇宙之大》里，落在湖面的一滴雨，和行星绕太阳走出的轨道，画的都是一个圆。

这里收录我已发布的 MV 渲染源码和制作说明。每支作品都有独立的目录，后续会随新作更新。想看某个画面怎么做，可以从下表的镜头代码读起。

| 作品 | 从一个镜头开始 | 渲染入口 | 成片规格 |
| --- | --- | --- | --- |
| [庐州月](12-庐州月MV/) | [一笔四季](12-庐州月MV/工程/画里庐州/场景包/sj/c25.py) · [晨河倒影](12-庐州月MV/工程/画里庐州/场景包/cr/c51.py) | [分段](12-庐州月MV/工程/画里庐州/转场二/分段.py) · [全片合成](12-庐州月MV/工程/画里庐州/转场二/quanpian.py) | 1080p · 24 fps |
| [老歌](7-老歌MV/工程/groove/) | [窗灯的明灭](7-老歌MV/工程/groove/pa_take.py) · [唱片变成圆楼](7-老歌MV/工程/groove/pc_take.py) | [Blender 分段渲染](7-老歌MV/工程/groove/pa_take.py) · [合成](7-老歌MV/tools/出片.sh) | 1080p · 24 fps |
| [玫瑰花的葬礼](8-玫瑰花的葬礼MV/) | [玫瑰小提琴](8-玫瑰花的葬礼MV/工程/花枝/overture.py) · [双手托花](8-玫瑰花的葬礼MV/工程/花枝/eighth.py) | [分镜](8-玫瑰花的葬礼MV/工程/花枝/reel.py) · [渲染](8-玫瑰花的葬礼MV/工程/工具/trial_huazhi.py) | 1080p · 48 fps |
| [宇宙之大](9-宇宙之大MV/工程/源码冻结-v9/) | [湖面涟漪](9-宇宙之大MV/工程/源码冻结-v9/sc_lake.glsl) · [行星轨道](9-宇宙之大MV/工程/源码冻结-v9/sc_solar.glsl) | [render.py](9-宇宙之大MV/工程/源码冻结-v9/render.py) | 1080p · 24 fps |
| [如果当时](10-如果当时MV/工程/film2_成片第五版源码/) | [雪原与纸伞](10-如果当时MV/工程/film2_成片第五版源码/hero.py) · [伞面题诗](10-如果当时MV/工程/film2_成片第五版源码/shi.py) | [lapjob.py](10-如果当时MV/工程/film2_成片第五版源码/lapjob.py) | 1080p · 48 fps |
| [出雨林记](4-出雨林记MV/工程/src/) | [用雨点勾勒轮廓](4-出雨林记MV/工程/src/shots.py) | [render.py](4-出雨林记MV/工程/src/render.py) | 1080p · 24 fps |
| [有桃花](5-有桃花MV/工程/) | [点亮长街的灯](5-有桃花MV/工程/th_s1.js) · [人物绘制](5-有桃花MV/工程/th_fig.js) | [render-local.cjs](5-有桃花MV/tools/render-local.cjs) | 1080p · 60 fps |
| [前程似锦](6-前程似锦MV/工程/) | [把云层织成锦缎](6-前程似锦MV/工程/qc_gl.js) · [字幕动效](6-前程似锦MV/工程/qc_type.js) | [渲染全片.ps1](6-前程似锦MV/渲染全片.ps1) | 1080p · 60 fps |

## 读代码与重渲

可以直接阅读分镜、绘制函数、着色器和合成脚本。要重渲成片，需要自行准备有权使用的音轨、字幕、字体、贴图、模型及预计算数据。仓库没有打包这些输入或成片，克隆后无法直接生成原视频。建议在独立工作目录中运行脚本，部分合成命令会覆盖同名输出。视频处理需要 FFmpeg 和 ffprobe。

### 庐州月

采用《画里庐州》二改版。开场和结尾共用[一座水榭](12-庐州月MV/工程/画里庐州/场景包/sx/s01h.py)，镜头从卷轴转向江面。想看一笔怎样画出四季，可以先读 [c25.py](12-庐州月MV/工程/画里庐州/场景包/sj/c25.py) 的三遍渲染，再看 [siji.py](12-庐州月MV/工程/画里庐州/场景包/sj/siji.py) 怎样把颜色、着色顺序和笔锋合到一起。

[镜头索引和试渲染步骤](12-庐州月MV/)列出了各段入口。全片由 [quanpian.py](12-庐州月MV/工程/画里庐州/转场二/quanpian.py) 处理转场和逐帧亮度，再由 [合成.py](12-庐州月MV/工程/画里庐州/转场二/合成.py) 拼接并配音轨。

### 老歌

[house.py](7-老歌MV/工程/groove/house.py) 搭建圆楼，[pa_take.py](7-老歌MV/工程/groove/pa_take.py) 中的 `blink` 控制灯亮起和熄灭的速度。其余分段共用场景、相机和材质代码。

- 在 `工程/groove` 放入 `wave.npz`、`sound.npz` 和 PNG 贴图。用 Blender 的 Python 环境运行各段脚本。在该目录检查首帧的示例为 `blender -b -P pa_take.py -- --out frames --list 0 --res 1920x1080 --spp 48`。
- 在 `工程/成片段` 准备 `fa、fb、fc、fd、fe1、ff1、fe2、ff2` 对应的 MKV 文件。项目根目录需放置 `song.mp3`，在 `工程/align` 准备 `t.txt` 与 `t_fix.json`。后期脚本使用 NumPy、Pillow 和 Windows 字体 STZHONGS.TTF。
- 在作品目录运行 `bash tools/出片.sh`。脚本检查各段帧数，再调用 [样片后期.py](7-老歌MV/tools/样片后期.py) 叠字和封装。

### 玫瑰花的葬礼

采用《花枝》第八稿。水面上是枯枝，开花的温室只出现在倒影里。[funeral.py](8-玫瑰花的葬礼MV/工程/花枝/funeral.py) 编排守灯、放灯和拢花的长镜头，[eighth.py](8-玫瑰花的葬礼MV/工程/花枝/eighth.py) 处理指尖托住花瓣的动作。画面用 ModernGL 分段渲染，字幕与音轨在本地合成。详见[渲染说明](8-玫瑰花的葬礼MV/README.md)。

### 宇宙之大

以 v9 为底稿。[film.py](9-宇宙之大MV/工程/源码冻结-v9/film.py) 编排场景，`sc_*.glsl` 绘制具体画面。[gal_bake.py](9-宇宙之大MV/工程/源码冻结-v9/gal_bake.py) 预计算两座星系交会时的粒子轨迹。

- 使用 Python、ModernGL、NumPy、SciPy 和 Pillow。部分预计算脚本还用到 pymunk 或 librosa。在 `工程/数据` 准备 NPZ 数据，在 `工程/素材` 准备字体、外部资源、`song.lrc` 与 `song.mp3`。
- 从 `工程` 运行 `python 源码冻结-v9/render.py 成片段-v9 1920 1080 24`。末尾的数字是每帧的采样数。默认每 120 帧一段，环境变量 `PARTS` 可指定所需分段的首帧编号。
- 55 段就绪后可运行 `bash 工具/合成.sh 成片段-v9 ../宇宙之大MV-1080p.mp4`。输出路径相对于分段目录。

### 如果当时

采用成片第五版。[hero.py](10-如果当时MV/工程/film2_成片第五版源码/hero.py) 负责约 89 至 117 秒的长镜头。其余主要镜头按段分布在 `film3_*.py` 中。

- 将 `工程/film2_成片第五版源码` 下的文件复制到独立工作目录的 `src`。在同级 `data` 准备字体、`song.lrc`、`chars.json`、人物与预计算数据。把环境变量 `RUGUO_HOME` 设为工作目录的绝对路径。
- 使用 Python、ModernGL、NumPy、SciPy 和 Pillow。在工作目录运行 `python src/lapjob.py 1920 1080 24 48 v5 4`。成片顺序为 `a、b、c、n、d、e、f、h`，其中 `n` 由 `hero.py` 渲染。
- [assemble5.sh](10-如果当时MV/工程/工具/第四轮/assemble5.sh) 记录了当时替换的帧位，依赖旧版底片和补渲片段。局部修改可参考 [part.py](10-如果当时MV/工程/工具/第三版/part.py)。

### 出雨林记

[shots.py](4-出雨林记MV/工程/src/shots.py) 控制雨势、方向和切点，`fix_a.py` 至 `fix_e.py` 保存不同段落的镜头细节。

- 使用 Python、NumPy、ModernGL 和 Pillow。几何预处理使用 fontTools 和 mapbox-earcut。Linux 渲染需要 EGL。
- 将字体、`lines.json` 和 `song.npz` 放在 `工程/数据` 中，将 `human.npz`、`glyphs.npz`、`props.npz` 放在 `工程/src` 中。
- 在 `工程` 运行 `python src/render.py 0 6586 1920x1080 picture.mp4`。结束帧不计入输出。将音轨放在 `素材/audio.wav`，运行 `bash 合成.sh picture.mp4`。

### 有桃花与前程似锦

两支作品都通过浏览器逐帧绘制。各自的 `工程/index.html` 列出了脚本加载顺序，`工程/cues.json` 记录分镜、卡点和转场。

- 准备 `工程/fonts` 内的字体、`工程/audio.wav` 和本地分析生成的 `工程/song.json`。后者包含节拍、强度曲线和带时间的逐字信息。公开版从 `lines[].chars[].c` 读取字幕文字，保留各句的原始断行位置。数据结构可参考 [listen.py](6-前程似锦MV/tools/mv-director/scripts/listen.py)。
- **有桃花** 使用 Canvas。安装 Node.js、Playwright 和 Chrome，在作品目录运行 `node tools/render-local.cjs --out 有桃花MV-人物重绘-1080p60.mp4 --workers 5`。
- **前程似锦** 使用 Canvas 和 WebGL。安装 Python、Playwright、Chromium、Pillow、NumPy 和 Matplotlib，在作品目录用 PowerShell 运行 `./渲染全片.ps1`。单独调用渲染器可运行 `python -X utf8 tools/mv-director/scripts/render.py 工程 video --workers 5`。

## 致谢

《有桃花》和《前程似锦》的浏览器运行时与部分工具基于亚里（Yari-tuber）的 [mv-director](https://github.com/Yari-tuber/mv-director)。项目内保留了这部分代码的 MIT 许可原文，见[《有桃花》许可](5-有桃花MV/tools/mv-director/LICENSE)和[《前程似锦》许可](6-前程似锦MV/tools/mv-director/LICENSE)。
