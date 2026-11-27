"""Part 3 renderer: "Someone is controlling the generator".

Reuses everything from Parts 1-2 (render.py, render2.py: lobby, office, phone, HUD,
subtitles, beams, smoke, stairs) and adds only the new Part 3 shots.

Usage: python3 render3.py <build3_dir> [--preview t1,t2,...]
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BUILD3 = sys.argv[1]
_argv = sys.argv
sys.argv = [_argv[0], os.environ.get("PART2_BUILD", "/tmp/claude-0/build2")]
import render2 as R2  # noqa: E402  (also builds Part 1 + Part 2 environments)
sys.argv = _argv
R = R2.R

from envs2 import EXHAUST, GEN, LH, LW, SEC_DOOR, SEC_WIN  # noqa: E402
from envs3 import build_basement, build_roof_door  # noqa: E402
from lib import *  # noqa: E402
from timeline3 import END, LINES, SC, T, Le, Ls  # noqa: E402

print("building Part 3 environments...", flush=True)
BASEMENT = build_basement()
ROOF = build_roof_door()
print("done.", flush=True)

OFF = 100.0          # time offset so Part 2's lobby animation (water, smoke) continues fully developed


def gen_level(t):
    """1 while the generator runs, sputters, then 0."""
    if t < T["gen_stop"] - 0.9:
        return 1.0
    if t < T["gen_stop"]:
        k = (t - (T["gen_stop"] - 0.9)) / 0.9
        return (1 - k) * (0.5 + 0.5 * math.sin(t * 40))
    return 0.0


def worker(pose, s, light=(0.5, 0.5, 0.6), glow=None, rim=None):
    return person_sprite(WORKER, pose, s, light=light, glow=glow, rim=rim)


def lobby(t, cx, cy, zoom, **kw):
    g = gen_level(t)
    kw.setdefault("smoke_k", 1.0 * (1 if g > 0 else max(0, 1 - (t - T["gen_stop"]) / 3)))
    f, to = R2.lobby_frame(t + OFF, cx, cy, zoom, gen_level=g, **kw)
    if t > T["gen_stop"]:
        k = clamp((t - T["gen_stop"]) / 0.5)
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(205 * k))))
    return f, to


def sister_pose(t, calm=0.0):
    knock = abs(math.sin(t * 5)) > 0.85 and calm < 0.5
    return dict(view="front", mouth="worried", brows=1.0 - 0.4 * calm, eyes_wide=0.5 * (1 - calm), eye=(0.3, 0.1),
                blink=blink_amount(t, 11), breath=t * 4.6,
                hands={"left": (-1.5, lerp(-6.4, -6.9, knock)), "right": (1.5, -6.6)}, arms_front=True)


def office_view(t, z, shadow=None, shadow_k=0.0, inner=1.0, sister_k=1.0, cx_off=0.0):
    cx = (SEC_WIN[0] + SEC_DOOR[2]) / 2 + 20 + cx_off
    cy = 960 + 40 * (z - 3.4)
    return lobby(t, cx, cy, z, smoke_k=0.4, sister_pose=sister_pose(t) if sister_k else None,
                 shadow_k=shadow_k, inner_light=inner, shadow_sprite=shadow, office_x=0.42)


def hero_close(t, bg, pose, sz, light=(0.36, 0.37, 0.48), glow=(1.8, -5.0, 2.6, (255, 236, 190), 100), rim=None, x=W / 2 + 70):
    f = bg
    place(f, person_sprite(HERO, pose, sz, light=light, glow=glow, rim=rim), x, 930 + 8.25 * sz)
    return f


def blurred_lobby(t, cx=700, cy=1150, z=2.6):
    f, _ = lobby(t, cx, cy, z, office=False)
    return f.reduce(4).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR)


# ====================================================================== SCENE 1 — THE SILHOUETTE

def shot_silhouette(t):
    """Continues Part 2's last frame: light on, figure behind the girl. Flicker; it turns."""
    a, b = SC[1], T["react"]
    p = ease(prog(t, a, b))
    fl = 1.0
    if T["flicker"] <= t < T["flicker"] + 1.4:
        fl = 1.0 if math.sin((t - T["flicker"]) * 38) > -0.2 else 0.08
    turned = t > T["flicker"] + 0.7
    sh = worker(dict(view="front" if turned else "back", glint=0, breath=t * 2), 46 * 1.0, light=(0.05, 0.05, 0.06))
    f, to = office_view(t, lerp(5.5, 4.1, p), shadow=sh, shadow_k=1.0, inner=fl, cx_off=-60 * p)
    if fl < 0.5:
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150)))
    return f


def shot_hero_react(t):
    a, b = T["react"], SC[2]
    lt = t - a
    p = ease(prog(t, a, b))
    bg = blurred_lobby(t, 520, 1150)
    pose = dict(view="front", turn=-0.5, eye=(-1, 0), mouth="o", brows=1.0, brows_up=0.7, eyes_wide=1.0, blink=0,
                breath=t * 5, flashlight="right", hands={"right": (lerp(1.8, 2.6, ease(prog(lt, 0.2, 0.7))), lerp(-4.4, -7.0, ease(prog(lt, 0.2, 0.7))))},
                arms_front=True)
    f = hero_close(t, bg, pose, lerp(175, 195, p), rim=("left", (190, 210, 255), 0.5))
    R2.beam(f, W / 2 + 70 + 2.6 * 190, 930 + 8.25 * 190 - 7.4 * 190, math.pi + 0.3, 700, 380, 50)
    return f


# ====================================================================== SCENE 2 — THE TRUTH

def door_and_worker(t, open_p, step_p, z=2.4, cx=330, cy=1080, talk=False):
    f, to = lobby(t, cx, cy, z, sister_pose=sister_pose(t, 1.0), inner_light=0.5)
    d = ImageDraw.Draw(f)
    x0, y0, _ = to(SEC_DOOR[0], SEC_DOOR[1])
    x1, y1, s = to(SEC_DOOR[2], SEC_DOOR[3])
    # worker steps into the doorway
    wx, wy, _ = to((SEC_DOOR[0] + SEC_DOOR[2]) / 2, SEC_DOOR[3] + lerp(0, 40, step_p))
    pose = dict(view="front", mouth=("small_o" if math.sin(t * 12) > 0 else "flat") if talk else "flat", brows=0.6,
                eye=(0.6, 0.2), blink=blink_amount(t, 13), breath=t * 2.4, turn=0.3,
                hands={"right": (2.2, lerp(-4.2, -7.2, ease(step_p))), "left": (-1.8, -4.0)}, flashlight="left",
                arms_front=True)
    if step_p > 0:
        spr = worker(pose, 50 * s * 0.587 * lerp(0.95, 1.05, step_p), light=(0.5, 0.5, 0.58),
                     glow=(0, -8.5, 3.5, (255, 236, 190), 120))
        place(f, spr, wx, wy)
    # glass door panel swinging toward us (hinge on the left edge)
    dw = (x1 - x0) * (1 - open_p)
    if dw > 2:
        panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dp = ImageDraw.Draw(panel)
        grow = 60 * s * open_p
        dp.polygon([(x0, y0), (x0 + dw, y0 - grow), (x0 + dw, y1 + grow), (x0, y1)], fill=(120, 140, 160, 70),
                   outline=(150, 150, 156, 255))
        f.alpha_composite(panel)
    # hero's flashlight spot on the doorway
    paste_glow(f, (x0 + x1) / 2 + 40, (y0 + y1) / 2 - 80, 260, (255, 236, 190), 60)
    return f


def shot_door_opens(t):
    a, b = SC[2], T["door_end"]
    lt = t - a
    return door_and_worker(t, ease(prog(lt, 0.3, 1.3)), ease(prog(lt, 1.1, 2.6)), z=lerp(2.4, 2.7, prog(t, a, b)))


def shot_worker_talk(t):
    a, b = T["door_end"], T["worker_end"]
    p = ease(prog(t, a, b))
    bg = office_view(t, 3.0, sister_k=1, inner=0.5)[0].reduce(4).filter(ImageFilter.GaussianBlur(2)).resize((W, H))
    speaking = Ls(6) <= t < Le(6)
    sz = lerp(190, 210, p)
    pose = dict(view="front", mouth=("o" if math.sin(t * 13) > 0.2 else "flat") if speaking else "flat",
                brows=0.5, eye=(0.5, 0.1), turn=0.25, blink=blink_amount(t, 13), breath=t * 2.4,
                hands={"left": (-1.8, -4.0)}, flashlight="left")
    place(bg, worker(pose, sz, light=(0.52, 0.52, 0.6), glow=(0.6, -9.0, 3.2, (255, 236, 190), 120),
                     rim=("right", (255, 160, 40), 0.4)), W / 2 + 90, 960 + 9.4 * sz)
    return bg


def shot_two_shot(t):
    a, b = T["worker_end"], SC[3]
    p = ease(prog(t, a, b))
    f = door_and_worker(t, 1.0, 1.0, z=lerp(1.9, 2.05, p), cx=480, cy=1250)
    hpose = dict(view="back", breath=t * 3.4, flashlight="right", hands={"right": (1.8, -6.0)})
    place(f, person_sprite(HERO, hpose, 92, light=(0.3, 0.3, 0.4), rim=("right", (255, 170, 60), 0.5)), 840, 2010)
    return f


# ====================================================================== SCENE 3 — THE REAL DANGER

def shot_point(t):
    a, b = SC[3], T["point_end"]
    lt = t - a
    bg = blurred_lobby(t, 300, 1150)
    pt = ease(prog(lt, 0.2, 0.9))
    sz = 200
    pose = dict(view="front", mouth="worried", brows=1.0, eye=(lerp(0.5, 1, pt), lerp(0, 0.7, pt)), turn=0.5 * pt,
                blink=blink_amount(t, 13), breath=t * 2.8,
                hands={"right": (lerp(2.0, 4.6, pt), lerp(-4.0, -5.0, pt)), "left": (-1.8, -4.0)}, flashlight="left",
                arms_front=True)
    place(bg, worker(pose, sz, light=(0.5, 0.5, 0.58), glow=(0.6, -9.0, 3.2, (255, 236, 190), 120)), W / 2 + 40, 960 + 9.4 * sz)
    return bg


def shot_basement(t):
    a, b = T["point_end"], T["basement_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    f = camera(BASEMENT, lerp(400, 640, p), lerp(900, 1050, p), lerp(1.05, 1.3, p))
    to = lambda x, y: world_to_screen((W, H), lerp(400, 640, p), lerp(900, 1050, p), lerp(1.05, 1.3, p), x, y)
    d = ImageDraw.Draw(f)
    # burst riser spraying
    sx, sy, s = to(812, 720)
    for i in range(70):
        ph = (t * 1.9 + i * 0.113) % 1.0
        ang = -0.2 + 0.9 * noise1(i * 1.3, 8)
        x = sx + math.cos(ang) * 400 * ph * s
        y = sy + (math.sin(ang) * 200 * ph + 900 * ph * ph) * s
        d.line([(x, y), (x + 3 * s, y + 18 * s)], fill=(150, 185, 215), width=max(2, int(3 * s)))
    # rising water with ripples
    level = lerp(1380, 1250, ease(prog(t, a, b + 3)))
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wl)
    pts = [to(x, level + 10 * math.sin(x * 0.02 + t * 2.0))[:2] for x in range(0, W + 60, 60)]
    dw.polygon(pts + [(W, H), (0, H)], fill=(40, 62, 88, 200))
    for k in range(14):
        y = level + 40 + (k * 61 + t * 30) % 600
        x = (k * 157) % W
        p1, p2 = to(x, y), to(x + 180, y)
        dw.line([p1[:2], p2[:2]], fill=(160, 190, 220, 90), width=3)
    f.alpha_composite(wl)
    # flashlight beam sweeping the room from the stairs
    R2.beam(f, 0, 600, 0.3 + 0.25 * math.sin(lt * 0.8), 1100, 520, 45)
    return f


def shot_cable(t):
    a, b = T["basement_end"], T["cable_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    f, to = lobby(t, GEN[0] - 40, 1380, lerp(3.4, 3.9, p), office=False, smoke_k=0.8)
    d = ImageDraw.Draw(f)
    # orange cable from the generator across the wet floor toward the basement door, water creeping toward the plug
    gx, gy, s = to(GEN[0] + 30, GEN[3] - 20)
    pts = [(gx, gy), (gx - 200, gy + 260), (gx - 420, gy + 330), (gx - 700, gy + 520), (-60, gy + 600)]
    d.line(pts, fill=(200, 96, 26), width=int(16 * s / 3.6 * 3))
    plug = (gx - 420, gy + 330)
    d.rounded_rectangle([plug[0] - 40, plug[1] - 26, plug[0] + 40, plug[1] + 26], radius=10, fill=(40, 40, 44))
    edge = lerp(plug[0] - 380, plug[0] - 90, ease(prog(lt, 0, 2.4)))
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(wl).polygon([(0, plug[1] - 200), (edge, plug[1] - 120 + 20 * math.sin(t * 3)), (edge + 40, plug[1] + 140), (0, plug[1] + 300)],
                               fill=(46, 70, 98, 170))
    f.alpha_composite(wl)
    if lt > 1.4 and int(t * 17) % 5 == 0:          # tiny warning spark (no explosion)
        paste_glow(f, plug[0] - 30, plug[1], 70, (170, 200, 255), 230)
    return f


def shot_realize(t):
    a, b = T["cable_end"], SC[4]
    lt = t - a
    p = ease(prog(t, a, b))
    bg = blurred_lobby(t)
    amber = 0.5 + 0.5 * math.cos((((t + OFF) * 1.4) % 1.0) * 2 * math.pi)
    pose = dict(view="front", turn=0.3, eye=(0.7, 0.3), mouth="worried", brows=1.0, eyes_wide=0.6, blink=blink_amount(t, 5),
                breath=t * 4.5, flashlight="right", hands={"right": (1.8, -4.4)})
    return hero_close(t, bg, pose, lerp(170, 190, p), rim=("right", (255, 160, 40), 0.9 * amber))


# ====================================================================== SCENE 4 — THE DECISION

def shot_sister(t):
    a, b = SC[4], T["sister_end"]
    p = ease(prog(t, a, b))
    f, _ = office_view(t, lerp(3.4, 3.8, p), inner=0.5)
    paste_glow(f, W / 2 + 60, 900, 380, (255, 236, 190), 60)
    return f


def shot_route(t):
    a, b = T["sister_end"], T["route_end"]
    lt = t - a
    bg = blurred_lobby(t, 300, 1150)
    up = ease(prog(lt, 0.3, 1.0))
    speaking = Ls(14) <= t < Le(14)
    sz = 200
    pose = dict(view="front", mouth=("o" if math.sin(t * 12) > 0.2 else "flat") if speaking else "flat", brows=0.8,
                eye=(0.2, -1 * up), turn=0.2, blink=blink_amount(t, 13), breath=t * 2.6,
                hands={"right": (lerp(2.0, 2.6, up), lerp(-4.0, -10.4, up)), "left": (-1.8, -4.0)}, flashlight="left",
                arms_front=True)
    place(bg, worker(pose, sz, light=(0.5, 0.5, 0.58), glow=(0.6, -9.0, 3.2, (255, 236, 190), 120)), W / 2 + 90, 960 + 9.4 * sz)
    return bg


def shot_corridor(t):
    a, b = T["route_end"], T["corridor_end"]
    p = ease(prog(t, a, b))
    f = camera(R.HALL["bg"], lerp(420, 640, p), 1000, lerp(1.4, 1.7, p))
    d = ImageDraw.Draw(f)
    d.rounded_rectangle([600, 640, 880, 720], radius=8, fill=(10, 50, 20))
    d.text((740, 681), "STAIR B  ↓", font=font(ANTON, 50), fill=(60, 255, 120), anchor="mm")
    paste_glow(f, 740, 680, 240, (40, 255, 100), 70)
    d.text((780, 420), "2", font=font(ANTON, 200), fill=(150, 150, 150), anchor="mm")
    R2.beam(f, W, 1900, math.pi + 0.55, 1100, 420, 50)
    return f


def shot_gen_stop(t):
    a, b = T["corridor_end"], T["dark"]
    p = ease(prog(t, a, b))
    cx = (GEN[0] + GEN[2]) / 2
    f, _ = lobby(t, cx, 1230, lerp(3.4, 3.8, p), office=False, smoke_k=1.2 if t < T["gen_stop"] else 0.6)
    return f


def shot_dark(t):
    a, b = T["dark"], SC[5]
    f, _ = lobby(t, 650, 1200, 1.05)
    k = clamp((t - a) / 0.4)
    f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (0.88 + 0.1 * k)))))
    return f


# ====================================================================== SCENE 5 — THE IMPOSSIBLE MESSAGE

def shot_torch(t):
    a, b = SC[5], T["torch_end"]
    lt = t - a
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    on = t >= T["torch_on"]
    if on:
        k = clamp((t - T["torch_on"]) / 0.12)
        pose = dict(view="front", mouth="worried", brows=1.0, eye=(0, 0.5), blink=blink_amount(t, 3), breath=t * 4.8,
                    flashlight="right", hands={"right": (1.2, -5.4)}, arms_front=True)
        spr = person_sprite(HERO, pose, 190, light=(0.2 + 0.25 * k, 0.2 + 0.25 * k, 0.26 + 0.25 * k),
                            glow=(1.2, -6.4, 3.4, (255, 236, 190), 170 * k))
        place(f, spr, W / 2 + 70, 930 + 8.25 * 190)
        R2.beam(f, W / 2 + 70 + 1.2 * 190, 930 + 8.25 * 190 - 6.4 * 190, -0.9, 900, 500, int(60 * k))
        paste_glow(f, W / 2 + 70 + 1.2 * 190, 930 + 8.25 * 190 - 6.4 * 190, 180, (255, 244, 220), int(255 * k))
    return f


def shot_message(t):
    a, b = T["torch_end"], T["msg_end"]
    lt = t - a
    bg_dark = lambda tt: R2.lobby_frame
    if lt < 1.3:
        vib = 1.0 if (lt % 0.45) < 0.3 else 0.0
        f = _phone(t, "incoming", lt, vib)
    else:
        f = _phone(t, "message", lt - 1.4, 0.0, scale=lerp(1.15, 1.25, prog(t, a + 1.3, b)))
    return f


def phone_screen3(w, h, mode, lt, battery=2):
    if mode != "message":
        return R2.phone_screen2(w, h, mode, lt, battery)
    scr = R2.phone_screen2(w, h, "incoming", lt, battery)
    d = ImageDraw.Draw(scr)
    d.rectangle([0, h * 0.24, w, h], fill=(150, 200, 235))
    ink = (20, 36, 52)
    d.text((w * 0.06, h * 0.3), "FROM: UNKNOWN", font=font(BEBAS, int(h * 0.11)), fill=ink, anchor="lm")
    msg = ["THE POWER IS", "NOT THE PROBLEM.", "CHECK THE ROOFTOP."]
    n = int(lt * 20)
    shown = 0
    for i, line in enumerate(msg):
        part = line[:max(0, n - shown)]
        shown += len(line)
        d.text((w * 0.06, h * (0.47 + i * 0.16)), part, font=font(ANTON, int(h * 0.14)), fill=(150, 10, 10) if i == 2 else ink,
               anchor="lm")
    for y in range(0, h, 3):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, 14))
    return scr


def _phone(t, mode, lt, vibrate, scale=1.15):
    f = Image.new("RGBA", (W, H), (4, 4, 6, 255))
    f.alpha_composite(radial(W, H, W / 2, 700, 900, (40, 50, 70), 120, 1.5))
    scr = phone_screen3(340, 280, mode, lt)
    vx = math.sin(t * 90) * 10 * vibrate
    R.draw_big_phone(f, W / 2 + 60 + vx, 1060, scale * 0.92, scr, ang=-2 + 2 * noise1(t * 0.8, 6) + vibrate * math.sin(t * 70) * 2,
                     sleeve=tuple(int(c * 0.35) for c in HERO["top"]), hand_col=tuple(int(c * 0.55) for c in HERO["skin"]))
    paste_glow(f, W / 2, 680, 520, (120, 170, 255), 60)
    return f


def shot_look_up(t):
    a, b = T["msg_end"], T["look_up_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    bg = Image.new("RGBA", (W, H), (6, 6, 8, 255))
    up = ease(prog(lt, 1.0, 2.2))
    pose = dict(view="front", mouth="worried", brows=1.0, brows_up=0.4 * up, eye=(0, lerp(0.6, -1, up)), blink=0,
                eyes_wide=0.6, breath=t * 4.2, flashlight="right", hands={"right": (1.4, -5.0)}, arms_front=True)
    f = hero_close(t, bg, pose, lerp(185, 205, p), glow=(1.4, -6.0, 3.6, (255, 236, 190), 150),
                   light=(0.34, 0.34, 0.42))
    return f


def shot_worker_pale(t):
    a, b = T["look_up_end"], SC[6]
    lt = t - a
    p = ease(prog(t, a, b))
    f = Image.new("RGBA", (W, H), (6, 6, 8, 255))
    pale = ease(prog(lt, 0.8, 1.8))
    sz = lerp(200, 225, p)
    pose = dict(view="front", mouth="small_o", brows=1.0, brows_up=0.6, eyes_wide=1.0, eye=(-0.4, -0.2), blink=0,
                breath=t * 5, hands={"left": (-1.8, -4.0)}, flashlight="left")
    light = (lerp(0.55, 0.62, pale), lerp(0.55, 0.66, pale), lerp(0.6, 0.78, pale))
    place(f, worker(pose, sz, light=light, glow=(0.5, -9.0, 3.4, (255, 236, 190), 150)), W / 2 + 90 + noise1(t * 9, 3) * 3,
          960 + 9.4 * sz)
    # bead of sweat
    if pale > 0.5:
        d = ImageDraw.Draw(f)
        y = 900 - 0.6 * sz + (lt - 1.3) * 60
        d.ellipse([W / 2 - 40 + 1.05 * sz - 10, y, W / 2 - 40 + 1.05 * sz + 10, y + 26], fill=(200, 220, 240))
    return f


# ====================================================================== SCENE 6 — CLIFFHANGER

def shot_shaft(t):
    a, b = SC[6], T["shaft_end"]
    p = ease(prog(t, a, b))
    up = R.STAIRS.transpose(Image.FLIP_TOP_BOTTOM)
    du = ImageDraw.Draw(up)
    du.rounded_rectangle([300, 1370, 450, 1430], radius=6, fill=(40, 8, 8))
    du.text((375, 1401), "EXIT", font=font(ANTON, 44), fill=(255, 70, 60), anchor="mm")
    f = camera(tint(up, (0.45, 0.45, 0.55)), 540, lerp(900, 700, p), lerp(1.0, 2.6, p))
    R2.beam(f, 700, 1950, -math.pi / 2 - 0.15, 1300, 360, 40)
    paste_glow(f, 540, 300, 300, (40, 40, 60), 40)
    return f


def shot_whisper(t):
    a, b = T["shaft_end"], T["whisper_end"]
    p = ease(prog(t, a, b))
    f = Image.new("RGBA", (W, H), (4, 4, 6, 255))
    speaking = Ls(26) <= t < Le(26)
    sz = lerp(260, 300, p)
    pose = dict(view="front", mouth=("small_o" if math.sin(t * 10) > 0.3 else "flat") if speaking else "flat", brows=1.0,
                brows_up=0.4, eyes_wide=0.8, eye=(0.3, -0.6), blink=0, breath=t * 4)
    place(f, worker(pose, sz, light=(0.35, 0.35, 0.42), glow=(0.0, -7.6, 3.0, (255, 220, 170), 160)), W / 2, 860 + 9.4 * sz)
    return f


def shot_roof_door(t):
    a, b = T["whisper_end"], T["black"]
    p = ease(prog(t, a, b))
    ks = [clamp(1 - abs(t - k) / 0.12) for k in (T["knock1"], T["knock2"], T["knock3"])]
    shake = max(ks)
    f = camera(ROOF, 540 + shake * 6 * math.sin(t * 90), lerp(1000, 820, p), lerp(1.0, 1.55, p))
    # flashlight circle on the door, trembling
    cx, cy = 540 + noise1(t * 3, 4) * 50, 760 + noise1(t * 3, 5) * 40
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 520, 0, 1) ** 1.3
    arr = np.asarray(f).astype(np.float32)
    arr[..., :3] = arr[..., :3] * (0.6 + 1.9 * m[..., None])
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    # dust falling from the frame on each knock
    d = ImageDraw.Draw(f)
    for kt in (T["knock1"], T["knock2"], T["knock3"]):
        if 0 <= t - kt < 1.2:
            for i in range(24):
                x = 300 + (i * 37) % 480
                y = 380 + (t - kt) * (300 + (i * 53) % 200)
                d.ellipse([x, y, x + 4, y + 4], fill=(180, 176, 160))
    return f


def shot_black(t):
    return Image.new("RGBA", (W, H), (0, 0, 0, 255))


SHOTS = [
    (SC[1], T["react"], shot_silhouette, "cut"),
    (T["react"], SC[2], shot_hero_react, "cut"),
    (SC[2], T["door_end"], shot_door_opens, "cut"),
    (T["door_end"], T["worker_end"], shot_worker_talk, "cut"),
    (T["worker_end"], SC[3], shot_two_shot, "cut"),
    (SC[3], T["point_end"], shot_point, "cut"),
    (T["point_end"], T["basement_end"], shot_basement, "fade"),
    (T["basement_end"], T["cable_end"], shot_cable, "cut"),
    (T["cable_end"], SC[4], shot_realize, "cut"),
    (SC[4], T["sister_end"], shot_sister, "cut"),
    (T["sister_end"], T["route_end"], shot_route, "cut"),
    (T["route_end"], T["corridor_end"], shot_corridor, "fade"),
    (T["corridor_end"], T["dark"], shot_gen_stop, "cut"),
    (T["dark"], SC[5], shot_dark, "cut"),
    (SC[5], T["torch_end"], shot_torch, "cut"),
    (T["torch_end"], T["msg_end"], shot_message, "cut"),
    (T["msg_end"], T["look_up_end"], shot_look_up, "cut"),
    (T["look_up_end"], SC[6], shot_worker_pale, "cut"),
    (SC[6], T["shaft_end"], shot_shaft, "cut"),
    (T["shaft_end"], T["whisper_end"], shot_whisper, "cut"),
    (T["whisper_end"], T["black"], shot_roof_door, "cut"),
    (T["black"], END + 1, shot_black, "cut"),
]

# ====================================================================== HUD / subtitles / titles (reuse)

R.HUD_ORDER = ["DAY", "TIME", "FLOOR", "POWER", "GENERATOR", "SIGNAL", "FOOD", "WATER", "BATTERY", "DANGER"]
R.HUD_STATES = [
    (SC[2] + 0.3, dict(DAY="1", TIME="23:24", FLOOR="1", POWER="OFF", GENERATOR="ON", SIGNAL="UNSTABLE",
                        FOOD="5 DAYS", WATER="10 L", BATTERY=3, DANGER="HIGH")),
    (SC[3] + 2.5, dict(DANGER="ELECTRIC")),
    (T["gen_stop"], dict(GENERATOR="OFF", TIME="23:29")),
    (T["torch_end"] + 1.3, dict(BATTERY=2, TIME="23:31", DANGER="UNKNOWN")),
]
R.HUD_VISIBLE = [(SC[2] + 0.3, T["whisper_end"])]
R.LINES = LINES
R.CHUNKS = R.build_chunks()


def draw_titles(frame, t):
    R.title_text(frame, t, "PART 3", 0.15, 2.4, 1620, 90, sub="SOMEONE IS CONTROLLING THE GENERATOR", sub_size=44)
    if t >= T["black"]:
        R.title_text(frame, t, "WHAT IS ON", T["black"] + 0.4, END + 5, 800, 110)
        R.title_text(frame, t, "THE ROOFTOP?", T["black"] + 0.4, END + 5, 925, 110, color=ORANGE)
        R.title_text(frame, t, "PART 4?", T["black"] + 1.7, END + 5, 1130, 200, color=ORANGE)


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
        out = os.path.join(BUILD3, "preview")
        os.makedirs(out, exist_ok=True)
        for ts in args[1].split(","):
            Image.frombytes("RGB", (W, H), make_frame(int(float(ts) * FPS))).save(os.path.join(out, f"f_{float(ts):06.2f}.png"))
        print("ok")
        return
    n = int(END * FPS)
    out_path = os.path.join(BUILD3, "video_silent.mp4")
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
