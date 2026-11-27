"""Shared drawing utilities, palette and the two recurring characters.

All characters are drawn procedurally from one function each, so their
design (proportions, colors, hair, clothing) is identical in every shot.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30

FONT_DIR = os.environ.get("FONT_DIR", "/tmp/claude-0/build")
ANTON = os.path.join(FONT_DIR, "Anton.ttf")
BEBAS = os.path.join(FONT_DIR, "Bebas.ttf")
_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# ---------------------------------------------------------------- palette
NAVY = (14, 22, 40)
NAVY2 = (24, 34, 58)
CHARCOAL = (40, 42, 48)
BROWN = (92, 64, 48)
ORANGE = (255, 140, 26)
YELLOW = (255, 214, 110)
WHITE = (245, 245, 240)

# ---------------------------------------------------------------- easing / math


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def prog(t, a, b):
    """Linear 0..1 progress of t between a and b."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def lerpc(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def noise1(x, seed=0):
    """Smooth 1D value noise in [-1,1]."""
    i = math.floor(x)
    f = x - i

    def h(n):
        n = (n * 374761393 + seed * 668265263) & 0xFFFFFFFF
        n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0
    return lerp(h(i), h(i + 1), f * f * (3 - 2 * f))


def blink_amount(t, seed=0):
    """Natural blinking: returns 0 (open) .. 1 (closed)."""
    period = 3.1 + (seed % 3) * 0.7
    ph = (t + seed * 1.37) % period
    if ph < 0.14:
        return math.sin(ph / 0.14 * math.pi)
    return 0.0


# ---------------------------------------------------------------- image helpers

def vgrad(w, h, stops):
    """Vertical gradient. stops: list of (pos0..1, (r,g,b))."""
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 1, 3), np.float32)
    for c in range(3):
        out[:, 0, c] = np.interp(ys[:, 0], [s[0] for s in stops], [s[1][c] for s in stops])
    return Image.fromarray(np.repeat(out, w, axis=1).astype(np.uint8), "RGB")


def radial(w, h, cx, cy, r, color, alpha=255, power=2.0):
    """RGBA radial glow."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(r, 1)
    a = np.clip(1 - d, 0, 1) ** power * alpha
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


from collections import OrderedDict

_radial_cache = OrderedDict()
_RADIAL_MAX = 160


def glow_sprite(r, color, alpha=255, power=2.0):
    """Radial glow sprite; cached at full alpha (bounded LRU), alpha applied per call."""
    key = (int(r), color, power)
    spr = _radial_cache.get(key)
    if spr is None:
        s = int(r) * 2 + 2
        spr = radial(s, s, s / 2, s / 2, r, color, 255, power)
        _radial_cache[key] = spr
        if len(_radial_cache) > _RADIAL_MAX:
            _radial_cache.popitem(last=False)
    else:
        _radial_cache.move_to_end(key)
    a = int(alpha)
    if a >= 255:
        return spr
    out = spr.copy()
    out.putalpha(spr.getchannel("A").point(lambda v, a=a: v * a // 255))
    return out


def paste_glow(img, x, y, r, color, alpha=255, power=2.0):
    g = glow_sprite(r, color, alpha, power)
    img.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2))) if _fits(img, g, x, y) else _paste_clipped(img, g, x - g.width / 2, y - g.height / 2)


def _fits(img, g, x, y):
    x0, y0 = x - g.width / 2, y - g.height / 2
    return x0 >= 0 and y0 >= 0 and x0 + g.width <= img.width and y0 + g.height <= img.height


def _paste_clipped(img, g, x0, y0):
    x0, y0 = int(x0), int(y0)
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(img.width, x0 + g.width), min(img.height, y0 + g.height)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    crop = g.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0))
    img.alpha_composite(crop, (cx0, cy0))


def paste_rgba(img, sprite, x0, y0):
    _paste_clipped(img, sprite, x0, y0)


def camera(world, cx, cy, zoom, out=(W, H), resample=Image.BILINEAR):
    """Crop a world image around (cx,cy) in world px at zoom (1 = world width
    maps to output width) and resize to output size."""
    ww, wh = world.size
    vw = ww / zoom
    vh = vw * out[1] / out[0]
    x0 = max(0.0, clamp(cx - vw / 2, 0, ww - vw))
    y0 = max(0.0, clamp(cy - vh / 2, 0, wh - vh))
    return world.resize(out, resample, box=(x0, y0, min(ww, x0 + vw), min(wh, y0 + vh)))


def world_to_screen(world_size, cx, cy, zoom, px, py, out=(W, H)):
    ww, wh = world_size
    vw = ww / zoom
    vh = vw * out[1] / out[0]
    x0 = clamp(cx - vw / 2, 0, ww - vw)
    y0 = clamp(cy - vh / 2, 0, wh - vh)
    s = out[0] / vw
    return (px - x0) * s, (py - y0) * s, s


def tint(img, mul, add=(0, 0, 0)):
    """Multiply RGB by mul (3 floats) and add, keeping alpha."""
    a = np.asarray(img).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array(mul, np.float32) + np.array(add, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), img.mode)


def vignette(w, h, strength=0.75):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.42
    a = np.clip((d - 0.35) / 0.65, 0, 1) ** 1.6 * 255 * strength
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def grain_tiles(n=8, seed=3):
    rng = np.random.default_rng(seed)
    tiles = []
    for _ in range(n):
        g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        tiles.append(g)
    return tiles


def ss_canvas(w, h, ss=2):
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def down(img, ss=2):
    return img.resize((img.width // ss, img.height // ss), Image.LANCZOS)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([min(box[0], box[2]), min(box[1], box[3]), max(box[0], box[2]), max(box[1], box[3])],
                        radius=r, fill=fill, outline=outline, width=width)


# ======================================================================
#  CHARACTERS
# ======================================================================
# Coordinates are in "units"; (0,0) is the point between the feet on the
# floor, y grows downward (so the head is at negative y). s = px per unit.

HERO = dict(
    skin=(243, 203, 172), skin_sh=(214, 166, 136),
    hair=(62, 40, 28), hair_hi=(92, 62, 44),
    top=(236, 178, 40), top_sh=(194, 136, 22), top_dark=(160, 108, 16),
    pants=(44, 48, 62), pants_sh=(32, 35, 46),
    shoe=(214, 214, 218), sole=(70, 70, 76),
    head_r=1.55, head_y=-8.25, shoulder_y=-6.55, shoulder_w=1.75, hem_y=-3.55,
    hip_w=1.45, leg_w=0.5, eye_rx=0.42, eye_ry=0.56, eye_dx=0.62, hood=True,
    tired=True, hair_style="hero",
)

BOY = dict(
    skin=(240, 198, 164), skin_sh=(208, 160, 128),
    hair=(118, 76, 42), hair_hi=(150, 102, 60),
    top=(54, 60, 78), top_sh=(40, 45, 60), top_dark=(30, 34, 46),
    pants=(36, 38, 48), pants_sh=(26, 28, 36),
    shoe=(70, 74, 86), sole=(30, 30, 34),
    head_r=1.62, head_y=-7.15, shoulder_y=-5.6, shoulder_w=1.35, hem_y=-3.0,
    hip_w=1.15, leg_w=0.5, eye_rx=0.46, eye_ry=0.6, eye_dx=0.64, hood=False,
    tired=False, hair_style="boy",
)


SISTER = dict(
    skin=(240, 198, 166), skin_sh=(208, 160, 130),
    hair=(108, 68, 38), hair_hi=(146, 98, 58),
    top=(52, 104, 108), top_sh=(38, 80, 84), top_dark=(28, 60, 64),
    pants=(58, 72, 104), pants_sh=(44, 54, 80),
    shoe=(220, 220, 224), sole=(80, 80, 86),
    head_r=1.5, head_y=-8.05, shoulder_y=-6.4, shoulder_w=1.55, hem_y=-3.5,
    hip_w=1.3, leg_w=0.46, eye_rx=0.44, eye_ry=0.58, eye_dx=0.6, hood=False,
    tired=False, hair_style="boy", long_hair=True, lashes=True,
)

SHADOW = dict(
    skin=(8, 8, 10), skin_sh=(6, 6, 8), hair=(6, 6, 8), hair_hi=(10, 10, 12),
    top=(10, 10, 12), top_sh=(8, 8, 10), top_dark=(6, 6, 8), pants=(8, 8, 10), pants_sh=(6, 6, 8),
    shoe=(8, 8, 10), sole=(6, 6, 8),
    head_r=1.45, head_y=-9.4, shoulder_y=-7.7, shoulder_w=2.1, hem_y=-4.2,
    hip_w=1.7, leg_w=0.6, eye_rx=0.4, eye_ry=0.5, eye_dx=0.6, hood=False, tired=False, hair_style="boy",
)


WORKER = dict(SHADOW)
WORKER.update(
    skin=(232, 186, 152), skin_sh=(200, 150, 120),
    hair=(150, 146, 140), hair_hi=(186, 182, 176),
    top=(48, 62, 92), top_sh=(36, 46, 70), top_dark=(26, 34, 52),
    pants=(60, 62, 70), pants_sh=(44, 46, 52), shoe=(52, 40, 32), sole=(26, 22, 20),
    cap=(120, 44, 36), glasses=True, mustache=True, stripes=True, tired=True,
)


class P:
    """Helper converting unit coords to pixel coords."""

    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def __call__(self, x, y):
        return (self.ox + x * self.s, self.oy + y * self.s)

    def box(self, x0, y0, x1, y1):
        a, b = self(x0, y0), self(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

    def r(self, v):
        return v * self.s


def _limb(d, p, pts, width, color, outline=None):
    if outline is not None:
        _limb(d, p, pts, width + 0.16, outline)
    q = [p(*pt) for pt in pts]
    w = max(1, int(p.r(width)))
    d.line(q, fill=color, width=w, joint="curve")
    for pt in q:
        rr = w / 2
        d.ellipse([pt[0] - rr, pt[1] - rr, pt[0] + rr, pt[1] + rr], fill=color)


def _elbow(sh, hand, bend):
    mx, my = (sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    ln = math.hypot(dx, dy) or 1
    return (mx - dy / ln * bend, my + dx / ln * bend)


def draw_phone(d, p, x, y, ang=0.0, glow=True, scale=1.0, flip=False):
    """2003-style candy-bar phone at unit coords x,y (center)."""
    w, h = 0.55 * scale, 1.0 * scale
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(px, py):
        return p(x + px * ca - py * sa, y + px * sa + py * ca)
    body = [rot(-w / 2, -h / 2), rot(w / 2, -h / 2), rot(w / 2, h / 2), rot(-w / 2, h / 2)]
    d.polygon(body, fill=(38, 40, 46))
    if not flip:
        scr = [rot(-w * 0.36, -h * 0.4), rot(w * 0.36, -h * 0.4), rot(w * 0.36, -h * 0.02), rot(-w * 0.36, -h * 0.02)]
        d.polygon(scr, fill=(170, 220, 255) if glow else (30, 40, 44))
        for i in range(3):
            for j in range(3):
                c = rot(-w * 0.22 + i * w * 0.22, h * 0.12 + j * h * 0.11)
                rr = p.r(0.035 * scale)
                d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(90, 94, 104))


def draw_person(d, ox, oy, s, look, pose):
    """Draw a character.

    pose keys:
      view: 'front' | 'back'
      turn: -1..1 head turn (front view)
      eye: (ex, ey) pupil offset -1..1
      blink: 0..1
      mouth: 'flat' | 'smile' | 'worried' | 'o' | 'small_o'
      brows: -1 relaxed .. 1 worried, 'up' surprised -> use brows_up 0..1
      brows_up: 0..1
      eyes_wide: 0..1
      hands: dict side -> (x,y) target in units, or None for hanging
      phone: None | 'left' | 'right'  (phone held in that hand)
      phone_glow: bool
      flashlight: None | 'left' | 'right'
      walk: None | phase (radians)
      sit: bool
      breath: phase (radians)
      lean: horizontal head/torso lean in units
    """
    L = look
    view = pose.get("view", "front")
    sit = pose.get("sit", False)
    walk = pose.get("walk")
    breath = math.sin(pose.get("breath", 0.0)) * 0.05
    lean = pose.get("lean", 0.0)
    p = P(ox, oy, s)

    bob = 0.0
    lstep = rstep = 0.0
    if walk is not None:
        bob = -abs(math.sin(walk)) * 0.18
        lstep = max(0, math.sin(walk)) * 0.45
        rstep = max(0, -math.sin(walk)) * 0.45

    sit_drop = 2.1 if sit else 0.0
    hy = L["head_y"] + sit_drop + bob + breath * 0.5
    shy = L["shoulder_y"] + sit_drop + bob + breath
    hem = L["hem_y"] + sit_drop + bob
    sw = L["shoulder_w"]
    hw = L["hip_w"]

    # ---- legs
    if sit:
        # thighs coming toward the viewer, shins down to floor
        for sx in (-1, 1):
            kx = sx * 0.85
            d.rounded_rectangle(p.box(kx - 0.75, hem - 0.4, kx + 0.75, hem + 0.95), radius=p.r(0.5), fill=L["pants"])
            d.rectangle(p.box(kx - 0.58, hem + 0.6, kx + 0.58, -0.35), fill=L["pants_sh"])
            d.ellipse(p.box(kx - 0.78, -0.62, kx + 0.78, 0.08), fill=L["shoe"])
            d.rectangle(p.box(kx - 0.78, -0.12, kx + 0.78, 0.06), fill=L["sole"])
    else:
        lw = L["leg_w"]
        for sx, step in ((-1, lstep), (1, rstep)):
            x = sx * 0.6
            top = hem - 0.3
            bot = -0.35 - step
            col = L["pants"] if view == "front" else L["pants_sh"]
            d.rounded_rectangle(p.box(x - lw, top, x + lw, bot), radius=p.r(0.25), fill=col)
            d.ellipse(p.box(x - 0.78, bot - 0.32, x + 0.78, bot + 0.36), fill=L["shoe"])
            d.rectangle(p.box(x - 0.78, bot + 0.18, x + 0.78, bot + 0.36), fill=L["sole"])

    # ---- arms behind torso in back view are drawn after, same for front
    hands = pose.get("hands", {}) or {}

    def arm(side, front_layer):
        sx = -1 if side == "left" else 1
        sh = (sx * (sw - 0.35) + lean * 0.5, shy + 0.45)
        tgt = hands.get(side)
        if tgt is None:
            swing = 0.0
            if walk is not None:
                swing = math.sin(walk + (0 if side == "left" else math.pi)) * 0.35
            hand = (sx * (sw + 0.15) + swing * 0.3, hem + 0.35)
            bend = -sx * 0.2
        else:
            hand = (tgt[0], tgt[1] + sit_drop)
            bend = sx * 0.55 * (1 if view == "front" else -1)
        el = _elbow(sh, hand, bend)
        _limb(d, p, [sh, el, hand], 0.82, L["top"], outline=L["top_dark"])
        hr = 0.42
        hc = p(*hand)
        d.ellipse([hc[0] - p.r(hr), hc[1] - p.r(hr), hc[0] + p.r(hr), hc[1] + p.r(hr)], fill=L["skin"])
        return hand

    # torso
    torso = [p(-sw + lean * 0.4, shy), p(sw + lean * 0.4, shy), p(hw + 0.1, hem), p(-hw - 0.1, hem)]
    d.polygon(torso, fill=L["top"])
    d.ellipse(p.box(-sw + lean * 0.4, shy - 0.25, -sw + 1.2 + lean * 0.4, shy + 1.0), fill=L["top"])
    d.ellipse(p.box(sw - 1.2 + lean * 0.4, shy - 0.25, sw + lean * 0.4, shy + 1.0), fill=L["top"])
    d.rounded_rectangle(p.box(-hw - 0.12, hem - 0.45, hw + 0.12, hem + 0.05), radius=p.r(0.2), fill=L["top_sh"])
    if view == "front":
        # side shading
        d.polygon([p(sw * 0.55 + lean * 0.4, shy + 0.2), p(sw + lean * 0.4, shy + 0.3), p(hw + 0.1, hem), p(hw * 0.6, hem)],
                  fill=L["top_sh"])
        if L["hood"]:
            # kangaroo pocket + strings
            d.rounded_rectangle(p.box(-0.95, hem - 1.25, 0.95, hem - 0.5), radius=p.r(0.25), fill=L["top_sh"])
            d.line([p(-0.32, shy + 0.15), p(-0.38, shy + 1.45)], fill=WHITE, width=max(1, int(p.r(0.09))))
            d.line([p(0.32, shy + 0.15), p(0.38, shy + 1.45)], fill=WHITE, width=max(1, int(p.r(0.09))))
        elif L.get("stripes"):
            d.line([p(0, shy + 0.2), p(0, hem - 0.1)], fill=L["top_dark"], width=max(1, int(p.r(0.08))))
            for yy in (shy + 1.3, shy + 2.1):
                d.rectangle(p.box(-hw - 0.05, yy, hw + 0.05, yy + 0.22), fill=(200, 205, 150))
        else:
            # jacket zip
            d.line([p(0, shy + 0.2), p(0, hem - 0.1)], fill=L["top_dark"], width=max(1, int(p.r(0.08))))
            d.polygon([p(-0.6, shy - 0.05), p(0, shy + 0.55), p(0.6, shy - 0.05)], fill=L["top_dark"])
    else:
        if L["hood"]:
            d.ellipse(p.box(-1.25, shy - 0.55, 1.25, shy + 1.35), fill=L["top_sh"])
            d.ellipse(p.box(-0.85, shy - 0.25, 0.85, shy + 0.95), fill=L["top_dark"])

    if view == "front" and L["hood"]:
        d.ellipse(p.box(-1.3 + lean, shy - 0.75, 1.3 + lean, shy + 0.55), fill=L["top_sh"])

    def arms_and_props():
      for side in ("left", "right"):
        hand = arm(side, True)
        if pose.get("phone") == side:
          draw_phone(d, p, hand[0], hand[1] - 0.35, glow=pose.get("phone_glow", True),
                       flip=(view == "back"), scale=pose.get("phone_scale", 1.0) * (0.8 if L is BOY else 1.0))
        if pose.get("flashlight") == side:
          fx, fy = hand
          d.rounded_rectangle(p.box(fx - 0.22, fy - 0.9, fx + 0.22, fy + 0.2), radius=p.r(0.1), fill=(60, 62, 70))
          d.ellipse(p.box(fx - 0.3, fy - 1.05, fx + 0.3, fy - 0.75), fill=(255, 244, 200))

    arms_front = pose.get("arms_front", False)
    if not arms_front:
        arms_and_props()
    _head(d, p, L, pose, view, hy, lean)
    if arms_front:
        arms_and_props()


def _head(d, p, L, pose, view, hy, lean):
    hx = lean
    hr = L["head_r"]
    turn = pose.get("turn", 0.0)
    if L.get("long_hair"):
        d.rounded_rectangle(p.box(hx - hr * 1.06, hy - hr * 0.5, hx + hr * 1.06, hy + hr * 1.55), radius=p.r(hr * 0.75),
                            fill=L["hair"])
        d.ellipse(p.box(hx - hr * 1.06, hy - hr * 1.15, hx + hr * 1.06, hy + hr * 0.6), fill=L["hair"])
    # ears
    if view == "front":
        for sx in (-1, 1):
            ex = hx + sx * (hr - 0.08) - turn * 0.25
            d.ellipse(p.box(ex - 0.3, hy - 0.25, ex + 0.3, hy + 0.45), fill=L["skin_sh"])
    d.ellipse(p.box(hx - hr, hy - hr * 1.02, hx + hr, hy + hr * 0.98), fill=L["skin"] if view == "front" else L["hair"])

    if view == "back":
        d.ellipse(p.box(hx - hr * 1.04, hy - hr * 1.1, hx + hr * 1.04, hy + hr * 0.75), fill=L["hair"])
        d.arc(p.box(hx - hr * 0.7, hy - hr * 0.9, hx + hr * 0.5, hy + hr * 0.2), 200, 300, fill=L["hair_hi"],
              width=max(1, int(p.r(0.12))))
        for sx in (-1, 1):
            ex = hx + sx * (hr - 0.02)
            d.ellipse(p.box(ex - 0.28, hy - 0.05, ex + 0.28, hy + 0.55), fill=L["skin_sh"])
        return

    fx = hx + turn * 0.55  # face center shift with head turn
    # hair (front)
    if L["hair_style"] == "hero":
        d.chord(p.box(hx - hr * 1.06, hy - hr * 1.18, hx + hr * 1.06, hy + hr * 0.62), 180, 360, fill=L["hair"])
        # short messy fringe
        fr = [p(hx - hr * 1.04, hy - 0.15), p(fx - 0.9, hy - 0.62), p(fx - 0.55, hy - 0.4), p(fx - 0.2, hy - 0.78),
              p(fx + 0.25, hy - 0.5), p(fx + 0.7, hy - 0.8), p(fx + 1.05, hy - 0.45), p(hx + hr * 1.04, hy - 0.2),
              p(hx + hr * 0.9, hy - 1.2), p(hx - hr * 0.9, hy - 1.2)]
        d.polygon(fr, fill=L["hair"])
        d.arc(p.box(hx - hr * 0.6, hy - hr * 1.1, hx + hr * 0.4, hy - hr * 0.35), 200, 290, fill=L["hair_hi"],
              width=max(1, int(p.r(0.12))))
    else:
        d.chord(p.box(hx - hr * 1.07, hy - hr * 1.2, hx + hr * 1.07, hy + hr * 0.75), 180, 360, fill=L["hair"])
        fr = [p(hx - hr * 1.06, hy + 0.05), p(fx - 0.95, hy - 0.45), p(fx - 0.5, hy - 0.62), p(fx, hy - 0.45),
              p(fx + 0.5, hy - 0.66), p(fx + 0.95, hy - 0.45), p(hx + hr * 1.06, hy + 0.05), p(hx + hr, hy - 1.2),
              p(hx - hr, hy - 1.2)]
        d.polygon(fr, fill=L["hair"])
        d.arc(p.box(hx - hr * 0.5, hy - hr * 1.12, hx + hr * 0.5, hy - hr * 0.4), 210, 300, fill=L["hair_hi"],
              width=max(1, int(p.r(0.12))))

    # eyes
    ex_, ey_ = pose.get("eye", (0.0, 0.0))
    blink = pose.get("blink", 0.0)
    wide = pose.get("eyes_wide", 0.0)
    erx = L["eye_rx"] * (1 + wide * 0.12)
    ery = L["eye_ry"] * (1 + wide * 0.2) * (1 - blink * 0.92)
    eyc = hy + 0.05
    for sx in (-1, 1):
        ecx = fx + sx * L["eye_dx"] * (1 - abs(turn) * 0.18)
        d.ellipse(p.box(ecx - erx, eyc - ery, ecx + erx, eyc + ery), fill=(252, 252, 250))
        if blink < 0.6:
            pr = 0.27 * (1 - wide * 0.15)
            px_ = ecx + ex_ * 0.17 + turn * 0.1
            py_ = eyc + ey_ * 0.2
            d.ellipse(p.box(px_ - pr, py_ - pr * (1 - blink), px_ + pr, py_ + pr * (1 - blink)), fill=(34, 26, 24))
            d.ellipse(p.box(px_ - 0.11 + 0.08, py_ - 0.15, px_ + 0.02 + 0.08, py_ - 0.03), fill=(255, 255, 255))
        if L["tired"]:
            d.arc(p.box(ecx - erx * 0.7, eyc + ery * 0.55, ecx + erx * 0.7, eyc + ery * 1.2), 30, 150,
                  fill=(226, 180, 150), width=max(1, int(p.r(0.06))))
        if L.get("lashes"):
            d.line([p(ecx + sx * erx * 0.9, eyc - ery * 0.6), p(ecx + sx * erx * 1.3, eyc - ery * 0.95)],
                   fill=(50, 32, 28), width=max(1, int(p.r(0.08))))
        # upper lid line
        d.arc(p.box(ecx - erx * 1.05, eyc - ery * 1.05, ecx + erx * 1.05, eyc + ery * 1.05), 200, 340,
              fill=(60, 40, 34), width=max(1, int(p.r(0.08))))
    # brows
    bw = pose.get("brows", 0.0)
    bu = pose.get("brows_up", 0.0)
    for sx in (-1, 1):
        bcx = fx + sx * L["eye_dx"] * (1 - abs(turn) * 0.18)
        by = eyc - L["eye_ry"] - 0.32 - bu * 0.28
        inner = (bcx - sx * 0.38, by - bw * 0.18)
        outer = (bcx + sx * 0.38, by + bw * 0.12 - bu * 0.05)
        d.line([p(*inner), p(*outer)], fill=L["hair"], width=max(1, int(p.r(0.17))))
    if L.get("glasses"):
        for sx in (-1, 1):
            ecx = fx + sx * L["eye_dx"] * (1 - abs(turn) * 0.18)
            d.ellipse(p.box(ecx - 0.56, eyc - 0.6, ecx + 0.56, eyc + 0.55), outline=(40, 36, 34),
                      width=max(1, int(p.r(0.1))))
            if pose.get("glint", 0) > 0:
                g = pose["glint"]
                d.ellipse(p.box(ecx - 0.25, eyc - 0.4, ecx + 0.05, eyc - 0.1), fill=(255, 255, 240))
        d.line([p(fx - 0.08, eyc - 0.1), p(fx + 0.08, eyc - 0.1)], fill=(40, 36, 34), width=max(1, int(p.r(0.1))))
    if L.get("cap"):
        d.chord(p.box(hx - hr * 1.08, hy - hr * 1.22, hx + hr * 1.08, hy + hr * 0.3), 180, 360, fill=L["cap"])
        d.ellipse(p.box(fx - hr * 0.2, hy - hr * 0.62, fx + hr * 1.15, hy - hr * 0.34), fill=tuple(int(c * 0.75) for c in L["cap"]))
    # nose
    d.arc(p.box(fx - 0.18, hy + 0.45, fx + 0.18, hy + 0.75), 10, 170, fill=L["skin_sh"], width=max(1, int(p.r(0.08))))
    if L.get("mustache"):
        d.chord(p.box(fx - 0.5, hy + 0.58, fx + 0.5, hy + 1.02), 180, 360, fill=L["hair"])
    # mouth
    m = pose.get("mouth", "flat")
    my = hy + 1.0
    lw = max(1, int(p.r(0.09)))
    mc = (120, 58, 52)
    if m == "smile":
        d.arc(p.box(fx - 0.38, my - 0.3, fx + 0.38, my + 0.15), 20, 160, fill=mc, width=lw)
    elif m == "worried":
        d.arc(p.box(fx - 0.32, my - 0.02, fx + 0.32, my + 0.32), 200, 340, fill=mc, width=lw)
    elif m == "o":
        d.ellipse(p.box(fx - 0.17, my - 0.12, fx + 0.17, my + 0.26), fill=(90, 36, 36))
    elif m == "small_o":
        d.ellipse(p.box(fx - 0.1, my - 0.06, fx + 0.1, my + 0.16), fill=(90, 36, 36))
    else:
        d.line([p(fx - 0.24, my + 0.05), p(fx + 0.24, my + 0.03)], fill=mc, width=lw)


def person_sprite(look, pose, s, light=(1, 1, 1), glow=None, ss=None, rim=None):
    """Render a character into a tight RGBA sprite.

    Returns (sprite, anchor_x, anchor_y) where anchor is the feet point in
    sprite pixels. light = RGB multiplier for scene lighting. glow = (ux, uy,
    radius_units, color, strength) additive light in unit coords (e.g. a
    phone screen lighting the face).
    """
    if ss is None:
        ss = 2 if s < 130 else 1.25
    half_w = 5.2
    top = {id(HERO): 10.6, id(BOY): 9.6}.get(id(look), 11.6)
    wpx = int(half_w * 2 * s) + 4
    hpx = int((top + 0.8) * s) + 4
    img = Image.new("RGBA", (int(wpx * ss), int(hpx * ss)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ax, ay = wpx / 2, top * s + 2
    draw_person(d, ax * ss, ay * ss, s * ss, look, pose)
    img = img.resize((wpx, hpx), Image.LANCZOS)
    from PIL import ImageChops
    r_, g_, b_, al = img.split()
    chans = [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip((r_, g_, b_), light)]
    if rim is not None:
        side, col, k = rim
        edge = ImageChops.subtract(al, ImageChops.offset(al, 6 if side == "left" else -6, 0))
        chans = [ImageChops.add(c, edge.point(lambda v, cc=cc: int(v * cc * k / 255))) for c, cc in zip(chans, col)]
    if glow is not None:
        gx, gy, gr, gcol, gk = glow
        q = 8
        sw_, sh_ = max(2, wpx // q), max(2, hpx // q)
        cx, cy = (ax + gx * s) / q, (ay + gy * s) / q
        yy, xx = np.mgrid[0:sh_, 0:sw_].astype(np.float32)
        dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (gr * s / q)
        m = np.clip(1 - dd, 0, 1) ** 1.6 * (gk / 255.0)
        mask = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((wpx, hpx), Image.BILINEAR)
        chans = [ImageChops.add(c, mask.point(lambda v, cc=cc: int(v * cc / 255))) for c, cc in zip(chans, gcol)]
    img = Image.merge("RGBA", chans + [al])
    return img, ax, ay


def place(frame, sprite_info, x, y):
    spr, ax, ay = sprite_info
    paste_rgba(frame, spr, x - ax, y - ay)


def draw_text_outline(d, xy, text, fnt, fill, stroke=6, stroke_fill=(0, 0, 0), anchor="mm"):
    d.text(xy, text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=anchor)
