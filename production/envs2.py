"""New environments for Part 2. Everything else is reused from envs.py."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from lib import *


# ---------------------------------------------------------------- stairs (shared geometry with Part 1)
STEP_N = 13


def step_ys():
    return [1920 - (1920 - 1000) * (1 - 0.86 ** k) / (1 - 0.86 ** STEP_N) for k in range(STEP_N + 1)]


def step_x(y):
    f = (1920 - y) / 920
    return 80 + (300 - 80) * f, 1000 + (780 - 1000) * f, f


def build_stairs_up():
    """From a landing looking up the flight the hero comes down (risers face us)."""
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    P_ = lambda pts: [(x * ss, y * ss) for x, y in pts]
    d.polygon(P_([(0, 0), (W, 0), (780, 520), (300, 520)]), fill=(64, 66, 74))
    d.polygon(P_([(0, 0), (300, 520), (300, 1000), (0, H)]), fill=(112, 114, 122))
    d.polygon(P_([(W, 0), (780, 520), (780, 1000), (W, H)]), fill=(92, 94, 102))
    d.rectangle(P_([(300, 520), (780, 1000)]), fill=(120, 122, 128))
    d.rectangle(P_([(420, 600), (660, 1000)]), fill=(70, 72, 80))      # steel door on the upper landing
    d.rectangle(P_([(430, 610), (650, 1000)]), fill=(84, 86, 94))
    d.rectangle(P_([(450, 780), (630, 800)]), fill=(60, 62, 68))
    ys = step_ys()
    for k in range(STEP_N):
        y0, y1 = ys[k], ys[k + 1]
        xl0, xr0, f = step_x(y0)
        xl1, xr1, _ = step_x(y1)
        shade = 1 - 0.4 * f
        riser = tuple(int(c * shade) for c in (138, 138, 146))
        tread = tuple(int(c * shade) for c in (82, 82, 90))
        mid = y0 + (y1 - y0) * 0.3
        d.polygon(P_([(xl0, y0), (xr0, y0), (xr1, mid), (xl1, mid)]), fill=riser)
        d.polygon(P_([(xl1, mid), (xr1, mid), (xr1, y1), (xl1, y1)]), fill=tread)
        d.line(P_([(xl1, mid), (xr1, mid)]), fill=(196, 170, 60), width=max(2, int(4 * ss * (1 - 0.6 * f))))
    d.line(P_([(980, 1500), (760, 900)]), fill=(150, 40, 36), width=16 * ss)
    d.polygon(P_([(0, 1240), (300, 760), (300, 790), (0, 1300)]), fill=(150, 90, 40))
    d.rectangle(P_([(520, 540), (600, 566)]), fill=(220, 220, 210))
    img = img.resize((W, H), Image.LANCZOS)
    img = tint(img, (0.42, 0.43, 0.52))
    return img


def build_footprints(stairs_img):
    """Part 1 stairwell (looking down) + wet footprints leading downward."""
    lit = stairs_img.copy()
    ov = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ys = step_ys()
    for k in range(STEP_N - 1):
        y0, y1 = ys[k], ys[k + 1]
        xl, xr, f = step_x(y0)
        side = -1 if k % 2 == 0 else 1
        cx = (xl + xr) / 2 + side * (xr - xl) * 0.12
        cy = y0 + (y1 - y0) * 0.3
        sw, sh = 80 * (1 - 0.55 * f), 36 * (1 - 0.55 * f)
        d.ellipse([(cx - sw) * 2, (cy - sh) * 2, (cx + sw * 0.3) * 2, (cy + sh) * 2], fill=(30, 40, 56, 235))
        d.ellipse([(cx + sw * 0.45) * 2, (cy - sh * 0.8) * 2, (cx + sw) * 2, (cy + sh * 0.8) * 2], fill=(30, 40, 56, 235))
        d.ellipse([(cx - sw * 0.6) * 2, (cy - sh * 0.5) * 2, (cx - sw * 0.2) * 2, (cy - sh * 0.1) * 2],
                  fill=(190, 215, 240, 200))
    lit.alpha_composite(ov.resize((W, H), Image.LANCZOS))
    dark = tint(lit, (0.35, 0.36, 0.45))
    return dict(lit=lit, dark=dark)


# ---------------------------------------------------------------- stair door on the 41st-floor corridor

def build_stairdoor_bg():
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, W, 1560)), fill=(118, 106, 90))
    for x in range(0, W, 70):
        d.rectangle(s((x, 0, x + 34, 1540)), fill=(112, 100, 86))
    d.rectangle(s((0, 1540, W, 1570)), fill=(84, 66, 52))
    d.rectangle(s((0, 1570, W, H)), fill=(84, 40, 38))
    d.rectangle(s((300, 470, 780, 1560)), fill=(150, 150, 156))     # frame
    d.rectangle(s((330, 500, 750, 1560)), fill=(6, 6, 8))          # opening (door drawn per frame)
    img = img.resize((W, H), Image.LANCZOS)
    return tint(img, (0.24, 0.26, 0.38))


# ---------------------------------------------------------------- LOBBY (first floor)

LW, LH = 1300, 2310
SEC_WIN = (110, 640, 330, 1100)       # security office window
SEC_DOOR = (350, 600, 480, 1360)      # security office glass door
GEN = (740, 1150, 930, 1390)          # generator box
BEACON = (835, 1120)
EXHAUST = (905, 1150)
EXIT_SIGN = (1020, 470)
PIPE_BURST = (640, 300)
WATER_TOP = 1380


def build_lobby():
    ss = 2
    img = Image.new("RGBA", (LW * ss, LH * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, LW, 380)), fill=(54, 54, 60))
    d.rectangle(s((0, 290, LW, 318)), fill=(90, 92, 100))               # water pipe along the ceiling
    d.rectangle(s((PIPE_BURST[0] - 22, 282, PIPE_BURST[0] + 22, 326)), fill=(70, 72, 80))
    d.rectangle(s((0, 380, LW, WATER_TOP)), fill=(132, 122, 108))
    for x in range(0, LW, 160):
        d.line(s((x, 380, x, WATER_TOP)), fill=(120, 110, 98), width=3 * ss)
    # security office
    d.rectangle(s((80, 520, 500, WATER_TOP)), fill=(98, 90, 82))
    d.rectangle(s((SEC_WIN[0] - 10, SEC_WIN[1] - 10, SEC_WIN[2] + 10, SEC_WIN[3] + 10)), fill=(160, 160, 166))
    d.rectangle(s(SEC_WIN), fill=(0, 0, 0, 0))
    d.rectangle(s((SEC_DOOR[0] - 10, SEC_DOOR[1] - 10, SEC_DOOR[2] + 10, SEC_DOOR[3])), fill=(160, 160, 166))
    d.rectangle(s(SEC_DOOR), fill=(0, 0, 0, 0))
    # mailboxes
    d.rectangle(s((560, 700, 720, 1080)), fill=(150, 130, 90))
    for r in range(8):
        for c in range(4):
            d.rectangle(s((568 + c * 38, 708 + r * 46, 600 + c * 38, 746 + r * 46)), fill=(120, 100, 66))
    # glass entrance doors on the right (dark street outside)
    d.rectangle(s((940, 560, 1270, WATER_TOP)), fill=(150, 150, 156))
    d.rectangle(s((956, 576, 1100, WATER_TOP)), fill=(16, 22, 38))
    d.rectangle(s((1110, 576, 1254, WATER_TOP)), fill=(16, 22, 38))
    d.line(s((1000, 640, 1060, 580)), fill=(60, 70, 90), width=4 * ss)
    # floor (marble tiles)
    d.rectangle(s((0, WATER_TOP, LW, LH)), fill=(146, 138, 126))
    y, gap = WATER_TOP, 30
    while y < LH:
        d.line(s((0, y, LW, y)), fill=(126, 118, 108), width=2 * ss)
        y += gap
        gap *= 1.2
    for i in range(-6, 20):
        x = i * 110
        d.line(s((x, WATER_TOP, (x - 650) * 2.2 + 650, LH)), fill=(126, 118, 108), width=2 * ss)
    # stairwell door frame in the left foreground
    d.rectangle(s((0, 0, 70, LH)), fill=(60, 62, 70))
    img = img.resize((LW, LH), Image.LANCZOS)
    img = tint(img, (0.36, 0.36, 0.44))
    return img


def build_office_interior(w, h):
    img = vgrad(w, h, [(0, (20, 22, 28)), (1, (12, 12, 16))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle([0, h * 0.62, w, h], fill=(26, 24, 26))                 # desk
    d.rectangle([w * 0.1, h * 0.45, w * 0.35, h * 0.62], fill=(30, 34, 40))  # dead CCTV monitor
    d.rectangle([w * 0.13, h * 0.47, w * 0.32, h * 0.6], fill=(8, 10, 12))
    d.rectangle([w * 0.65, h * 0.2, w * 0.9, h * 0.5], fill=(22, 22, 26))   # key cabinet
    return img


def draw_generator(d, x0, y0, x1, y1, shake=0.0):
    w, h = x1 - x0, y1 - y0
    x0 += shake
    x1 += shake
    d.rounded_rectangle([x0, y0 + h * 0.1, x1, y1 - h * 0.12], radius=int(w * 0.06), fill=(196, 150, 36))
    d.rounded_rectangle([x0 + w * 0.12, y0 + h * 0.25, x1 - w * 0.12, y1 - h * 0.25], radius=int(w * 0.04),
                        fill=(40, 40, 44))
    for k in range(4):
        d.line([x0 + w * 0.2, y0 + h * (0.33 + k * 0.08), x1 - w * 0.3, y0 + h * (0.33 + k * 0.08)],
               fill=(70, 70, 76), width=max(2, int(w * 0.02)))
    d.rectangle([x1 - w * 0.28, y0 + h * 0.32, x1 - w * 0.16, y0 + h * 0.5], fill=(150, 40, 30))
    d.rectangle([x1 - w * 0.12, y0 - h * 0.05, x1 - w * 0.04, y0 + h * 0.22], fill=(80, 80, 86))    # exhaust
    for cx in (x0 + w * 0.18, x1 - w * 0.18):
        d.ellipse([cx - w * 0.1, y1 - h * 0.22, cx + w * 0.1, y1], fill=(24, 24, 26))
    d.rectangle([x0 + w * 0.42, y0 - h * 0.02, x0 + w * 0.58, y0 + h * 0.1], fill=(60, 60, 64))  # beacon base
