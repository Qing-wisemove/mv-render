"""Check the encoded character-redraw release and build final-video contact sheets."""
from pathlib import Path
import contextlib
import hashlib
import json
import math
import os
import re
import runpy
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
ROOT = PROJECT / '工程'
VIDEO = PROJECT / '有桃花MV-人物重绘-1080p60.mp4'
BASE = PROJECT / '有桃花MV-1080p60.mp4'
QA = ROOT / 'out' / 'character_release_check'
OD = QA / 'out'
FRAMES = QA / 'frames'
for p in [OD, FRAMES]:
    p.mkdir(parents=True, exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(QA / 'mplconfig')

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding='utf-8').stdout

info = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(VIDEO)]))
v = next(s for s in info['streams'] if s['codec_type'] == 'video')
a = next(s for s in info['streams'] if s['codec_type'] == 'audio')
assert (v['width'], v['height'], v['r_frame_rate']) == (1920, 1080, '60/1')
assert int(v['nb_frames']) == 14548
assert abs(float(v['duration']) - float(a['duration'])) < .05
manifest = json.loads((ROOT / 'out' / f'{VIDEO.stem}.render.json').read_text(encoding='utf-8'))
for rel, expected in manifest['sources'].items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected, f'Source changed: {rel}'
assert len(json.loads(Path(manifest['textlog']).read_text(encoding='utf-8'))['frames']) == 14548

def audio_hash(file):
    return run(['ffmpeg', '-v', 'error', '-i', str(file), '-map', '0:a:0', '-c:a', 'copy', '-f', 'hash', '-hash', 'sha256', '-']).strip()

same_audio = audio_hash(VIDEO) == audio_hash(BASE)
print(f'Encoded file: 14548 frames, 1920x1080/60, audio duration delta {abs(float(v["duration"]) - float(a["duration"])):.6f}s; original audio packets identical={same_audio}', flush=True)

# Isolate all check outputs and the new lyric log from the v1 review artifacts.
for name in ['song.json', 'cues.json']:
    shutil.copy2(ROOT / name, QA / name)
linked = OD / 'mv.mp4'
if linked.exists() and not linked.samefile(VIDEO):
    linked.unlink()
if not linked.exists():
    try:
        linked.hardlink_to(VIDEO)
    except OSError:
        shutil.copy2(VIDEO, linked)
shutil.copy2(Path(manifest['textlog']), OD / 'textlog.json')
check = PROJECT / 'tools' / 'mv-director' / 'scripts' / 'check.py'
sys.argv = [str(check), str(QA)]
print('Running original mv-director pixel/lyric check.', flush=True)
with (QA / 'check_console.txt').open('w', encoding='utf-8') as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
    runpy.run_path(str(check), run_name='__main__')
report = (OD / '审片.md').read_text(encoding='utf-8')
bar_rate = int(re.search(r'小节头命中率 \*\*(\d+)%', report).group(1))
big_good = len(re.findall(r'\| ✓ 炸了 \|', report))
big_bad = len(re.findall(r'\| ✗ 没炸起来 \|', report))
dead = re.findall(r'- ✗ (\d+\.\d+)–(\d+\.\d+)s', report)
lyric_rows = [line for line in report.splitlines() if line.startswith('| line')]
assert bar_rate >= 70, f'Bar hit rate regressed: {bar_rate}'
assert big_good == 26 and big_bad == 0, f'Big moments failed: {big_good}/{big_good + big_bad}'
assert len(lyric_rows) == 31 and not any('✗' in line for line in lyric_rows), 'Lyric coverage/timing failed'
release_report = report.replace('# 审片：mv.mp4', f'# 审片：{VIDEO.name}', 1)
release_report = release_report.replace('out/审片_运动曲线.png', '工程/out/character_release_check/out/审片_运动曲线.png').replace('out/stills/审片_大时刻.jpg', '工程/out/character_release_check/out/stills/审片_大时刻.jpg')
(PROJECT / '人物重绘版审片报告.md').write_text(release_report, encoding='utf-8')
print(f'Motion/lyrics: bars {bar_rate}%, big moments {big_good}/26, lyrics {len(lyric_rows)}/31; low-motion intervals {len(dead)}', flush=True)

print('Extracting encoded frames every 2.5 seconds.', flush=True)
run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', '-i', str(VIDEO), '-vf', "select='not(mod(n,150))',scale=480:270:flags=lanczos", '-fps_mode', 'vfr', '-q:v', '3', '-start_number', '0', str(FRAMES / 'frame_%03d.jpg')])
files = sorted(FRAMES.glob('frame_*.jpg'))
assert len(files) == math.ceil(14548 / 150), f'Contact frame count: {len(files)}'
items = [(f, i * 2.5) for i, f in enumerate(files)]
end = FRAMES / 'end.jpg'
run(['ffmpeg', '-y', '-v', 'error', '-ss', '242.2', '-i', str(VIDEO), '-frames:v', '1', '-vf', 'scale=480:270:flags=lanczos', str(end)])
items.append((end, 242.2))
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 19)
title_font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 24)
sheets = []
for first in range(0, len(items), 25):
    group = items[first:first + 25]
    w, h, gap, label, top = 480, 270, 6, 30, 42
    sheet = Image.new('RGB', (5 * (w + gap) - gap, top + math.ceil(len(group) / 5) * (h + label)), '#16161a')
    d = ImageDraw.Draw(sheet)
    d.text((10, 6), f'人物重绘成片 · {group[0][1]:.1f}–{group[-1][1]:.1f} 秒 · 每 2.5 秒抽帧', font=title_font, fill='#b9dfd5')
    for i, (file, t) in enumerate(group):
        x, y = i % 5 * (w + gap), top + i // 5 * (h + label)
        d.text((x + 8, y + 3), f'{t:.1f} s', font=font, fill='#f0d28c')
        with Image.open(file) as im:
            sheet.paste(im.convert('RGB'), (x, y + label))
    dest = QA / f'final_contact_{first // 25 + 1}.jpg'
    sheet.save(dest, quality=93)
    sheets.append(str(dest))
summary = {'video': str(VIDEO), 'frames': int(v['nb_frames']), 'fps': v['r_frame_rate'], 'duration': float(v['duration']),
    'audioDurationDelta': abs(float(v['duration']) - float(a['duration'])), 'audioPacketsMatchV1': same_audio,
    'sourceHashesMatch': True, 'barHitRatePercent': bar_rate, 'bigMomentsPassed': big_good, 'lyricLinesPassed': len(lyric_rows),
    'lowMotionIntervals': dead, 'contactFrames': len(items), 'contactSheets': sheets, 'probe': info}
(QA / 'release_validation.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Written {len(sheets)} contact sheets, {len(items)} encoded-frame samples, and release_validation.json', flush=True)
