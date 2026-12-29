# 玫瑰花的葬礼 · 花枝

成片采用第八稿，1920 × 1080，48 fps。故事里的两段时间隔着一层水面。现在，手里只剩一根枯枝。过去，湖里的温室还亮着灯。

## 从镜头读起

| 画面 | 代码 |
| --- | --- |
| 湖面花瓣聚成小提琴，弓落下时花瓣散开 | [开场](工程/花枝/overture.py) · [琴身与花朵](工程/花枝/violin.py) |
| 手握住枯枝，双手合拢托起一朵花 | [手掌曲面](工程/花枝/palm.py) · [第八稿的动作](工程/花枝/eighth.py) |
| 守灯、放灯，手伸向水中倒影 | [长镜头](工程/花枝/funeral.py) · [温室](工程/花枝/house.py) · [湖面着色器](工程/花枝/water.glsl) |
| 花瓣的卷曲、受光和遮挡 | [顶点着色器](工程/花枝/petal.vert) · [片元着色器](工程/花枝/petal.frag) · [碰撞处理](工程/花枝/contact.cpp) |

[reel.py](工程/花枝/reel.py) 的 `scene(t)` 以秒为单位调度全片。[trials.py](工程/花枝/trials.py) 把它注册为 `film`。[camera.py](工程/花枝/camera.py) 负责相机、反射、采样和后期处理。

## 本地输入

仓库只提供渲染源码、分段表和工具。演奏工程、音符表、音视频、歌词、字体和预计算数据均不随源码发布。要渲染，需要自行提供相应输入。

- 画面依赖 `band.npz`、`glyph.npz`、`cues.npz`、`hold.npz` 等预计算数据。使用镜头平滑缓存时还需 `cam.npz`。这些文件与场景脚本放在同一目录。
- 公开版将原先内嵌的演奏表移到本地文件接口。[local_motion.py](工程/花枝/local_motion.py) 在场景脚本旁读取同名的 `.motion.json` 文件。`overture`、`prelude` 使用 `events` 和 `fingers`，前者为时间与动作编号组成的二列数组，后者按编号给出手指、琴弦和位置参数。`staff`、`staff_first` 使用 `heights` 表示画面中标记的相对高度。
- 最后合成使用本地的 `工程/素材/song.mp3`、`song.lrc` 和可调字重的 `serif.ttf`。这一步与无声画面渲染分开执行。

## 渲染和合成

画面入口保留原工程的 Colab 路径约定。需要支持 EGL 和 OpenGL 4.3 的 GPU、Python、NumPy、Pillow、ModernGL、g++ 和 FFmpeg。把 `工程/花枝` 的内容与绘制所需的输入放在 `/content/mv27/h/`，将 [trial_huazhi.py](工程/工具/trial_huazhi.py) 放在 `/content/mv27/`，并按运行环境准备 `/content/mv27/nvidia.json`。首次运行会将 `contact.cpp` 编译成 `contact.so`。

在 `/content/mv27/` 运行下列命令可查看静帧和一小段无声画面。参数中的时间单位为秒。

```bash
python trial_huazhi.py film sheet stills 960x540 8,68,150 3
python trial_huazhi.py film clip sample 1920x1080 68,69 6
```

[pieces.json](工程/工具/pieces.json) 保存第八稿的 55 个分段。每项的两个整数表示起始帧和结束帧，结束帧不计入该段。把帧号除以 48 即可得到渲染时间。以首帧编号命名片段，例如 `s00000.mp4`。合成脚本按分段表依次读取 HEVC 片段，核对无声画面共 12,432 帧。

将分段放入本地 `工程/花枝分段-第八稿-1080p/`，在本作品目录执行下列命令。需要 FFmpeg 和 ffprobe。请为成片指定新文件名。

```bash
python 工程/工具/captions_huazhi.py 工程/out/captions 259
python 工程/工具/join4.py 花枝-1080p.mp4 1920 1080 15
```

[字幕脚本](工程/工具/captions_huazhi.py) 按本地逐行时间生成字图和滤镜配置。[合成脚本](工程/工具/join4.py) 依次拼接画面、叠加字幕、封装音轨。
