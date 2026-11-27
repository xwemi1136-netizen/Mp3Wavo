# PART 2 — WHAT IS HAPPENING ON THE FIRST FLOOR?
### Production plan (continues directly from Part 1's final frame)

| Spec | Value |
|---|---|
| Duration | 85.0 s |
| Format | 9:16, 1080 × 1920, 30 fps, H.264 + AAC, −14 LUFS |
| Style | Identical to Part 1 (same character rigs, palette, HUD, subtitle system, grain and vignette) |
| Narrator | Kokoro‑82M `am_michael`, speed 1.12 (unchanged from Part 1) |
| New dialogue voices | Sister: `af_bella`, muffled behind glass. Boy: `af_sky`, pitched up 2 semitones, distant stairwell echo |
| Output | `output/you_woke_up_ep2.mp4` |

**What was reused rather than rebuilt:** the hero and boy rigs (`lib.py`), the 41st-floor corridor and the Part 1 stairwell (`envs.py`), and the entry hall and outer hallway. The HUD, subtitle chunker and renderer, title cards, phone UI and close-up phone, vignette and grain come from `render.py` (imported). The synth library (footsteps, clang, boom, creak, beeps, reverbs, ducking) comes from `audio.py`, and the narration pipeline from `narration.py`, now extended with per-line voices. No dependencies were reinstalled.

**New for Part 2:** the sister and the silhouette rigs (`lib.py`: `SISTER`, `SHADOW`), and the environments in `envs2.py`: the looking-up stair flight, the wet-footprint stairwell, the stair door, the flooded lobby with the security office, the generator and the office interior. The shot list is in `render2.py`, the audio in `audio2.py`, the voice lines in `narration2.py`, and the beat timeline in `timeline2.py`.

**Safety and realism:** the danger is shown without injuries or explosions. The threats are water spreading near a running generator, and generator exhaust (smoke) inside a building. Both are real hazards during long blackouts. The cliffhanger figure is an unlit silhouette and is never shown attacking anyone.

---

## 1. Narration (as recorded)

| # | Sc | In | Out | Voice | Line |
|---|---|---|---|---|---|
| 1 | 1 | 0.50 | 1.84 | narrator | You remember the message. |
| 2 | 1 | 2.04 | 3.66 | narrator | Do not go to the first floor. |
| 3 | 1 | 4.02 | 8.71 | narrator | But when you ask the boy why, he tells you something that makes you even more nervous. |
| 4 | 2 | 9.51 | 12.51 | narrator | He tells you that his sister went downstairs an hour ago. |
| 5 | 2 | 12.75 | 14.23 | narrator | She was supposed to come back. |
| 6 | 2 | 14.51 | 15.61 | narrator | But she never did. |
| 7 | 2 | 16.73 | 19.08 | narrator | Then, a metallic bang echoes up the stairwell. |
| 8 | 3 | 19.96 | 21.41 | narrator | You decide to investigate. |
| 9 | 3 | 21.69 | 23.89 | narrator | Your flashlight is the only light you have. |
| 10 | 3 | 24.17 | 26.12 | narrator | You slowly walk down the staircase. |
| 11 | 3 | 26.45 | 29.37 | narrator | But after a few floors, you notice something strange. |
| 12 | 3 | 29.77 | 31.48 | narrator | Wet footprints. Leading down. |
| 13 | 4 | 32.52 | 34.45 | narrator | The first floor is partially flooded. |
| 14 | 4 | 34.73 | 39.13 | narrator | An emergency generator is running nearby, and smoke is filling the lobby. |
| 15 | 4 | 39.41 | 42.28 | narrator | Suddenly, you understand why someone sent that warning. |
| 16 | 5 | 43.27 | 43.81 | **sister** | "Help!" |
| 17 | 5 | 44.21 | 46.04 | narrator | Then you hear someone calling for help. |
| 18 | 5 | 46.28 | 49.60 | narrator | Behind the security office door, you see the boy's sister. |
| 19 | 5 | 49.88 | 51.01 | narrator | She's still alive. |
| 20 | 5 | 51.41 | 52.33 | **boy** | "Is she there?" |
| 21 | 6 | 53.37 | 55.19 | narrator | You have almost no battery left. |
| 22 | 6 | 55.43 | 57.30 | narrator | The emergency call won't connect. |
| 23 | 6 | 57.58 | 61.48 | narrator | There is a fire exit on the other side. But the water keeps spreading. |
| 24 | 6 | 61.80 | 65.45 | narrator | You have found the girl, but you still don't know how to reach her safely. |
| 25 | 7 | 66.49 | 68.53 | narrator | But then, you receive another message. |
| 26 | 7 | 70.05 | 75.30 | narrator | And suddenly, you realize that the generator might not be the only thing you need to worry about. |

Lines 7, 9, 12 and 23 were added to the brief's voice-over. They describe what is on screen and bring the episode into the 75–90 s range. The final reveal (75.4–79.9) and the end card (79.9–85.0) have no narration.

---

## 2. Characters

- **Hero** and **boy**: unchanged from Part 1 (same rig and colours). From Scene 2 the hero carries a black flashlight in his right hand; his phone goes in his pocket and comes back out for the call.
- **Sister (new)**, about 17. Light skin `#F0C6A6`. **Shoulder-length medium-brown hair** `#6C4426`, the same colour family as her brother's. Large eyes with small lashes. **Teal zip jacket** `#34686C`, blue jeans `#3A4868`, white sneakers. She is frightened but alert, with her hands on the glass.
- **Silhouette (new)**: a tall figure, all near-black `#08080A`, back-lit, no face or details. It is seen only once the second light turns on.

**AI reference prompt, sister:** `Character turnaround sheet in the same simple 2D cartoon style as the reference boy, a frightened 17-year-old girl, his older sister, round head, light skin, shoulder-length medium-brown hair with rounded fringe, very large white oval eyes with small lashes, worried eyebrows, teal zip jacket, blue jeans, white sneakers. Front, back and 4 expressions (calling for help, scared, relieved, shocked). Plain dark background, no text`

**AI reference prompt, silhouette:** `Tall featureless human silhouette standing in a dark small office, back-lit by a cold flashlight, completely black shape, no face visible, 2D cartoon style, no text`

---

## 3. Storyboard, camera and animation (shot by shot)

| Shot | Time | Content | Camera | Motion |
|---|---|---|---|---|
| **SCENE 1 — THE WARNING** | | | | |
| 1A | 0.00–2.00 | **Continuation of Part 1's final frames:** the boy's trembling hand holds the phone reading "DO NOT GO TO THE FIRST FLOOR." Title "PART 2 / WHAT IS HAPPENING ON THE FIRST FLOOR?" | Slow push 1.30 → 1.38 | Hand tremble ±6 px, screen glow, distant metallic tail from Part 1 |
| 1B | 2.00–4.00 | The hero's frightened face, exactly as Part 1 ended (eyes left, red rim light). His eyes come back down to the boy. | Static close-up | Eyes −1 → down, rim light fades, he blinks for the first time |
| 1C | 4.00–9.11 | The boy hesitates: he looks away and down (0.3–1.0 s), then back up at the hero (3.6–4.4 s), while the flashlight trembles. | Push 215 → 245 px/u toward his face | Breathing 4 rad/s, blinking |
| **SCENE 2 — SOMETHING IS WRONG** | | | | |
| 2A | 9.11–16.06 | Two-shot in the 41st-floor corridor. The boy (left) talks, with his mouth animating, and looks up at the hero (right), who holds his phone. The emergency light flickers. | Push zoom 1.30 → 1.42 | Boy's mouth cycles ~2 Hz, both blinking |
| 2B | 16.06–17.48 | **BANG**: a white flash and camera shake. Both snap their heads toward the stairwell (screen left), eyes wide and mouths open. | Shake ±30 px, decaying over 0.6 s | Heads turn over 0.3 s |
| 2C | 17.48–19.56 | Insert: a hand in the yellow sleeve grabs the flashlight from the entry shelf, lifts it, and clicks it on. The beam flares. | Static | Hand reaches over 0.5 s, lifts over 0.6 s, beam on at +1.15 s |
| **SCENE 3 — THE STAIRCASE** | | | | |
| 3A | 19.56–23.09 | The stair door under its red EXIT sign. The hero (back view) pushes it open with his left hand, and his beam enters the darkness. The boy peeks in from the left. | Locked, the hero walks away (scale 118 → 96) | Door swings 0.6–1.7 s, beam sways |
| 3B | 23.09–24.37 | Looking down the stairwell (Part 1 asset). The emergency light flickers and a **faint orange glow far below** flickers. The flashlight beam sweeps across. | Tilt down + push 1.05 → 1.35 | Beam ±220 px sine sweep |
| 3C | 24.37–26.55 | From the landing looking up: the hero walks **down toward camera**, flashlight forward. The boy follows a few steps above with his own flashlight. | Locked low angle | Walk 5 rad/s, perspective scale per step |
| 3D | 26.55–29.67 | Montage of landings: painted floor numbers **38 → 27 → 15 → 6**, each revealed by the flashlight beam sweeping across the wall. | Quick cuts with a dip to black | Beam circle crosses the frame in each 0.78 s beat |
| 3E | 29.67–32.12 | **Wet footprints** on the steps, leading down. The beam follows them; a drip falls and ripples. Orange glow below. | Push 1.1 → 1.3 while following down | Beam travels y 1700 → 1080 |
| **SCENE 4 — THE FIRST FLOOR** | | | | |
| 4A | 32.12–34.63 | Second-floor landing: smoke drifts in, the emergency light is weaker, and the hero covers his nose with his sleeve. | Push 150 → 170 px/u | Smoke particles rise, the arm lifts to the face |
| 4B | 34.63–39.26 | **Lobby reveal** from the stair doorway (hero back view, left). Flooded marble floor with moving ripples. A pipe sprays from the ceiling. A **portable generator** shakes by the entrance doors, puffing exhaust smoke. The amber beacon rotates, and haze gathers under the ceiling. The SECURITY office is at the left, the EXIT → sign above the doors. | Pull out zoom 1.6 → 1.0 | Spray streaks, water lines drift, generator vibrates ±2 px |
| 4C | 39.26–42.77 | The hero realises the danger: amber light pulses on his face, smoke passes in front, and he shifts his weight back. | Medium close-up, background blurred | Amber rim light 1.4 Hz |
| **SCENE 5 — THE UNEXPECTED DISCOVERY** | | | | |
| 5A | 42.77–45.11 | **"HELP!"** (muffled). The hero's head snaps toward the security office; eyes wide, mouth open. | Static | Head turn over 0.35 s |
| 5B | 45.11–50.48 | Security office glass door: **the sister** behind the glass with her hands on it, calling out (mouth animates), knocking (3 knocks). The hero's flashlight circle slides onto the glass. Glass reflections. | Push 3.4 → 3.9 | Knocking hand, blinking, breathing 4.6 rad/s |
| 5C | 50.48–51.31 | Low angle on the hero's sneakers at the edge of the water. He steps forward, ripples reach his shoes, and he pulls back. | Static | Step 0–0.6 s, retreat 1.0–1.4 s |
| 5D | 51.31–52.97 | Looking up the stairwell shaft: the boy's tiny flashlight far above. **"IS SHE THERE?"** echoes down. | Slow push 1.0 → 1.25 | Flashlight flicker |
| **SCENE 6 — A DIFFICULT DECISION** | | | | |
| 6A | 52.97–57.38 | Phone close-up: **3%** blinking red. "CALLING 911…" then "CALL FAILED / NETWORK BUSY". | Push 1.05 → 1.15 | Handheld drift ±2° |
| 6B | 57.38–61.70 | The lobby pans from the green **EXIT →** sign down to the water, which keeps spreading toward camera. | Pan down + pull out 2.3 → 1.6 | Water edge advances 1700 → 2120 world px across Scenes 4–6 |
| 6C | 61.70–66.09 | The hero, torn, looks between the office and the exit (sinusoidal head turns). Amber rim light. | Push 165 → 185 px/u | Head and eyes oscillate at 1.3 rad/s |
| **SCENE 7 — THE NEW MESSAGE** | | | | |
| 7A | 66.09–69.75 | The phone **vibrates** three times (shake ±10 px), showing "NEW MESSAGE". Then "FROM: UNKNOWN / **THE GENERATOR IS NOT SUPPOSED TO BE RUNNING.**" types on (20 chars/s). | Push 1.15 → 1.25 | Vibration pulses 0.3 s on / 0.15 s off |
| 7B | 69.75–72.45 | The hero **freezes**: no blinking, eyes widen, then slowly turn toward the generator (1.0–2.0 s). | Push 240 → 300 px/u | Breathing slows (2 rad/s) |
| 7C | 72.45–75.40 | Generator close-up: vibrating, exhaust smoke, amber beacon, reflections in the water. | Push 3.4 → 4.2 | — |
| 7D | 75.40–76.60 | **Silence.** The security office again: the sister at the glass, everything still. | Slow push | All SFX and music drop to −30 dB |
| 7E | 76.60–79.90 | **A second light switches on inside the office** (flickers on over 0.25 s) and reveals **a dark silhouette standing behind the sister**. She doesn't notice. | Slow zoom toward the silhouette, +1.6 zoom | Light flicker, sister breathing |
| 7F | 79.90–85.00 | **Cut to black.** "WHO IS IN THE / **SECURITY ROOM?**" (80.4), then "**PART 3?**" (81.9). | — | Fade-ins 0.4 s |

---

## 4. Keyframe image prompts (new shots only; use the Part 1 style suffix and negative prompt)

| KF | Shot | Prompt |
|---|---|---|
| P1 | 2A | `Dark apartment-building corridor, a frightened 11-year-old boy with a flashlight on the left talking up to a young man in a yellow hoodie holding an old phone on the right, both front-facing, emergency light flickering at the end of the corridor, cold blue shadows` |
| P2 | 2C | `Close-up of a hand in a yellow hoodie sleeve picking up a black flashlight from a small wooden shelf in a dark entry hall, beam just switching on` |
| P3 | 3A | `Back view of the young man in yellow hoodie pushing open a grey steel stairwell door under a red glowing exit sign, flashlight beam into darkness, small boy peeking from the left` |
| P4 | 3C | `Low angle from a concrete stair landing looking up a flight of stairs with yellow safety edges, the young man in yellow hoodie walking down toward camera with a flashlight, the boy following a few steps above with his own flashlight, dim emergency light` |
| P5 | 3D | `Concrete stairwell wall with a huge painted floor number and an orange stripe, almost dark, lit by a single flashlight circle` |
| P6 | 3E | `Looking down concrete stairs with yellow safety edges, glossy wet footprints on every step leading down into darkness, faint orange glow at the bottom, flashlight circle` |
| P7 | 4B | `Wide view of a building lobby during a blackout, marble floor partially flooded with dark rippling water, burst pipe spraying from the ceiling, small yellow portable generator by the glass entrance doors puffing exhaust smoke, amber warning beacon, a security office with a glass door on the left, a green exit sign, smoky haze, young man silhouette in the foreground stairwell doorway` |
| P8 | 5B | `Close-up of a glass office door at night, a frightened 17-year-old girl with shoulder-length brown hair and teal jacket pressing her hands against the glass and calling for help, warm flashlight circle on the glass, reflections` |
| P9 | 5C | `Low-angle close-up of light grey sneakers stopping at the edge of dark water spreading across a marble lobby floor, ripples` |
| P10 | 7C | `Close-up of a small yellow portable generator running indoors on a wet floor, exhaust smoke rising, amber beacon, ominous` |
| P11 | 7E | `Same girl behind the glass door, a cold light suddenly switched on behind her revealing a tall completely black silhouette standing right behind her, she does not notice, horror suspense, no gore` |

## 5. Animation prompts (image-to-video)

| Shot | Prompt |
|---|---|
| 1A | `Trembling child's hand holding an old phone toward camera, slow push-in, screen glow pulses` |
| 1C | `Boy looks down and away, hesitates, then looks back up, flashlight trembling, slow push toward his face` |
| 2A→2B | `Boy talks quietly to the young man; suddenly both flinch and snap their heads toward the left as a loud bang echoes, camera shakes briefly` |
| 2C | `Hand reaches in, grabs the flashlight, lifts it, clicks it on, beam flares toward camera` |
| 3A | `Young man pushes the stairwell door open slowly with his left hand and steps into darkness, flashlight beam sweeps` |
| 3B | `Camera tilts down the dark stairwell, emergency light flickers, faint orange light pulses far below, flashlight beam sweeps over the steps` |
| 3C | `Young man walks carefully down the stairs toward camera, boy follows a few steps behind, both flashlights bobbing` |
| 3D | `Flashlight beam slides across a painted floor number on a dark wall` (×4 numbers, hard cuts) |
| 3E | `Flashlight beam follows wet footprints down the stairs, a water drip falls and ripples` |
| 4A | `Smoke drifts in, young man coughs and covers his nose with his sleeve` |
| 4B | `Slow pull-back revealing the flooded lobby: water ripples, pipe sprays, generator vibrates and puffs smoke, amber beacon rotates, haze drifts` |
| 5A | `Young man's head snaps to the left toward a voice calling for help` |
| 5B | `Girl knocks on the glass and calls out, flashlight circle slides onto the glass, slow push-in` |
| 5C | `Sneakers step toward the water and pull back as ripples arrive` |
| 6A | `Phone held in hand, battery icon blinks, call fails` |
| 6B | `Camera pans from the green exit sign down to the spreading water` |
| 7A | `Phone vibrates three times in the hand, then a message appears` |
| 7B | `Young man freezes, eyes widen, slowly turns his eyes toward the generator, slow push-in, no blinking` |
| 7E | `A light flickers on inside the office, revealing a dark silhouette standing behind the girl, slow zoom toward the silhouette, then cut to black` |

---

## 6. Sound effects (all synthesized)

| Time | SFX |
|---|---|
| 0.2 | Metallic clang tail continuing from Part 1, far below |
| 0–20 | Hallway air tone |
| **16.06** | **Metallic BANG** in the stairwell (modal clang + sub boom, 4.5 s reverb) |
| 18.63 | Flashlight click |
| 20.1 / 20.2 / 22.8 | Push-bar latch, door creak, heavy door thud |
| 19.6–32 | Stairwell wind, 120 Hz emergency-light buzz |
| 24.4–31.9 | **Footsteps on concrete stairs** (the hero's, and the boy's lighter steps 0.21 s later) |
| 30.0–32.2 | Water drips echoing |
| 31.6–75.5 | **Generator hum** (~26 Hz firing pulses + harmonics + mechanical noise), rising as we near it |
| 32.1–75.5 | Burst-pipe spray hiss |
| 33.1 / 39.9 | **Distant voices** (muffled murmurs from outside and the floors above) |
| 44.7 | Faint siren outside |
| 46.7–47.3 | Knocks on the security-office glass |
| 50.8 | Splash when he tests the water |
| 53.1–55.5 | Keypad 9-1-1 (DTMF), ringback, then **fast busy** tones |
| 66.09 / 66.54 / 66.99 | **Phone vibration** buzzes |
| 67.44 | Message chime |
| **75.5–76.6** | **Silence** (everything drops to −30 dB) |
| 76.60 | Light switch click + flicker buzz, then a dissonant sting + boom |
| 79.90 | Cut-to-black boom |

Music: D-minor dark ambient pad (same synth as Part 1). An Eb clash enters from Scene 4. A heartbeat pulse runs from Scene 3, accelerating from 70 to ~115 BPM. A tremolo tension cluster grows, and a 4 s riser ends in the silence before the reveal. Narration is ducked over everything: music about −10 dB, effects about −8 dB under speech.

## 7. Subtitles
The style is the same as Part 1: Anton 104 px, white with orange key words, at most 3 words per chunk, centred at y ≈ 1390. Faces in close-ups are framed around y ≈ 900, above the subtitle band. The 81 timed cues are in `subtitles_part2.srt`. Dialogue lines are shown in orange quotes ("HELP!", "IS SHE THERE?").

## 8. Survival-interface updates

| Time | Change |
|---|---|
| 9.41 | HUD appears: DAY 1 · TIME **23:02** · FLOOR 41 · POWER OFF · SIGNAL UNSTABLE · FOOD 5 DAYS · WATER **10 L** · PHONE **6%** |
| 26.55–29.67 | FLOOR counts down 38 → 27 → 15 → 6, TIME 23:09 |
| 32.12 | FLOOR 2, **DANGER: SMOKE** |
| 34.63 | FLOOR **1**, TIME 23:14 |
| 52.97 | TIME **23:19**, PHONE **3%** (blinking red), **DANGER: HIGH** |
| 75.2 | HUD fades out for the reveal |

## 9. Export
H.264 High, 1080 × 1920, 30 fps, CRF 20, max 7.5 Mbps, AAC 256 kbps at 48 kHz, loudness-normalised to −14 LUFS / −1.5 dBTP, `+faststart`. Rebuild both episodes with `production/make_video.sh`.
