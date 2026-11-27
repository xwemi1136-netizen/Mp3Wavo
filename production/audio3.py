"""Part 3 music + sound design + mix. Reuses audio.py (synth library) and audio2.py (generator, music style).

Usage: python3 audio3.py <build3_dir>   -> build3/mix.wav
"""
import math
import os
import sys

_argv = sys.argv
sys.argv = [_argv[0], os.environ.get("PART2_BUILD", "/tmp/claude-0/build2")]
import audio2 as A2  # noqa: E402
sys.argv = _argv
A = A2.A

import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

from timeline3 import BUILD3, END, LINES, SC, T, Le, Ls  # noqa: E402

SR = A.SR
N = int((END + 0.5) * SR)
A.N = N
rng = np.random.default_rng(11)
SIL0, SIL1 = Le(26) + 0.6, T["knock1"] - 0.05          # silence right before the knocks


def curve(points):
    return A.curve(points, N)


def music():
    t = np.arange(N) / SR

    def voice(f, det=0.5, harm=6):
        y = np.zeros(N)
        for dd in (-det, 0, det):
            ph = 2 * np.pi * (f + dd) * t + rng.uniform(0, 6.28)
            for h in range(1, harm + 1):
                y += np.sin(ph * h) / h * (0.8 ** h)
        return y

    pad = voice(73.42) + 0.7 * voice(110.0) + 0.45 * voice(174.61) + 0.5 * voice(77.78)
    pad = A.lp(pad, 900) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t))
    g = curve([(0, 0.85), (SC[2], 0.5), (SC[3], 0.65), (SC[4], 0.6), (T["gen_stop"] - 0.05, 0.75), (T["gen_stop"], 0.0),
               (SC[5], 0.0), (SC[5] + 2, 0.5), (SC[6], 0.8), (SIL0 - 0.05, 0.95), (SIL0, 0.0), (T["black"], 0.0),
               (T["black"] + 1, 0.3), (END, 0.25)])
    pad *= g * 0.05
    pulse = np.zeros(N)
    bt = 1.0
    while bt < SIL0:
        bpm = 72 + 40 * (bt / SIL0) ** 2
        if not (T["gen_stop"] < bt < SC[5] + 1.5):
            for off, amp in ((0, 1.0), (0.17, 0.6)):
                n = int(0.35 * SR)
                k = np.arange(n) / SR
                th = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 30)) * k) * np.exp(-k * 12) * amp
                i = int((bt + off) * SR)
                pulse[i:i + n] += th[:max(0, min(n, N - i))]
        bt += 60 / bpm
    pulse *= curve([(0, 0.5), (SC[3], 0.5), (SC[6], 0.9), (END, 0.9)]) * 0.3
    hi = np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 932.3 * t) + 0.5 * np.sin(2 * np.pi * 1244.5 * t)
    hi *= (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * curve([(0, 0.3), (SC[2], 0.1), (SC[5], 0.3), (SC[6], 0.6),
                                                            (SIL0 - 0.05, 1.0), (SIL0, 0)]) * 0.012
    n = int(4 * SR)
    k = np.arange(n) / SR
    rz = np.zeros(N)
    i0 = int((SIL0 - 4) * SR)
    rz[i0:i0 + n] = np.sin(2 * np.pi * np.cumsum(200 + 1800 * (k / k[-1]) ** 2) / SR) * (k / k[-1]) ** 2 * 0.05
    return pad + pulse + hi + rz


def heavy_knock():
    """Fist on a steel door, heard close: low thud + metallic ring."""
    n = int(1.2 * SR)
    k = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 + 40 * np.exp(-k * 40)) * k) * np.exp(-k * 14)
    for f, dec, a in ((310, 9, 0.35), (523, 12, 0.25), (887, 16, 0.18), (1240, 20, 0.1)):
        x += np.sin(2 * np.pi * f * k) * np.exp(-k * dec) * a
    x += A.bp(A.noise(1.2), 150, 2500) * np.exp(-k * 50) * 0.6
    return x


def sfx():
    b = A.Bus()
    b.L = np.zeros(N + SR * 6)
    b.R = np.zeros(N + SR * 6)
    R = A.reverb
    # generator running until it sputters out
    gen = A2.generator(T["gen_stop"] + 0.3)
    k = np.arange(len(gen)) / SR
    env = np.interp(k, [0, SC[3] + 6, T["cable_end"] - 1, T["corridor_end"], T["gen_stop"] - 0.9, T["gen_stop"], T["gen_stop"] + 0.3],
                    [0.3, 0.3, 0.45, 0.35, 0.5, 0.15, 0.0])
    sput = np.where(k > T["gen_stop"] - 0.9, (np.sin(2 * np.pi * 3.5 * k) > -0.2).astype(float), 1.0)
    b.add(gen * env * sput * 0.16, 0, 1.0, 0.35)
    b.add(R(A.click(500, 0.08), A.IR_BIG, 0.5), T["gen_stop"], 0.5)
    b.add(R(A.boom(1.5), A.IR_BIG, 0.5), T["gen_stop"] + 0.05, 0.2)
    # lobby: pipe spray hiss (stops with the pumps), distant drips
    spray = A.bp(A.noise(T["gen_stop"] + 1), 1500, 9000) * 0.014
    b.add(spray * np.interp(np.arange(len(spray)) / SR, [0, T["gen_stop"], T["gen_stop"] + 1], [1, 1, 0.3]), 0, 1.0, -0.1)
    for j in range(30):
        b.add(R(A.beep(1500 + (j * 137) % 900, 0.025, 0.5), A.IR_BIG, 0.7), 1.0 + j * 2.9, 0.06, -0.6 + (j % 5) * 0.3)
    # light flicker buzz on the silhouette, glass door, footsteps in water
    for j in range(5):
        b.add(A.bp(np.sign(np.sin(2 * np.pi * 120 * np.arange(int(0.12 * SR)) / SR)), 200, 4000) * 0.04,
              T["flicker"] + j * 0.25, 1.0, -0.3)
    b.add(R(A.click(800, 0.06), A.IR_ROOM, 0.4), SC[2] + 0.35, 0.6)
    b.add(R(A.creak(1.0), A.IR_ROOM, 0.4), SC[2] + 0.4, 0.07)
    for j in range(3):
        sp = A.bp(A.noise(0.35), 300, 4000) * np.exp(-np.arange(int(0.35 * SR)) / SR * 12)
        b.add(sp, SC[2] + 1.3 + j * 0.5, 0.18, -0.3)
    # basement: gushing water, pump struggling, echo
    d = T["basement_end"] - T["point_end"] + 1
    gush = A.bp(A.noise(d), 200, 3000) * 0.05 + A.lp(A.noise(d), 200) * 0.06
    b.add(R(gush * A.env_ad(len(gush), 0.4, 0.6), A.IR_BIG, 0.5), T["point_end"] - 0.2, 0.9)
    # electrical crackle near the cable (subtle)
    for j in range(6):
        cr = A.hp(A.noise(0.05), 3000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 60)
        b.add(cr, T["basement_end"] + 1.4 + j * 0.29, 0.25, 0.2)
    # darkness, then flashlight click
    b.add(A.click(2200, 0.03), T["torch_on"], 0.6)
    # phone vibration + message tone
    for j in range(3):
        kz = np.arange(int(0.3 * SR)) / SR
        vib = A.lp(np.sign(np.sin(2 * np.pi * 160 * kz)) * (1 + 0.5 * np.sin(2 * np.pi * 37 * kz)), 900) * A.env_ad(len(kz), 0.01, 0.03)
        b.add(vib * 0.12, T["torch_end"] + j * 0.45, 1.0, 0.1)
    b.add(A.beep(1568, 0.08, 0.3), T["torch_end"] + 1.35, 1.0)
    b.add(A.beep(2093, 0.12, 0.3), T["torch_end"] + 1.46, 1.0)
    # stairwell wind going up 41 floors
    d = T["whisper_end"] - SC[6] + 1
    wind = A.bp(A.noise(d), 120, 700) * 0.06 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * np.arange(int(d * SR)) / SR))
    b.add(R(wind * A.env_ad(len(wind), 1.0, 1.0), A.IR_BIG, 0.6), SC[6], 0.9)
    # the knocks from the other side of the rooftop door, then cut to black
    for kt in (T["knock1"], T["knock2"], T["knock3"]):
        b.add(R(heavy_knock(), A.IR_BIG, 0.45), kt, 0.6)
    b.add(R(A.boom(3.0), A.IR_BIG, 0.4), T["black"], 0.3)
    return b


def voice():
    v = np.zeros(N + SR * 2)
    for l in LINES:
        x, sr = sf.read(l["wav"])
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            g = math.gcd(sr, SR)
            x = resample_poly(x, SR // g, sr // g)
        x = A.hp(x, 70)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        fx = l.get("fx", "")
        if fx == "worker":
            x = A.reverb(x + A.bp(x, 2000, 4500) * 0.2, A.IR_ROOM, 0.25) * 0.9
        elif fx == "whisper":
            x = A.hp(x, 250) * 0.75 + A.bp(A.noise(len(x) / SR + 0.01)[:len(x)], 2000, 7000) * np.abs(x) * 0.6
        else:
            x = x + A.bp(x, 2500, 5000) * 0.25
            x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        i = int(l["start"] * SR)
        n = min(len(x), len(v) - i)
        v[i:i + n] += x[:n]
    return A.reverb(v, A.IR_ROOM, 0.08)[:len(v)]


def main():
    m = music()
    b = sfx()
    v = voice()[:N]
    du = A.duck_env(v)
    m = A.reverb(m, A.IR_HALL, 0.35)[:N]
    sil = np.ones(N)
    sil[int(SIL0 * SR):int(SIL1 * SR)] = 0.03
    L = v + m * du * 0.62 * sil + b.L[:N] * (0.4 + 0.6 * du) * sil
    Rr = v + np.roll(m, int(0.012 * SR)) * du * 0.62 * sil + b.R[:N] * (0.4 + 0.6 * du) * sil
    out = np.stack([L, Rr], 1)
    out /= max(1e-9, np.max(np.abs(out))) / 0.89
    n_end = int(END * SR)
    out = out[:n_end]
    out[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))[:, None]
    sf.write(os.path.join(BUILD3, "mix.wav"), out.astype(np.float32), SR)
    print("wrote mix.wav", n_end / SR)


if __name__ == "__main__":
    main()
