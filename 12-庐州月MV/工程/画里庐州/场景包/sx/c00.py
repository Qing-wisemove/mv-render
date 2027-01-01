"""F0000–F0477. Lotus lights, the score of An Xiang and the hanging scroll."""
IS_EXIT=False

import os
SET=os.path.dirname(os.path.abspath(__file__))
scene_path=os.path.join(SET,"s01h.py")
with open(scene_path,encoding="utf-8") as script:
    exec(compile(script.read(),scene_path,"exec"))
