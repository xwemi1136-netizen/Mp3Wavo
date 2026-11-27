"""Synthesize music + sound effects and mix them with the voice-over.

Everything is generated from scratch (no copyrighted or sampled material).
Usage: python3 audio.py <build_dir>
Writes build/mix.wav (48 kHz stereo).
"""
import math
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from timeline import BUILD, END, LINES, SC, TB, T, Le, Ls

SR = 48000
N = int((END + 0.5) * SR)
rng = np.random.default_rng(1)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def env_ad(n, a, d):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    nd = max(1, int(d * SR))
    if nd < n:
        e[-nd:] *= np.linspace(1, 0, nd)
    return e


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, f1, f2, order=2):
    return sosfilt(butter(order, [f1, f2], "band", fs=SR, output="sos"), x)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def pink(dur):
    n = int(dur * SR)
    w = np.fft.rfft(rng.standard_normal(n))
    f = np.arange(len(w)) + 1
    return np.fft.irfft(w / np.sqrt(f), n) * 30


def ir(dur=2.2, damp=4000, seed=3):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = r.standard_normal(n) * np.exp(-t * 6.9 / dur)
    x = lp(x, damp)
    x[0] = 1.0
    return x / np.sqrt(np.sum(x ** 2))


IR_ROOM = ir(0.9, 5000, 4)
IR_HALL = ir(2.6, 3500, 5)
IR_BIG = ir(4.5, 2500, 6)


def reverb(x, irr, wet=0.4):
    y = fftconvolve(x, irr)[:len(x) + len(irr)]
    out = np.zeros(len(y))
    out[:len(x)] += x * (1 - wet)
    out += y * wet
    return out


class Bus:
    def __init__(self):
        self.L = np.zeros(N + SR * 6)
        self.R = np.zeros(N + SR * 6)

    def add(self, x, at, gain=1.0, pan=0.0):
        i = int(at * SR)
        if i < 0:
            x = x[-i:]
            i = 0
        n = min(len(x), len(self.L) - i)
        if n <= 0:
            return
        gl = gain * math.cos((pan + 1) * math.pi / 4) * 1.414
        gr = gain * math.sin((pan + 1) * math.pi / 4) * 1.414
        self.L[i:i + n] += x[:n] * gl
        self.R[i:i + n] += x[:n] * gr

    def add_st(self, l, r, at, gain=1.0):
        self.add(l, at, gain, -1)
        self.add(r, at, gain, 1)


def curve(points, n=N):
    """Piecewise-linear gain curve over the timeline. points: [(t, v), ...]"""
    ts = np.arange(n) / SR
    return np.interp(ts, [p[0] for p in points], [p[1] for p in points])


# ====================================================================== MUSIC

def music():
    t = np.arange(N) / SR
    D2, A2, F3, C3, E3, Bb2 = 73.42, 110.0, 174.61, 130.81, 164.81, 116.54

    def pad_voice(f, det=0.6, harm=6):
        y = np.zeros(N)
        for dd in (-det, 0, det):
            ph = 2 * np.pi * (f + dd) * t + rng.uniform(0, 6.28)
            for h in range(1, harm + 1):
                y += np.sin(ph * h) / h * (0.8 ** h)
        return y

    # chord changes: Dm (0-33), Bb (33-45), Dm (45-59), Bb->A tension (59-..)
    root = pad_voice(D2) * curve([(0, 1), (32.5, 1), (33.5, 0), (44.5, 0), (45.5, 1), (END, 1)])
    root += pad_voice(Bb2) * curve([(0, 0), (32.5, 0), (33.5, 1), (44.5, 1), (45.5, 0), (59, 0), (60, 0.8), (END, 0.8)])
    fifth = pad_voice(A2) * 0.7
    third = pad_voice(F3) * 0.45
    pad = root + fifth + third
    pad = lp(pad, 900)
    pad *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t)
    pad_gain = curve([(0, 0.0), (1.5, 0.5), (11, 0.55), (TB - 0.2, 0.35), (TB + 0.6, 0.0), (TB + 2.5, 0.0),
                      (SC[3], 0.45), (SC[4], 0.55), (SC[5], 0.7), (SC[6], 0.6), (SC[7], 0.75), (SC[8], 0.85),
                      (T["black"] - 0.05, 0.9), (T["black"], 0.0), (T["black"] + 0.8, 0.0), (END, 0.25)])
    pad *= pad_gain * 0.05

    # sub drone (D1) for weight
    sub = np.sin(2 * np.pi * 36.71 * t) * curve([(0, 0.0), (2, 0.3), (TB, 0.2), (TB + 1, 0.4), (SC[8], 0.7),
                                                   (T["black"], 0.8), (T["black"] + 0.01, 0), (END, 0.3)]) * 0.12

    # heartbeat pulse from scene 3, speeding up
    pulse = np.zeros(N)
    bt = SC[3] + 0.5
    while bt < T["black"]:
        bpm = 62 + 30 * (bt - SC[3]) / (T["black"] - SC[3])
        for off, amp in ((0, 1.0), (0.18, 0.6)):
            n = int(0.35 * SR)
            k = np.arange(n) / SR
            th = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 30)) * k) * np.exp(-k * 12) * amp
            i = int((bt + off) * SR)
            pulse[i:i + n] += th[:max(0, min(n, N - i))]
        bt += 60 / bpm
    pulse *= curve([(0, 0), (SC[3], 0), (SC[3] + 1, 0.5), (SC[5], 0.35), (SC[6], 0.6), (SC[8], 0.9), (END, 0.9)]) * 0.35

    # high tension: minor-second cluster with tremolo (scene 6 onward)
    hi = (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 932.3 * t) + 0.5 * np.sin(2 * np.pi * 1318.5 * t))
    hi *= 0.6 + 0.4 * np.sin(2 * np.pi * 6.5 * t)
    hi *= curve([(0, 0), (SC[5] + 2, 0), (SC[5] + 6, 0.25), (SC[6], 0.15), (SC[7], 0.4), (SC[8], 0.6),
                 (T["black"] - 0.05, 0.9), (T["black"], 0)]) * 0.012

    # riser before the cut to black
    rise_t0, rise_t1 = T["black"] - 3.5, T["black"]
    n = int((rise_t1 - rise_t0) * SR)
    k = np.arange(n) / SR
    fr = 200 + 1600 * (k / k[-1]) ** 2
    riser = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (k / k[-1]) ** 2 * 0.05
    riser += bp(noise(n / SR), 500, 6000) * (k / k[-1]) ** 3 * 0.04
    rz = np.zeros(N)
    rz[int(rise_t0 * SR):int(rise_t0 * SR) + n] = riser
    return pad + sub + pulse + hi + rz


# ====================================================================== SFX

def footstep(level=1.0, seed=0):
    r = np.random.default_rng(seed)
    n = int(0.22 * SR)
    k = np.arange(n) / SR
    x = r.standard_normal(n) * np.exp(-k * 40)
    x = bp(x, 80, 1600) * 1.4
    x += np.sin(2 * np.pi * 70 * k) * np.exp(-k * 30) * 0.4
    return x * level


def knock():
    n = int(0.4 * SR)
    k = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 120 * k) * 0.8 + np.sin(2 * np.pi * 240 * k) * 0.4 + np.sin(2 * np.pi * 410 * k) * 0.2)
    x *= np.exp(-k * 22)
    x += bp(noise(0.4), 200, 2500) * np.exp(-k * 60) * 0.6
    return x


def click(f=3000, d=0.03):
    k = tt(d)
    return (bp(noise(d), f * 0.6, min(f * 1.6, 20000)) * np.exp(-k * 200) + np.sin(2 * np.pi * 900 * k) * np.exp(-k * 120) * 0.3)


def beep(f, d, vol=1.0):
    k = tt(d)
    x = np.sign(np.sin(2 * np.pi * f * k)) * 0.3 + np.sin(2 * np.pi * f * k) * 0.7
    return lp(x * env_ad(len(k), 0.004, 0.01), 5000) * vol


def tone2(f1, f2, d):
    k = tt(d)
    return (np.sin(2 * np.pi * f1 * k) + np.sin(2 * np.pi * f2 * k)) * 0.5 * env_ad(len(k), 0.005, 0.01)


def whoosh(d=0.8, up=True):
    n = int(d * SR)
    k = np.arange(n) / n
    x = noise(d)
    out = np.zeros(n)
    seg = 2048
    for i in range(0, n, seg):
        f = 300 + 4000 * (k[i] if up else 1 - k[i])
        out[i:i + seg] = bp(x[i:i + seg + 0], max(60, f * 0.5), min(f * 1.5, 20000))[:len(out[i:i + seg])]
    return lp(out, 8000) * np.sin(np.pi * k) ** 2


def boom(d=3.0):
    k = tt(d)
    f = 30 + 60 * np.exp(-k * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 1.2)
    x += lp(noise(d), 400) * np.exp(-k * 5) * 0.5
    return x


def clang(d=4.0):
    k = tt(d)
    x = np.zeros(len(k))
    for f, dec, a in ((196, 1.2, 1), (311, 1.6, 0.8), (467, 2.2, 0.6), (689, 3.0, 0.5), (1021, 4.5, 0.35),
                      (1517, 6.0, 0.25)):
        x += np.sin(2 * np.pi * f * k + rng.uniform(0, 6)) * np.exp(-k * dec) * a
    x += bp(noise(d), 1500, 6000) * np.exp(-k * 25) * 0.4
    return x


def creak(d=1.2):
    k = tt(d)
    f = 260 + 120 * np.sin(2 * np.pi * 1.3 * k) + 40 * rng.standard_normal(len(k)).cumsum() / 4000
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    pulses = (np.sin(2 * np.pi * 38 * k) > 0.6).astype(float)
    x = bp(saw * (0.3 + 0.7 * pulses), 300, 2500)
    return x * np.sin(np.pi * k / d) ** 1.5


def siren(d=8.0):
    k = tt(d)
    f = 750 + 350 * np.sin(2 * np.pi * 0.17 * k)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return lp(x, 1500) * np.sin(np.pi * k / d)


def horn(d=0.5):
    k = tt(d)
    x = np.sign(np.sin(2 * np.pi * 415 * k)) + np.sign(np.sin(2 * np.pi * 349 * k))
    return lp(x, 1800) * env_ad(len(k), 0.02, 0.08) * 0.5


def murmur(d):
    """TV speech-like murmur: band-limited noise with syllabic modulation."""
    k = tt(d)
    syl = np.clip(np.sin(2 * np.pi * 4.2 * k + 3 * np.sin(2 * np.pi * 0.7 * k)), 0, 1) ** 2
    x = bp(noise(d), 300, 3000) * syl
    x += np.sin(2 * np.pi * (140 + 30 * np.sin(2 * np.pi * 1.1 * k)) * k) * syl * 0.3
    return x


def glitch(d=0.3):
    x = noise(d)
    x = np.round(x * 3) / 3
    hold = 24
    x = np.repeat(x[::hold], hold)[:int(d * SR)]
    return hp(x, 300) * env_ad(len(x), 0.005, 0.08)


def sfx():
    b = Bus()
    # ---------------- scene 1: city ambience fading as the blackout spreads
    amb = lp(pink(SC[2] + 1), 700) * 0.06 + bp(noise(SC[2] + 1), 2000, 6000) * 0.004
    amb *= np.interp(np.arange(len(amb)) / SR, [0, 0.5, 4, 9, SC[2] + 1], [0, 1, 1, 0.45, 0.4])
    b.add(amb, 0, 1.0, -0.2)
    b.add(amb[::-1].copy(), 0, 0.8, 0.3)
    b.add(reverb(horn(0.45), IR_BIG, 0.6), 2.2, 0.05, 0.5)
    b.add(reverb(horn(0.3), IR_BIG, 0.6), 5.6, 0.04, -0.6)
    # distant power-down thumps as buildings go dark
    for k_, at in enumerate((2.4, 4.1, 5.9, 7.6)):
        b.add(reverb(boom(1.2), IR_BIG, 0.7), at, 0.06, (-0.5, 0.5, -0.2, 0.3)[k_])
    b.add(whoosh(1.1, True), SC[2] - 0.95, 0.35)

    # ---------------- scene 2: room tone + fridge hum + TV, then shutdown
    d2 = TB - SC[2]
    k = tt(d2)
    hum = (np.sin(2 * np.pi * 60 * k) * 0.5 + np.sin(2 * np.pi * 120 * k) * 0.3 + np.sin(2 * np.pi * 180 * k) * 0.1)
    b.add(hum * 0.03 * env_ad(len(k), 0.4, 0.01), SC[2])
    b.add(reverb(murmur(d2), IR_ROOM, 0.3) * 0.035, SC[2] - 0.2, 1.0, -0.4)
    b.add(np.sin(2 * np.pi * 15000 * k) * 0.003, SC[2])
    # shutdown: hum pitch drop, CRT pop, relay clunk
    kd = tt(0.9)
    f = 60 * (1 - 0.6 * kd / 0.9)
    drop = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.sin(2 * np.pi * np.cumsum(2 * f) / SR) * 0.3) * np.linspace(1, 0, len(kd))
    b.add(drop * 0.08, TB)
    b.add(click(1200, 0.05) * 0.5 + 0, TB, 0.6)
    b.add(reverb(boom(0.8), IR_ROOM, 0.4), TB + 0.02, 0.18)
    b.add(bp(noise(0.18), 1000, 9000) * np.linspace(1, 0, int(0.18 * SR)) * 0.25, TB)
    # silent room tone afterwards
    rt = lp(pink(SC[6] - TB), 400) * 0.012
    b.add(rt, TB + 0.5)

    # ---------------- scene 3: footsteps to the window, distant city, phone
    st = SC[3] + 0.1
    i = 0
    while st < T["walk_end"] - 0.3:
        b.add(reverb(footstep(0.5, i), IR_ROOM, 0.25), st, 0.4, -0.2 + 0.4 * (i % 2))
        st += 0.42
        i += 1
    city2 = lp(pink(T["pov_end"] - T["walk_end"] + 1), 500) * 0.05
    b.add(city2 * env_ad(len(city2), 0.4, 0.5), T["walk_end"] - 0.2)
    b.add(reverb(horn(0.6), IR_BIG, 0.7), T["walk_end"] + 1.5, 0.04, 0.4)
    # phone: ringback while calling, fast-busy when the call fails
    c0 = T["pov_end"]
    cyc = 0.0
    while c0 + cyc < SC[4] - 0.2:
        b.add(bp(tone2(440, 480, 0.8), 300, 3400) * 0.08, c0 + cyc + 0.1, 1.0, 0.3)
        for j in range(2):
            b.add(bp(tone2(480, 620, 0.25), 300, 3400) * 0.09, c0 + cyc + 1.0 + j * 0.5, 1.0, 0.3)
        b.add(beep(1400, 0.06, 0.06), c0 + cyc + 0.02, 1.0, 0.3)
        cyc += 1.6

    # ---------------- scene 4: fridge, hallway, elevator, stairwell
    b.add(click(400, 0.08) * 0.6, SC[4] + 0.25, 0.7)
    b.add(lp(noise(0.25), 300) * np.exp(-tt(0.25) * 12) * 0.5, SC[4] + 0.3, 0.6)
    st = T["fridge_end"] + 0.05
    i = 0
    while st < T["hall_end"] - 0.1:
        b.add(reverb(footstep(0.45, 30 + i), IR_HALL, 0.4), st, 0.45, -0.1 + 0.2 * (i % 2))
        st += 0.46
        i += 1
    for pt in (0.6, 1.25):
        b.add(reverb(click(2500, 0.04), IR_HALL, 0.35), T["hall_end"] + pt, 0.9)
    wind = bp(noise(SC[5] - T["react_end"] + 0.5), 150, 900) * 0.05
    wind *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * np.arange(len(wind)) / SR)
    wr = reverb(wind * env_ad(len(wind), 0.5, 1.0), IR_BIG, 0.5)
    b.add(wr, T["react_end"] - 0.3, 0.9)
    b.add(reverb(beep(1800, 0.03, 0.4), IR_BIG, 0.8), T["react_end"] + 1.5, 0.1, 0.6)   # distant drip

    # ---------------- scene 5: glitch into map, city blips, counter ticks
    b.add(glitch(0.3), SC[5], 0.35)
    b.add(whoosh(0.9, False), SC[5] - 0.1, 0.25)
    t0 = Ls(13) + 0.8
    for i in range(17):
        b.add(beep(900 - i * 30, 0.05, 0.12), t0 + i * 0.22, 1.0, -0.6 + i * 0.07)
    cnt = Ls(13) + 3.6
    tk = cnt
    while tk < cnt + 1.6:
        b.add(click(4000, 0.015) * 0.25, tk, 1.0)
        tk += 0.045
    b.add(reverb(boom(2.0), IR_BIG, 0.5), cnt + 1.6, 0.16)
    b.add(whoosh(0.8, True), T["nyc"] - 0.4, 0.2)
    b.add(reverb(siren(6.0), IR_BIG, 0.7), T["nyc"], 0.04, -0.5)

    # ---------------- scene 6: night, sirens far away, low-battery beeps
    b.add(glitch(0.25), SC[6], 0.25)
    night = lp(pink(SC[9] - SC[6]), 300) * 0.02
    b.add(night, SC[6])
    b.add(reverb(siren(9.0), IR_BIG, 0.8), SC[6] + 0.5, 0.035, 0.6)
    for j in range(2):
        b.add(beep(2100, 0.09, 0.25), T["night_window_end"] + 0.35 + j * 0.18, 1.0, 0.1)
    # something in the hallway: muffled shuffle + creak
    b.add(reverb(lp(footstep(0.6, 77), 600), IR_HALL, 0.6), T["phone_end"] + 0.4, 0.25, -0.5)
    b.add(reverb(lp(creak(0.7), 900), IR_HALL, 0.6), T["phone_end"] + 1.1, 0.06, -0.5)

    # ---------------- scene 7: slow footsteps, knocks, door opening
    st = SC[7] + 0.2
    i = 0
    while st < T["knock1"] - 0.4:
        b.add(reverb(footstep(0.35, 50 + i), IR_ROOM, 0.3), st, 0.4)
        st += 0.6
        i += 1
    for kt in (T["knock1"], T["knock2"], T["knock3"]):
        b.add(reverb(knock(), IR_ROOM, 0.3), kt, 0.55)
    b.add(click(1500, 0.05), T["door_open"] + 0.2, 0.5)
    b.add(reverb(creak(1.3), IR_HALL, 0.4), T["door_open"] + 0.35, 0.1)
    hall_air = bp(noise(SC[8] - T["door_open"] + 6), 100, 600) * 0.02
    b.add(hall_air * env_ad(len(hall_air), 0.6, 0.4), T["door_open"] + 0.4)

    # ---------------- scene 8: message notification, distant metallic sound, hit
    b.add(beep(1568, 0.08, 0.3), T["raise_end"] + 0.25, 1.0)
    b.add(beep(2093, 0.12, 0.3), T["raise_end"] + 0.36, 1.0)
    b.add(lp(reverb(clang(4.0), IR_BIG, 0.85), 2500), T["msg_end"] + 2.1, 0.22, -0.3)
    b.add(reverb(boom(3.0), IR_BIG, 0.4), T["black"], 0.3)
    b.add(lp(reverb(clang(3.0), IR_BIG, 0.9), 1500), T["black"] + 0.05, 0.06, 0.3)
    return b


# ====================================================================== VO

def voice():
    v = np.zeros(N + SR * 2)
    for l in LINES:
        x, sr = sf.read(l["wav"])
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            g = math.gcd(sr, SR)
            x = resample_poly(x, SR // g, sr // g)
        x = hp(x, 70)
        # gentle presence lift + normalization
        x = x + bp(x, 2500, 5000) * 0.25
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        i = int(l["start"] * SR)
        v[i:i + len(x)] += x
    # very light room so it sits in the scene
    v = reverb(v, IR_ROOM, 0.08)[:len(v)]
    return v


def movavg(x, win):
    c = np.cumsum(np.concatenate([np.zeros(win // 2 + 1), x, np.zeros(win)]))
    return (c[win:win + len(x)] - c[:len(x)]) / win


def duck_env(v):
    a = movavg(np.abs(v), int(0.05 * SR))
    att = np.clip(a / 0.05, 0, 1)
    # smooth release
    att = movavg(att, int(0.35 * SR))
    return 1 - 0.55 * np.clip(att * 1.5, 0, 1)


def main():
    print("music...", flush=True)
    m = music()
    print("sfx...", flush=True)
    b = sfx()
    print("voice...", flush=True)
    v = voice()[:N]
    du = duck_env(v)
    m = reverb(m, IR_HALL, 0.35)[:N]
    m_l = m * du
    m_r = np.roll(m, int(0.012 * SR)) * du
    sfx_l, sfx_r = b.L[:N] * (0.6 + 0.4 * du), b.R[:N] * (0.6 + 0.4 * du)
    L = v + m_l * 0.62 + sfx_l
    R = v + m_r * 0.62 + sfx_r
    out = np.stack([L, R], 1)
    out /= max(1e-9, np.max(np.abs(out))) / 0.89
    n_end = int(END * SR)
    fade = int(0.4 * SR)
    out = out[:n_end]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sf.write(os.path.join(BUILD, "mix.wav"), out.astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "music_only.wav"), np.stack([m_l, m_r], 1)[:n_end].astype(np.float32) * 0.62 * 3, SR)
    print("wrote mix.wav", out.shape[0] / SR, "s")


if __name__ == "__main__":
    main()
