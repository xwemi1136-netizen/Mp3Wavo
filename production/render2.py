"""Part 2 renderer: "What is happening on the first floor?"

Reuses Part 1's characters, environments, HUD, subtitle and phone systems
(imported from render.py) and adds only the new Part 2 shots.

Usage: python3 render2.py <build2_dir> [--preview t1,t2,...]
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BUILD2 = sys.argv[1]
_argv = sys.argv
sys.argv = [_argv[0], os.environ.get("PART1_BUILD", "/tmp/claude-0/build")]
import render as R  # noqa: E402  (builds the Part 1 environments once)
sys.argv = _argv

from envs import build_outer_hall  # noqa: E402
ENTRY = R.ENTRY
from envs2 import *  # noqa: E402
from lib import *  # noqa: E402

from timeline2 import END, LINES, SC, T, Le, Ls  # noqa: E402

print("building Part 2 environments...", flush=True)
STAIRS_UP = build_stairs_up()
FOOT = build_footprints(R.STAIRS)
SDOOR = build_stairdoor_bg()
LOBBY = build_lobby()
OFFICE = build_office_interior(SEC_DOOR[2] - SEC_DOOR[0] + 260, SEC_DOOR[3] - SEC_DOOR[1])
OUTER = build_outer_hall()
print("done.", flush=True)

L_DARK = (0.34, 0.37, 0.52)
L_LOBBY = (0.42, 0.42, 0.5)


def hero(pose, s, light=L_DARK, glow=None, rim=None):
    return person_sprite(HERO, pose, s, light=light, glow=glow, rim=rim)


def boy(pose, s, light=(0.45, 0.45, 0.55), glow=None, rim=None):
    return person_sprite(BOY, pose, s, light=light, glow=glow, rim=rim)


def sister(pose, s, light=(0.55, 0.55, 0.62), glow=None, rim=None):
    return person_sprite(SISTER, pose, s, light=light, glow=glow, rim=rim)


def beam(frame, x, y, ang, length, width, alpha=60, color=(255, 236, 190)):
    """Soft flashlight cone from (x,y) toward angle (radians, 0 = right, pi/2 = down)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ex, ey = x + math.cos(ang) * length, y + math.sin(ang) * length
    px, py = -math.sin(ang) * width / 2, math.cos(ang) * width / 2
    ImageDraw.Draw(lay).polygon([(x, y), (ex + px, ey + py), (ex - px, ey - py)], fill=color + (alpha,))
    frame.alpha_composite(lay.reduce(4).filter(ImageFilter.GaussianBlur(28 / 4)).resize((W, H), Image.BILINEAR))
    paste_glow(frame, ex, ey, width * 0.55, color, int(alpha * 1.2))


def emergency_flicker(t, seed=0):
    v = 0.8 + 0.2 * noise1(t * 9, seed)
    if (int(t * 7 + seed) % 23) == 0:
        v *= 0.35
    return v


def smoke(frame, t, origin, t0, density=1.0, to_screen=lambda x, y: (x, y, 1.0), spread=1.0):
    """Drifting smoke puffs rising from origin (world coords)."""
    n = int(46 * density)
    for i in range(n):
        life = 6.0
        age = (t - t0 + i * life / n) % life
        if t - t0 < age:
            continue
        ox, oy = origin
        x = ox + age * (26 + 10 * noise1(i * 3.1, 2)) * spread - age ** 1.6 * 14 * spread + noise1(t * 0.7 + i, 3) * 30
        y = oy - age * 70 + age ** 2 * 3
        sx, sy, s = to_screen(x, y)
        r = max(8, round((30 + age * 46) * s / 8) * 8)
        a = int(70 * (1 - age / life) * min(1, age * 2))
        if a > 2:
            paste_glow(frame, sx, sy, r, (120, 118, 116), a, 1.4)


# ====================================================================== SCENE 1

def shot_recap_message(t):
    f = R.boy_close(t, 0, 1.0, 235).reduce(4).filter(ImageFilter.GaussianBlur(18 / 4)).resize((W, H), Image.BILINEAR)
    f = tint(f, (0.45, 0.45, 0.5))
    scr = R.phone_screen(340, 280, "message", t, 5.0)
    tr = noise1(t * 8, 15) * 6
    R.draw_big_phone(f, W / 2 + tr, 1080, lerp(1.3, 1.38, prog(t, 0, T["msg_end"])), scr, ang=2 + noise1(t * 2, 16) * 1.5,
                     hand_col=tuple(int(c * 0.7) for c in BOY["skin"]), sleeve=BOY["top"])
    paste_glow(f, W / 2, 760, 500, (140, 190, 255), 60)
    return f


def shot_recap_face(t):
    lt = t - T["msg_end"]
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    f.alpha_composite(tint(ENTRY["bg"].reduce(4).filter(ImageFilter.GaussianBlur(16 / 4)).resize((W, H), Image.BILINEAR), (0.6, 0.6, 0.7)))
    back = ease(prog(lt, 0.7, 1.4))
    sz = 270
    pose = dict(view="front", turn=lerp(-0.45, -0.05, back), eye=(lerp(-1, 0.1, back), lerp(0, 0.8, back)),
                mouth="small_o" if lt < 1.2 else "worried", brows=1.0, brows_up=lerp(0.6, 0.2, back), eyes_wide=lerp(1, 0.4, back),
                blink=0.0 if lt < 1.3 else blink_amount(t, 3), breath=t * 4.0)
    spr = hero(pose, sz, light=(0.36, 0.38, 0.5), glow=(0, -7.0, 3.4, (255, 220, 160), 120),
               rim=("left", (255, 60, 40), 0.35 * (1 - back)))
    place(f, spr, W / 2 + 70, 930 + 8.25 * sz)
    return f


def shot_boy_hesitate(t):
    lt = t - T["face_end"]
    p = ease(prog(t, T["face_end"], SC[2]))
    lower = ease(prog(lt, 0.2, 1.4))
    f = R.boy_close(t, lt, 1.0 - lower, lerp(225, 250, p))
    return _boy_face_override(t, lt, f, p)


def _boy_face_override(t, lt, f, p):
    return f


def boy_talk(t, lt, sz, look_away):
    """Boy close-up with eye/mouth acting (hesitation, then talking)."""
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    bg = OUTER.resize((W, int(W * OUTER.height / OUTER.width))).filter(ImageFilter.GaussianBlur(10.0))
    f.alpha_composite(bg.crop((0, 0, W, min(H, bg.height))), (0, 0))
    talking = math.sin(t * 13) > 0.1 and look_away < 0.5
    pose = dict(view="front", eye=(lerp(0, -0.9, look_away), lerp(-1, 0.7, look_away)), turn=-0.25 * look_away,
                mouth="small_o" if talking else "worried", brows=1.0, blink=blink_amount(t, 9), breath=t * 4.0,
                flashlight="left", hands={"left": (-1.4, -3.9), "right": (1.3, -3.4)})
    spr = boy(pose, sz, light=(0.5, 0.48, 0.52), glow=(-1.4, -5.2, 3.6, (255, 220, 150), 130), rim=("right", (120, 150, 230), 0.5))
    fy = 830 + 7.15 * sz
    place(f, spr, W / 2 + noise1(t * 9, 14) * 3, fy)
    paste_glow(f, W / 2 - 1.4 * sz, fy - 4.9 * sz, 220, (255, 240, 200), 230)
    return f


def shot_boy_hesitate2(t):
    lt = t - T["face_end"]
    p = ease(prog(t, T["face_end"], SC[2]))
    away = ease(prog(lt, 0.3, 1.0)) * (1 - ease(prog(lt, 3.6, 4.4)))
    return boy_talk(t, lt, lerp(215, 245, p), away)


# ====================================================================== SCENE 2

def two_shot(t, turn_to_stairs=0.0, shake=0.0, cam_z=1.35):
    f = camera(R.HALL["bg"], 540 + shake * noise1(t * 40, 1) * 12, 1180 + shake * noise1(t * 40, 2) * 12, cam_z)
    paste_glow(f, 540, 300, 140, (255, 230, 170), int(120 * emergency_flicker(t, 2)))
    k = turn_to_stairs
    bpose = dict(view="front", turn=lerp(0.35, -0.8, k), eye=(lerp(0.8, -1, k), lerp(-0.9, 0, k)),
                 mouth=("small_o" if (math.sin(t * 13) > 0.1 and k < 0.1 and t < T["bang"]) else "worried") if k < 0.5 else "o",
                 brows=1.0, brows_up=0.6 * k, eyes_wide=k, blink=blink_amount(t, 9) if k < 0.1 else 0,
                 breath=t * 4.0, flashlight="left", hands={"left": (-1.3, -3.9)})
    hpose = dict(view="front", turn=lerp(-0.35, -0.8, k), eye=(lerp(-0.8, -1, k), lerp(0.8, 0, k)),
                 mouth="worried" if k < 0.5 else "o", brows=lerp(0.8, 1.0, k), brows_up=0.6 * k, eyes_wide=k,
                 blink=blink_amount(t, 4) if k < 0.1 else 0, breath=t * 3.2,
                 hands={"right": (1.4, -4.6)}, phone="right", phone_glow=True)
    place(f, boy(bpose, 104, glow=(-1.3, -5.0, 3.0, (255, 220, 150), 120)), 330, 1830)
    place(f, hero(hpose, 116, glow=(1.4, -5.2, 3.2, (120, 175, 255), 90), rim=("left", (255, 220, 150), 0.4)), 760, 1880)
    paste_glow(f, 330 - 1.3 * 104, 1830 - 4.8 * 104, 110, (255, 240, 200), 210)
    return f


def shot_talk(t):
    p = ease(prog(t, SC[2], T["bang"]))
    return two_shot(t, 0.0, 0.0, lerp(1.3, 1.42, p))


def shot_bang(t):
    lt = t - T["bang"]
    k = ease(prog(lt, 0.05, 0.35))
    sh = max(0.0, 1 - lt / 0.6)
    f = two_shot(t, k, sh * 2.5, 1.42 + 0.05 * k)
    if lt < 0.12:
        f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - lt / 0.12)))))
    return f


def shot_grab(t):
    lt = t - T["grab"]
    f = camera(ENTRY["bg"], 220, 900, 2.4)
    d = ImageDraw.Draw(f)
    # small shelf with a flashlight
    d.rectangle([140, 1100, 760, 1140], fill=(40, 30, 26))
    grab = ease(prog(lt, 0.3, 0.8))
    lift = ease(prog(lt, 0.8, 1.4))
    fx, fy = lerp(450, 520, lift), lerp(1060, 820, lift)
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(fl)
    dl.rounded_rectangle([fx - 150, fy - 34, fx + 150, fy + 34], radius=20, fill=(46, 48, 56))
    dl.rounded_rectangle([fx - 190, fy - 52, fx - 140, fy + 52], radius=14, fill=(60, 62, 70))
    f.alpha_composite(fl)
    # hand + yellow sleeve reaching in from the right
    hx, hy = lerp(W + 200, fx + 40, grab), lerp(1500, fy + 10, grab)
    hd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hd)
    dh.line([(hx + 60, hy + 40), (hx + 700, hy + 600)], fill=HERO["top"], width=260)
    dh.ellipse([hx - 110, hy - 90, hx + 130, hy + 120], fill=HERO["skin"])
    f.alpha_composite(tint(hd, (0.5, 0.54, 0.7)))
    f = tint(f, (0.9, 0.92, 1.0))
    on = lt > 1.15
    if on:
        k = clamp((lt - 1.15) / 0.15)
        beam(f, fx - 190, fy, math.pi + 0.15, 900, 520, int(70 * k))
        paste_glow(f, fx - 190, fy, 260, (255, 240, 200), int(240 * k))
    return f


# ====================================================================== SCENE 3

def shot_stairdoor(t):
    a = SC[3]
    lt = t - a
    f = SDOOR.copy()
    d = ImageDraw.Draw(f)
    op = ease(prog(lt, 0.6, 1.7))
    x0, y0, x1, y1 = 330, 500, 750, 1560
    if op > 0:
        f.alpha_composite(radial(W, H, 540, 900, 360, (255, 200, 140), int(40 * op), 1.6))
    dw = (x1 - x0) * (1 - op)
    if dw > 2:
        d.polygon([(x1 - dw, y0 - 40 * op), (x1, y0), (x1, y1), (x1 - dw, y1 + 40 * op)], fill=(66, 70, 80))
        if op < 0.5:
            d.rectangle([x1 - dw + 30, 1000, x1 - 30, 1030], fill=(40, 42, 48))
    # EXIT sign
    d.rounded_rectangle([450, 380, 630, 450], radius=8, fill=(40, 8, 8))
    d.text((540, 416), "EXIT", font=font(ANTON, 52), fill=(255, 70, 60), anchor="mm")
    f.alpha_composite(radial(W, H, 540, 415, 300, (255, 40, 30), 70, 1.5))
    # hero, back view, flashlight pointing into the stairwell
    walk = lt < 0.6 or lt > 2.0
    pose = dict(view="back", walk=t * 5 if walk else None, breath=t * 3.4, flashlight="right",
                hands={"right": (1.6, -6.0), "left": (lerp(-1.6, -2.4, prog(lt, 0.3, 0.8)), lerp(-3.6, -5.6, prog(lt, 0.3, 0.8)))})
    sc = lerp(118, 96, ease(prog(lt, 0, 2.9)))
    fy = lerp(2150, 1960, ease(prog(lt, 0, 2.9)))
    place(f, hero(pose, sc, light=(0.28, 0.3, 0.44), rim=("right", (255, 220, 160), 0.4)), 640, fy)
    beam(f, 640 + 1.6 * sc, fy - 6.4 * sc, -math.pi / 2 - 0.25, 600, 420, 55)
    # boy peeking at the left edge
    place(f, boy(dict(view="front", turn=0.6, eye=(1, 0), mouth="worried", brows=1.0, blink=blink_amount(t, 9),
                      breath=t * 4, flashlight="right", hands={"right": (1.2, -4)}), 88), 150, 1900)
    return f


def shot_look_down(t):
    a, b = T["door_end"], T["look_down_end"]
    p = ease(prog(t, a, b))
    f = camera(R.STAIRS, 540, lerp(900, 1050, p), lerp(1.05, 1.35, p))
    f = tint(f, (emergency_flicker(t, 4),) * 3)
    # faint orange light far below
    paste_glow(f, 390, lerp(1060, 1160, p), 180, (255, 140, 40), int(90 + 40 * noise1(t * 3, 5)))
    bx = 540 + 220 * math.sin(t * 0.9)
    beam(f, 900, 1950, math.atan2(1250 - 1950, bx - 900), 800, 360, 45)
    return f


def stairs_pos(k):
    """Feet position + scale for a figure standing on step index k (float) of STAIRS_UP."""
    ys = step_ys()
    k = clamp(k, 0, STEP_N - 0.01)
    i = int(k)
    y = lerp(ys[i], ys[i + 1], k - i)
    xl, xr, f = step_x(y)
    return (xl + xr) / 2, y, 1 - 0.78 * f


def shot_descend(t):
    a, b = T["look_down_end"], T["descend_end"]
    lt = t - a
    p = prog(t, a, b)
    f = STAIRS_UP.copy()
    f = tint(f, (emergency_flicker(t, 6),) * 3)
    # boy higher up, following
    bx, by, bs = stairs_pos(lerp(10.5, 7.5, p))
    place(f, boy(dict(view="front", walk=t * 5, mouth="worried", brows=1.0, eye=(0, 0.6), blink=blink_amount(t, 9),
                      breath=t * 4, flashlight="right", hands={"right": (1.2, -4.2)}), 112 * bs), bx - 230 * bs, by)
    paste_glow(f, bx - 230 * bs + 1.2 * 112 * bs, by - 4.8 * 112 * bs, 80 * bs, (255, 236, 190), 200)
    hx, hy, hs = stairs_pos(lerp(6.5, 1.0, p))
    pose = dict(view="front", walk=t * 5, mouth="flat", brows=0.7, eye=(0, 0.8), blink=blink_amount(t, 3),
                breath=t * 3.4, flashlight="right", hands={"right": (1.8, -4.6)}, phone=None)
    place(f, hero(pose, 120 * hs, light=(0.32, 0.34, 0.46), glow=(1.8, -5.0, 2.6, (255, 236, 190), 110)), hx + 40 * hs, hy)
    beam(f, hx + 40 * hs + 1.8 * 120 * hs, hy - 5.4 * 120 * hs, math.pi / 2 + 0.2, 500, 380, 45)
    f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 40)))
    return f


FLOOR_NUMS = ["38", "27", "15", "6"]


def floor_at(t):
    a, b = T["descend_end"], T["floors_end"]
    i = int(prog(t, a, b) * len(FLOOR_NUMS) * 0.999)
    return FLOOR_NUMS[min(i, len(FLOOR_NUMS) - 1)]


def shot_floors(t):
    a, b = T["descend_end"], T["floors_end"]
    seg = (b - a) / len(FLOOR_NUMS)
    i = min(len(FLOOR_NUMS) - 1, int((t - a) / seg))
    lt = (t - a) - i * seg
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(f)
    base = vgrad(W, H, [(0, (96, 98, 106)), (1, (70, 72, 80))]).convert("RGBA")
    bd = ImageDraw.Draw(base)
    bd.polygon([(0, 1150), (W, 1050), (W, 1110), (0, 1210)], fill=(150, 90, 40))
    bd.text((W / 2 + 40 * i - 60, 760), FLOOR_NUMS[i], font=font(ANTON, 520), fill=(210, 210, 204), anchor="mm")
    bd.rectangle([0, 1600, W, H], fill=(60, 60, 66))
    for k in range(5):
        bd.rectangle([0, 1620 + k * 60, W, 1630 + k * 60], fill=(196, 170, 60))
    dark = tint(base, (0.12, 0.13, 0.18))
    # flashlight beam sweeping across the painted floor number
    cx = lerp(-100, W + 100, lt / seg)
    cy = 820 + 80 * math.sin(lt * 3 + i)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 430, 0, 1) ** 1.4
    out = np.asarray(dark).astype(np.float32) + (np.asarray(base).astype(np.float32) - np.asarray(dark).astype(np.float32)) * m[..., None]
    f = Image.fromarray(out.astype(np.uint8), "RGBA")
    if lt < 0.08:
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 160)))
    return f


def shot_footprints(t):
    a, b = T["floors_end"], SC[4]
    p = ease(prog(t, a, b))
    lit, dark = FOOT["lit"], FOOT["dark"]
    cy = lerp(1700, 1080, p)
    cx = 540 + 60 * math.sin(t * 2.1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1 - np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.3) ** 2) / 420, 0, 1) ** 1.3
    out = np.asarray(dark).astype(np.float32) + (np.asarray(lit).astype(np.float32) - np.asarray(dark).astype(np.float32)) * m[..., None]
    f = Image.fromarray(out.astype(np.uint8), "RGBA")
    f = camera(f, 540, lerp(1150, 1000, p), lerp(1.1, 1.3, p))
    # a drip falling and rippling on a step
    dt = (t * 0.8) % 1.0
    d = ImageDraw.Draw(f)
    if dt < 0.6:
        d.ellipse([560, 600 + dt * 900, 572, 618 + dt * 900], fill=(170, 200, 230))
    else:
        r = (dt - 0.6) * 160
        d.ellipse([566 - r, 1150 - r * 0.3, 566 + r, 1150 + r * 0.3], outline=(170, 200, 230), width=3)
    paste_glow(f, 390, 600, 200, (255, 140, 40), int(70 + 30 * noise1(t * 3, 5)))
    return f


# ====================================================================== SCENE 4 + lobby helpers

def water_edge(t):
    return lerp(1700, 2120, ease(prog(t, SC[4] + 2.5, SC[7])))


def lobby_frame(t, cx, cy, zoom, smoke_k=1.0, office=True, sister_pose=None, shadow_k=0.0, inner_light=0.0,
                gen_level=1.0, shadow_sprite=None, office_x=0.42):
    base = camera(LOBBY, cx, cy, zoom)
    to = lambda x, y: world_to_screen((LW, LH), cx, cy, zoom, x, y)
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # security office interior behind the glass (window + door)
    ox0, oy0, _ = to(SEC_WIN[0], SEC_DOOR[1])
    ox1, oy1, s = to(SEC_DOOR[2], SEC_DOOR[3])
    if office and ox1 > 0 and ox0 < W:
        inter = OFFICE.copy()
        if inner_light > 0:
            inter.alpha_composite(radial(inter.width, inter.height, inter.width * 0.55, inter.height * 0.28,
                                         inter.height * 0.7, (190, 210, 255), int(200 * inner_light), 1.4))
        iw, ih = inter.size
        if shadow_k > 0:
            sh = shadow_sprite if shadow_sprite is not None else person_sprite(SHADOW, dict(view="back"), 46)
            spr = sh[0].copy()
            spr.putalpha(spr.split()[3].point(lambda v: int(v * shadow_k)))
            paste_rgba(inter, spr, iw * office_x - sh[1], ih * 0.98 - sh[2])
        if sister_pose is not None:
            sp = sister(sister_pose, 50, light=(0.72, 0.7, 0.76) if inner_light == 0 else (0.8, 0.8, 0.88),
                        glow=(0, -7.5, 3.4, (255, 236, 190), 150))
            place(inter, sp, iw * 0.66, ih * 1.02)
        tw, th = max(1, int(ox1 - ox0)), max(1, int(oy1 - oy0))
        inter = inter.resize((tw, th))
        paste_rgba(f, inter, ox0, oy0)
    f.alpha_composite(base)
    d = ImageDraw.Draw(f)
    # labels / signs (editing-layer text)
    sx, sy, _ = to((SEC_WIN[0] + SEC_DOOR[2]) / 2, 560)
    d.text((sx, sy), "SECURITY", font=font(BEBAS, int(52 * s)), fill=(190, 190, 190), anchor="mm")
    ex, ey, _ = to(*EXIT_SIGN)
    d.rounded_rectangle([ex - 110 * s, ey - 34 * s, ex + 110 * s, ey + 34 * s], radius=int(6 * s), fill=(10, 50, 20))
    d.text((ex, ey), "EXIT →", font=font(ANTON, int(46 * s)), fill=(60, 255, 120), anchor="mm")
    paste_glow(f, ex, ey, 220 * s, (40, 255, 100), 60)
    # burst pipe spray
    px, py, _ = to(*PIPE_BURST)
    for i in range(60):
        ph = (t * 1.6 + i * 0.137) % 1.0
        dx = (noise1(i * 1.7, 4) * 60 + 10) * ph
        x = px + dx * s
        y = py + (ph * 1080) * s
        d.line([(x, y), (x + 2 * s, y + 26 * s)], fill=(150, 180, 210), width=max(1, int(3 * s)))
    fx_, fy_, _ = to(PIPE_BURST[0] + 20, WATER_TOP + 10)
    paste_glow(f, fx_, fy_, 120 * s, (160, 190, 220), 90)
    # water on the floor
    edge = water_edge(t)
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wl)
    pts = []
    for k in range(0, 27):
        wx = k * 50
        wy = edge + 30 * math.sin(k * 0.9 + t * 0.6) + 20 * noise1(k * 0.5 + t * 0.3, 7)
        pts.append(to(wx, wy)[:2])
    top = [to(1300, WATER_TOP)[:2], to(0, WATER_TOP)[:2]]
    dw.polygon(pts + top, fill=(46, 70, 98, 190))
    for k in range(18):
        wy = WATER_TOP + 20 + (k * 47 + t * 25) % (edge - WATER_TOP)
        x0w = (k * 173) % 1100
        a1, b1, _ = to(x0w, wy)
        a2, b2, _ = to(x0w + 160, wy)
        dw.line([(a1, b1), (a2, b2)], fill=(170, 195, 220, 110), width=max(1, int(3 * s)))
    f.alpha_composite(wl)
    # beacon on the generator (amber, rotating) + reflection in water
    draw_generator(d, *[v for pair in (to(GEN[0], GEN[1])[:2], to(GEN[2], GEN[3])[:2]) for v in pair],
                   shake=noise1(t * 30, 9) * 2 * s * gen_level)
    bx, by, _ = to(*BEACON)
    ph = (t * 1.4) % 1.0
    amber = int(220 * (0.5 + 0.5 * math.cos(ph * 2 * math.pi)) * gen_level)
    paste_glow(f, bx, by, 60 * s, (255, 160, 30), amber)
    d.ellipse([bx - 14 * s, by - 18 * s, bx + 14 * s, by + 6 * s], fill=(255, 170, 40) if amber > 110 else (120, 70, 20))
    paste_glow(f, bx, by + 300 * s, 160 * s, (255, 160, 30), int(amber * 0.35))
    f.alpha_composite(Image.new("RGBA", (W, H), (255, 150, 40, int(amber * 0.06))))
    # smoke from the exhaust spreading into the lobby + ceiling haze
    if smoke_k > 0:
        smoke(f, t, EXHAUST, SC[4] - 6, density=smoke_k, to_screen=to, spread=-1.0)
    haze = vgrad(W, H, [(0, (110, 108, 106)), (0.5, (90, 90, 92)), (1, (60, 60, 64))]).convert("RGBA")
    haze.putalpha(int(70 * smoke_k))
    f.alpha_composite(haze)
    return f, to


def shot_smoke_landing(t):
    a, b = SC[4], T["smoke_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    f = tint(STAIRS_UP, (0.7 * emergency_flicker(t, 8),) * 3)
    hx, hy, hs = stairs_pos(0.5)
    cover = ease(prog(lt, 0.9, 1.5))
    pose = dict(view="front", mouth="worried", brows=1.0, eye=(lerp(0, -0.8, cover), 0.3), blink=blink_amount(t, 3),
                breath=t * 4, flashlight="right", hands={"right": (1.8, -4.6), "left": (lerp(-1.6, -0.3, cover), lerp(-3.6, -7.0, cover))},
                arms_front=cover > 0.5)
    sz = lerp(150, 170, p)
    place(f, hero(pose, sz, light=(0.34, 0.35, 0.46), glow=(1.8, -5.0, 2.6, (255, 236, 190), 110)), W / 2 + 70, 930 + 8.25 * sz)
    smoke(f, t, (900, 1500), a - 3, density=0.8, spread=-1.0)
    haze = Image.new("RGBA", (W, H), (110, 108, 106, int(60 + 30 * p)))
    f.alpha_composite(haze)
    return f


def shot_lobby_reveal(t):
    a, b = T["smoke_end"], T["lobby_end"]
    p = ease(prog(t, a, b))
    f, to = lobby_frame(t, lerp(420, 650, p), lerp(1450, 1250, p), lerp(1.6, 1.03, p))
    # hero in the stair doorway (back view, left foreground)
    hx, hy, s = to(250, 2120)
    pose = dict(view="back", breath=t * 3.6, flashlight="right", hands={"right": (1.8, -6.0)})
    place(f, hero(pose, 64 * s, light=(0.3, 0.3, 0.4), rim=("right", (255, 170, 60), 0.5)), hx, hy)
    beam(f, hx + 1.8 * 64 * s, hy - 6.4 * 64 * s, -0.15, 700 * s, 420 * s, 45)
    return f


def shot_realize(t):
    a, b = T["lobby_end"], SC[5]
    lt = t - a
    p = ease(prog(t, a, b))
    f, _ = lobby_frame(t, 700, 1150, 2.6, office=False)
    f = f.reduce(4).filter(ImageFilter.GaussianBlur(8 / 4)).resize((W, H), Image.BILINEAR)
    step = ease(prog(lt, 1.2, 2.0))
    sz = lerp(170, 160, step) + 14 * p
    amber = 0.5 + 0.5 * math.cos(((t * 1.4) % 1.0) * 2 * math.pi)
    pose = dict(view="front", mouth="worried", brows=1.0, eyes_wide=0.5, eye=(0.6, 0.2), turn=0.25, blink=blink_amount(t, 5),
                breath=t * 4.2, flashlight="right", hands={"right": (1.8, -4.4)})
    place(f, hero(pose, sz, light=(0.36, 0.36, 0.46), rim=("right", (255, 160, 40), 0.9 * amber),
                  glow=(1.8, -5.0, 2.6, (255, 236, 190), 100)), W / 2 + 70, 930 + 8.25 * sz)
    smoke(f, t, (1000, 1800), a - 4, density=0.7, spread=-1.2)
    return f


# ====================================================================== SCENE 5

def shot_help(t):
    a, b = SC[5], T["help_end"]
    lt = t - a
    f, _ = lobby_frame(t, 520, 1150, 2.6)
    f = f.reduce(4).filter(ImageFilter.GaussianBlur(9 / 4)).resize((W, H), Image.BILINEAR)
    k = ease(prog(lt, 0.4, 0.75))
    sz = 175
    pose = dict(view="front", turn=lerp(0.25, -0.75, k), eye=(lerp(0.6, -1, k), 0), mouth="o" if k > 0.5 else "worried",
                brows=1.0, brows_up=0.5 * k, eyes_wide=k, blink=0, breath=t * 4.2, flashlight="right",
                hands={"right": (1.8, -4.4)})
    place(f, hero(pose, sz, light=(0.36, 0.36, 0.46), rim=("left", (190, 210, 255), 0.4 * k),
                  glow=(1.8, -5.0, 2.6, (255, 236, 190), 100)), W / 2 + 70, 930 + 8.25 * sz)
    return f


def office_close(t, p, sister_k=1.0, shadow_k=0.0, inner_light=0.0, zoom_extra=0.0):
    z = lerp(3.4, 3.9, p) + zoom_extra
    cx = (SEC_WIN[0] + SEC_DOOR[2]) / 2 + 20
    cy = 960 + 40 * zoom_extra
    knock = abs(math.sin(t * 5)) > 0.85
    spose = dict(view="front", mouth="o" if (math.sin(t * 6) > 0.3 and inner_light == 0) else "worried", brows=1.0,
                 eyes_wide=0.5, eye=(0.3, 0.1), blink=blink_amount(t, 11), breath=t * 4.6,
                 hands={"left": (-1.5, lerp(-6.4, -6.9, knock)), "right": (1.5, -6.6)}, arms_front=True)
    f, to = lobby_frame(t, cx, cy, z, smoke_k=0.5, sister_pose=spose if sister_k > 0 else None, shadow_k=shadow_k,
                        inner_light=inner_light)
    return f, to


def shot_office(t):
    a, b = T["help_end"], T["office_end"]
    p = ease(prog(t, a, b))
    f, to = office_close(t, p)
    # hero's flashlight circle landing on the glass
    bx = lerp(-200, 560, ease(prog(t, a, a + 1.2)))
    paste_glow(f, bx, 900, 380, (255, 236, 190), 70)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(gl)
    for k in range(3):  # glass reflections
        x = 200 + k * 260 + 40 * math.sin(t * 0.5 + k)
        d.line([(x, 500), (x + 120, 1300)], fill=(200, 210, 230, 22), width=14)
    f.alpha_composite(gl)
    return f


def shot_water(t):
    a, b = T["office_end"], T["water_end"]
    lt = t - a
    f, to = lobby_frame(t, 520, 1960, 3.0, office=False)
    # hero's sneakers step toward the water and stop
    fwd = ease(prog(lt, 0.0, 0.6)) - ease(prog(lt, 1.0, 1.4)) * 0.6
    fy = 1700 + 120 * fwd
    d = ImageDraw.Draw(f)
    for sx in (-1, 1):
        x = 540 + sx * 120
        y = fy + (0 if sx < 0 else -40 * fwd)
        d.rectangle([x - 70, y - 600, x + 70, y - 40], fill=tuple(int(c * 0.4) for c in HERO["pants"]))
        d.ellipse([x - 110, y - 80, x + 110, y + 40], fill=tuple(int(c * 0.45) for c in HERO["shoe"]))
        d.rectangle([x - 110, y + 10, x + 110, y + 40], fill=(30, 30, 34))
    # ripples spreading toward the shoes
    for k in range(4):
        r = ((t * 120 + k * 90) % 360)
        d.ellipse([300 - r, 1640 - r * 0.25, 300 + r, 1640 + r * 0.25], outline=(170, 200, 230, 120), width=3)
    paste_glow(f, 600, 1500, 300, (255, 236, 190), 50)
    return f


def shot_boy_above(t):
    a, b = T["water_end"], SC[6]
    p = ease(prog(t, a, b))
    up = R.STAIRS.transpose(Image.FLIP_TOP_BOTTOM)
    du = ImageDraw.Draw(up)
    du.rounded_rectangle([300, 1370, 450, 1430], radius=6, fill=(40, 8, 8))
    du.text((375, 1401), "EXIT", font=font(ANTON, 44), fill=(255, 70, 60), anchor="mm")
    f = camera(tint(up, (0.6, 0.6, 0.7)), 540, 900, lerp(1.0, 1.25, p))
    paste_glow(f, 540, lerp(700, 650, p), 90, (255, 236, 190), int(200 + 40 * noise1(t * 4, 2)))
    paste_glow(f, 540, 700, 260, (255, 236, 190), 50)
    return f


# ====================================================================== SCENE 6

def phone_screen2(w, h, mode, lt, battery):
    scr = Image.new("RGBA", (w, h), (150, 200, 235, 255))
    d = ImageDraw.Draw(scr)
    ink = (20, 36, 52)
    fb, fs = font(ANTON, int(h * 0.15)), font(BEBAS, int(h * 0.11))
    for i in range(4):
        hh = h * 0.04 * (i + 1)
        d.rectangle([w * 0.06 + i * w * 0.05, h * 0.2 - hh, w * 0.06 + i * w * 0.05 + w * 0.03, h * 0.2],
                    fill=ink if i < 1 else (110, 150, 180))
    bx0, by0, bx1, by1 = w * 0.72, h * 0.07, w * 0.92, h * 0.19
    d.rectangle([bx0, by0, bx1, by1], outline=ink, width=3)
    if int(lt * 2.5) % 2 == 0:
        d.rectangle([bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * battery / 100 + 2, by1 - 4], fill=(200, 30, 30))
    d.text((w * 0.62, h * 0.13), f"{battery}%", font=fs, fill=(190, 20, 20), anchor="rm")
    if mode == "calling":
        d.text((w / 2, h * 0.45), "CALLING 911" + "." * (1 + int(lt * 3) % 3), font=fb, fill=ink, anchor="mm")
        d.text((w / 2, h * 0.68), "EMERGENCY", font=fs, fill=ink, anchor="mm")
    elif mode == "failed":
        d.text((w / 2, h * 0.45), "CALL FAILED", font=fb, fill=(170, 20, 20), anchor="mm")
        d.text((w / 2, h * 0.68), "NETWORK BUSY", font=fs, fill=ink, anchor="mm")
    elif mode == "incoming":
        d.text((w / 2, h * 0.5), "NEW MESSAGE", font=fb, fill=ink, anchor="mm")
    elif mode == "message":
        d.text((w * 0.06, h * 0.3), "FROM: UNKNOWN", font=fs, fill=ink, anchor="lm")
        msg = ["THE GENERATOR", "IS NOT SUPPOSED", "TO BE RUNNING."]
        n = int(lt * 20)
        shown = 0
        for i, line in enumerate(msg):
            part = line[:max(0, n - shown)]
            shown += len(line)
            d.text((w * 0.06, h * (0.47 + i * 0.16)), part, font=fb, fill=(150, 10, 10) if i == 2 else ink, anchor="lm")
    for y in range(0, h, 3):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, 14))
    return scr


def phone_shot(t, mode, lt, battery, bg_t, vibrate=0.0, scale=1.1):
    bg, _ = lobby_frame(bg_t, 700, 1200, 2.2, office=False)
    f = tint(bg.reduce(4).filter(ImageFilter.GaussianBlur(16 / 4)).resize((W, H), Image.BILINEAR), (0.6, 0.6, 0.7))
    scr = phone_screen2(340, 280, mode, lt, battery)
    vx = math.sin(t * 90) * 10 * vibrate
    R.draw_big_phone(f, W / 2 + 60 + vx, 1060, scale * 0.92, scr, ang=-2 + 2 * noise1(t * 0.8, 6) + vibrate * math.sin(t * 70) * 2,
                     sleeve=tuple(int(c * 0.35) for c in HERO["top"]), hand_col=tuple(int(c * 0.55) for c in HERO["skin"]))
    paste_glow(f, W / 2, 680, 520, (120, 170, 255), 60)
    return f


def shot_call911(t):
    a, b = SC[6], T["phone_end"]
    lt = t - a
    mode = "calling" if lt < 2.4 else "failed"
    return phone_shot(t, mode, lt, 3, t, scale=lerp(1.05, 1.15, prog(t, a, b)))


def shot_exit_pan(t):
    a, b = T["phone_end"], T["exit_end"]
    p = ease(prog(t, a, b))
    f, to = lobby_frame(t, lerp(1050, 820, p), lerp(720, 1500, p), lerp(2.3, 1.6, p))
    return f


def shot_dilemma(t):
    a, b = T["exit_end"], SC[7]
    lt = t - a
    p = ease(prog(t, a, b))
    f, _ = lobby_frame(t, 420, 1100, 2.4)
    f = f.reduce(4).filter(ImageFilter.GaussianBlur(8 / 4)).resize((W, H), Image.BILINEAR)
    look = math.sin(lt * 1.3)
    sz = lerp(165, 185, p)
    amber = 0.5 + 0.5 * math.cos(((t * 1.4) % 1.0) * 2 * math.pi)
    pose = dict(view="front", turn=-0.5 * look, eye=(-look, 0.1), mouth="worried", brows=1.0, blink=blink_amount(t, 5),
                breath=t * 4.2, flashlight="right", hands={"right": (1.8, -4.4)})
    place(f, hero(pose, sz, light=(0.36, 0.36, 0.46), rim=("right", (255, 160, 40), 0.8 * amber),
                  glow=(1.8, -5.0, 2.6, (255, 236, 190), 100)), W / 2 + 70, 930 + 8.25 * sz)
    return f


# ====================================================================== SCENE 7

def shot_vibrate(t):
    a, b = SC[7], T["vibrate_end"]
    lt = t - a
    if lt < 1.3:
        vib = 1.0 if (lt % 0.45) < 0.3 else 0.0
        return phone_shot(t, "incoming", lt, 3, t, vibrate=vib, scale=1.15)
    return phone_shot(t, "message", lt - 1.4, 3, t, scale=lerp(1.15, 1.25, prog(t, a + 1.3, b)))


def shot_freeze(t):
    a, b = T["vibrate_end"], T["freeze_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    f = tint(camera(LOBBY, 700, 1150, 2.6).reduce(4).filter(ImageFilter.GaussianBlur(14 / 4)).resize((W, H), Image.BILINEAR), (0.8, 0.8, 0.9))
    look = ease(prog(lt, 1.0, 2.0))
    sz = lerp(240, 300, p)
    amber = 0.5 + 0.5 * math.cos(((t * 1.4) % 1.0) * 2 * math.pi)
    pose = dict(view="front", turn=0.5 * look, eye=(lerp(0, 1, look), lerp(0.6, 0, look)), mouth="small_o",
                brows=1.0, brows_up=0.5, eyes_wide=0.8, blink=0, breath=t * 2.0)
    place(f, hero(pose, sz, light=(0.34, 0.35, 0.46), glow=(0, -6.6, 3.0, (120, 170, 255), 110),
                  rim=("right", (255, 160, 40), 0.9 * amber)), W / 2 + 70, 930 + 8.25 * sz)
    return f


def shot_generator(t):
    a, b = T["freeze_end"], T["gen_end"]
    p = ease(prog(t, a, b))
    cx = (GEN[0] + GEN[2]) / 2
    f, to = lobby_frame(t, cx, lerp(1240, 1220, p), lerp(3.4, 4.2, p), office=False, smoke_k=1.2)
    return f


def shot_reveal(t):
    a, b = T["gen_end"], T["black"]
    lt = t - a
    p = ease(prog(t, a, b))
    lon = ease(prog(t, T["light_on"], T["light_on"] + 0.25))
    flick = 1.0 if t > T["light_on"] + 0.25 else (1.0 if math.sin(t * 60) > 0 else 0.2)
    f, to = office_close(t, p, shadow_k=lon, inner_light=lon * flick, zoom_extra=1.6 * ease(prog(t, T["light_on"], b)))
    if lt < 0.12:
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 120)))
    return f


def shot_black(t):
    return Image.new("RGBA", (W, H), (0, 0, 0, 255))


SHOTS = [
    (SC[1], T["msg_end"], shot_recap_message, "cut"),
    (T["msg_end"], T["face_end"], shot_recap_face, "cut"),
    (T["face_end"], SC[2], shot_boy_hesitate2, "cut"),
    (SC[2], T["bang"], shot_talk, "cut"),
    (T["bang"], T["grab"], shot_bang, "cut"),
    (T["grab"], SC[3], shot_grab, "cut"),
    (SC[3], T["door_end"], shot_stairdoor, "fade"),
    (T["door_end"], T["look_down_end"], shot_look_down, "cut"),
    (T["look_down_end"], T["descend_end"], shot_descend, "cut"),
    (T["descend_end"], T["floors_end"], shot_floors, "cut"),
    (T["floors_end"], SC[4], shot_footprints, "cut"),
    (SC[4], T["smoke_end"], shot_smoke_landing, "fade"),
    (T["smoke_end"], T["lobby_end"], shot_lobby_reveal, "cut"),
    (T["lobby_end"], SC[5], shot_realize, "cut"),
    (SC[5], T["help_end"], shot_help, "cut"),
    (T["help_end"], T["office_end"], shot_office, "cut"),
    (T["office_end"], T["water_end"], shot_water, "cut"),
    (T["water_end"], SC[6], shot_boy_above, "cut"),
    (SC[6], T["phone_end"], shot_call911, "cut"),
    (T["phone_end"], T["exit_end"], shot_exit_pan, "fade"),
    (T["exit_end"], SC[7], shot_dilemma, "cut"),
    (SC[7], T["vibrate_end"], shot_vibrate, "cut"),
    (T["vibrate_end"], T["freeze_end"], shot_freeze, "cut"),
    (T["freeze_end"], T["gen_end"], shot_generator, "cut"),
    (T["gen_end"], T["black"], shot_reveal, "cut"),
    (T["black"], END + 1, shot_black, "cut"),
]

# ====================================================================== HUD / subtitles (reuse Part 1 systems)

R.HUD_ORDER = ["DAY", "TIME", "FLOOR", "POWER", "SIGNAL", "FOOD", "WATER", "BATTERY", "DANGER"]
R.HUD_STATES = [
    (SC[2] + 0.3, dict(DAY="1", TIME="23:02", FLOOR="41", POWER="OFF", SIGNAL="UNSTABLE", FOOD="5 DAYS",
                        WATER="10 L", BATTERY=6)),
    (T["descend_end"], dict(TIME="23:09", FLOOR="38")),
] + [(T["descend_end"] + i * (T["floors_end"] - T["descend_end"]) / 4, dict(FLOOR=n)) for i, n in enumerate(FLOOR_NUMS)] + [
    (SC[4], dict(FLOOR="2", DANGER="SMOKE")),
    (T["smoke_end"], dict(FLOOR="1", TIME="23:14")),
    (SC[6], dict(TIME="23:19", BATTERY=3, DANGER="HIGH")),
]
R.HUD_VISIBLE = [(SC[2] + 0.3, T["gen_end"] - 0.2)]
R.LINES = LINES
R.CHUNKS = R.build_chunks()


def draw_titles(frame, t):
    if t >= T["black"]:
        R.title_text(frame, t, "WHO IS IN THE", T["black"] + 0.5, END + 5, 800, 104)
        R.title_text(frame, t, "SECURITY ROOM?", T["black"] + 0.5, END + 5, 920, 104, color=ORANGE)
        R.title_text(frame, t, "PART 3?", T["black"] + 2.0, END + 5, 1120, 200, color=ORANGE)
    R.title_text(frame, t, "PART 2", 0.15, 2.0, 330, 96, sub="WHAT IS HAPPENING ON THE FIRST FLOOR?", sub_size=46)


def shot_at(t):
    for i, (a, b, fn, tr) in enumerate(SHOTS):
        if a <= t < b:
            return i
    return len(SHOTS) - 1


def make_frame(fi):
    t = fi / FPS
    i = shot_at(t)
    a, b, fn, tr = SHOTS[i]
    frame = fn(t).convert("RGBA")
    lt = t - a
    if tr == "fade" and lt < 0.4 and i > 0:
        prev = SHOTS[i - 1][2](a - 1e-3).convert("RGBA")
        frame = Image.blend(prev, frame, ease(lt / 0.4))
    frame.alpha_composite(R.VIG)
    g = R.GRAIN[fi % len(R.GRAIN)]
    arr = np.asarray(frame).astype(np.float32)
    gg = np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)[:H, :W]
    arr[..., :3] += gg[..., None] * 5.0
    frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    R.draw_hud(frame, t)
    draw_titles(frame, t)
    R.draw_sub(frame, t)
    return frame.convert("RGB").tobytes()


def main():
    args = sys.argv[2:]
    if args and args[0] == "--preview":
        out = os.path.join(BUILD2, "preview")
        os.makedirs(out, exist_ok=True)
        for ts in args[1].split(","):
            Image.frombytes("RGB", (W, H), make_frame(int(float(ts) * FPS))).save(os.path.join(out, f"f_{float(ts):06.2f}.png"))
        print("ok")
        return
    n = int(END * FPS)
    out_path = os.path.join(BUILD2, "video_silent.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", out_path], stdin=subprocess.PIPE)
    with Pool(4, maxtasksperchild=60) as pool:
        for k, buf in enumerate(pool.imap(make_frame, range(n), chunksize=4)):
            ff.stdin.write(buf)
            if k % 150 == 0:
                print(f"frame {k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", out_path)


if __name__ == "__main__":
    main()
