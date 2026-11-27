"""Reusable environments. Each is built once (static art) and reused by every
shot that shows that location, so architecture and props never change.

Window lights use a per-pixel "off time" map: a window pixel is lit while
offtime > t. That lets buildings go dark one by one, with flicker.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from lib import *

TB = None  # blackout moment (s); set by render.py from the timeline


# ====================================================================== lights

class LitLayer:
    """Base image + window-light overlay that can switch off over time."""

    def __init__(self, base, lit, offt):
        self.base = base                                # RGBA PIL
        self.lit_rgb = np.asarray(lit)[..., :3].copy()  # uint8 HxWx3
        self.lit_a = np.asarray(lit)[..., 3].astype(np.float32)
        self.offt = np.asarray(offt, dtype=np.float32)
        self.size = base.size

    def region(self, box, t, base=None, dim=1.0):
        """Return RGBA crop (integer box) with lights evaluated at time t."""
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        b = (base or self.base).crop((x0, y0, x1, y1))
        off = self.offt[y0:y1, x0:x1]
        on = off > t
        # flicker during the last 0.35 s before a light dies
        fl = (off - t < 0.35) & on
        if fl.any():
            ph = np.sin(off[fl] * 997.0 + t * 63.0)
            on_f = on.copy()
            on_f[fl] = ph > -0.2
            on = on_f
        a = self.lit_a[y0:y1, x0:x1] * on * dim
        ov = np.dstack([self.lit_rgb[y0:y1, x0:x1], a.astype(np.uint8)])
        b = b.copy()
        b.alpha_composite(Image.fromarray(ov, "RGBA"))
        return b


def cam_box(size, cx, cy, zoom, out=(W, H)):
    ww, wh = size
    vw = ww / zoom
    vh = vw * out[1] / out[0]
    x0 = clamp(cx - vw / 2, 0, ww - vw)
    y0 = clamp(cy - vh / 2, 0, wh - vh)
    return x0, y0, x0 + vw, y0 + vh


def render_layer(layer, t, cx, cy, zoom, out=(W, H), base=None, dim=1.0):
    x0, y0, x1, y1 = cam_box(layer.size, cx, cy, zoom, out)
    ix0, iy0 = int(x0), int(y0)
    ix1, iy1 = min(layer.size[0], int(math.ceil(x1)) + 1), min(layer.size[1], int(math.ceil(y1)) + 1)
    crop = layer.region((ix0, iy0, ix1, iy1), t, base=base, dim=dim)
    return crop.resize(out, Image.BILINEAR, box=(x0 - ix0, y0 - iy0, x1 - ix0, y1 - iy0))


WARM_WINDOWS = [(255, 205, 120), (255, 190, 100), (255, 220, 150), (250, 180, 90), (200, 215, 255)]


def draw_windows(dl, doff, x0, y0, x1, y1, ww, wh, gx, gy, rng, p_lit, t_off_fn, dark_draws=None,
                 dark_col=None, margin=None):
    mx = margin if margin is not None else gx
    cols = max(1, int((x1 - x0 - 2 * mx + gx) // (ww + gx)))
    rows = max(1, int((y1 - y0 - gy) // (wh + gy)))
    used = cols * (ww + gx) - gx
    sx = x0 + (x1 - x0 - used) / 2
    out = []
    for r in range(rows):
        wy = y0 + gy + r * (wh + gy)
        for c in range(cols):
            wx = sx + c * (ww + gx)
            box = [wx, wy, wx + ww - 1, wy + wh - 1]
            if dark_draws is not None:
                for dd, col in zip(dark_draws, dark_col):
                    dd.rectangle(box, fill=col)
            if rng.random() < p_lit:
                col = WARM_WINDOWS[rng.integers(len(WARM_WINDOWS))]
                k = rng.uniform(0.7, 1.0)
                dl.rectangle(box, fill=(int(col[0] * k), int(col[1] * k), int(col[2] * k), int(rng.uniform(170, 245))))
                doff.rectangle(box, fill=float(t_off_fn(r, rows, c)))
            out.append((wx, wy, r, c))
    return out


# ====================================================================== AERIAL CITY (scene 1)

AW, AH = 1400, 2490


def build_aerial():
    rng = np.random.default_rng(11)
    sky = vgrad(AW, AH, [(0, (34, 40, 72)), (0.22, (66, 64, 96)), (0.40, (178, 112, 92)), (0.48, (236, 150, 88)),
                         (1, (236, 150, 88))]).convert("RGBA")
    sky.alpha_composite(radial(AW, AH, 1120, 1130, 700, (255, 196, 120), 160, 1.6))
    layers = {}

    def new():
        b = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
        l = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
        o = Image.new("F", (AW, AH), -1.0)
        return b, l, o, ImageDraw.Draw(b), ImageDraw.Draw(l), ImageDraw.Draw(o)

    # wave: lights die from left/back toward the hero tower in the middle
    def wave_t(x, depth):
        dist = abs(x - 700) / 700
        return 1.6 + (1 - dist) * 6.2 + depth * -0.6 + rng.uniform(-0.5, 0.5)

    # ---- far layer
    b, l, o, db, dl, do = new()
    x = -20
    while x < AW:
        w = int(rng.uniform(40, 90))
        h = int(rng.uniform(140, 470))
        top = 1420 - h
        col = (int(rng.uniform(118, 140)), int(rng.uniform(92, 104)), int(rng.uniform(108, 122)), 255)
        db.rectangle([x, top, x + w, 1700], fill=col)
        if rng.random() < 0.3:
            db.rectangle([x + w * 0.4, top - 40, x + w * 0.6, top], fill=col)
        tt = wave_t(x + w / 2, 2)
        draw_windows(dl, do, x, top, x + w, 1460, 5, 6, 5, 7, rng, 0.45, lambda r, R, c, tt=tt: tt + rng.uniform(-0.3, 0.3))
        x += w + int(rng.uniform(-10, 8))
    hz = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    hz.alpha_composite(vgrad(AW, AH, [(0, (0, 0, 0)), (1, (0, 0, 0))]).convert("RGBA").resize((1, 1)).resize((AW, AH)))
    layers["far"] = LitLayer(b, l, o)

    # ---- mid layer
    b, l, o, db, dl, do = new()
    x = -30
    while x < AW:
        w = int(rng.uniform(90, 170))
        h = int(rng.uniform(380, 900))
        top = 1820 - h
        c0 = int(rng.uniform(58, 74))
        col = (c0, c0 - 6, c0 + 8, 255)
        db.rectangle([x, top, x + w, 2100], fill=col)
        db.rectangle([x + w - 14, top, x + w, 2100], fill=(c0 + 30, c0 + 14, c0 + 4, 255))  # sunlit edge
        if rng.random() < 0.35:
            db.polygon([(x + 10, top), (x + w / 2, top - 70), (x + w - 10, top)], fill=col)
        tt = wave_t(x + w / 2, 1)
        draw_windows(dl, do, x + 6, top + 10, x + w - 16, 1840, 9, 12, 8, 10, rng, 0.55,
                     lambda r, R, c, tt=tt: tt + rng.uniform(-0.4, 0.4) + (R - r) * 0.01)
        x += w + int(rng.uniform(-20, 30))
    layers["mid"] = LitLayer(b, l, o)

    # ---- near layer: hero tower + flanking buildings + street
    b, l, o, db, dl, do = new()
    # flanking buildings
    for (bx0, bx1, top, c0) in [(-10, 250, 1350, 50), (230, 500, 1620, 44), (900, 1150, 1500, 46), (1130, 1410, 1260, 52)]:
        col = (c0, c0 - 4, c0 + 8, 255)
        db.rectangle([bx0, top, bx1, AH], fill=col)
        db.rectangle([bx1 - 18, top, bx1, AH], fill=(c0 + 34, c0 + 16, c0 + 4, 255))
        db.rectangle([bx0, top - 12, bx1, top], fill=(c0 + 14, c0 + 10, c0 + 16, 255))
        tt = wave_t((bx0 + bx1) / 2, 0)
        draw_windows(dl, do, bx0 + 10, top + 14, bx1 - 22, 2330, 14, 18, 12, 14, rng, 0.6,
                     lambda r, R, c, tt=tt: tt + rng.uniform(-0.3, 0.3))
    # hero tower: brick-brown, light piers, setback crown, water tank, antenna
    tx0, tx1, ttop = 520, 880, 900
    db.rectangle([tx0, ttop, tx1, AH], fill=(92, 64, 48, 255))
    for px in range(tx0, tx1 + 1, 60):
        db.rectangle([px - 4, ttop, px + 4, AH], fill=(128, 96, 74, 255))
    db.rectangle([tx1 - 22, ttop, tx1, AH], fill=(150, 104, 72, 255))
    db.rectangle([tx0 + 40, ttop - 150, tx1 - 40, ttop], fill=(84, 58, 44, 255))  # crown
    db.rectangle([tx0 + 30, ttop - 12, tx1 - 30, ttop + 4], fill=(170, 130, 96, 255))
    db.rectangle([tx0 + 30, ttop - 162, tx1 - 30, ttop - 150], fill=(170, 130, 96, 255))
    # water tank
    db.rectangle([600, ttop - 250, 680, ttop - 162], fill=(70, 50, 40, 255))
    db.polygon([(595, ttop - 250), (640, ttop - 290), (685, ttop - 250)], fill=(60, 44, 36, 255))
    db.line([(780, ttop - 162), (780, ttop - 330)], fill=(60, 60, 66, 255), width=5)
    floors = 41
    fh = (2380 - ttop) / floors
    hero_win = None
    for f in range(floors):
        fy = 2380 - (f + 1) * fh
        for c in range(6):
            wx = tx0 + 14 + c * 60
            box = [wx, fy + 8, wx + 34, fy + fh - 8]
            db.rectangle(box, fill=(34, 30, 38, 255))
            if f == 40 and c == 2:
                hero_win = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
                dl.rectangle(box, fill=(255, 196, 110, 250))
                do.rectangle(box, fill=999.0)
            elif rng.random() < 0.62:
                col = WARM_WINDOWS[rng.integers(len(WARM_WINDOWS))]
                dl.rectangle(box, fill=col + (int(rng.uniform(170, 240)),))
                do.rectangle(box, fill=999.0)   # hero tower stays lit in scene 1
    # street
    db.rectangle([0, 2380, AW, AH], fill=(30, 30, 36, 255))
    db.rectangle([0, 2380, AW, 2400], fill=(70, 66, 70, 255))
    for sx in range(60, AW, 260):
        db.line([(sx, 2390), (sx, 2300)], fill=(40, 40, 46, 255), width=5)
        db.line([(sx, 2300), (sx + 26, 2300)], fill=(40, 40, 46, 255), width=4)
        dl.ellipse([sx + 16, 2294, sx + 36, 2312], fill=(255, 220, 150, 255))
        do.ellipse([sx + 16, 2294, sx + 36, 2312], fill=float(wave_t(sx, 0) + 0.5))
    layers["near"] = LitLayer(b, l, o)
    # streetlight glow sprites positions (for halos)
    lamps = [(sx + 26, 2303, wave_t(sx, 0) + 0.5) for sx in range(60, AW, 260)]
    return dict(sky=sky, layers=layers, hero_win=hero_win, lamps=lamps)


# ====================================================================== SKYLINE FROM THE 41ST FLOOR

SW, SH = 1300, 2310
SHZ = 1050


def build_skyline():
    rng = np.random.default_rng(23)
    sky_day = vgrad(SW, SH, [(0, (66, 84, 122)), (0.25, (118, 116, 138)), (0.42, (212, 156, 116)),
                             (0.46, (230, 178, 128)), (1, (230, 178, 128))]).convert("RGBA")
    sky_day.alpha_composite(radial(SW, SH, 250, SHZ - 60, 620, (255, 210, 150), 140, 1.7))
    sky_night = vgrad(SW, SH, [(0, (4, 6, 16)), (0.3, (10, 13, 30)), (0.45, (24, 28, 50)), (1, (24, 28, 50))]).convert("RGBA")
    ds = ImageDraw.Draw(sky_night)
    for _ in range(900):
        x, y = rng.uniform(0, SW), rng.uniform(0, SHZ - 60) ** 1.0
        r = rng.choice([0.6, 0.9, 1.3, 1.8], p=[0.55, 0.28, 0.12, 0.05])
        a = int(rng.uniform(90, 255) * (1 - y / SHZ * 0.6))
        ds.ellipse([x - r, y - r, x + r, y + r], fill=(235, 238, 255, a))
    # faint milky band
    band = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(band).polygon([(0, 260), (SW, 40), (SW, 260), (0, 520)], fill=(120, 130, 170, 26))
    sky_night.alpha_composite(band.filter(ImageFilter.GaussianBlur(40)))
    sky_dusk = Image.blend(sky_day, sky_night, 0.55)
    sky_dusk.alpha_composite(radial(SW, SH, 300, SHZ, 700, (200, 90, 60), 90, 1.6))

    bd = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    bn = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    lit = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    off = Image.new("F", (SW, SH), -1.0)
    dd, dn, dl, do = ImageDraw.Draw(bd), ImageDraw.Draw(bn), ImageDraw.Draw(lit), ImageDraw.Draw(off)

    def group_fn():
        r = rng.random()
        if r < 0.45:
            base = TB + rng.uniform(0.0, 0.5)
            return lambda rr, R, c: base + rng.uniform(-0.1, 0.1)
        if r < 0.88:
            base = TB + rng.uniform(5.0, 12.5)
            return lambda rr, R, c: base + rng.uniform(-0.6, 0.6)
        return lambda rr, R, c: 999.0

    beacons = []
    # far
    x = -10
    while x < SW:
        w = int(rng.uniform(26, 60))
        top = SHZ + int(rng.uniform(-50, 50))
        c = int(rng.uniform(132, 150))
        dd.rectangle([x, top, x + w, SHZ + 200], fill=(c, c - 26, c - 16, 255))
        dn.rectangle([x, top, x + w, SHZ + 200], fill=(14, 16, 28, 255))
        draw_windows(dl, do, x, top, x + w, SHZ + 190, 3, 4, 4, 6, rng, 0.5, group_fn())
        x += w + int(rng.uniform(-6, 6))
    # mid skyscrapers rising above the horizon
    for i in range(9):
        w = int(rng.uniform(80, 150))
        cxp = rng.uniform(0, SW)
        top = SHZ - int(rng.uniform(80, 380))
        x0 = int(cxp - w / 2)
        c = int(rng.uniform(86, 104))
        dd.rectangle([x0, top, x0 + w, SH], fill=(c, c - 8, c + 6, 255))
        dd.rectangle([x0 + w - 12, top, x0 + w, SH], fill=(c + 40, c + 20, c + 4, 255))
        dn.rectangle([x0, top, x0 + w, SH], fill=(10, 12, 22, 255))
        if rng.random() < 0.5:
            dd.rectangle([x0 + w * 0.3, top - 60, x0 + w * 0.7, top], fill=(c, c - 8, c + 6, 255))
            dn.rectangle([x0 + w * 0.3, top - 60, x0 + w * 0.7, top], fill=(10, 12, 22, 255))
            dd.line([(x0 + w / 2, top - 60), (x0 + w / 2, top - 130)], fill=(60, 60, 70, 255), width=3)
            dn.line([(x0 + w / 2, top - 60), (x0 + w / 2, top - 130)], fill=(14, 14, 24, 255), width=3)
            beacons.append((x0 + w / 2, top - 130))
        draw_windows(dl, do, x0 + 4, top + 8, x0 + w - 14, SH, 7, 9, 7, 9, rng, 0.55, group_fn(),
                     dark_draws=[dd], dark_col=[(c - 30, c - 34, c - 20, 255)])
    # road band seen between the near buildings
    road_y = 1930
    for dr, col in ((dd, (52, 50, 56, 255)), (dn, (10, 10, 16, 255))):
        dr.rectangle([0, road_y - 60, SW, road_y + 70], fill=col)
    for dr, col in ((dd, (150, 140, 110, 255)), (dn, (30, 30, 34, 255))):
        for xx in range(0, SW, 60):
            dr.rectangle([xx, road_y + 4, xx + 30, road_y + 8], fill=col)
    signals = []
    for xx in range(90, SW, 330):
        for dr, col in ((dd, (40, 40, 46, 255)), (dn, (6, 6, 10, 255))):
            dr.rectangle([xx, road_y - 140, xx + 6, road_y - 50], fill=col)
            dr.rectangle([xx - 8, road_y - 170, xx + 14, road_y - 130], fill=col)
        signals.append((xx + 3, road_y - 150))
        # street lamps
        dl.ellipse([xx + 40, road_y - 120, xx + 56, road_y - 104], fill=(255, 220, 150, 255))
        do.ellipse([xx + 40, road_y - 120, xx + 56, road_y - 104], fill=float(TB + rng.uniform(5.5, 7.0)))
    # near rooftops (we look down on them)
    x = -40
    k = 0
    while x < SW:
        w = int(rng.uniform(220, 380))
        top = SHZ + int(rng.uniform(260, 620))
        c = int(rng.uniform(70, 86))
        if k % 2 == 1:
            x += 120  # leave a gap to see the street
        for dr, col, side, roof in ((dd, (c, c - 12, c - 18, 255), (c + 44, c + 18, c, 255), (c - 18, c - 22, c - 22, 255)),
                                     (dn, (8, 9, 16, 255), (12, 13, 22, 255), (6, 7, 12, 255))):
            dr.rectangle([x, top, x + w, SH], fill=col)
            dr.rectangle([x + w - 16, top, x + w, SH], fill=side)
            dr.polygon([(x, top), (x + 26, top - 36), (x + w - 10, top - 36), (x + w, top)], fill=roof)
            # rooftop water tank
            tx = x + w * 0.3
            dr.rectangle([tx, top - 110, tx + 54, top - 36], fill=side)
            dr.polygon([(tx - 4, top - 110), (tx + 27, top - 140), (tx + 58, top - 110)], fill=col)
        draw_windows(dl, do, x + 8, top + 16, x + w - 24, SH, 14, 20, 12, 18, rng, 0.55, group_fn(),
                     dark_draws=[dd], dark_col=[(c - 34, c - 38, c - 30, 255)])
        x += w + 8
        k += 1
    layer = LitLayer(bd, lit, off)
    return dict(layer=layer, base_day=bd, base_night=bn, sky_day=sky_day, sky_night=sky_night, sky_dusk=sky_dusk,
                road_y=road_y, signals=signals, beacons=beacons)


def skyline_frame(SK, t, box, out, tod=0.0, traffic=True):
    """Render skyline region box (world coords) to out size. tod: 0 day, 1 night."""
    x0, y0, x1, y1 = box
    ix0, iy0, ix1, iy1 = int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))
    if tod <= 0:
        sky = SK["sky_day"]
        base = SK["base_day"]
    elif tod >= 1:
        sky = SK["sky_night"]
        base = SK["base_night"]
    else:
        sky = SK["sky_dusk"] if tod < 0.75 else SK["sky_night"]
        base = None
    crop_sky = sky.crop((ix0, iy0, ix1, iy1))
    if base is None:
        base_c = Image.blend(SK["base_day"].crop((ix0, iy0, ix1, iy1)), SK["base_night"].crop((ix0, iy0, ix1, iy1)), tod)
        lay = SK["layer"]
        tmp = LitLayer.__new__(LitLayer)
        tmp.__dict__.update(lay.__dict__)
        reg = _region_with_base(lay, (ix0, iy0, ix1, iy1), t, base_c, dim=1 - 0.3 * tod)
    else:
        reg = SK["layer"].region((ix0, iy0, ix1, iy1), t, base=base, dim=1 - 0.3 * tod)
    crop_sky.alpha_composite(reg)
    d = ImageDraw.Draw(crop_sky)
    ry = SK["road_y"] - iy0
    # traffic: cars slow down after the blackout and some stop
    if traffic:
        slow = ease(prog(t, TB + 1, TB + 9))
        for i in range(14):
            lane = i % 2
            speed = (120 + (i * 37) % 60) * (1 - 0.92 * slow)
            base_pos = (i * 211.7) % (SW + 200)
            # integrate speed approx: position with decaying speed
            tt = t if t < TB + 1 else TB + 1 + (t - TB - 1) * (1 - 0.46 * slow)
            pos = (base_pos + (120 + (i * 37) % 60) * tt * (1 if lane else -1)) % (SW + 200) - 100
            yy = ry + (18 if lane else 44)
            xx = pos - ix0
            col = (255, 240, 200) if lane else (255, 60, 50)
            r = 4
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col)
            d.ellipse([xx + 12 - r, yy - r, xx + 12 + r, yy + r], fill=col)
        # traffic signals die at TB + 5
        if t < TB + 5:
            for (sx, sy) in SK["signals"]:
                ph = int(t / 4) % 2
                d.ellipse([sx - ix0 - 5, sy - iy0 - 5, sx - ix0 + 5, sy - iy0 + 5], fill=(80, 255, 120) if ph else (255, 70, 60))
    if tod > 0.5:
        a = clamp((tod - 0.5) * 2)
        for j, (bx, by) in enumerate(SK["beacons"][:4]):
            if math.sin(t * 2.6 + j * 1.7) > 0.3:
                paste_glow(crop_sky, bx - ix0, by - iy0, 22, (255, 50, 40), int(220 * a))
        # emergency vehicle flashers moving slowly along the road
        for j in range(2):
            ex = (300 + j * 600 + t * 18 * (1 if j else -1)) % SW - ix0
            col = (255, 40, 40) if int(t * 4 + j) % 2 else (60, 90, 255)
            paste_glow(crop_sky, ex, ry + 30, 60, col, int(200 * a))
    return crop_sky.resize(out, Image.BILINEAR, box=(x0 - ix0, y0 - iy0, x1 - ix0, y1 - iy0))


def _region_with_base(lay, box, t, base_crop, dim=1.0):
    x0, y0, x1, y1 = box
    off = lay.offt[y0:y1, x0:x1]
    on = off > t
    a = lay.lit_a[y0:y1, x0:x1] * on * dim
    ov = np.dstack([lay.lit_rgb[y0:y1, x0:x1], a.astype(np.uint8)])
    b = base_crop.copy()
    b.alpha_composite(Image.fromarray(ov, "RGBA"))
    return b


# ====================================================================== APARTMENT LIVING ROOM

RW, RH = 1300, 2310
WIN = (90, 360, 650, 1180)            # outer window frame
GLASS = (110, 380, 630, 1160)         # glass (hole)
SOFA_X, SOFA_FEET_Y = 880, 1800
TV_POS = (210, 2040)


def build_room():
    ss = 2
    img = Image.new("RGBA", (RW * ss, RH * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def R(box, **kw):
        d.rectangle([v * ss for v in box], **kw)

    def RR(box, r, **kw):
        d.rounded_rectangle([v * ss for v in box], radius=r * ss, **kw)

    def E(box, **kw):
        d.ellipse([v * ss for v in box], **kw)

    def PL(pts, **kw):
        d.polygon([(x * ss, y * ss) for x, y in pts], **kw)

    def LN(pts, **kw):
        kw["width"] = kw.get("width", 1) * ss
        d.line([(x * ss, y * ss) for x, y in pts], **kw)

    R((0, 0, RW, 250), fill=(66, 58, 54))
    R((0, 240, RW, 262), fill=(176, 156, 132))
    R((0, 262, RW, 1520), fill=(150, 124, 100))
    # subtle wallpaper stripes
    for x in range(0, RW, 70):
        R((x, 262, x + 34, 1500), fill=(146, 120, 97))
    R((0, 1490, RW, 1522), fill=(96, 74, 58))
    # floor
    R((0, 1522, RW, RH), fill=(112, 80, 58))
    y = 1522
    gap = 26
    while y < RH:
        LN([(0, y), (RW, y)], fill=(96, 68, 50), width=2)
        y += gap
        gap *= 1.12
    for i in range(14):
        x = i * 110 + (i % 3) * 20
        LN([(x, 1522), ((x - 650) * 1.8 + 650, RH)], fill=(102, 72, 52), width=2)
    # rug
    E((520, 1830, 1300, 2160), fill=(110, 56, 46))
    E((550, 1850, 1270, 2140), outline=(150, 100, 70), width=6 * ss)
    # window
    R(WIN, fill=(205, 196, 182))
    R(GLASS, fill=(0, 0, 0, 0))
    R((364, 380, 376, 1160), fill=(205, 196, 182))
    R((110, 764, 630, 776), fill=(205, 196, 182))
    R((70, 1160, 670, 1200), fill=(220, 212, 198))
    R((70, 1196, 670, 1206), fill=(150, 136, 120))
    # curtain rod + curtains
    LN([(30, 320), (720, 320)], fill=(60, 50, 44), width=10)
    for cx0, cx1 in ((30, 150), (600, 720)):
        PL([(cx0, 318), (cx1, 318), (cx1 + (10 if cx0 > 100 else -10), 1330), (cx0 + (0 if cx0 > 100 else -10), 1330)],
           fill=(66, 84, 108))
        for k in range(5):
            fx = cx0 + 12 + k * (cx1 - cx0) / 5
            LN([(fx, 330), (fx + (3 if k % 2 else -3), 1320)], fill=(54, 70, 92), width=7)
    # wall clock 4:10
    cx, cy, r = 820, 620, 62
    E((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=(50, 40, 36))
    E((cx - r, cy - r, cx + r, cy + r), fill=(238, 232, 218))
    for k in range(12):
        a = k / 12 * 2 * math.pi
        LN([(cx + math.sin(a) * r * 0.78, cy - math.cos(a) * r * 0.78), (cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9)],
           fill=(60, 50, 46), width=4)
    ha = (4 + 10 / 60) / 12 * 2 * math.pi
    ma = 10 / 60 * 2 * math.pi
    LN([(cx, cy), (cx + math.sin(ha) * r * 0.5, cy - math.cos(ha) * r * 0.5)], fill=(40, 34, 30), width=7)
    LN([(cx, cy), (cx + math.sin(ma) * r * 0.75, cy - math.cos(ma) * r * 0.75)], fill=(40, 34, 30), width=5)
    E((cx - 6, cy - 6, cx + 6, cy + 6), fill=(200, 80, 30))
    # framed picture
    R((1010, 560, 1220, 760), fill=(60, 44, 36))
    R((1024, 574, 1206, 746), fill=(84, 104, 120))
    PL([(1024, 746), (1090, 650), (1140, 700), (1170, 660), (1206, 746)], fill=(60, 78, 70))
    # floor lamp
    LN([(1250, 1590), (1250, 960)], fill=(50, 46, 44), width=8)
    E((1200, 1580, 1300, 1606), fill=(44, 40, 38))
    PL([(1196, 960), (1304, 960), (1284, 860), (1216, 860)], fill=(232, 214, 170))
    # sofa
    RR((540, 1380, 1210, 1640), 50, fill=(86, 92, 108))
    RR((560, 1400, 870, 1600), 40, fill=(96, 102, 118))
    RR((880, 1400, 1190, 1600), 40, fill=(96, 102, 118))
    RR((520, 1580, 1230, 1730), 30, fill=(78, 84, 100))
    RR((480, 1470, 600, 1770), 40, fill=(74, 80, 96))
    RR((1150, 1470, 1270, 1770), 40, fill=(74, 80, 96))
    RR((610, 1440, 760, 1560), 30, fill=(200, 120, 50))   # orange pillow
    for lx in (540, 1200):
        R((lx, 1765, lx + 22, 1800), fill=(40, 32, 28))
    # TV (CRT, back towards camera) in the foreground, bottom-left
    PL([(20, 1930), (430, 1870), (470, 2310), (0, 2310)], fill=(46, 46, 52))
    PL([(20, 1930), (430, 1870), (440, 1910), (30, 1975)], fill=(62, 62, 70))
    PL([(120, 2010), (380, 1970), (390, 2150), (130, 2200)], fill=(38, 38, 44))
    for k in range(8):
        LN([(150 + k * 28, 2030 - k * 4), (156 + k * 28, 2160 - k * 6)], fill=(30, 30, 34), width=5)
    R((0, 2230, 520, RH), fill=(70, 52, 40))
    img = img.resize((RW, RH), Image.LANCZOS)
    return img


def build_room_table():
    """Coffee table drawn separately because it sits in front of the hero's legs."""
    ss = 2
    img = Image.new("RGBA", (RW * ss, RH * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rounded_rectangle(s((640, 1880, 1140, 1930)), radius=10 * ss, fill=(122, 86, 60))
    d.rectangle(s((640, 1915, 1140, 1940)), fill=(92, 64, 44))
    for lx in (660, 1110):
        d.rectangle(s((lx, 1940, lx + 18, 2060)), fill=(80, 56, 40))
    # mug, remote, unlit candle
    d.rounded_rectangle(s((700, 1830, 744, 1885)), radius=6 * ss, fill=(230, 226, 214))
    d.arc(s((734, 1842, 762, 1870)), 270, 90, fill=(230, 226, 214), width=6 * ss)
    d.rounded_rectangle(s((820, 1868, 920, 1884)), radius=4 * ss, fill=(36, 36, 40))
    d.rectangle(s((1020, 1820, 1050, 1884)), fill=(236, 228, 200))
    d.line(s((1035, 1820, 1035, 1806)), fill=(40, 40, 40), width=3 * ss)
    return img.resize((RW, RH), Image.LANCZOS)


def light_room(flat, mode):
    a = np.asarray(flat).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb = a[..., :3]
    if mode == "lit":
        rgb = rgb * np.array([1.02, 0.94, 0.80])
        g1 = np.clip(1 - np.sqrt((xx - 1250) ** 2 + (yy - 900) ** 2) / 700, 0, 1) ** 2
        g2 = np.clip(1 - np.sqrt((xx - 650) ** 2 + (yy - 250) ** 2) / 1300, 0, 1) ** 2
        rgb = rgb * (0.78 + 0.35 * g1[..., None] + 0.32 * g2[..., None]) + (g1[..., None] * np.array([60, 40, 10]))
    elif mode == "dark":
        rgb = rgb * np.array([0.36, 0.42, 0.58])
        wl = np.clip(1 - np.sqrt((xx - 370) ** 2 + ((yy - 900) * 0.7) ** 2) / 1100, 0, 1) ** 1.5
        rgb = rgb * (0.62 + 0.75 * wl[..., None]) + wl[..., None] * np.array([14, 16, 26])
    else:  # night
        rgb = rgb * np.array([0.16, 0.19, 0.32])
        wl = np.clip(1 - np.sqrt((xx - 370) ** 2 + ((yy - 950) * 0.7) ** 2) / 1000, 0, 1) ** 1.6
        rgb = rgb * (0.55 + 0.9 * wl[..., None]) + wl[..., None] * np.array([6, 8, 18])
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def build_room_all():
    flat = build_room()
    table = build_room_table()
    out = dict(table_flat=table)
    for m in ("lit", "dark", "night"):
        out[m] = light_room(flat, m)
        out["table_" + m] = light_room(table, m)
    return out


# ====================================================================== KITCHEN / FRIDGE

FR = (560, 520, 1000, 1660)  # fridge box in frame coords


def build_kitchen():
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, W, 1660)), fill=(160, 150, 130))
    for y in range(1000, 1300, 50):
        for x in range(0, 560, 50):
            d.rectangle(s((x + 2, y + 2, x + 48, y + 48)), fill=(176, 170, 152))
    # upper cabinets
    d.rectangle(s((0, 380, 540, 860)), fill=(110, 78, 56))
    for x in (10, 280):
        d.rectangle(s((x, 395, x + 250, 845)), fill=(124, 90, 64))
        d.rectangle(s((x + 220, 600, x + 232, 680)), fill=(200, 190, 170))
    # counter + lower cabinets
    d.rectangle(s((0, 1300, 560, 1340)), fill=(70, 70, 74))
    d.rectangle(s((0, 1340, 560, 1660)), fill=(110, 78, 56))
    for x in (10, 280):
        d.rectangle(s((x, 1360, x + 250, 1640)), fill=(124, 90, 64))
    # three 4-liter water bottles on the counter  (=12 liters)
    for i, bx in enumerate((40, 150, 260)):
        d.rounded_rectangle(s((bx, 1110, bx + 90, 1300)), radius=18 * ss, fill=(150, 190, 220))
        d.rectangle(s((bx + 30, 1080, bx + 60, 1112)), fill=(70, 120, 200))
        d.rectangle(s((bx + 10, 1170, bx + 80, 1230)), fill=(70, 120, 200))
    # floor
    d.rectangle(s((0, 1660, W, H)), fill=(70, 64, 60))
    for x in range(-400, W + 400, 120):
        d.line(s((x, 1660, (x - 540) * 1.7 + 540, H)), fill=(58, 52, 50), width=3 * ss)
    for y in (1720, 1810, 1930):
        d.line(s((0, y, W, y)), fill=(58, 52, 50), width=3 * ss)
    # fridge shell (behind door)
    x0, y0, x1, y1 = FR
    d.rounded_rectangle(s((x0 - 10, y0 - 10, x1 + 10, y1)), radius=26 * ss, fill=(200, 198, 190))
    d.rectangle(s((1000, 0, W, 1660)), fill=(150, 140, 122))
    img = img.resize((W, H), Image.LANCZOS)

    # fridge interior with food (lit version), dark version derived
    inter = Image.new("RGBA", ((x1 - x0) * ss, (y1 - y0) * ss), (0, 0, 0, 0))
    di = ImageDraw.Draw(inter)
    iw, ih = x1 - x0, y1 - y0
    S = lambda b: [v * ss for v in b]
    di.rectangle(S((0, 0, iw, ih)), fill=(214, 222, 226))
    di.rectangle(S((0, 0, iw, 380)), fill=(200, 210, 216))  # freezer
    di.rectangle(S((0, 372, iw, 392)), fill=(170, 176, 180))
    for sy in (640, 880, 1100):
        di.rectangle(S((10, sy, iw - 10, sy + 10)), fill=(180, 200, 210))
    # freezer: ice tray + frozen boxes
    di.rectangle(S((40, 250, 200, 360)), fill=(150, 170, 200))
    di.rectangle(S((230, 280, 400, 360)), fill=(200, 80, 60))
    # shelf 1: milk carton, juice, eggs
    di.polygon([(x * ss, y * ss) for x, y in [(40, 640), (40, 470), (70, 440), (110, 470), (110, 640)]], fill=(240, 240, 236))
    di.rectangle(S((40, 520, 110, 580)), fill=(60, 110, 200))
    di.rectangle(S((140, 520, 210, 640)), fill=(250, 160, 40))
    di.rounded_rectangle(S((240, 590, 420, 640)), radius=8 * ss, fill=(200, 180, 150))
    for k in range(5):
        di.ellipse(S((250 + k * 34, 572, 278 + k * 34, 600)), fill=(250, 240, 220))
    # shelf 2: leftovers containers, cheese
    di.rounded_rectangle(S((40, 790, 200, 880)), radius=10 * ss, fill=(230, 120, 80))
    di.rounded_rectangle(S((220, 810, 300, 880)), radius=8 * ss, fill=(250, 220, 90))
    di.rounded_rectangle(S((320, 760, 410, 880)), radius=8 * ss, fill=(120, 170, 90))
    # shelf 3: bottles
    for k, col in enumerate([(80, 150, 90), (200, 60, 50), (60, 90, 160), (220, 200, 160)]):
        bx = 40 + k * 95
        di.rounded_rectangle(S((bx, 960, bx + 60, 1100)), radius=12 * ss, fill=col)
        di.rectangle(S((bx + 20, 930, bx + 40, 962)), fill=col)
    # crisper drawers
    di.rounded_rectangle(S((20, 1120, iw / 2 - 10, ih - 20)), radius=10 * ss, fill=(190, 210, 214))
    di.rounded_rectangle(S((iw / 2 + 10, 1120, iw - 20, ih - 20)), radius=10 * ss, fill=(190, 210, 214))
    for k in range(3):
        di.ellipse(S((40 + k * 50, 1150, 90 + k * 50, 1200)), fill=(90, 160, 70))
        di.ellipse(S((iw / 2 + 30 + k * 50, 1150, iw / 2 + 80 + k * 50, 1200)), fill=(220, 90, 40))
    inter = inter.resize((iw, ih), Image.LANCZOS)
    lit = tint(inter, (0.9, 0.95, 1.0))
    dark = tint(inter, (0.12, 0.14, 0.2))
    kit_dark = tint(img, (0.22, 0.25, 0.36))
    return dict(bg=kit_dark, inter_lit=lit, inter_dark=dark)


# ====================================================================== HALLWAY (one-point perspective)

VP = (540, 880)


def build_hallway():
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda pts: [(x * ss, y * ss) for x, y in pts]
    ex0, ey0, ex1, ey1 = 330, 560, 750, 1240  # end wall
    d.polygon(s([(0, 0), (W, 0), (ex1, ey0), (ex0, ey0)]), fill=(62, 60, 64))        # ceiling
    d.polygon(s([(0, 0), (ex0, ey0), (ex0, ey1), (0, H)]), fill=(120, 108, 92))       # left wall
    d.polygon(s([(W, 0), (ex1, ey0), (ex1, ey1), (W, H)]), fill=(104, 94, 80))        # right wall
    d.polygon(s([(0, H), (ex0, ey1), (ex1, ey1), (W, H)]), fill=(84, 40, 38))         # carpet
    for k in range(1, 9):
        f = k / 9
        y = ey1 + (H - ey1) * f ** 1.8
        xl = ex0 * (1 - f ** 1.8)
        xr = ex1 + (W - ex1) * f ** 1.8
        d.line(s([(xl, y), (xr, y)]), fill=(74, 34, 32), width=2 * ss)
    d.rectangle([ex0 * ss, ey0 * ss, ex1 * ss, ey1 * ss], fill=(132, 120, 104))     # end wall
    # elevator doors on the end wall
    d.rectangle([380 * ss, 760 * ss, 640 * ss, ey1 * ss], fill=(150, 152, 158))
    d.rectangle([386 * ss, 766 * ss, 508 * ss, ey1 * ss], fill=(168, 170, 176))
    d.rectangle([512 * ss, 766 * ss, 634 * ss, ey1 * ss], fill=(168, 170, 176))
    d.rectangle([450 * ss, 700 * ss, 570 * ss, 740 * ss], fill=(20, 20, 22))   # floor display (dark)
    d.rectangle([660 * ss, 960 * ss, 700 * ss, 1040 * ss], fill=(150, 152, 158))  # call buttons
    d.ellipse([672 * ss, 972 * ss, 688 * ss, 988 * ss], fill=(110, 110, 116))
    d.ellipse([672 * ss, 1006 * ss, 688 * ss, 1022 * ss], fill=(110, 110, 116))
    # apartment doors along the walls
    for k, f in enumerate([0.12, 0.42, 0.66]):
        for side in (-1, 1):
            def wall_pt(u, v):
                # u: 0 near .. 1 far along wall, v: 0 floor .. 1 ceiling
                fx = (1 - u) ** 1.0
                if side < 0:
                    xn, xf = 0, ex0
                else:
                    xn, xf = W, ex1
                x = xn + (xf - xn) * u
                ytop = 0 + (ey0 - 0) * u
                ybot = H + (ey1 - H) * u
                return (x, ybot + (ytop - ybot) * v)
            u0, u1 = f, f + 0.12
            pts = [wall_pt(u0, 0), wall_pt(u1, 0), wall_pt(u1, 0.62), wall_pt(u0, 0.62)]
            d.polygon(s(pts), fill=(96, 66, 46))
            fr = [wall_pt(u0, 0.62), wall_pt(u1, 0.62), wall_pt(u1, 0.65), wall_pt(u0, 0.65)]
            d.polygon(s(fr), fill=(150, 140, 120))
            kn = wall_pt(u1 - 0.02, 0.3)
            d.ellipse([(kn[0] - 6) * ss, (kn[1] - 6) * ss, (kn[0] + 6) * ss, (kn[1] + 6) * ss], fill=(200, 180, 120))
    # emergency light box above the elevator
    d.rectangle([500 * ss, 590 * ss, 580 * ss, 616 * ss], fill=(220, 220, 214))
    img = img.resize((W, H), Image.LANCZOS)
    dark = tint(img, (0.2, 0.23, 0.34))
    dark.alpha_composite(radial(W, H, 540, 640, 520, (255, 210, 140), 70, 1.8))
    return dict(bg=dark, end=(ex0, ey0, ex1, ey1))


# ====================================================================== STAIRWELL (looking down)

def build_stairs():
    """Looking down a stair flight to a dark landing that turns out of sight."""
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    P_ = lambda pts: [(x * ss, y * ss) for x, y in pts]
    d.polygon(P_([(0, 0), (W, 0), (780, 520), (300, 520)]), fill=(70, 72, 80))            # ceiling
    d.polygon(P_([(0, 0), (300, 520), (300, 1000), (0, H)]), fill=(118, 120, 128))       # left wall
    d.polygon(P_([(W, 0), (780, 520), (780, 1000), (W, H)]), fill=(96, 98, 106))         # right wall
    d.rectangle(P_([(300, 520), (780, 1000)]), fill=(128, 130, 136))                     # landing wall
    d.rectangle(P_([(310, 600), (440, 1000)]), fill=(6, 6, 8))                           # turn going further down
    d.polygon(P_([(300, 1000), (780, 1000), (760, 880), (320, 880)]), fill=(92, 94, 100))  # landing floor
    n = 13
    ys = [1920 - (1920 - 1000) * (1 - 0.86 ** k) / (1 - 0.86 ** n) for k in range(n + 1)]
    for k in range(n):
        y0, y1 = ys[k], ys[k + 1]
        f = (1920 - y0) / 920
        xl0, xr0 = 80 + (300 - 80) * f, 1000 + (780 - 1000) * f
        f1 = (1920 - y1) / 920
        xl1, xr1 = 80 + (300 - 80) * f1, 1000 + (780 - 1000) * f1
        shade = 1 - 0.45 * f
        tread = tuple(int(c * shade) for c in (150, 150, 158))
        riser = tuple(int(c * shade) for c in (70, 70, 78))
        mid = y0 + (y1 - y0) * 0.62
        d.polygon(P_([(xl0, y0), (xr0, y0), (xr1, mid), (xl1, mid)]), fill=tread)
        d.polygon(P_([(xl1, mid), (xr1, mid), (xr1, y1), (xl1, y1)]), fill=riser)
        d.line(P_([(xl0, y0), (xr0, y0)]), fill=(196, 170, 60), width=int(4 * ss * (1 - 0.6 * f)))   # safety nosing
    # handrail + posts on the right
    d.line(P_([(980, 1500), (760, 900)]), fill=(150, 40, 36), width=16 * ss)
    for k in range(0, n, 2):
        f = (1920 - ys[k]) / 920
        x = 1000 + (780 - 1000) * f - 20
        yt = 1500 - 600 * f
        d.line(P_([(x, ys[k]), (x, yt)]), fill=(60, 60, 66), width=int(10 * ss * (1 - 0.5 * f)))
    # wall paint stripe + emergency light + exit sign
    d.polygon(P_([(0, 1240), (300, 760), (300, 790), (0, 1300)]), fill=(150, 90, 40))
    d.rectangle(P_([(520, 600), (600, 628)]), fill=(220, 220, 210))
    img = img.resize((W, H), Image.LANCZOS)
    img = tint(img, (0.55, 0.56, 0.66))
    img.alpha_composite(radial(W, H, 560, 640, 520, (255, 220, 160), 120, 1.7))
    img.alpha_composite(radial(W, H, 375, 520, 260, (255, 40, 30), 150, 1.5))
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle([300, 490, 450, 550], radius=6, fill=(40, 8, 8))
    dd.text((375, 521), "EXIT", font=font(ANTON, 44), fill=(255, 70, 60), anchor="mm")
    # darkness swallowing the turn
    img.alpha_composite(radial(W, H, 375, 900, 260, (0, 0, 0), 200, 1.0))
    return img


# ====================================================================== ENTRY DOOR + OUTER HALL

DOOR = (360, 520, 720, 1560)


def build_entry():
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = lambda b: [v * ss for v in b]
    d.rectangle(s((0, 0, W, 360)), fill=(60, 54, 50))
    d.polygon([(x * ss, y * ss) for x, y in [(0, 0), (260, 360), (260, 1660), (0, H)]], fill=(138, 114, 94))
    d.polygon([(x * ss, y * ss) for x, y in [(W, 0), (820, 360), (820, 1660), (W, H)]], fill=(126, 104, 86))
    d.rectangle(s((260, 360, 820, 1660)), fill=(150, 124, 100))
    d.polygon([(x * ss, y * ss) for x, y in [(0, H), (260, 1660), (820, 1660), (W, H)]], fill=(104, 74, 54))
    # door frame (door itself drawn per frame)
    x0, y0, x1, y1 = DOOR
    d.rectangle(s((x0 - 26, y0 - 26, x1 + 26, y1)), fill=(214, 204, 186))
    d.rectangle(s((x0, y0, x1, y1)), fill=(10, 10, 12))
    # coat hooks with a jacket, shoe mat
    d.rectangle(s((110, 760, 220, 784)), fill=(80, 60, 46))
    d.polygon([(x * ss, y * ss) for x, y in [(120, 780), (200, 780), (215, 1080), (105, 1080)]], fill=(60, 72, 60))
    d.rectangle(s((330, 1600, 760, 1650)), fill=(80, 60, 50))
    d.ellipse(s((880, 1750, 980, 1800)), fill=(200, 200, 205))
    d.ellipse(s((960, 1770, 1060, 1820)), fill=(200, 200, 205))
    img = img.resize((W, H), Image.LANCZOS)
    dark = tint(img, (0.17, 0.2, 0.33))
    return dict(bg=dark)


def build_outer_hall():
    """What is behind the open front door: the dark common hallway."""
    w, h = DOOR[2] - DOOR[0], DOOR[3] - DOOR[1]
    img = Image.new("RGBA", (w, h), (12, 12, 16, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(0, h), (w * 0.35, h * 0.62), (w * 0.65, h * 0.62), (w, h)], fill=(40, 22, 22))
    d.polygon([(0, 0), (w * 0.35, h * 0.3), (w * 0.35, h * 0.62), (0, h)], fill=(30, 28, 30))
    d.polygon([(w, 0), (w * 0.65, h * 0.3), (w * 0.65, h * 0.62), (w, h)], fill=(26, 24, 28))
    d.rectangle([w * 0.35, h * 0.3, w * 0.65, h * 0.62], fill=(20, 20, 24))
    return img


# ====================================================================== MAP (historical)

LON0, LON1, LAT0, LAT1 = -85.6, -70.4, 39.4, 47.0
MAP_Y0 = 640
MAP_PX = W / (LON1 - LON0)
MAP_PY = MAP_PX / math.cos(math.radians(43))


def ll(lon, lat):
    return ((lon - LON0) * MAP_PX, MAP_Y0 + (LAT1 - lat) * MAP_PY)


LAKES = {
    "michigan": [(-87.6, 41.7), (-87.0, 41.65), (-86.6, 41.9), (-86.25, 42.6), (-86.2, 43.3), (-86.5, 44.0),
                 (-86.1, 44.9), (-85.4, 45.3), (-85.0, 45.8), (-86.0, 45.95), (-87.6, 45.95)],
    "huron": [(-82.5, 43.05), (-82.2, 43.6), (-81.7, 44.4), (-81.3, 45.25), (-82.5, 45.9), (-83.6, 46.1),
              (-84.6, 45.9), (-84.0, 45.5), (-83.4, 45.0), (-83.3, 44.4), (-83.9, 43.9), (-83.5, 43.7),
              (-82.9, 44.0), (-82.6, 43.7)],
    "georgian": [(-80.0, 44.5), (-80.9, 44.6), (-81.3, 45.25), (-80.6, 45.9), (-80.0, 45.3)],
    "superior": [(-87.6, 46.4), (-85.0, 46.5), (-84.6, 46.6), (-84.8, 47.2), (-87.6, 47.2)],
    "erie": [(-83.5, 41.7), (-82.8, 41.5), (-81.7, 41.5), (-80.5, 42.0), (-79.8, 42.25), (-78.9, 42.85),
             (-79.3, 42.88), (-80.4, 42.6), (-81.3, 42.65), (-82.3, 42.2), (-83.1, 42.05), (-83.5, 41.9)],
    "ontario": [(-79.8, 43.3), (-79.1, 43.25), (-78.0, 43.35), (-77.0, 43.25), (-76.2, 43.5), (-76.2, 44.0),
                (-76.6, 44.2), (-77.5, 44.0), (-78.5, 43.9), (-79.4, 43.65), (-79.8, 43.35)],
    "stclair": [(-82.9, 42.3), (-82.5, 42.35), (-82.5, 42.6), (-82.8, 42.65)],
}
OCEAN = [(-75.6, 38.6), (-75.05, 38.8), (-74.9, 39.0), (-74.4, 39.4), (-74.0, 40.0), (-74.0, 40.5), (-73.95, 40.6),
         (-73.5, 40.6), (-72.5, 40.8), (-71.9, 41.05), (-72.6, 40.97), (-73.6, 40.9), (-73.75, 40.85),
         (-73.6, 41.0), (-72.9, 41.25), (-72.0, 41.3), (-71.4, 41.4), (-71.0, 41.5), (-70.6, 41.55),
         (-70.0, 41.65), (-69.95, 41.8), (-70.0, 42.05), (-70.2, 42.05), (-70.6, 41.8), (-70.7, 42.2),
         (-70.9, 42.4), (-70.8, 42.6), (-70.6, 43.0), (-70.2, 43.6), (-69.5, 43.9), (-69.5, 38.6)]
BORDER = [(-83.1, 42.05), (-83.1, 42.3), (-82.5, 42.6), (-82.4, 43.0), (-82.2, 44.0), (-82.5, 45.3), (-83.6, 46.1),
          (-84.4, 46.5)]
BORDER2 = [(-79.0, 42.85), (-79.05, 43.25), (-79.2, 43.45), (-77.5, 43.6), (-76.4, 44.1), (-75.5, 44.6),
           (-74.7, 45.0), (-71.5, 45.0), (-71.1, 45.3), (-70.4, 45.7), (-70.0, 46.4)]
BORDER3 = [(-83.1, 42.05), (-82.3, 41.75), (-81.3, 42.25), (-80.2, 42.4), (-79.0, 42.85)]
AFFECTED = [(-84.9, 42.9), (-84.0, 43.8), (-82.6, 44.6), (-81.0, 44.9), (-79.6, 44.9), (-77.6, 45.3), (-75.8, 45.7),
            (-74.6, 45.2), (-73.4, 45.0), (-73.3, 43.0), (-72.6, 42.0), (-71.9, 41.4), (-72.6, 40.9), (-73.9, 40.4),
            (-74.6, 40.2), (-75.2, 40.6), (-75.8, 41.3), (-77.5, 41.7), (-79.8, 41.6), (-80.5, 40.6), (-81.8, 40.3),
            (-83.4, 40.6), (-84.8, 41.2)]
# cities that lost power, roughly in the order the cascade spread (all within ~minutes)
CITIES_OFF = [("CLEVELAND", -81.69, 41.50), ("AKRON", -81.52, 41.08), ("TOLEDO", -83.54, 41.65),
              ("DETROIT", -83.05, 42.33), ("LANSING", -84.55, 42.73), ("ERIE", -80.09, 42.13),
              ("LONDON", -81.25, 42.98), ("TORONTO", -79.38, 43.65), ("HAMILTON", -79.87, 43.26),
              ("BUFFALO", -78.88, 42.89), ("ROCHESTER", -77.61, 43.16), ("SYRACUSE", -76.15, 43.05),
              ("OTTAWA", -75.70, 45.42), ("ALBANY", -73.76, 42.65), ("NEW YORK", -74.0, 40.71),
              ("NEWARK", -74.17, 40.74), ("HARTFORD", -72.68, 41.76)]
# large cities nearby that largely kept power
CITIES_ON = [("MONTREAL", -73.57, 45.50), ("BOSTON", -71.06, 42.36), ("PHILADELPHIA", -75.16, 39.95)]
LABELS = {"DETROIT", "CLEVELAND", "TORONTO", "OTTAWA", "NEW YORK"}


def build_map():
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), (8, 12, 22, 255))
    d = ImageDraw.Draw(img)
    S = lambda pts: [(ll(*p)[0] * ss, ll(*p)[1] * ss) for p in pts]
    # land
    d.rectangle([0, ll(0, LAT1)[1] * ss, W * ss, ll(0, LAT0)[1] * ss], fill=(36, 42, 58))
    water = (12, 20, 36)
    d.polygon(S(OCEAN), fill=water)
    for k, pts in LAKES.items():
        d.polygon(S(pts), fill=water)
    img = img.resize((W, H), Image.LANCZOS)
    # top/bottom fade so text sits on dark
    top = vgrad(W, H, [(0, (8, 12, 22)), (0.27, (8, 12, 22)), (0.33, (8, 12, 22)), (1, (8, 12, 22))]).convert("RGBA")
    a = np.zeros((H, W), np.uint8)
    y0, y1 = int(ll(0, LAT1)[1]), int(ll(0, LAT0)[1])
    for y in range(H):
        if y < y0 + 60:
            a[y] = int(255 * clamp(1 - (y - y0) / 60)) if y >= y0 else 255
        elif y > y1 - 60:
            a[y] = int(255 * clamp((y - (y1 - 60)) / 60))
    top.putalpha(Image.fromarray(a))
    img.alpha_composite(top)
    lines = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lines)
    for b in (BORDER, BORDER2, BORDER3):
        pts = S(b)
        for i in range(len(pts) - 1):
            (xa, ya), (xb, yb) = pts[i], pts[i + 1]
            n = int(math.hypot(xb - xa, yb - ya) / (14 * ss)) + 1
            for j in range(n):
                if j % 2 == 0:
                    f0, f1 = j / n, min(1, (j + 0.6) / n)
                    dl.line([(xa + (xb - xa) * f0, ya + (yb - ya) * f0), (xa + (xb - xa) * f1, ya + (yb - ya) * f1)],
                            fill=(170, 180, 200, 150), width=3 * ss)
    lines = lines.resize((W, H), Image.LANCZOS)
    reg = Image.new("L", (W * ss, H * ss), 0)
    ImageDraw.Draw(reg).polygon(S(AFFECTED), fill=255)
    lm = Image.new("L", (W * ss, H * ss), 0)
    dlm = ImageDraw.Draw(lm)
    for pts in LAKES.values():
        dlm.polygon(S(pts), fill=255)
    dlm.polygon(S(OCEAN), fill=255)
    reg = np.asarray(reg.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    land = 1 - np.asarray(lm.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    region = Image.fromarray((reg * land * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    return dict(base=img, lines=lines, region=np.asarray(region).astype(np.float32) / 255)


# ====================================================================== NYC SKYLINE (historical)

def build_nyc():
    rng = np.random.default_rng(5)
    img = vgrad(W, H, [(0, (6, 9, 22)), (0.45, (16, 22, 46)), (0.62, (40, 40, 66)), (1, (40, 40, 66))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(0, 1000)
        r = rng.choice([0.7, 1.1, 1.6])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 234, 255, int(rng.uniform(80, 220))))
    img.alpha_composite(radial(W, H, 820, 620, 140, (255, 240, 210), 70, 1.5))
    d.ellipse([790, 590, 850, 650], fill=(236, 232, 214))
    base_y = 1500
    sil = (8, 10, 18)
    x = -20
    while x < W:
        w = int(rng.uniform(40, 110))
        h = int(rng.uniform(150, 520))
        d.rectangle([x, base_y - h, x + w, H], fill=sil)
        x += w - 4
    # a few iconic-ish tall towers with spires (generic Midtown silhouette)
    def tower(cx, h, w):
        d.rectangle([cx - w, base_y - h, cx + w, H], fill=sil)
        d.rectangle([cx - w * 0.7, base_y - h - 80, cx + w * 0.7, base_y - h], fill=sil)
        d.rectangle([cx - w * 0.4, base_y - h - 150, cx + w * 0.4, base_y - h - 80], fill=sil)
        d.polygon([(cx - 8, base_y - h - 150), (cx, base_y - h - 260), (cx + 8, base_y - h - 150)], fill=sil)
    tower(420, 720, 60)
    tower(680, 560, 40)
    d.rectangle([0, 1560, W, H], fill=(4, 5, 10))
    # river reflection
    d.rectangle([0, 1500, W, 1560], fill=(14, 18, 34))
    return img
