"""Read visual cues supplied with the local production assets."""
import json
from pathlib import Path

import numpy as np


def _load(module_file):
    path = Path(module_file).with_suffix(".motion.json")
    if not path.is_file():
        raise FileNotFoundError(f"缺少本地动作数据 {path.name}，见《花枝》目录的 README.md")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_motion(module_file):
    data = _load(module_file)
    events = np.asarray(data["events"], dtype=float)
    fingers = {int(key): tuple(value) for key, value in data["fingers"].items()}
    if events.ndim != 2 or events.shape[1] != 2 or not len(events):
        raise ValueError("events 需要非空的二列数组")
    if not np.isfinite(events).all() or np.any(np.diff(events[:, 0]) < 0):
        raise ValueError("事件必须是有限数值，按时间升序排列")
    if any(len(fingers.get(int(key), ())) != 3 for key in events[:, 1]):
        raise ValueError("每个动作编号都需要三个指法参数")
    return events, fingers


def read_heights(module_file):
    heights = np.asarray(_load(module_file)["heights"], dtype=float)
    if heights.shape != (6,) or not np.isfinite(heights).all():
        raise ValueError("heights 需要六个有限数值")
    return heights
