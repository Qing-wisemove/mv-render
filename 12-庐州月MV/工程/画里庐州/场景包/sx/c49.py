"""F0000–F0279. The same pavilion, looking back out to the river."""
IS_EXIT=True

import os
SET=os.path.dirname(os.path.abspath(__file__))
scene_path=os.path.join(SET,"s01h.py")
with open(scene_path,encoding="utf-8") as script:
    exec(compile(script.read(),scene_path,"exec"))
