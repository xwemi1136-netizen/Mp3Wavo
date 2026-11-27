"""Part 2 music + sound design + mix. Reuses the synth library from audio.py.

Usage: python3 audio2.py <build2_dir>   -> build2/mix.wav
"""
import math
import os
import sys

_argv = sys.argv
sys.argv = [_argv[0], os.environ.get("PART1_BUILD", "/tmp/claude-0/build")]
import audio as A  # noqa: E402
sys.argv = _argv

import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

from timeline2 import BUILD2, END, LINES, SC, T, Le, Ls  # noqa: E402

SR = A.SR
N = int((END + 0.5) * SR)
A.N = N
rng = np.random.default_rng(7)
SIL0, SIL1 = T["gen_end"] + 0.1, T["light_on"]       # brief silence before the reveal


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

    pad = voice(73.42) + 0.7 * voice(110.0) + 0.45 * voice(174.61)
    pad += voice(77.78) * curve([(0, 0), (SC[4], 0), (SC[4] + 2, 0.5), (SC[7], 0.8), (END, 0.8)])   # Eb clash
    pad = A.lp(pad, 900) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t))
    g = curve([(0, 0.6), (T["bang"] - 0.05, 0.5), (T["bang"], 0.9), (SC[3], 0.55), (SC[4], 0.65), (SC[5], 0.7),
               (SC[6], 0.75), (SC[7], 0.85), (SIL0 - 0.05, 0.95), (SIL0, 0.0), (T["black"], 0.0), (T["black"] + 1, 0.3),
               (END, 0.25)])
    pad *= g * 0.05
    # heartbeat that speeds up toward the end
    pulse = np.zeros(N)
    bt = SC[3]
    while bt < SIL0:
        bpm = 70 + 45 * (bt / SIL0) ** 2
        for off, amp in ((0, 1.0), (0.17, 0.6)):
            n = int(0.35 * SR)
            k = np.arange(n) / SR
            th = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 30)) * k) * np.exp(-k * 12) * amp
            i = int((bt + off) * SR)
            pulse[i:i + n] += th[:max(0, min(n, N - i))]
        bt += 60 / bpm
    pulse *= curve([(0, 0), (SC[3], 0.4), (SC[5], 0.6), (SC[7], 0.9), (END, 0.9)]) * 0.3
    hi = np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 932.3 * t) + 0.5 * np.sin(2 * np.pi * 1244.5 * t)
    hi *= (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * curve([(0, 0.1), (SC[4], 0.2), (SC[6], 0.4), (SC[7], 0.7),
                                                            (SIL0 - 0.05, 1.0), (SIL0, 0)]) * 0.012
    n = int((SIL0 - (SIL0 - 4)) * SR)
    k = np.arange(n) / SR
    riser = np.sin(2 * np.pi * np.cumsum(200 + 1800 * (k / k[-1]) ** 2) / SR) * (k / k[-1]) ** 2 * 0.05
    rz = np.zeros(N)
    i0 = int((SIL0 - 4) * SR)
    rz[i0:i0 + n] = riser
    return pad + pulse + hi + rz


def generator(d):
    """Small petrol generator: ~25 Hz firing pulses, harmonics, mechanical noise."""
    k = np.arange(int(d * SR)) / SR
    f = 26 + 0.6 * np.sin(2 * np.pi * 0.3 * k)
    ph = np.cumsum(f) / SR
    fire = np.clip(np.sin(2 * np.pi * ph), 0, 1) ** 6
    x = A.lp(fire, 400) * 2.0
    x += sum(np.sin(2 * np.pi * f * h * k) / h for h in (2, 3, 4, 6)) * 0.25
    x += A.bp(A.noise(d), 800, 3000) * fire * 0.25
    return x


def sfx():
    b = A.Bus()
    b.L = np.zeros(N + SR * 6)
    b.R = np.zeros(N + SR * 6)
    R = A.reverb
    # carry-over metallic sound from Part 1, then hallway air
    b.add(A.lp(R(A.clang(3.0), A.IR_BIG, 0.85), 2000), 0.2, 0.12, -0.3)
    air = A.bp(A.noise(SC[3] + 1), 100, 600) * 0.02
    b.add(air * A.env_ad(len(air), 0.3, 1.0), 0)
    b.add(A.beep(1568, 0.08, 0.15), 0.3, 1.0)
    # the BANG
    b.add(R(A.clang(4.0), A.IR_BIG, 0.6), T["bang"], 0.45, -0.4)
    b.add(R(A.boom(2.0), A.IR_BIG, 0.5), T["bang"], 0.35)
    # flashlight click
    b.add(A.click(2200, 0.03), T["grab"] + 1.15, 0.6)
    # stair door: push bar latch, creak, heavy close later
    b.add(R(A.click(900, 0.06), A.IR_HALL, 0.3), SC[3] + 0.55, 0.6)
    b.add(R(A.creak(1.1), A.IR_HALL, 0.5), SC[3] + 0.6, 0.08)
    b.add(R(A.boom(0.6), A.IR_BIG, 0.6), T["door_end"] - 0.3, 0.15)
    # stairwell wind + emergency-light buzz
    d = SC[4] - SC[3] + 1
    wind = A.bp(A.noise(d), 150, 900) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * np.arange(int(d * SR)) / SR))
    b.add(R(wind, A.IR_BIG, 0.5)[:len(wind)] * A.env_ad(len(wind), 0.6, 0.8), SC[3])
    kk = np.arange(int(d * SR)) / SR
    buzz = A.bp(np.sign(np.sin(2 * np.pi * 120 * kk)), 100, 2000) * 0.006
    b.add(buzz, SC[3], 1.0, 0.5)
    # footsteps on concrete stairs (hero + boy), echoing
    st, i = T["look_down_end"], 0
    while st < T["floors_end"] + 2.2:
        b.add(R(A.footstep(0.55, 100 + i), A.IR_BIG, 0.45), st, 0.45, -0.15 + 0.3 * (i % 2))
        b.add(R(A.hp(A.footstep(0.3, 200 + i), 300), A.IR_BIG, 0.5), st + 0.21, 0.25, 0.4)
        st += 0.38
        i += 1
    # drips on the wet steps
    for j in range(5):
        b.add(R(A.beep(1700 + 200 * j, 0.025, 0.5), A.IR_BIG, 0.7), T["floors_end"] + 0.3 + j * 0.55, 0.12, -0.3 + 0.15 * j)
    # first floor: generator, water spray, distant voices
    gstart = SC[4] - 0.5
    gen = generator(SIL0 - gstart)
    gen *= np.interp(np.arange(len(gen)) / SR + gstart, [gstart, SC[4] + 2, T["smoke_end"], T["freeze_end"], T["gen_end"], SIL0],
                     [0.05, 0.12, 0.35, 0.35, 0.45, 0.0])
    b.add(gen * 0.16, gstart, 1.0, 0.35)
    spray = A.bp(A.noise(SIL0 - SC[4]), 1500, 9000) * 0.014
    spray *= np.interp(np.arange(len(spray)) / SR, [0, 2.5, 4, SIL0 - SC[4] - 0.2, SIL0 - SC[4]], [0, 0.3, 1, 1, 0])
    b.add(spray, SC[4], 1.0, -0.1)
    b.add(A.lp(R(A.murmur(2.0), A.IR_BIG, 0.8), 900), SC[4] + 1.0, 0.06, 0.6)
    b.add(A.lp(R(A.murmur(1.5), A.IR_BIG, 0.8), 700), T["lobby_end"] + 0.6, 0.05, 0.7)
    b.add(R(A.siren(6), A.IR_BIG, 0.8), SC[5] + 2, 0.02, 0.8)
    # splash when he tests the water
    sp = A.bp(A.noise(0.4), 300, 4000) * np.exp(-np.arange(int(0.4 * SR)) / SR * 10)
    b.add(sp, T["office_end"] + 0.35, 0.3)
    # knocking on the security-office glass
    for j in range(3):
        b.add(A.hp(A.knock(), 400) * 0.6, T["help_end"] + 1.6 + j * 0.3, 0.25, -0.4)
    # phone: keypad 9-1-1, ringback, fast busy
    for j, f in enumerate((1477, 697, 697)):
        b.add(A.tone2(f, 852 if j == 0 else 1209, 0.12) * 0.15, SC[6] + 0.1 + j * 0.22, 1.0, 0.2)
    b.add(A.bp(A.tone2(440, 480, 1.4), 300, 3400) * 0.08, SC[6] + 0.9, 1.0, 0.2)
    for j in range(5):
        b.add(A.bp(A.tone2(480, 620, 0.25), 300, 3400) * 0.09, SC[6] + 2.45 + j * 0.5, 1.0, 0.2)
    # phone vibration (3 buzzes) + message tone
    for j in range(3):
        kz = np.arange(int(0.3 * SR)) / SR
        vib = A.lp(np.sign(np.sin(2 * np.pi * 160 * kz)) * (1 + 0.5 * np.sin(2 * np.pi * 37 * kz)), 900) * A.env_ad(len(kz), 0.01, 0.03)
        b.add(vib * 0.12, SC[7] + j * 0.45, 1.0, 0.1)
    b.add(A.beep(1568, 0.08, 0.3), SC[7] + 1.35, 1.0)
    b.add(A.beep(2093, 0.12, 0.3), SC[7] + 1.46, 1.0)
    # reveal: light switches on (click + flicker buzz), sting, then cut to black
    b.add(A.click(3000, 0.04), T["light_on"], 0.7)
    kf = np.arange(int(0.4 * SR)) / SR
    flick = A.bp(np.sign(np.sin(2 * np.pi * 120 * kf)), 200, 4000) * (np.sin(2 * np.pi * 30 * kf) > 0) * 0.05
    b.add(flick, T["light_on"], 1.0, -0.3)
    hitd = 3.0
    kh = np.arange(int(hitd * SR)) / SR
    sting = (np.sin(2 * np.pi * 622 * kh) + np.sin(2 * np.pi * 659 * kh) + np.sin(2 * np.pi * 1318 * kh) * 0.5) * np.exp(-kh * 1.2)
    b.add(R(sting, A.IR_BIG, 0.6) * 0.05, T["light_on"] + 0.25, 1.0)
    b.add(R(A.boom(3.0), A.IR_BIG, 0.4), T["light_on"] + 0.25, 0.35)
    b.add(R(A.boom(3.0), A.IR_BIG, 0.4), T["black"], 0.3)
    return b


def voice():
    v = np.zeros(N + SR * 2)
    for l in LINES:
        x, sr = sf.read(l["wav"])
        if x.ndim > 1:
            x = x.mean(1)
        fx = l.get("fx", "")
        if fx == "boy_far":
            x = resample_poly(x, 8, 9)          # +2 semitones (played at 24 kHz -> higher, younger)
            sr_eff = sr
        else:
            sr_eff = sr
        if sr_eff != SR:
            g = math.gcd(sr_eff, SR)
            x = resample_poly(x, SR // g, sr_eff // g)
        x = A.hp(x, 70)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        if fx == "muffled":
            x = A.reverb(A.lp(x, 1100), A.IR_ROOM, 0.35) * 0.75
        elif fx == "boy_far":
            x = A.reverb(A.lp(x, 3500), A.IR_BIG, 0.6) * 0.45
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
    i0, i1 = int(SIL0 * SR), int(SIL1 * SR)
    sil[i0:i1] = 0.03
    L = v + m * du * 0.62 + b.L[:N] * (0.4 + 0.6 * du) * sil
    Rr = v + np.roll(m, int(0.012 * SR)) * du * 0.62 + b.R[:N] * (0.4 + 0.6 * du) * sil
    out = np.stack([L, Rr], 1)
    out /= max(1e-9, np.max(np.abs(out))) / 0.89
    n_end = int(END * SR)
    out = out[:n_end]
    out[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))[:, None]
    sf.write(os.path.join(BUILD2, "mix.wav"), out.astype(np.float32), SR)
    print("wrote mix.wav", n_end / SR)


if __name__ == "__main__":
    main()
