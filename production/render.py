"""Render the full video frames and pipe them into ffmpeg.

Usage: python3 render.py <build_dir> [--preview t1,t2,...] [--from S --to E]
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import envs
from envs import *
from lib import *

from timeline import BUILD, END, LINES, SC, TB, T, Le, Ls  # noqa: E402

envs.TB = TB


# ====================================================================== asset build (once, before fork)

print("building environments...", flush=True)
AER = build_aerial()
SK = build_skyline()
ROOM = build_room_all()
KIT = build_kitchen()
HALL = build_hallway()
STAIRS = build_stairs()
ENTRY = build_entry()
OUTER = build_outer_hall()
MAP = build_map()
NYC = build_nyc()
VIG = vignette(W, H, 0.85)
GRAIN = grain_tiles(6)
print("done.", flush=True)


def hero(pose, s, light=(1, 1, 1), glow=None, rim=None):
    return person_sprite(HERO, pose, s, light=light, glow=glow, rim=rim)


def boy(pose, s, light=(1, 1, 1), glow=None, rim=None):
    return person_sprite(BOY, pose, s, light=light, glow=glow, rim=rim)


LIGHT_LIT = (1.02, 0.95, 0.84)
LIGHT_DARK = (0.46, 0.52, 0.7)
LIGHT_NIGHT = (0.3, 0.34, 0.52)

# ====================================================================== SHOTS
# each shot: f(t) -> RGBA frame (W x H)


def shot_aerial(t):
    lt = t - SC[1]
    end = SC[2]
    hx, hy = AER["hero_win"]
    p = ease(prog(lt, 0, end - 0.9))
    zn = lerp(1.0, 3.3, p)
    w = ease_in(prog(lt, end - 0.9, end))
    zn *= 1 + 7 * w
    cx = lerp(700, hx, ease(prog(lt, 0, end - 1.2)))
    cy = lerp(1450, hy, ease(prog(lt, 0, end - 1.2)))
    frame = camera(AER["sky"], lerp(700, cx, 0.15), lerp(1245, cy, 0.15), 1 + (zn - 1) * 0.12)
    for name, k in (("far", 0.3), ("mid", 0.6), ("near", 1.0)):
        lay = AER["layers"][name]
        z = 1 + (zn - 1) * k
        ccx = lerp(700, cx, k)
        ccy = lerp(1245, cy, k) if name != "near" else cy
        img = render_layer(lay, lt, ccx, ccy, z)
        if name == "far":
            haze = Image.new("RGBA", (W, H), (226, 150, 110, 70))
            img = Image.alpha_composite(img, Image.composite(haze, Image.new("RGBA", (W, H), (0, 0, 0, 0)), img.split()[3]))
        frame.alpha_composite(img)
        if name == "near":
            # street-lamp halos and moving traffic
            for (lx, ly, toff) in AER["lamps"]:
                if lt < toff:
                    sx, sy, s = world_to_screen(lay.size, ccx, ccy, z, lx, ly)
                    paste_glow(frame, sx, sy, 40 * s, (255, 210, 140), 120)
            slow = ease(prog(lt, 3.0, 9.0))
            d = ImageDraw.Draw(frame)
            for i in range(18):
                lane = i % 2
                v = (90 + (i * 31) % 50)
                tt = lt if lt < 3 else 3 + (lt - 3) * (1 - 0.5 * slow)
                pos = (i * 97.3 + v * tt * (1 if lane else -1)) % 1500 - 50
                wy = 2425 + lane * 30
                sx, sy, s = world_to_screen(lay.size, ccx, ccy, z, pos, wy)
                col = (255, 236, 190) if lane else (255, 64, 50)
                r = max(2, 4 * s)
                d.rounded_rectangle([sx - 14 * s, sy - 7 * s, sx + 14 * s, sy + 7 * s], radius=3 * s, fill=(30, 30, 38))
                d.ellipse([sx + (10 if lane else -14) * s - r, sy - r, sx + (10 if lane else -14) * s + r, sy + r], fill=col)
    # antenna beacon on hero tower
    if math.sin(lt * 3.0) > 0.4:
        sx, sy, s = world_to_screen(AER["layers"]["near"].size, cx, cy, zn, 780, 900 - 330)
        paste_glow(frame, sx, sy, 30 * s, (255, 60, 40), 230)
    # haze + warm wash
    frame.alpha_composite(Image.new("RGBA", (W, H), (240, 170, 120, 18)))
    if w > 0:
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 214, 160, int(255 * w ** 2))))
    return frame


def room_frame(t, mode, cx, cy, zoom, tod=0.0):
    """Living room through a camera, with the skyline behind the glass."""
    room = ROOM[mode]
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    gx0, gy0, sx_, = None, None, None
    x0, y0, s = world_to_screen((RW, RH), cx, cy, zoom, GLASS[0], GLASS[1])
    x1, y1, _ = world_to_screen((RW, RH), cx, cy, zoom, GLASS[2], GLASS[3])
    # skyline region seen through the window: slight parallax with camera x
    par = (cx - 650) * 0.25
    box = (250 + par, 620, 1050 + par, 620 + 800 * (GLASS[3] - GLASS[1]) / (GLASS[2] - GLASS[0]))
    if x1 > 0 and x0 < W:
        sky = skyline_frame(SK, t, box, (max(1, int(x1 - x0)), max(1, int(y1 - y0))), tod=tod)
        if mode != "lit":
            sky = tint(sky, (0.92, 0.95, 1.05) if tod < 0.5 else (1, 1, 1))
        frame.alpha_composite(sky, (int(x0), int(y0))) if x0 >= 0 and y0 >= 0 else paste_rgba(frame, sky, x0, y0)
    frame.alpha_composite(camera(room, cx, cy, zoom))
    return frame


def room_cam_to(cx, cy, zoom):
    return lambda px, py: world_to_screen((RW, RH), cx, cy, zoom, px, py)


def put_table(frame, mode, cx, cy, zoom):
    frame.alpha_composite(camera(ROOM["table_" + mode], cx, cy, zoom))


def tv_glow(frame, t, cx, cy, zoom, k=1.0):
    sx, sy, s = world_to_screen((RW, RH), cx, cy, zoom, 380, 1900)
    flick = 0.75 + 0.25 * noise1(t * 7, 3)
    paste_glow(frame, sx, sy, 900 * s, (110, 150, 255), int(90 * flick * k), 1.6)


def shot_room_lit(t):
    lt = t - SC[2]
    p = ease(prog(t, SC[2], T["tv_insert"]))
    cx, cy, zoom = lerp(820, 860, p), lerp(1560, 1500, p), lerp(1.25, 1.6, p)
    frame = room_frame(t, "lit", cx, cy, zoom)
    to = room_cam_to(cx, cy, zoom)
    hx, hy, s = to(SOFA_X, SOFA_FEET_Y)
    flick = 0.7 + 0.3 * noise1(t * 7, 3)
    pose = dict(sit=True, mouth="flat", brows=-0.3, blink=blink_amount(t, 1), eye=(-0.5, 0.4),
                breath=t * 2.2, hands={"left": (-1.0, -3.1), "right": (1.1, -3.0)}, turn=-0.15)
    place(frame, hero(pose, 64 * s, light=LIGHT_LIT, glow=(-2, -6, 6, (90, 130, 255), 60 * flick)), hx, hy)
    put_table(frame, "lit", cx, cy, zoom)
    tv_glow(frame, t, cx, cy, zoom)
    return frame


def shot_tv(t):
    """Insert: CRT screen showing an abstract picture, then it collapses."""
    lt = t - T["tv_insert"]
    frame = Image.new("RGBA", (W, H), (20, 18, 20, 255))
    d = ImageDraw.Draw(frame)
    z = 1 + 0.04 * lt
    cx, cy = W / 2, H / 2 - 80
    bw, bh = 860 * z, 720 * z
    d.rounded_rectangle([cx - bw / 2 - 60, cy - bh / 2 - 60, cx + bw / 2 + 60, cy + bh / 2 + 200], radius=40, fill=(52, 52, 58))
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=60, fill=(10, 12, 14))
    off = TB - T["tv_insert"]
    sw, sh = bw - 40, bh - 40
    if lt < off:
        # abstract "news" picture: studio colors, anchor silhouette, lower bar (no text)
        scr = Image.new("RGBA", (int(sw), int(sh)), (40, 70, 140, 255))
        ds = ImageDraw.Draw(scr)
        ds.rectangle([0, 0, sw, sh * 0.55], fill=(60, 100, 170))
        ds.ellipse([sw * 0.4, sh * 0.25, sw * 0.6, sh * 0.5], fill=(220, 180, 150))
        ds.rectangle([sw * 0.32, sh * 0.48, sw * 0.68, sh * 0.9], fill=(40, 40, 60))
        ds.rectangle([0, sh * 0.78, sw, sh * 0.9], fill=(200, 40, 40))
        ds.rectangle([0, sh * 0.9, sw, sh], fill=(240, 240, 240))
        for y in range(0, int(sh), 4):
            ds.line([(0, y), (sw, y)], fill=(0, 0, 0, 50))
        if off - lt < 0.25:
            scr = tint(scr, (1, 1, 1), (40 * math.sin(lt * 80), 0, 0))
        mask = Image.new("L", scr.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, sh], radius=50, fill=255)
        frame.paste(scr, (int(cx - sw / 2), int(cy - sh / 2)), mask)
        paste_glow(frame, cx, cy, 900, (120, 160, 255), 60)
    else:
        k = lt - off
        # CRT collapse: vertical squash to a line, then a dot, then afterglow fades
        if k < 0.12:
            hh = sh * (1 - k / 0.12) + 6
            d.rectangle([cx - sw / 2, cy - hh / 2, cx + sw / 2, cy + hh / 2], fill=(230, 236, 255))
        elif k < 0.3:
            ww = sw * (1 - (k - 0.12) / 0.18) + 8
            d.rectangle([cx - ww / 2, cy - 3, cx + ww / 2, cy + 3], fill=(240, 244, 255))
            paste_glow(frame, cx, cy, 200, (200, 220, 255), 200)
        else:
            a = clamp(1 - (k - 0.3) / 0.7)
            paste_glow(frame, cx, cy, 60, (220, 230, 255), int(255 * a))
    # red standby light
    d.ellipse([cx + bw / 2 - 20, cy + bh / 2 + 110, cx + bw / 2 + 4, cy + bh / 2 + 134],
              fill=(255, 40, 30) if lt < off else (60, 20, 20))
    if lt > off:
        frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 20, int(110 * clamp((lt - off) / 0.3)))))
    return frame


def shot_room_dark(t):
    a, b = T["tv_end"], SC[3]
    p = ease(prog(t, a + 0.4, b))
    cx, cy, zoom = lerp(860, SOFA_X, p), lerp(1500, 1470, p), lerp(1.6, 2.6, p)
    frame = room_frame(t, "dark", cx, cy, zoom)
    to = room_cam_to(cx, cy, zoom)
    hx, hy, s = to(SOFA_X, SOFA_FEET_Y)
    lt = t - a
    turn = lerp(0, -0.75, ease(prog(lt, 0.4, 1.4))) + lerp(0, 0.75, ease(prog(lt, 2.6, 3.4)))
    eye = (lerp(0, -1, ease(prog(lt, 0.3, 1.2))) + lerp(0, 1.0, ease(prog(lt, 2.5, 3.2))), 0.0)
    raise_p = ease(prog(lt, 2.4, 3.4))
    phone_y = lerp(-3.1, -5.6, raise_p)
    pose = dict(sit=True, mouth="flat" if lt < 1.5 else "worried", brows=lerp(0, 0.9, prog(lt, 0.6, 2.0)),
                blink=blink_amount(t, 2), eye=(eye[0], lerp(0, 0.8, raise_p)), turn=turn, breath=t * 2.4,
                hands={"left": (-1.0, -3.1), "right": (lerp(1.1, 0.7, raise_p), phone_y)},
                phone="right" if lt > 2.2 else None, phone_glow=True, arms_front=raise_p > 0.5)
    glow = (0.5, -6.6, 3.8, (120, 170, 255), 110 * raise_p) if raise_p > 0 else None
    place(frame, hero(pose, 64 * s, light=LIGHT_DARK, glow=glow, rim=("left", (120, 150, 200), 0.35)), hx, hy)
    put_table(frame, "dark", cx, cy, zoom)
    return frame


def shot_walk_to_window(t):
    a, b = SC[3], T["walk_end"]
    p = prog(t, a, b)
    cx, cy, zoom = lerp(760, 420, ease(p)), lerp(1450, 1080, ease(p)), lerp(1.3, 1.9, ease(p))
    frame = room_frame(t, "dark", cx, cy, zoom)
    to = room_cam_to(cx, cy, zoom)
    wx, wy = lerp(820, 380, ease(p)), lerp(2080, 1760, ease(p))
    hx, hy, s = to(wx, wy)
    sc = lerp(1.25, 1.0, ease(p))
    pose = dict(view="back", walk=t * 7.0 if p < 0.92 else None, breath=t * 2.4)
    place(frame, hero(pose, 64 * s * sc, light=(0.34, 0.38, 0.52), rim=("right", (150, 170, 220), 0.5)), hx, hy)
    return frame


def shot_window_pov(t):
    a, b = T["walk_end"], T["pov_end"]
    p = ease(prog(t, a, b))
    vw = lerp(1100, 860, p)
    cx, cy = lerp(650, 700, p), lerp(1280, 1220, p)
    vh = vw * H / W
    box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    frame = skyline_frame(SK, t, box, (W, H), tod=0.0)
    frame = tint(frame, (0.9, 0.92, 1.0))
    d = ImageDraw.Draw(frame)
    # window mullions + frame in the foreground (slight parallax)
    off = (p - 0.5) * 30
    d.rectangle([0, 0, 60 + off, H], fill=(52, 50, 54))
    d.rectangle([W - 60 + off, 0, W, H], fill=(52, 50, 54))
    d.rectangle([W / 2 - 10 + off * 1.3, 0, W / 2 + 10 + off * 1.3, H], fill=(70, 68, 72))
    d.rectangle([0, 1560, W, 1580], fill=(70, 68, 72))
    d.rectangle([0, 1800, W, H], fill=(36, 34, 38))
    # faint reflection of the hero in the glass
    ref = hero(dict(view="front", mouth="worried", brows=0.8, eye=(0, 0.3), blink=blink_amount(t, 4)), 120,
               light=(0.5, 0.55, 0.7))
    spr = ref[0].copy()
    spr.putalpha(spr.split()[3].point(lambda v: int(v * 0.14)))
    paste_rgba(frame, spr, 300 - ref[1], 1900 - ref[2])
    return frame


def phone_screen(w, h, mode, t, lt, battery=None):
    """2003 monochrome-blue phone screen UI."""
    scr = Image.new("RGBA", (w, h), (150, 200, 235, 255))
    d = ImageDraw.Draw(scr)
    f_small = font(BEBAS, int(h * 0.11))
    f_big = font(ANTON, int(h * 0.15))
    ink = (20, 36, 52)
    # signal bars + battery icon
    bars = 1 if mode in ("calling", "failed") else 2
    for i in range(4):
        hh = h * 0.04 * (i + 1)
        col = ink if i < bars else (110, 150, 180)
        d.rectangle([w * 0.06 + i * w * 0.05, h * 0.2 - hh, w * 0.06 + i * w * 0.05 + w * 0.03, h * 0.2], fill=col)
    bat = battery if battery is not None else 74
    bx0, by0, bx1, by1 = w * 0.72, h * 0.07, w * 0.92, h * 0.19
    d.rectangle([bx0, by0, bx1, by1], outline=ink, width=3)
    d.rectangle([bx1, by0 + (by1 - by0) * 0.3, bx1 + 6, by1 - (by1 - by0) * 0.3], fill=ink)
    fillc = (200, 30, 30) if bat < 15 else ink
    d.rectangle([bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * bat / 100, by1 - 4], fill=fillc)
    if mode == "calling":
        dots = "." * (1 + int(lt * 3) % 3)
        d.text((w / 2, h * 0.45), "CALLING" + dots, font=f_big, fill=ink, anchor="mm")
        d.text((w / 2, h * 0.68), "HOME", font=f_small, fill=ink, anchor="mm")
    elif mode == "failed":
        d.text((w / 2, h * 0.45), "CALL FAILED", font=f_big, fill=(170, 20, 20), anchor="mm")
        d.text((w / 2, h * 0.68), "NETWORK BUSY", font=f_small, fill=ink, anchor="mm")
    elif mode == "battery":
        blink = int(lt * 2.5) % 2 == 0
        d.text((w / 2, h * 0.47), f"{bat}%", font=font(ANTON, int(h * 0.3)), fill=(190, 20, 20) if blink else ink,
               anchor="mm")
        d.text((w / 2, h * 0.75), "BATTERY LOW", font=f_small, fill=ink, anchor="mm")
    elif mode == "message":
        d.text((w * 0.06, h * 0.3), "1 NEW MESSAGE", font=f_small, fill=ink, anchor="lm")
        msg = ["DO NOT GO", "TO THE", "FIRST FLOOR."]
        n_chars = int(lt * 22)
        shown = 0
        for i, line in enumerate(msg):
            part = line[:max(0, n_chars - shown)]
            shown += len(line)
            d.text((w * 0.06, h * (0.47 + i * 0.16)), part, font=f_big, fill=(150, 10, 10) if i == 2 else ink,
                   anchor="lm")
    for y in range(0, h, 3):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, 14))
    return scr


def draw_big_phone(frame, cx, cy, sc, screen, ang=0.0, hand_col=HERO["skin"], sleeve=HERO["top"]):
    """Close-up candy-bar phone held in a hand."""
    pw, ph = int(430 * sc), int(900 * sc)
    ph_img = Image.new("RGBA", (pw + 260, ph + 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph_img)
    ox, oy = 130, 60
    d.rounded_rectangle([ox, oy, ox + pw, oy + ph], radius=int(70 * sc), fill=(58, 60, 68))
    d.rounded_rectangle([ox + 10, oy + 10, ox + pw - 10, oy + ph - 10], radius=int(64 * sc), fill=(44, 46, 52))
    sw, sh = int(pw * 0.78), int(ph * 0.36)
    sx, sy = ox + (pw - sw) // 2, oy + int(ph * 0.12)
    d.rectangle([sx - 8, sy - 8, sx + sw + 8, sy + sh + 8], fill=(20, 22, 26))
    ph_img.paste(screen.resize((sw, sh)), (sx, sy))
    # keypad
    for r in range(4):
        for c in range(3):
            kx = ox + pw * (0.22 + c * 0.28)
            ky = oy + ph * (0.6 + r * 0.09)
            d.rounded_rectangle([kx - pw * 0.1, ky - ph * 0.03, kx + pw * 0.1, ky + ph * 0.03], radius=12, fill=(90, 94, 104))
    d.ellipse([ox + pw * 0.4, oy + ph * 0.035, ox + pw * 0.6, oy + ph * 0.07], fill=(28, 28, 32))
    # hand: fingers wrapping the sides + sleeve
    d.rounded_rectangle([ox - 40, oy + ph * 0.55, ox + 40, oy + ph * 0.9], radius=40, fill=hand_col)
    for k in range(4):
        fy = oy + ph * (0.5 + k * 0.1)
        d.rounded_rectangle([ox + pw - 30, fy, ox + pw + 50, fy + ph * 0.085], radius=30, fill=hand_col)
    d.rounded_rectangle([ox - 30, oy + ph * 0.85, ox + pw + 60, oy + ph + 400], radius=80, fill=hand_col)
    d.rectangle([ox - 60, oy + ph + 120, ox + pw + 90, oy + ph + 500], fill=sleeve)
    if ang:
        ph_img = ph_img.rotate(ang, resample=Image.BICUBIC, expand=True)
    paste_rgba(frame, ph_img, cx - ph_img.width / 2, cy - ph_img.height / 2 + 200 * sc)
    return frame


def shot_call(t):
    a, b = T["pov_end"], SC[4]
    lt = t - a
    p = ease(prog(t, a, b))
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # background: dark room near the window, out of focus
    bg = room_frame(t, "dark", 380, 900, 3.0)
    bg = bg.filter(ImageFilter.GaussianBlur(14))
    frame.alpha_composite(tint(bg, (0.7, 0.7, 0.8)))
    # hero medium close-up, face lit by the phone
    sz = lerp(150, 175, p)
    fail = lt > 1.0
    pose = dict(view="front", mouth="worried" if fail else "flat", brows=lerp(0.4, 1.0, prog(lt, 0.8, 2.0)),
                eye=(0.25, 0.85), blink=blink_amount(t, 5), breath=t * 3.0, turn=0.1,
                hands={"left": (-0.7, -4.5), "right": (0.7, -5.2)}, arms_front=True)
    spr = hero(pose, sz, light=LIGHT_DARK, glow=(0.3, -7.2, 3.0, (120, 175, 255), 120))
    place(frame, spr, W / 2 - 60, 640 + sz * 8.25)
    # phone in the foreground with UI
    mode = "calling" if (lt % 1.6) < 1.0 else "failed"
    scr = phone_screen(320, 260, mode, t, lt % 1.6, battery=74)
    draw_big_phone(frame, W / 2 + 190, 1240 - 30 * p, 0.85, scr, ang=4, sleeve=tuple(int(c * 0.5) for c in HERO["top"]))
    paste_glow(frame, W / 2 + 150, 1350, 340, (120, 170, 255), 50)
    return frame


def shot_fridge(t):
    a, b = SC[4], T["fridge_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    frame = KIT["bg"].copy()
    x0, y0, x1, y1 = FR
    iw, ih = x1 - x0, y1 - y0
    openp = ease(prog(lt, 0.25, 0.95))
    # interior: dark, revealed by the phone light circle sweeping
    lx = lerp(0.3, 0.75, ease(prog(lt, 0.9, 2.6))) * iw
    ly = lerp(0.4, 0.8, ease(prog(lt, 0.9, 2.6))) * ih
    yy, xx = np.mgrid[0:ih, 0:iw].astype(np.float32)
    m = np.clip(1 - np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2) / 300, 0, 1) ** 1.3 * clamp((lt - 0.7) / 0.3)
    lit = np.asarray(KIT["inter_lit"]).astype(np.float32)
    dk = np.asarray(KIT["inter_dark"]).astype(np.float32)
    inter = dk + (lit - dk) * m[..., None]
    inter = Image.fromarray(inter.astype(np.uint8), "RGBA")
    frame.alpha_composite(inter, (x0, y0))
    d = ImageDraw.Draw(frame)
    # door (hinge on the right). front face shrinks, inner side swings out
    fw = iw * (1 - openp)
    dc = (186, 184, 178)
    dk_c = tuple(int(c * 0.25) for c in dc)
    d.rectangle([x1 - fw, y0, x1, y1], fill=tuple(int(c * 0.28) for c in dc))
    if fw > 30:
        d.rectangle([x1 - fw + 20, y0 + 420, x1 - fw + 34, y0 + 640], fill=(40, 42, 50))
    sw_ = 230 * openp
    d.polygon([(x1, y0 - 10), (x1 + sw_, y0 - 60 * openp), (x1 + sw_, y1 + 60 * openp), (x1, y1)],
              fill=(52, 54, 60))
    if openp > 0.3:
        for k in range(4):
            yy0 = y0 + 300 + k * 230
            d.rectangle([x1 + 20 * openp, yy0, x1 + sw_ - 20, yy0 + 18], fill=(70, 74, 80))
    # hero on the left, holding the phone towards the fridge
    raise_p = ease(prog(lt, 0.5, 1.0))
    pose = dict(view="front", turn=0.55, eye=(1, 0.3), mouth="worried" if lt > 1.6 else "flat", brows=0.6,
                blink=blink_amount(t, 6), breath=t * 2.6,
                hands={"right": (lerp(1.6, 3.6, raise_p), lerp(-3.4, -6.0, raise_p)), "left": (-1.6, -3.6)},
                phone="right", phone_glow=True, arms_front=True)
    spr = hero(pose, 110, light=(0.38, 0.43, 0.6), glow=(3.6, -6.4, 4.5, (130, 180, 255), 120))
    place(frame, spr, 260, 1880)
    # light cone from phone into the fridge
    if lt > 0.7:
        cone = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(cone).polygon([(660, 1220), (x0 + lx - 160, y0 + ly - 200), (x0 + lx + 160, y0 + ly + 200)],
                                     fill=(170, 200, 255, 30))
        frame.alpha_composite(cone.filter(ImageFilter.GaussianBlur(30)))
    return frame


def shot_hall_walk(t):
    a, b = T["fridge_end"], T["hall_end"]
    p = prog(t, a, b)
    frame = HALL["bg"].copy()
    fy = lerp(1880, 1460, ease(p))
    sc = lerp(78, 46, ease(p))
    pose = dict(view="back", walk=t * 6.5, breath=t * 2.6, phone="right", phone_glow=True,
                hands={"right": (1.4, -5.0)})
    spr = hero(pose, sc, light=(0.3, 0.33, 0.48), rim=("left", (180, 160, 120), 0.3))
    place(frame, spr, 540, fy)
    paste_glow(frame, 540 + 1.4 * sc, fy - 5.0 * sc, 260 * sc / 78, (120, 170, 255), 70)
    # emergency light flicker
    paste_glow(frame, 540, 603, 70, (255, 230, 170), int(150 + 40 * noise1(t * 9, 2)))
    return frame


def shot_panel(t):
    a, b = T["hall_end"], T["panel_end"]
    lt = t - a
    frame = Image.new("RGBA", (W, H), (40, 42, 48, 255))
    d = ImageDraw.Draw(frame)
    z = 1 + 0.05 * lt
    for x in range(0, W, 6):
        c = 70 + int(10 * noise1(x * 0.05, 9))
        d.line([(x, 0), (x, H)], fill=(c, c + 2, c + 8), width=6)
    cx, cy = 540, 860
    d.rounded_rectangle([cx - 190 * z, cy - 380 * z, cx + 190 * z, cy + 380 * z], radius=30, fill=(120, 124, 132))
    d.rounded_rectangle([cx - 170 * z, cy - 360 * z, cx + 170 * z, cy + 360 * z], radius=24, fill=(150, 154, 162))
    # dark floor display
    d.rounded_rectangle([cx - 140 * z, cy - 320 * z, cx + 140 * z, cy - 180 * z], radius=12, fill=(14, 14, 16))
    presses = [0.6, 1.25]
    pressed = any(0 <= lt - pt < 0.18 for pt in presses)
    for i, by in enumerate((cy - 20 * z, cy + 200 * z)):
        d.ellipse([cx - 90 * z, by - 90 * z, cx + 90 * z, by + 90 * z], fill=(96, 98, 106))
        rr = (66 if not (pressed and i == 1) else 58) * z
        d.ellipse([cx - rr, by - rr, cx + rr, by + rr], fill=(176, 178, 186))
        if i == 0:
            d.polygon([(cx, by - 30 * z), (cx - 28 * z, by + 18 * z), (cx + 28 * z, by + 18 * z)], fill=(70, 72, 80))
        else:
            d.polygon([(cx, by + 30 * z), (cx - 28 * z, by - 18 * z), (cx + 28 * z, by - 18 * z)], fill=(70, 72, 80))
    # finger: moves in from lower right, presses twice
    tgt = (cx + 10, cy + 200 * z)
    ph = 0.0
    for pt in presses:
        ph = max(ph, 1 - abs(lt - pt) / 0.3)
    approach = ease(prog(lt, 0, 0.5))
    fx = lerp(W + 200, tgt[0] + 20, approach) + (1 - ph) * 70
    fy = lerp(H, tgt[1] + 10, approach) + (1 - ph) * 80
    hand = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hand)
    sk = HERO["skin"]
    dh.line([(fx + 170, fy + 260), (fx + 640, fy + 1100)], fill=HERO["top"], width=300)      # sleeve
    dh.ellipse([fx + 40, fy + 120, fx + 300, fy + 380], fill=sk)                          # fist
    for k in range(3):
        dh.ellipse([fx + 40 + k * 18, fy + 230 + k * 50, fx + 150 + k * 18, fy + 300 + k * 50], fill=HERO["skin_sh"])
        dh.ellipse([fx + 46 + k * 18, fy + 226 + k * 50, fx + 152 + k * 18, fy + 292 + k * 50], fill=sk)
    dh.line([(fx + 110, fy + 190), (fx, fy)], fill=sk, width=78)                               # index finger
    dh.ellipse([fx - 39, fy - 39, fx + 39, fy + 39], fill=sk)
    dh.ellipse([fx - 22, fy - 26, fx + 14, fy + 4], fill=(250, 226, 214))                     # nail
    frame.alpha_composite(tint(hand, (0.55, 0.6, 0.78)))
    frame = tint(frame, (0.45, 0.5, 0.66))
    paste_glow(frame, fx, fy - 200, 500, (120, 170, 255), 50)
    return frame


def shot_react(t):
    a, b = T["panel_end"], T["react_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    frame = HALL["bg"].copy()
    frame = camera(frame, 540, 1000, 1.9).filter(ImageFilter.GaussianBlur(6))
    sz = lerp(150, 168, p)
    look = ease(prog(lt, 0.6, 1.4))
    pose = dict(view="front", turn=lerp(0, -0.7, look), eye=(lerp(0, -1, look), 0.1), mouth="worried",
                brows=lerp(0.5, 1.0, look), blink=blink_amount(t, 7), breath=t * 3.0,
                hands={"right": (1.8, -4.6), "left": (-1.8, -3.6)}, phone="right", phone_glow=True, arms_front=True)
    spr = hero(pose, sz, light=(0.4, 0.44, 0.6), glow=(1.8, -5.2, 4.0, (120, 175, 255), 100),
               rim=("left", (200, 70, 60), 0.6 * look))
    place(frame, spr, W / 2 + 60, 1460 + sz * 3.6)
    # red EXIT glow from the left as he looks at the stairwell
    frame.alpha_composite(radial(W, H, -100, 700, 900, (255, 40, 30), int(80 * look), 1.6))
    return frame


def shot_stairs(t):
    a, b = T["react_end"], SC[5]
    p = ease(prog(t, a, b))
    frame = camera(STAIRS, lerp(540, 470, p), lerp(960, 820, p), lerp(1.0, 1.45, p))
    flick = 0.85 + 0.15 * noise1(t * 11, 4)
    frame = tint(frame, (flick, flick, flick))
    return frame


def shot_map(t):
    a, b = SC[5], T["nyc"]
    lt = t - a
    frame = MAP["base"].copy()
    fade = ease(prog(lt, 0, 0.6))
    # affected region: orange wash that spreads from Ohio
    rp = ease(prog(t, Ls(13) + 0.6, Ls(13) + 4.5))
    if rp > 0:
        ox, oy = ll(-81.7, 41.5)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        spread = np.clip((rp * 900 - np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2)) / 120, 0, 1)
        a_ = MAP["region"] * spread * 0.55
        ov = np.zeros((H, W, 4), np.uint8)
        ov[..., 0], ov[..., 1], ov[..., 2] = 255, 120, 20
        ov[..., 3] = (a_ * 255).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(ov, "RGBA"))
    frame.alpha_composite(MAP["lines"])
    d = ImageDraw.Draw(frame)
    fl = font(BEBAS, 34)
    t0 = Ls(13) + 0.8
    for i, (name, lon, lat) in enumerate(CITIES_OFF):
        x, y = ll(lon, lat)
        toff = t0 + i * 0.22
        if t < toff:
            paste_glow(frame, x, y, 46, (255, 220, 140), 230)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 240, 200))
        else:
            k = clamp((t - toff) / 0.3)
            if k < 1:
                paste_glow(frame, x, y, 46, (255, 220, 140), int(230 * (1 - k)))
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(60, 64, 80), outline=(255, 140, 26), width=2)
        if name in LABELS:
            d.text((x + 12, y - 4), name, font=fl, fill=(230, 230, 230), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    for name, lon, lat in CITIES_ON:
        x, y = ll(lon, lat)
        paste_glow(frame, x, y, 40, (255, 220, 140), 180)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 240, 200))
    d.text((W - 40, ll(0, LAT0)[1] - 30), "SIMPLIFIED MAP • APPROXIMATE AREA", font=font(BEBAS, 32), fill=(150, 156, 170),
           anchor="rm")
    d.text((40, ll(0, LAT1)[1] + 40), "CANADA", font=font(BEBAS, 40), fill=(140, 150, 170), anchor="lm")
    d.text((70, ll(-87.0, 40.0)[1]), "UNITED STATES", font=font(BEBAS, 40), fill=(140, 150, 170), anchor="lm")
    if fade < 1:
        frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - fade)))))
    return frame


def shot_nyc(t):
    a, b = T["nyc"], SC[6]
    p = ease(prog(t, a, b))
    frame = camera(NYC, 540, 1000, lerp(1.05, 1.2, p))
    return frame


def shot_night_window(t):
    a, b = SC[6], T["night_window_end"]
    p = ease(prog(t, a, b))
    tod = lerp(0.55, 1.0, ease(prog(t, a, a + 2.8)))
    cx, cy, zoom = lerp(380, 380, p), lerp(1120, 1050, p), lerp(1.55, 1.9, p)
    frame = room_frame(t, "night", cx, cy, zoom, tod=tod)
    to = room_cam_to(cx, cy, zoom)
    hx, hy, s = to(380, 1760)
    pose = dict(view="back", breath=t * 2.4, hands={"right": (1.4, -5.0)}, phone="right", phone_glow=True)
    place(frame, hero(pose, 64 * s, light=(0.2, 0.22, 0.36), rim=("left", (120, 140, 200), 0.7)), hx, hy)
    return frame


def shot_phone_low(t):
    a, b = T["night_window_end"], T["phone_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    bg = room_frame(t, "night", 380, 900, 2.6, tod=1.0).filter(ImageFilter.GaussianBlur(16))
    frame = tint(bg, (0.6, 0.6, 0.7))
    bat = 7
    scr = phone_screen(320, 260, "battery", t, lt, battery=bat)
    draw_big_phone(frame, W / 2, 1050 - 40 * p, lerp(0.95, 1.05, p), scr, ang=-3 + 2 * noise1(t * 0.8, 6),
                   sleeve=tuple(int(c * 0.35) for c in HERO["top"]), hand_col=tuple(int(c * 0.55) for c in HERO["skin"]))
    paste_glow(frame, W / 2, 800, 520, (120, 170, 255), 60)
    return frame


def shot_hear(t):
    a, b = T["phone_end"], SC[7]
    lt = t - a
    p = ease(prog(t, a, b))
    bg = room_frame(t, "night", 600, 1100, 2.2, tod=1.0).filter(ImageFilter.GaussianBlur(10))
    frame = tint(bg, (0.75, 0.75, 0.85))
    sz = lerp(160, 190, p)
    turn = ease(prog(lt, 0.5, 1.6))
    pose = dict(view="front", turn=lerp(0, 0.75, turn), eye=(lerp(0, 1, turn), 0), mouth="small_o" if lt > 0.4 else "worried",
                brows=1.0, brows_up=0.4 * turn, eyes_wide=0.5 * turn, blink=0 if lt > 0.3 else blink_amount(t, 8),
                breath=t * 3.4, hands={"right": (1.2, -4.4), "left": (-1.8, -3.6)}, phone="right", phone_glow=True,
                arms_front=True)
    spr = hero(pose, sz, light=LIGHT_NIGHT, glow=(1.2, -5.4, 3.6, (120, 175, 255), 80),
               rim=("left", (110, 140, 220), 0.6))
    place(frame, spr, W / 2 - 20, 1480 + sz * 3.6)
    return frame


def door_layer(frame, openp, t, boy_vis=False, knock_shake=0.0):
    """Front door. openp 0 closed .. 1 open (hinge on the left, swings inward)."""
    x0, y0, x1, y1 = DOOR
    d = ImageDraw.Draw(frame)
    if openp > 0:
        hall = OUTER.copy()
        if boy_vis:
            # boy standing in the doorway with flashlight
            bl = boy(dict(view="front", eye=(0, -1), mouth="worried", brows=1.0, blink=blink_amount(t, 9),
                          breath=t * 3.8, flashlight="right", hands={"right": (1.1, -3.9)}),
                     68, light=(0.42, 0.42, 0.5), glow=(1.1, -5.0, 3.0, (255, 220, 150), 110))
            place(hall, bl, hall.width / 2, hall.height - 20)
            paste_glow(hall, hall.width / 2 + 75, hall.height - 20 - 4.8 * 68, 150, (255, 236, 190), 200)
        frame.alpha_composite(hall, (x0, y0))
        if boy_vis:
            # flashlight beam spilling into the apartment
            beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bx, by = x0 + (x1 - x0) / 2 + 75, y1 - 20 - 4.8 * 68
            wob = noise1(t * 1.5, 11) * 60
            ImageDraw.Draw(beam).polygon([(bx, by), (bx - 380 + wob, H), (bx + 420 + wob, H)], fill=(255, 230, 170, 40))
            frame.alpha_composite(beam.filter(ImageFilter.GaussianBlur(24)))
    # door panel
    shake = knock_shake * math.sin(t * 90) * 3
    dw = (x1 - x0) * (1 - openp)
    grow = 120 * openp
    col = (32, 24, 20) if openp == 0 else (28, 22, 18)
    pts = [(x0 + shake, y0), (x0 + dw + shake, y0 - grow * 0.3), (x0 + dw + shake, y1 + grow * 0.3), (x0 + shake, y1)]
    if dw > 2:
        d.polygon(pts, fill=col)
        if openp < 0.5:
            # panels, peephole, handle
            for (py0, py1) in ((0.08, 0.45), (0.55, 0.92)):
                d.rectangle([x0 + dw * 0.12 + shake, y0 + (y1 - y0) * py0, x0 + dw * 0.88 + shake, y0 + (y1 - y0) * py1],
                            outline=(22, 16, 14), width=6)
            hx = x0 + dw * 0.86 + shake
            d.ellipse([hx - 16, 1040, hx + 16, 1072], fill=(110, 96, 60))
            d.ellipse([x0 + dw / 2 - 8 + shake, 820, x0 + dw / 2 + 8 + shake, 836], fill=(60, 60, 60))
    # light leaking under the closed door (flashlight in the hallway)
    if openp == 0:
        k = clamp((t - (T["knock1"] - 0.8)) / 0.6)
        if k > 0:
            fl = (0.6 + 0.4 * noise1(t * 3, 12)) * k
            d.rectangle([x0 + 10, y1 - 6, x1 - 10, y1], fill=(int(255 * fl), int(220 * fl), int(150 * fl)))
            paste_glow(frame, (x0 + x1) / 2 + noise1(t, 13) * 60, y1, 200, (255, 220, 150), int(90 * fl))


def shot_door_approach(t):
    a, b = SC[7], T["door_open"]
    lt = t - a
    p = ease(prog(t, a, T["knock1"] - 0.2))
    frame = ENTRY["bg"].copy()
    ks = max([clamp(1 - abs(t - kt) / 0.12) for kt in (T["knock1"], T["knock2"], T["knock3"])])
    door_layer(frame, 0.0, t, knock_shake=ks)
    frame = camera(frame, 540, 1000, lerp(1.0, 1.25, ease(prog(t, a, b))))
    walking = t < T["knock1"] - 0.3
    sc = lerp(96, 80, p)
    fy = lerp(2120, 1990, p)
    pose = dict(view="back", walk=(t * 5.5) if walking else None, breath=t * 3.6,
                hands={"right": (1.4, -5.0)}, phone="right", phone_glow=True)
    place(frame, hero(pose, sc, light=(0.24, 0.27, 0.42), rim=("right", (120, 140, 200), 0.5)), 540, fy)
    return frame


def shot_door_open(t):
    a, b = T["door_open"], T["boy_close"]
    openp = ease(prog(t, a + 0.3, a + 1.6))
    frame = ENTRY["bg"].copy()
    door_layer(frame, openp, t, boy_vis=True)
    frame = camera(frame, 540, 1000, lerp(1.25, 1.45, ease(prog(t, a, b))))
    # hero's hand on the door edge / hero at the side, back view
    pose = dict(view="back", breath=t * 3.6, hands={"left": (-1.6, -4.6)})
    place(frame, hero(pose, 92, light=(0.24, 0.27, 0.42), rim=("left", (255, 220, 150), 0.6 * openp)), 860, 2050)
    return frame


def boy_close(t, lt, raise_p=0.0, sz=230):
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    bg = OUTER.resize((W, int(W * OUTER.height / OUTER.width))).filter(ImageFilter.GaussianBlur(10))
    frame.alpha_composite(bg.crop((0, 0, W, min(H, bg.height))), (0, 0))
    pose = dict(view="front", eye=(lerp(0, 0.2, raise_p), -1), mouth="worried", brows=1.0, blink=blink_amount(t, 9),
                breath=t * 4.0, flashlight="left", hands={"left": (-1.4, -3.9),
                                                          "right": (lerp(1.4, 0.9, raise_p), lerp(-3.2, -6.6, raise_p))},
                phone="right" if raise_p > 0.05 else None, phone_glow=True, phone_scale=1.5, arms_front=raise_p > 0.3)
    tremble = noise1(t * 9, 14) * 3
    spr = boy(pose, sz, light=(0.5, 0.48, 0.52), glow=(-1.4, -5.2, 3.6, (255, 220, 150), 130),
              rim=("right", (120, 150, 230), 0.5))
    fy = 830 + 7.15 * sz
    place(frame, spr, W / 2 + tremble, fy)
    paste_glow(frame, W / 2 - 1.4 * sz, fy - 4.9 * sz, 220, (255, 240, 200), 230)
    return frame


def shot_boy_close(t):
    a, b = T["boy_close"], SC[8]
    p = ease(prog(t, a, b))
    frame = boy_close(t, t - a, 0.0, lerp(210, 235, p))
    return frame


def shot_boy_raise(t):
    a, b = SC[8], T["raise_end"]
    raise_p = ease(prog(t, a + 0.6, b - 0.3))
    return boy_close(t, t - a, raise_p, 235)


def shot_message(t):
    a, b = T["raise_end"], T["msg_end"]
    lt = t - a
    p = ease(prog(t, a, b))
    frame = boy_close(t, 0, 1.0, 235).filter(ImageFilter.GaussianBlur(18))
    frame = tint(frame, (0.45, 0.45, 0.5))
    scr = phone_screen(340, 280, "message", t, max(0, lt - 0.35))
    tremble = noise1(t * 8, 15) * 6
    draw_big_phone(frame, W / 2 + tremble, 900, lerp(1.3, 1.42, p), scr, ang=2 + noise1(t * 2, 16) * 1.5,
                   hand_col=tuple(int(c * 0.7) for c in BOY["skin"]), sleeve=BOY["top"])
    paste_glow(frame, W / 2, 760, 500, (140, 190, 255), 60)
    return frame


def shot_final_face(t):
    a, b = T["msg_end"], T["black"]
    lt = t - a
    p = ease(prog(t, a, b))
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    bg = ENTRY["bg"].filter(ImageFilter.GaussianBlur(16))
    frame.alpha_composite(tint(bg, (0.6, 0.6, 0.7)))
    sz = lerp(230, 330, p)
    read = lt < 1.0
    ex = (math.sin(lt * 7) * 0.8 if read else lerp(0, -1, ease(prog(lt, 1.6, 2.1))))
    widen = ease(prog(lt, 0.8, 1.2))
    pose = dict(view="front", turn=lerp(0, -0.45, ease(prog(lt, 1.7, 2.4))), eye=(ex, lerp(0.5, 0, widen)),
                mouth="small_o" if widen > 0.5 else "flat", brows=lerp(0.4, 1.0, widen), brows_up=0.6 * widen,
                eyes_wide=widen, blink=0.0, breath=t * 4.0)
    spr = hero(pose, sz, light=(0.36, 0.38, 0.5), glow=(0, -7.0, 3.4, (255, 220, 160), 120),
               rim=("left", (255, 60, 40), 0.35 * ease(prog(lt, 1.7, 2.6))))
    place(frame, spr, W / 2, 860 + 8.25 * sz)
    return frame


def shot_black(t):
    return Image.new("RGBA", (W, H), (0, 0, 0, 255))


SHOTS = [
    (SC[1], SC[2], shot_aerial, "cut"),
    (SC[2], T["tv_insert"], shot_room_lit, "fade"),
    (T["tv_insert"], T["tv_end"], shot_tv, "cut"),
    (T["tv_end"], SC[3], shot_room_dark, "cut"),
    (SC[3], T["walk_end"], shot_walk_to_window, "cut"),
    (T["walk_end"], T["pov_end"], shot_window_pov, "fade"),
    (T["pov_end"], SC[4], shot_call, "cut"),
    (SC[4], T["fridge_end"], shot_fridge, "fade"),
    (T["fridge_end"], T["hall_end"], shot_hall_walk, "cut"),
    (T["hall_end"], T["panel_end"], shot_panel, "cut"),
    (T["panel_end"], T["react_end"], shot_react, "cut"),
    (T["react_end"], SC[5], shot_stairs, "cut"),
    (SC[5], T["nyc"], shot_map, "glitch"),
    (T["nyc"], SC[6], shot_nyc, "fade"),
    (SC[6], T["night_window_end"], shot_night_window, "glitch"),
    (T["night_window_end"], T["phone_end"], shot_phone_low, "cut"),
    (T["phone_end"], SC[7], shot_hear, "cut"),
    (SC[7], T["door_open"], shot_door_approach, "cut"),
    (T["door_open"], T["boy_close"], shot_door_open, "cut"),
    (T["boy_close"], SC[8], shot_boy_close, "cut"),
    (SC[8], T["raise_end"], shot_boy_raise, "cut"),
    (T["raise_end"], T["msg_end"], shot_message, "cut"),
    (T["msg_end"], T["black"], shot_final_face, "cut"),
    (T["black"], END + 1, shot_black, "cut"),
]

# ====================================================================== HUD

HUD_STATES = [
    # (time, dict) values change only when the story justifies it
    (SC[2] + 0.5, dict(DAY="1", TIME="16:10", FLOOR="41", POWER="ON", BATTERY=82)),
    (TB, dict(POWER="OFF")),
    (SC[3] + 0.2, dict(TIME="16:25", SIGNAL="UNSTABLE", BATTERY=74)),
    (SC[4] + 0.3, dict(TIME="17:05", FOOD="6 DAYS", WATER="12 L", BATTERY=63)),
    (SC[6] + 0.3, dict(TIME="22:48", FOOD="5 DAYS", WATER="10 L", BATTERY=7)),
    (SC[7] + 0.2, dict(TIME="22:51")),
]
HUD_VISIBLE = [(SC[2] + 0.5, SC[5] - 0.1), (SC[6] + 0.3, T["boy_close"])]
HUD_ORDER = ["DAY", "TIME", "FLOOR", "POWER", "SIGNAL", "FOOD", "WATER", "BATTERY"]


def hud_state(t):
    st, changed = {}, {}
    for ts, upd in HUD_STATES:
        if t >= ts:
            for k, v in upd.items():
                if st.get(k) != v:
                    changed[k] = ts
                st[k] = v
    return st, changed


def draw_hud(frame, t):
    vis = 0.0
    for a, b in HUD_VISIBLE:
        vis = max(vis, min(prog(t, a, a + 0.35), 1 - prog(t, b - 0.25, b)))
    if vis <= 0:
        return
    st, changed = hud_state(t)
    rows = [k for k in HUD_ORDER if k in st]
    x0, y0 = 40, 190
    rh = 46
    w = 360
    hgt = 22 + rh * len(rows) + 10
    panel = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle([0, 0, w - 1, hgt - 1], radius=14, fill=(8, 12, 22, 175), outline=(255, 140, 26, 200), width=3)
    d.rectangle([0, 14, 6, hgt - 14], fill=(255, 140, 26, 230))
    fl, fv = font(BEBAS, 36), font(ANTON, 34)
    for i, k in enumerate(rows):
        y = 18 + i * rh + rh / 2
        v = st[k]
        age = t - changed.get(k, -99)
        flash = age < 1.2 and (int(age * 6) % 2 == 0)
        crit = (k == "BATTERY" and v < 15) or (k == "POWER" and v == "OFF") or (k == "SIGNAL")
        label = "PHONE" if k == "BATTERY" else k
        d.text((22, y), label, font=fl, fill=(200, 205, 215, 255), anchor="lm")
        if k == "BATTERY":
            bx = 168
            d.rectangle([bx, y - 13, bx + 64, y + 13], outline=(230, 230, 230, 255), width=3)
            d.rectangle([bx + 64, y - 6, bx + 70, y + 6], fill=(230, 230, 230, 255))
            col = (255, 50, 40, 255) if v < 15 else (255, 140, 26, 255) if v < 70 else (120, 220, 120, 255)
            if not (v < 15 and int(t * 2.5) % 2):
                d.rectangle([bx + 4, y - 9, bx + 4 + 56 * v / 100, y + 9], fill=col)
            txt = f"{v}%"
            d.text((w - 22, y), txt, font=fv, fill=(255, 60, 50, 255) if v < 15 else (255, 255, 255, 255), anchor="rm")
        else:
            col = (255, 140, 26, 255) if (crit or flash) else (255, 255, 255, 255)
            if k == "POWER" and v == "OFF":
                col = (255, 70, 50, 255) if not flash else (255, 200, 60, 255)
            d.text((w - 22, y), v, font=fv, fill=col, anchor="rm")
    if vis < 1:
        panel.putalpha(panel.split()[3].point(lambda a: int(a * vis)))
    frame.alpha_composite(panel, (x0, y0))


# ====================================================================== SUBTITLES / TITLES

def parse_words(sub):
    words = []
    hl = False
    for tok in sub.split(" "):
        s = tok
        start_hl = s.startswith("*") or s.startswith("\"*") or s.startswith("*\"")
        if s.startswith("*"):
            hl = True
            s = s[1:]
        w_hl = hl
        if s.endswith("*") or s.endswith("*\"") or "*" in s:
            if s.replace("\"", "").endswith("*"):
                hl = False
        s = s.replace("*", "")
        words.append((s.upper(), w_hl))
    return words


def build_chunks():
    chunks = []
    for l in LINES:
        words = parse_words(l["sub"])
        # group into chunks of <= 3 words (or <= 16 chars)
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 15 or w[0].endswith((".", ",", "?", ":")):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        total = sum(sum(len(x[0]) + 2 for x in g) for g in groups)
        t = l["start"]
        for g in groups:
            dur = l["dur"] * sum(len(x[0]) + 2 for x in g) / total
            chunks.append(dict(start=t, end=t + dur, words=g, scene=l["scene"]))
            t += dur
    # hold each chunk until the next one starts (max +0.5s)
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1]["start"] if i + 1 < len(chunks) else c["end"] + 0.6
        c["end"] = min(nxt, c["end"] + 0.5)
    return chunks


CHUNKS = build_chunks()


def draw_sub(frame, t):
    for c in CHUNKS:
        if c["start"] <= t < c["end"]:
            break
    else:
        return
    if c["scene"] == 8 and c["words"][0][0] == "TO":
        return  # final card handles "to be continued"
    age = t - c["start"]
    pop = 1 + 0.12 * (1 - ease_out(age / 0.15)) if age < 0.15 else 1.0
    size = int(104 * pop)
    f = font(ANTON, size)
    # layout: up to 2 lines
    words = c["words"]
    d = ImageDraw.Draw(frame)
    space = size * 0.28
    widths = [d.textlength(w, font=f) for w, _ in words]
    lines, cur, cw = [], [], 0
    for (wd, hl), wpx in zip(words, widths):
        if cur and cw + space + wpx > 900:
            lines.append((cur, cw))
            cur, cw = [], 0
        cur.append((wd, hl, wpx))
        cw += (space if cw else 0) + wpx
    lines.append((cur, cw))
    lines = lines[:2]
    y = 1390 - (len(lines) - 1) * size * 0.58
    for ln, lw in lines:
        x = W / 2 - lw / 2
        for wd, hl, wpx in ln:
            d.text((x, y), wd, font=f, fill=ORANGE if hl else (255, 255, 255), anchor="lm", stroke_width=9,
                   stroke_fill=(0, 0, 0))
            x += wpx + space
        y += size * 1.16


def title_text(frame, t, text, a, b, y, size, color=(255, 255, 255), sub=None, sub_color=ORANGE, sub_size=None,
               font_path=None):
    if not (a <= t < b):
        return
    k = min(ease(prog(t, a, a + 0.4)), 1 - ease(prog(t, b - 0.35, b)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(font_path or ANTON, size)
    dy = (1 - k) * 30
    d.text((W / 2, y + dy), text, font=f, fill=color, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    if sub:
        d.text((W / 2, y + size * 0.85 + dy), sub, font=font(BEBAS, sub_size or int(size * 0.5)), fill=sub_color,
               anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    if k < 1:
        layer.putalpha(layer.split()[3].point(lambda v: int(v * k)))
    frame.alpha_composite(layer)


def draw_titles(frame, t):
    # scene 1 date stamp
    title_text(frame, t, "AUGUST 14, 2003", 0.25, 5.4, 330, 112, sub="4:10 PM", sub_size=60)
    # scene 5 historical overlays
    if SC[5] <= t < SC[6]:
        hb = min(ease(prog(t, SC[5] + 0.4, SC[5] + 0.8)), 1 - ease(prog(t, SC[6] - 0.3, SC[6])))
        if hb > 0:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle([W / 2 - 230, 168, W / 2 + 230, 228], radius=10, fill=(255, 140, 26, 230))
            d.text((W / 2, 199), "REAL HISTORICAL EVENT", font=font(BEBAS, 46), fill=(10, 10, 14), anchor="mm")
            layer.putalpha(layer.split()[3].point(lambda v: int(v * hb)))
            frame.alpha_composite(layer)
        cnt = Ls(13) + 3.6
        title_text(frame, t, "AUGUST 14, 2003", SC[5] + 0.6, cnt, 320, 104, sub="BLACKOUT BEGINS \u2022 4:10 PM EDT",
                   sub_size=48)
        if cnt <= t < T["nyc"]:
            k = ease_out(prog(t, cnt, cnt + 1.6))
            n = int(50_000_000 * k / 10000) * 10000
            title_text(frame, t, f"{n:,}", cnt, T["nyc"], 320, 140, color=ORANGE, sub="PEOPLE (APPROX.)", sub_color=WHITE,
                       sub_size=50)
        title_text(frame, t, "UNITED STATES + CANADA", Ls(13) + 6.4, T["nyc"], 500, 64,
                   sub="8 U.S. STATES + ONTARIO", sub_color=(200, 205, 215), sub_size=42)
        title_text(frame, t, "NEW YORK CITY", T["nyc"] + 0.2, SC[6] - 0.1, 330, 96, sub="NIGHT OF AUGUST 14, 2003",
                   sub_size=48)
    # ending card
    if t >= T["black"]:
        k = ease(prog(t, Ls(25) - 0.05, Ls(25) + 0.4))
        if k > 0:
            title_text(frame, t, "TO BE CONTINUED...", Ls(25) - 0.05, END + 5, 860, 92)
        title_text(frame, t, "PART 2?", Ls(25) + 0.7, END + 5, 1060, 210, color=ORANGE)


# ====================================================================== frame assembly

def shot_at(t):
    for i, (a, b, fn, tr) in enumerate(SHOTS):
        if a <= t < b:
            return i
    return len(SHOTS) - 1


def make_frame(fi):
    t = fi / FPS
    i = shot_at(t)
    a, b, fn, tr = SHOTS[i]
    frame = fn(t)
    if frame.mode != "RGBA":
        frame = frame.convert("RGBA")
    # transitions at the start of a shot
    lt = t - a
    if tr == "fade" and lt < 0.4 and i > 0:
        prev = SHOTS[i - 1][2](a - 1e-3).convert("RGBA")
        frame = Image.blend(prev, frame, ease(lt / 0.4))
    elif tr == "glitch" and lt < 0.3:
        arr = np.asarray(frame).copy()
        rng = np.random.default_rng(fi)
        for _ in range(14):
            y = rng.integers(0, H - 40)
            hgt = rng.integers(8, 60)
            arr[y:y + hgt] = np.roll(arr[y:y + hgt], rng.integers(-120, 120), axis=1)
        arr[..., 0] = np.roll(arr[..., 0], 8, axis=1)
        frame = Image.fromarray(arr, "RGBA")
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - lt / 0.3)))))
    # global look: vignette + grain
    frame.alpha_composite(VIG)
    g = GRAIN[fi % len(GRAIN)]
    arr = np.asarray(frame).astype(np.float32)
    gg = np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)[:H, :W]
    arr[..., :3] += gg[..., None] * 5.0
    frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    draw_hud(frame, t)
    draw_titles(frame, t)
    draw_sub(frame, t)
    return frame.convert("RGB").tobytes()


def main():
    args = sys.argv[2:]
    if args and args[0] == "--preview":
        out = os.path.join(BUILD, "preview")
        os.makedirs(out, exist_ok=True)
        for ts in args[1].split(","):
            fi = int(float(ts) * FPS)
            Image.frombytes("RGB", (W, H), make_frame(fi)).save(os.path.join(out, f"f_{float(ts):06.2f}.png"))
        print("ok")
        return
    n = int(END * FPS)
    s0 = 0
    if args and args[0] == "--range":
        s0, n = int(float(args[1]) * FPS), int(float(args[2]) * FPS)
    out_path = os.path.join(BUILD, "video_silent.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", out_path], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, buf in enumerate(pool.imap(make_frame, range(s0, n), chunksize=4)):
            ff.stdin.write(buf)
            if k % 150 == 0:
                print(f"frame {s0 + k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", out_path)


if __name__ == "__main__":
    main()
