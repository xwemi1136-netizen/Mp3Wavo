"""Part 3 master timeline (derived from build3/narration.json)."""
import json
import os
import sys

BUILD3 = next((a for a in sys.argv[1:] if not a.startswith("-") and "build3" in a), "/tmp/claude-0/build3")
LINES = json.load(open(os.path.join(BUILD3, "narration.json")))["lines"]
END = 89.5


def Ls(i):
    return LINES[i]["start"]


def Le(i):
    return LINES[i]["start"] + LINES[i]["dur"]


LEAD = {1: 0.5, 2: 0.4, 3: 0.4, 4: 0.4, 5: 0.6, 6: 0.5}
SC = {}
for _l in LINES:
    SC.setdefault(_l["scene"], _l["start"] - LEAD[_l["scene"]])
SC[1] = 0.0
SC[7] = END

T = dict(
    flicker=Ls(2) - 0.1, react=Le(2) - 0.6,
    door_end=Ls(5) - 0.25, worker_end=Ls(7) - 0.3,
    point_end=Ls(9) - 0.1, basement_end=Ls(11) - 0.2, cable_end=Ls(12) - 0.1,
    sister_end=Ls(14) - 0.1, route_end=Ls(15) - 0.2, corridor_end=Ls(16) - 0.1, gen_stop=Ls(16) + 1.2,
    dark=Ls(17) - 0.2,
    torch_on=SC[5] + 0.9, torch_end=Ls(19) - 0.1, msg_end=Ls(21) - 0.1, look_up_end=Ls(23) - 0.1,
    shaft_end=Ls(26) - 0.2, whisper_end=Le(26) + 0.2,
    knock1=Le(26) + 2.4, knock2=Le(26) + 2.85, knock3=Le(26) + 3.3, black=Le(26) + 4.9,
)
