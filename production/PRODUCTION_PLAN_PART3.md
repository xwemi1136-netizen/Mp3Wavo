# PART 3 — SOMEONE IS CONTROLLING THE GENERATOR
### Production plan (continues directly from Part 2's final frame)

| Spec | Value |
|---|---|
| Duration | 89.5 s |
| Format | 9:16, 1080 × 1920, 30 fps, H.264 + AAC, −14 LUFS |
| Style | Identical to Parts 1–2: same rigs, palette, HUD, subtitle system, grain and vignette |
| Narrator | Kokoro‑82M `am_michael`, speed 1.12 (unchanged) |
| New voice | Maintenance worker: `am_onyx` (speed 0.98), plus a whisper version (speed 0.82, breathy) for the last line |
| Output | `output/you_woke_up_ep3.mp4` |

**Reused:** the hero, boy and sister rigs, and the Part 1 stairwell and 41st-floor corridor. From Part 2: the whole flooded lobby renderer (`render2.lobby_frame`), the security office, generator, smoke, water, beams, phone UI and HUD/subtitles. Two small backward-compatible hooks were added to it: `gen_level`, to sputter and stop the generator, and `shadow_sprite`, to put a specific figure in the office. The audio synth library and the generator engine sound (`audio.py`, `audio2.py`) are also reused.

**New:** the `WORKER` rig in `lib.py`. He has the same tall, broad proportions as Part 2's silhouette, so he *is* that shape: grey hair, a red cap, round glasses, a grey mustache, and a navy work jacket with reflective stripes. The new environments are in `envs3.py`: the flooded basement plant room and the rooftop access door. The shot list is in `render3.py`, audio in `audio3.py`, voice lines in `narration3.py`, and the timeline in `timeline3.py`.

**Safety:** the electrical danger is shown as water creeping toward a cable joint, with a tiny spark. There are no explosions and no injuries. The knocking on the roof door is never explained.

---

## 1. Narration (as recorded)

| # | Sc | In | Out | Voice | Line |
|---|---|---|---|---|---|
| 1 | 1 | 0.50 | 1.92 | narrator | You thought the girl was alone. |
| 2 | 1 | 2.28 | 4.69 | narrator | But someone else was standing right behind her. |
| 3 | 1 | 5.17 | 8.35 | narrator | The lights flicker. And the shadow slowly turns toward you. |
| 4 | 2 | 9.87 | 11.20 | narrator | Then the door opens. |
| 5 | 2 | 11.76 | 13.68 | narrator | It's the building's maintenance worker. |
| 6 | 2 | 13.96 | 16.84 | narrator | He tells you that he turned on the generator himself. |
| 7 | 2 | 17.16 | 19.35 | **worker** | "I had to keep the water pumps running." |
| 8 | 2 | 19.75 | 23.41 | narrator | He has been down here for hours, trying to keep the building alive. |
| 9 | 3 | 24.29 | 26.15 | narrator | But then, he shows you the basement. |
| 10 | 3 | 26.43 | 28.82 | narrator | A broken pipe is flooding the lower floors. |
| 11 | 3 | 29.14 | 32.59 | narrator | And the generator is running dangerously close to the water. |
| 12 | 3 | 32.95 | 35.07 | **worker** | "If that water reaches the cables..." |
| 13 | 3 | 35.55 | 38.13 | narrator | One spark, and the whole lobby becomes deadly. |
| 14 | 4 | 39.09 | 42.88 | narrator | He tells you there is another exit, through the second floor corridor. |
| 15 | 4 | 43.16 | 47.41 | **worker** | "The second floor stairs lead down behind the office. It's the only safe way." |
| 16 | 4 | 47.81 | 49.64 | narrator | You finally have a way to reach her. |
| 17 | 4 | 50.12 | 52.16 | narrator | But suddenly, the generator stops. |
| 18 | 4 | 52.80 | 54.83 | narrator | And the entire building goes dark again. |
| 19 | 5 | 56.55 | 57.88 | narrator | You turn on your flashlight. |
| 20 | 5 | 58.36 | 60.10 | narrator | Then, another message arrives. |
| 21 | 5 | 61.06 | 63.88 | narrator | "The power is not the problem. Check the rooftop." |
| 22 | 5 | 64.36 | 66.59 | narrator | Someone knows what's happening in this building. |
| 23 | 5 | 66.87 | 68.82 | narrator | And they want you to go to the rooftop. |
| 24 | 5 | 69.22 | 71.65 | narrator | You look at the worker. His face turns pale. |
| 25 | 6 | 72.79 | 74.61 | narrator | You look up, into the dark stairwell. |
| 26 | 6 | 75.01 | 77.85 | narrator | Forty-one floors above you, something is waiting. |
| 27 | 6 | 78.57 | 81.12 | **worker (whisper)** | "Whatever you do... don't open that door." |

The brief's narration is used verbatim. Lines 3, 7, 8, 12, 13, 15, 21, 24 and 26 are additions. They voice the worker's explanations that the brief describes, read the on-screen message aloud, and carry the episode to 75–90 s. Lines 3 and 14 are short narration lines bridging the beats the brief describes.

## 2. New character: the maintenance worker
- Middle-aged (about 55). Light skin, **grey hair and a grey mustache**, **round black-framed glasses**, **dark-red cap**.
- **Navy work jacket** `#303E5C` with two **reflective stripes**, grey trousers, brown work boots. He carries a small flashlight.
- Built on the same tall, broad proportions as Part 2's silhouette, so the reveal is consistent: the "shadow" is him, lit from behind.
- Acting: calm but exhausted, and protective. In the last scene he is terrified (pale, eyes wide, a bead of sweat).

**AI reference prompt:** `Character turnaround sheet in the same simple 2D cartoon style as the reference characters, a 55-year-old building maintenance worker, tall and broad, light skin, grey hair, grey mustache, round black glasses, dark red baseball cap, navy work jacket with two reflective silver stripes, grey work trousers, brown boots, small flashlight. Front, back and expressions (tired, explaining, pointing, terrified, whispering). Plain dark background, no text`

## 3. Storyboard, camera and animation

| Shot | Time | Content | Camera | Motion |
|---|---|---|---|---|
| **SCENE 1 — THE SILHOUETTE** | | | | |
| 1A | 0.00–7.75 | **Exactly Part 2's last frame:** security office, a cold light on, a dark figure behind the frightened sister. At 5.07 the light **flickers** (1.4 s strobe). In the dark frames the figure **turns from back view to front view**, and the round glasses become faintly visible. | Pulls back from Part 2's tight framing (zoom 5.5 → 4.1) to reveal the full figure | Sister breathing and knocking, light strobe, figure turn |
| 1B | 7.75–9.47 | The hero's reaction: eyes wide, mouth open. He snaps his flashlight up toward the office. | Push 175 → 195 px/u | Arm raise 0.2–0.7 s, beam |
| **SCENE 2 — THE TRUTH** | | | | |
| 2A | 9.47–13.71 | The office glass door swings open. **The worker steps out** into the doorway, palm raised: "it's okay". The hero's flashlight is on him. | Push 2.4 → 2.7 | Door swing 0.3–1.3 s, step 1.1–2.6 s |
| 2B | 13.71–19.45 | Worker medium close-up, warm light from the hero's flashlight. He explains, mouth animating on his line ("I had to keep the water pumps running"). | Slow push 190 → 210 px/u | Blinking, breathing, amber rim from the generator beacon |
| 2C | 19.45–23.89 | Two-shot across the water: the hero (back view, right) and the worker at the office door, with the sister calmer behind the glass. | Slow push | Spray, ripples, beacon |
| **SCENE 3 — THE REAL DANGER** | | | | |
| 3A | 23.89–26.33 | The worker points toward the basement stairs. | Static medium | Arm extends 0.2–0.9 s, eyes follow |
| 3B | 26.33–32.75 | **Basement:** a burst riser sprays, the water level rises (1380 → 1250), orange extension cables run down into the room, the pump is half-submerged, and a flashlight sweeps the room. | Pan right + push 1.05 → 1.3 | 70 spray streaks, ripples, rising water |
| 3C | 32.75–35.45 | **Cable close-up:** the generator's cable runs across the wet floor, and water creeps toward the plug joint. A tiny blue spark flickers once the water arrives. | Push 3.4 → 3.9 | Water edge advances over 2.4 s |
| 3D | 35.45–38.69 | The hero realises: amber rim light, worried. | Push 170 → 190 px/u | — |
| **SCENE 4 — THE DECISION** | | | | |
| 4A | 38.69–43.06 | The sister behind the glass, with the hero's flashlight on her. | Push 3.4 → 3.8 | Knocking hands, breathing |
| 4B | 43.06–47.61 | The worker points **up** (second floor) and explains the route (worker line). | Static medium | Arm rises 0.3–1.0 s |
| 4C | 47.61–50.02 | **Second-floor corridor:** a big painted "2", a green "STAIR B ↓" sign, a flashlight beam. | Pan + push 1.4 → 1.7 | — |
| 4D | 50.02–52.59 | **Generator sputters and stops** at 51.32: shaking, stutter, the beacon dies, smoke thins, then everything drops to black. | Push 3.4 → 3.8 | gen_level 1 → stutter → 0 |
| 4E | 52.59–55.95 | **Total darkness.** | — | Fade to 98% black |
| **SCENE 5 — THE IMPOSSIBLE MESSAGE** | | | | |
| 5A | 55.95–58.26 | Black, then **click**: the hero's flashlight comes on under his face and lights him up. | Static | Light ramps on over 0.12 s |
| 5B | 58.26–64.26 | The phone vibrates three times ("NEW MESSAGE"), then **FROM: UNKNOWN / THE POWER IS / NOT THE PROBLEM. / CHECK THE ROOFTOP.** types on. PHONE 2%. | Push 1.15 → 1.25 | Vibration shake ±10 px |
| 5C | 64.26–69.12 | The hero reads it, then slowly looks **up**. | Push 185 → 205 px/u | Eyes rise 1.0–2.2 s |
| 5D | 69.12–72.29 | **The worker turns pale:** skin shifts colder and lighter, eyes go wide, a bead of sweat runs down. | Push 200 → 225 px/u | Tremble ±3 px |
| **SCENE 6 — CLIFFHANGER** | | | | |
| 6A | 72.29–78.37 | Looking up the 41-floor stairwell shaft, with the flashlight beam going up. | Long push upward, zoom 1.0 → 2.6 | Beam |
| 6B | 78.37–81.32 | Extreme close-up of the worker, lit from below, **whispering**: "Whatever you do... don't open that door." | Push 260 → 300 px/u | Mouth animates |
| 6C | 81.32–86.02 | **Rooftop access door** ("ROOF ACCESS / ALARM WILL SOUND", the "R" landing sign) under a trembling flashlight circle. **Silence** from 81.7 to 83.5. Then **three heavy knocks from the other side** (83.52 / 83.97 / 84.42): the door shakes and dust falls. | Slow dolly in, zoom 1.0 → 1.55 | Shake on every knock |
| 6D | 86.02–89.50 | **Cut to black.** "WHAT IS ON / **THE ROOFTOP?**" then **PART 4?** | — | Fade-ins |

## 4. Keyframe image prompts (new shots; add the Part 1 style suffix and negative prompt)

| KF | Shot | Prompt |
|---|---|---|
| Q1 | 1A | `Close view through a security office glass door at night, frightened teenage girl with shoulder-length brown hair and teal jacket in front, behind her a tall completely dark silhouette with faint round glasses lit from behind by a flickering cold light` |
| Q2 | 2A | `Security office glass door swinging open in a flooded dark lobby, a middle-aged maintenance worker with grey mustache, round glasses, red cap and navy work jacket with reflective stripes stepping out with a calming raised hand, flashlight beam on him` |
| Q3 | 2B | `Medium close-up of the same maintenance worker explaining calmly but tired, warm flashlight light on his face, blurred office and girl behind him` |
| Q4 | 3B | `Basement plant room flooding, burst vertical water pipe spraying, dark water rising, orange extension cables hanging down from the stairs into the room, half submerged blue water pump, electrical panel with lightning symbol, flashlight beam` |
| Q5 | 3C | `Close-up of an orange extension cable and its plug junction lying on a wet marble floor next to a small yellow generator, dark water creeping toward the plug, a tiny blue spark` |
| Q6 | 4C | `Dark apartment-building corridor, big painted number 2 on the wall, green glowing stair sign, flashlight beam` |
| Q7 | 5A | `Pitch black, young man in yellow hoodie suddenly lit from below by his own flashlight, worried face` |
| Q8 | 5D | `Close-up of the maintenance worker turning pale with fear, eyes wide behind round glasses, a bead of sweat, flashlight from below, black background` |
| Q9 | 6A | `Looking straight up a high-rise stairwell shaft into darkness, railings spiraling up, a flashlight beam pointing up` |
| Q10 | 6C | `Top landing of a concrete stairwell, grey steel rooftop access door with small black wired-glass window, red push bar, yellow warning placard, a trembling flashlight circle on the door, dust falling from the frame` |

## 5. Animation prompts (image-to-video)

| Shot | Prompt |
|---|---|
| 1A | `The light behind the girl flickers on and off; during the flicker the dark figure behind her slowly turns to face the camera; the camera slowly pulls back` |
| 1B | `Young man gasps and raises his flashlight toward the office` |
| 2A | `The glass door swings open and the maintenance worker steps out into the doorway, raising one hand calmly` |
| 2B | `The worker explains, speaking, blinking, tired eyes, slow push-in` |
| 3A | `The worker points toward the basement stairs, eyes following his hand` |
| 3B | `Camera pans across a flooding basement, a burst pipe sprays, water rises slowly, flashlight beam sweeps` |
| 3C | `Dark water creeps slowly toward the cable plug on the wet floor; a tiny blue spark flickers` |
| 4B | `The worker raises his arm and points upward while speaking` |
| 4D | `The generator shakes harder, sputters, its amber beacon flickers out and everything goes black` |
| 5A | `In total darkness a flashlight clicks on and lights the young man's face from below` |
| 5B | `The old phone vibrates three times in the hand, then a message types onto the screen` |
| 5C | `Young man reads the message, then slowly lifts his eyes upward` |
| 5D | `The worker's face drains of color, his eyes widen, a bead of sweat runs down` |
| 6A | `Slow, long push straight up the dark stairwell shaft` |
| 6B | `Extreme close-up of the worker whispering, lit from below` |
| 6C | `Slow dolly toward the rooftop door; silence; then three heavy knocks from the other side shake the door and shake dust from the frame; hard cut to black` |

## 6. Sound effects (all synthesized)

| Time | SFX |
|---|---|
| 0–51.6 | **Generator hum** (continuing from Part 2), pipe spray hiss, echoing drips |
| 5.07–6.3 | Electrical flicker buzz on the office light |
| 9.8–11.3 | Door latch, glass door creak, wading steps in water |
| 26.1–33.8 | **Basement water gushing** with a big echo |
| 34.2–35.7 | Subtle electrical crackle at the cable joint |
| **50.4–51.3** | **Generator sputters**, then stops: relay click and low thump at 51.32 |
| 52–56 | Near silence, the building's quiet |
| 56.85 | Flashlight click |
| 58.26 / 58.71 / 59.16 | **Phone vibration** |
| 59.61 | Message chime |
| 72.3–81.3 | Stairwell wind rising up 41 floors |
| **81.7–83.5** | **Total silence** (−70 dB) |
| **83.52 / 83.97 / 84.42** | **Three heavy knocks on the steel door** (low thud + metallic ring + stairwell reverb) |
| 86.02 | Cut-to-black boom |

Music: the same D-minor dark ambient synth with the Eb clash from Part 2. It cuts out when the generator dies and returns with the flashlight. A heartbeat pulse accelerates to about 112 BPM, a tension cluster and a 4 s riser build into the silence, and the final drone sits under the end card. Narration is ducked over everything.

## 7. Subtitles
Same system as Parts 1–2: Anton 104 px, white with orange key words, 3 words per chunk, y ≈ 1390, faces framed above. The 84 cues are in `subtitles_part3.srt`. Dialogue appears in orange quotes. The rooftop message is both read aloud and shown on the phone.

## 8. Survival-interface updates

| Time | Change |
|---|---|
| 9.77 | HUD returns: DAY 1 · TIME **23:24** · FLOOR 1 · POWER OFF · **GENERATOR ON** · SIGNAL UNSTABLE · FOOD 5 DAYS · WATER 10 L · PHONE **3%** · DANGER HIGH |
| 26.4 | **DANGER: ELECTRIC** |
| 51.32 | **GENERATOR OFF**, TIME 23:29 |
| 59.56 | PHONE **2%**, TIME **23:31**, **DANGER: UNKNOWN** |
| 81.3 | HUD fades out for the cliffhanger |

## 9. Export
H.264 High, 1080 × 1920, 30 fps, CRF 20, max 7.5 Mbps, AAC 256 kbps at 48 kHz, −14 LUFS / −1.5 dBTP, `+faststart`. Rebuild all three episodes with `production/make_video.sh`.
