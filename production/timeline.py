"""Master timeline shared by the renderer and the audio mixer.

Every beat is derived from the narration timing in narration.json, so picture,
subtitles, sound effects and music all stay locked to the voice-over.
"""
import json
import os
import sys

BUILD = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "/tmp/claude-0/build"
NAR = json.load(open(os.path.join(BUILD, "narration.json")))
LINES = NAR["lines"]
END = 90.0


def Ls(i):
    return LINES[i]["start"]


def Le(i):
    return LINES[i]["start"] + LINES[i]["dur"]


SCENE_LEAD = {1: 0.6, 2: 0.5, 3: 0.3, 4: 0.3, 5: 0.5, 6: 0.4, 7: 0.3, 8: 0.3}
SC = {}
for _l in LINES:
    if _l["scene"] not in SC:
        SC[_l["scene"]] = _l["start"] - SCENE_LEAD[_l["scene"]]
SC[1] = 0.0
SC[9] = END

TB = SC[2] + 5.2  # blackout moment in the apartment (TV dies)
T = dict(
    tv_insert=TB - 0.7, tv_end=TB + 1.0,
    walk_end=SC[3] + 3.4, pov_end=Ls(8) - 0.3,
    fridge_end=Ls(10) - 0.1, hall_end=Ls(10) + 1.6, panel_end=Le(10) + 0.2, react_end=Ls(11) + 3.0,
    map_in=SC[5] + 1.6, nyc=Ls(14) - 0.6,
    night_window_end=Ls(16) + 0.1, phone_end=Ls(18) + 0.2,
    knock1=Ls(19) + 0.95, knock2=Ls(19) + 1.35, knock3=Ls(19) + 1.75,
    door_open=Ls(20) + 0.2, boy_close=Ls(20) + 2.9,
    raise_end=Ls(22) - 0.35, msg_end=Ls(23) + 0.15, black=Ls(25) - 0.2,
)
