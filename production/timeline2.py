"""Part 2 master timeline (derived from build2/narration.json)."""
import json
import os
import sys

BUILD2 = next((a for a in sys.argv[1:] if not a.startswith("-") and "build2" in a), "/tmp/claude-0/build2")
NAR = json.load(open(os.path.join(BUILD2, "narration.json")))
LINES = NAR["lines"]
END = 85.0


def Ls(i):
    return LINES[i]["start"]


def Le(i):
    return LINES[i]["start"] + LINES[i]["dur"]


LEAD = {1: 0.5, 2: 0.4, 3: 0.4, 4: 0.4, 5: 0.5, 6: 0.4, 7: 0.4}
SC = {}
for l in LINES:
    SC.setdefault(l["scene"], l["start"] - LEAD[l["scene"]])
SC[1] = 0.0
SC[8] = END

T = dict(
    msg_end=2.0, face_end=4.0,
    bang=Le(5) + 0.45, grab=Ls(6) + 0.75,
    door_end=Ls(8) + 1.4, look_down_end=Ls(9) + 0.2, descend_end=Ls(10) + 0.1, floors_end=Ls(11) - 0.1,
    smoke_end=Ls(13) - 0.1, lobby_end=Ls(14) - 0.15,
    help_end=Ls(16) + 0.9, office_end=Ls(18) + 0.6, water_end=Ls(19) - 0.1,
    phone_end=Ls(22) - 0.2, exit_end=Ls(23) - 0.1,
    vibrate_end=Ls(25) - 0.3, freeze_end=Ls(25) + 2.4, gen_end=Le(25) + 0.1,
    light_on=Le(25) + 1.3, black=Le(25) + 4.6,
)

