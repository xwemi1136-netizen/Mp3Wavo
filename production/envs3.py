"""New environments for Part 3. Everything else is reused from envs.py / envs2.py."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from lib import *


def build_basement():
    """Basement plant room seen from the bottom of the stairs: pipes, pump, cables, rising water."""
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, W, H)), fill=(84, 86, 90))
    for y in range(0, H, 90):                                   # concrete block wall
        off = 0 if (y // 90) % 2 == 0 else 60
        for x in range(-60 + off, W, 120):
            d.rectangle(s((x + 3, y + 3, x + 117, y + 87)), fill=(92, 94, 98))
    d.rectangle(s((0, 0, W, 210)), fill=(56, 58, 62))              # ceiling slab
    for k, y in enumerate((260, 330, 400)):                         # pipes along the wall
        d.rectangle(s((0, y, W, y + 34)), fill=(110 + k * 10, 96, 70))
        for x in range(60, W, 260):
            d.rectangle(s((x, y - 8, x + 18, y + 42)), fill=(70, 70, 74))
    d.rectangle(s((760, 400, 794, 1500)), fill=(120, 106, 80))      # vertical riser (burst)
    d.polygon(s((790, 700, 830, 680, 836, 740, 792, 760)), fill=(60, 50, 40))
    # pump + electrical panel
    d.rounded_rectangle(s((180, 1040, 480, 1300)), radius=30 * ss, fill=(40, 90, 120))
    d.ellipse(s((230, 1080, 380, 1230)), fill=(30, 70, 96))
    d.rectangle(s((470, 1150, 640, 1190)), fill=(40, 90, 120))
    d.rectangle(s((880, 560, 1040, 900)), fill=(150, 150, 150))
    d.rectangle(s((892, 572, 1028, 888)), fill=(128, 128, 130))
    d.polygon(s((960, 640, 930, 720, 965, 720, 940, 800, 1000, 700, 965, 700, 990, 640)), fill=(230, 190, 30))
    # orange extension cables hanging down from the stairs into the room
    d.line(s((0, 520, 120, 600, 220, 900, 300, 1080)), fill=(220, 110, 30), width=14 * ss)
    d.line(s((0, 560, 90, 700, 140, 1000, 160, 1320)), fill=(200, 96, 26), width=12 * ss)
    # bottom steps on the left
    for k in range(6):
        y = 1300 + k * 90
        d.rectangle(s((0, y, 360 - k * 40, y + 90)), fill=(110 - k * 6, 110 - k * 6, 116 - k * 6))
        d.rectangle(s((0, y, 360 - k * 40, y + 8)), fill=(196, 170, 60))
    img = img.resize((W, H), Image.LANCZOS)
    return tint(img, (0.42, 0.43, 0.52))


def build_roof_door():
    """Top landing of the stairwell: the rooftop access door."""
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, W, H)), fill=(96, 98, 106))
    d.polygon(s((0, 0, W, 0, 860, 300, 220, 300)), fill=(62, 64, 72))
    d.rectangle(s((0, 1500, W, H)), fill=(70, 70, 76))
    for k in range(4):                                             # last steps up to the landing
        y = 1500 + k * 105
        d.rectangle(s((0, y, W, y + 10)), fill=(196, 170, 60))
    d.rectangle(s((280, 420, 800, 1500)), fill=(150, 150, 156))      # frame
    d.rectangle(s((310, 450, 770, 1500)), fill=(78, 82, 92))        # steel door
    d.rectangle(s((330, 470, 750, 1480)), outline=(60, 64, 74), width=6 * ss)
    d.rectangle(s((450, 560, 630, 760)), fill=(10, 10, 14))         # small wired-glass window (black)
    for k in range(1, 4):
        d.line(s((450 + k * 45, 560, 450 + k * 45, 760)), fill=(50, 50, 56), width=2 * ss)
        d.line(s((450, 560 + k * 50, 630, 560 + k * 50)), fill=(50, 50, 56), width=2 * ss)
    d.rectangle(s((340, 1000, 740, 1040)), fill=(120, 30, 26))      # push bar
    d.rectangle(s((640, 900, 740, 960)), fill=(150, 150, 156))      # alarm box
    d.rectangle(s((340, 1120, 740, 1300)), fill=(220, 200, 60))      # warning placard (text added in edit)
    img = img.resize((W, H), Image.LANCZOS)
    img = tint(img, (0.32, 0.33, 0.42))
    dd = ImageDraw.Draw(img)
    dd.text((540, 1170), "ROOF ACCESS", font=font(ANTON, 64), fill=(40, 34, 10), anchor="mm")
    dd.text((540, 1250), "ALARM WILL SOUND", font=font(BEBAS, 46), fill=(90, 20, 14), anchor="mm")
    dd.text((540, 360), "R", font=font(ANTON, 120), fill=(140, 140, 140), anchor="mm")
    return img
