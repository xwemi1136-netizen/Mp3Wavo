"""Generate the voice-over line by line with Kokoro-82M (offline neural TTS).

Writes one WAV per line plus build/narration.json with durations, which the
renderer and the audio mixer use as the master timeline.

Usage: python3 narration.py <kokoro_dir> <build_dir>
  kokoro_dir must contain model.onnx and voices.npz
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

# (scene, spoken text, subtitle text, pause after line in seconds)
# Subtitle text uses *asterisks* to mark words highlighted in orange.
LINES = [
    (1, "Imagine waking up one day and discovering that the entire city has lost electricity.",
        "Imagine waking up one day and discovering that the *entire city* has *lost electricity.*", 0.35),
    (1, "No lights. No elevators. No internet.",
        "*No lights.* *No elevators.* *No internet.*", 0.25),
    (1, "And nobody knows when it will come back.",
        "And *nobody knows* when it will come back.", 0.6),
    (2, "You live on the forty-first floor of an ordinary apartment building.",
        "You live on the *41st floor* of an ordinary apartment building.", 0.3),
    (2, "At first, you think it's just another temporary power outage.",
        "At first, you think it's just another *temporary* power outage.", 0.3),
    (2, "But something feels different.",
        "But something feels *different.*", 0.7),
    (3, "You look outside, and realize that the entire neighborhood is affected.",
        "You look outside and realize the *entire neighborhood* is affected.", 0.3),
    (3, "You try calling your family, but the call won't connect.",
        "You try calling your family, but the call *won't connect.*", 0.35),
    (3, "Something much bigger is happening.",
        "Something *much bigger* is happening.", 0.7),
    (4, "You check the refrigerator. No power.",
        "You check the refrigerator. *No power.*", 0.4),
    (4, "You try the elevator. It's completely dead.",
        "You try the elevator. It's *completely dead.*", 0.45),
    (4, "And suddenly, you realize that getting down from the forty-first floor is going to be a serious problem.",
        "And suddenly you realize that getting down from the *41st floor* is going to be a *serious problem.*", 0.7),
    (5, "And this isn't entirely fictional.",
        "And this isn't *entirely fictional.*", 0.35),
    (5, "On August fourteenth, two thousand three, a massive blackout affected approximately fifty million people across the United States and Canada.",
        "On *August 14, 2003,* a massive blackout affected approximately *50 million people* across the *United States and Canada.*", 0.35),
    (5, "For many people, normal life suddenly stopped.",
        "For many people, normal life *suddenly stopped.*", 0.7),
    (6, "By nightfall, you understand that the biggest problem isn't the darkness.",
        "By nightfall, you understand the biggest problem *isn't the darkness.*", 0.3),
    (6, "It's the uncertainty.",
        "It's the *uncertainty.*", 0.35),
    (6, "You don't know how long this will last.",
        "You don't know *how long* this will last.", 0.3),
    (6, "And your phone is almost dead.",
        "And your phone is *almost dead.*", 0.9),
    (7, "But then, someone knocks on your door.",
        "But then, *someone knocks* on your door.", 1.1),
    (7, "When you finally open it, you discover a little boy, standing alone in the darkness.",
        "When you finally open it, you discover a *little boy* standing *alone* in the darkness.", 0.8),
    (8, "Then, he shows you a message on his phone.",
        "Then he shows you a *message* on his phone.", 0.5),
    (8, "It says: Do not go to the first floor.",
        "It says: *\"Do not go to the first floor.\"*", 0.9),
    (8, "Why?",
        "*Why?*", 0.5),
    (8, "And what is happening downstairs?",
        "And what is happening *downstairs?*", 1.6),
    (8, "To be continued.",
        "*To be continued.*", 0.5),
]

# Extra silence (seconds) inserted at the start of a scene, for visual beats
SCENE_LEAD = {1: 0.6, 2: 0.5, 3: 0.3, 4: 0.3, 5: 0.5, 6: 0.4, 7: 0.3, 8: 0.3}

VOICE = "am_michael"
SPEED = 1.12


def main():
    kdir, bdir = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(bdir, "vo"), exist_ok=True)
    k = Kokoro(os.path.join(kdir, "model.onnx"), os.path.join(kdir, "voices.npz"))
    t = 0.0
    out = []
    prev_scene = None
    for i, item in enumerate(LINES):
        scene, spoken, sub, pause = item[:4]
        opts = item[4] if len(item) > 4 else {}
        voice = opts.get("voice", VOICE)
        if scene != prev_scene:
            t += SCENE_LEAD[scene]
            prev_scene = scene
        samples, sr = k.create(spoken, voice=voice, speed=opts.get("speed", SPEED), lang="en-us")
        samples = np.asarray(samples, dtype=np.float32)
        # trim leading/trailing near-silence so timing is tight
        idx = np.where(np.abs(samples) > 0.01)[0]
        if len(idx):
            samples = samples[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
        path = os.path.join(bdir, "vo", f"line{i:02d}.wav")
        sf.write(path, samples, sr)
        dur = len(samples) / sr
        out.append(dict(i=i, scene=scene, start=round(t, 3), dur=round(dur, 3),
                        sub=sub, spoken=spoken, wav=path, sr=sr, voice=voice,
                        fx=opts.get("fx", "")))
        t += dur + pause * 0.8
    with open(os.path.join(bdir, "narration.json"), "w") as f:
        json.dump(dict(lines=out, total=round(t, 3)), f, indent=1)
    for o in out:
        print(f"{o['scene']} {o['start']:6.2f} {o['dur']:5.2f}  {o['spoken'][:60]}")
    print("TOTAL", round(t, 2))


if __name__ == "__main__":
    main()
