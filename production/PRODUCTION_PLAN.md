# YOU WOKE UP IN A WORLD WITHOUT ELECTRICITY — Episode 1
### Complete production plan (vertical animated survival short)

| Spec | Value |
|---|---|
| Duration | 90.0 s |
| Format | 9:16 vertical, 1080 × 1920, 30 fps |
| Language | English |
| Voice | Natural male narrator, medium-low, serious, restrained |
| Style | Dark cinematic 2D/2.5D cartoon, survival-sim HUD |
| Historical anchor | Northeast Blackout, August 14, 2003 (~50 million people, 8 U.S. states + Ontario) |
| Fiction | The main character, his building, the boy, the message and every individual event |

> **How this episode was actually produced.** No AI image or video generator was available in the production environment, so the delivered video (`build/you_woke_up_ep1.mp4`) was made procedurally: every character, environment, light change and camera move is drawn and animated in code (`lib.py`, `envs.py`, `render.py`). The narration is an offline neural TTS voice (Kokoro‑82M, voice `am_michael`, `narration.py`). The music and every sound effect are synthesized from scratch (`audio.py`), so nothing is copyrighted. This plan describes that build **and** provides copy‑ready prompts for anyone who wants to remake or upgrade the episode with AI image and video tools (see §6 and §13 for the alternative workflow).

---

## 0. Historical facts used (and only these)

| Fact on screen / in narration | Notes |
|---|---|
| Date: **August 14, 2003** | Northeast Blackout. |
| Start: **about 4:10 PM EDT** | The cascade spread across the grid within minutes after 4:06 PM; most areas, NYC included, lost power around 4:10–4:11 PM. The HUD time **16:10** matches this. |
| **About 50 million people** affected | Widely cited figure (U.S.–Canada Power System Outage Task Force). Shown as "50,000,000 PEOPLE (APPROX.)". |
| **United States + Canada**, "8 U.S. states + Ontario" | Ohio, Michigan, Pennsylvania, New York, Vermont, Massachusetts, Connecticut, New Jersey, and the province of Ontario. |
| Cities shown going dark | Cleveland, Akron, Toledo, Detroit, Lansing, Erie, London (ON), Toronto, Hamilton, Buffalo, Rochester, Syracuse, Ottawa, Albany, New York, Newark, Hartford. |
| Cities shown staying lit | Montreal (Hydro‑Québec grid stayed up), Boston and Philadelphia (largely unaffected). |
| Map | Labelled **"SIMPLIFIED MAP • APPROXIMATE AREA"**; the orange area is illustrative, not a precise outage boundary. |

No other statistics or claims are made. The story world is clearly separated from history by the orange **"REAL HISTORICAL EVENT"** badge, which appears only in Scene 5.

**Period details kept accurate in the fiction:** 2003 phones were candy-bar or flip phones with no flashlight, so the hero lights the fridge with the glow of his phone **screen** (people did exactly this that night). The TV is a CRT, and the failed call plays the North American "fast busy" (reorder) tone that overloaded networks gave.

---

## 1. Final English narration (as recorded)

| # | Scene | In | Out | Line |
|---|---|---|---|---|
| 1 | 1 | 0.60 | 5.92 | Imagine waking up one day and discovering that the entire city has lost electricity. |
| 2 | 1 | 6.20 | 8.66 | No lights. No elevators. No internet. |
| 3 | 1 | 8.86 | 10.89 | And nobody knows when it will come back. |
| 4 | 2 | 11.87 | 15.77 | You live on the 41st floor of an ordinary apartment building. |
| 5 | 2 | 16.02 | 19.66 | At first, you think it's just another temporary power outage. |
| 6 | 2 | 19.89 | 21.36 | But something feels different. |
| 7 | 3 | 22.22 | 26.14 | You look outside, and realize that the entire neighborhood is affected. |
| 8 | 3 | 26.38 | 29.44 | You try calling your family, but the call won't connect. |
| 9 | 3 | 29.72 | 31.45 | Something much bigger is happening. |
| 10 | 4 | 32.31 | 34.65 | You check the refrigerator. No power. |
| 11 | 4 | 34.97 | 37.57 | You try the elevator. It's completely dead. |
| 12 | 4 | 37.93 | 43.93 | And suddenly, you realize that getting down from the 41st floor is going to be a serious problem. |
| 13 | 5 | 44.99 | 46.85 | And this isn't entirely fictional. |
| 14 | 5 | 47.13 | 55.98 | On August 14, 2003, a massive blackout affected approximately 50 million people across the United States and Canada. |
| 15 | 5 | 56.26 | 58.90 | For many people, normal life suddenly stopped. |
| 16 | 6 | 59.86 | 63.85 | By nightfall, you understand that the biggest problem isn't the darkness. |
| 17 | 6 | 64.09 | 65.34 | It's the uncertainty. |
| 18 | 6 | 65.62 | 67.53 | You don't know how long this will last. |
| 19 | 6 | 67.77 | 69.37 | And your phone is almost dead. |
| 20 | 7 | 70.39 | 72.35 | But then, someone knocks on your door. |
| 21 | 7 | 73.23 | 78.13 | When you finally open it, you discover a little boy, standing alone in the darkness. |
| 22 | 8 | 79.07 | 81.19 | Then, he shows you a message on his phone. |
| 23 | 8 | 81.59 | 83.65 | It says: "Do not go to the first floor." |
| 24 | 8 | 84.37 | 84.87 | Why? |
| 25 | 8 | 85.27 | 87.00 | And what is happening downstairs? |
| 26 | 8 | 88.28 | 89.37 | To be continued. |

Two changes from the brief, both for timing and flow: Scene 8's "But then he shows you…" became "Then, he shows you…" because Scene 7 already opens with "But then", and the speaking rate is 1.12× so the episode fits in 90 s.

---

## 2. Character references

### 2.1 Main character ("YOU") — 25-year-old man
- **Build:** cartoon proportions. The head is about 30% of body height, with a short torso and long legs. Total height is ~10.6 "units" (1 unit = head radius ÷ 1.55).
- **Head:** round, light skin `#F3CBAC`, shading `#D6A688`. Short, slightly messy **dark-brown hair** `#3E281C` with a jagged fringe and a single highlight arc.
- **Eyes:** large white ovals (0.42 × 0.56 units), dark pupils with a white catch-light, a thin upper-lid line, and faint **under-eye bags** to show tiredness.
- **Brows:** short and thick, angle driven by emotion (relaxed → worried → raised).
- **Clothes:** **yellow hoodie** `#ECB228` (shadow `#C28816`, outline `#A06C10`) with kangaroo pocket, white drawstrings and a hood collar. **Dark trousers** `#2C303E`. **Light-grey sneakers** `#D6D6DA` with dark soles.
- **Prop:** grey 2003 candy-bar phone with a blue-glowing screen.
- **Emotional arc:** relaxed/half-smiling (S2) → confused (S2 end) → worried (S3–S4) → anxious and tired (S6) → startled (S7) → wide-eyed fear (S8).

**AI image prompt (character sheet):**
```
Character turnaround sheet, simple 2D cartoon style, flat colors with soft cel shading, a 25-year-old man,
round head, light skin, short slightly messy dark brown hair with a jagged fringe, very large expressive
white oval eyes with small dark pupils, faint tired under-eye bags, thick short eyebrows, small nose,
simple line mouth, bright mustard-yellow hoodie with kangaroo pocket and white drawstrings, dark navy
trousers, light grey sneakers, holding a small grey 2003 candy-bar mobile phone. Front view, three-quarter
view, back view, side view, plus 6 expression heads (neutral, relaxed smile, confused, worried, scared
wide-eyed, shocked open mouth). Plain dark navy background, consistent proportions, clean outlines,
no text, no logos
```
Negative: `realistic, anime, photo, extra fingers, distorted face, different outfit, text, watermark, smartphone with touchscreen`

### 2.2 The boy — about 10–12 years old
- Same design language: a **bigger head relative to body**, rounder face, larger eyes.
- **Medium-brown hair** `#764C2A`, short with a rounded fringe. Light skin `#F0C6A4`.
- **Dark slate zip jacket** `#363C4E` with a darker collar and zip line, dark trousers, dark grey sneakers.
- **Small black flashlight** with a warm beam. In Scene 8 he holds a small grey phone.
- **Expression:** always frightened: worried brows, downturned mouth, and eyes looking **up** at the hero.

**AI image prompt:**
```
Character turnaround sheet, same simple 2D cartoon style as reference, a frightened 11-year-old boy,
round head, light skin, short medium-brown hair with rounded fringe, very large white oval eyes looking
up, worried eyebrows, small downturned mouth, dark slate-blue zip jacket, dark trousers, dark grey
sneakers, holding a small black flashlight with a warm beam. Front, three-quarter, back views and
4 expression heads (scared, exhausted, pleading, whispering). Plain dark background, no text
```

**Consistency rule:** both characters are generated from **one** drawing function each (`lib.draw_person` with the `HERO` / `BOY` look tables). That guarantees identical hair, clothing, proportions, colours and accessories in every shot. If you use AI tools instead, always pass the character sheet as a reference image (IP-Adapter, character reference, or "--cref"), keep the seed, and keep the outfit text identical.

---

## 3. Environment references

Palette: navy `#0E1628`, charcoal `#282A30`, muted brown `#5C4030`, warm orange `#FF8C1A`, soft yellow `#FFD66E`, white `#F5F5F0`. Before the blackout the lighting is warm (×1.02, 0.94, 0.80). After it, everything is cold (×0.36, 0.42, 0.58) and the window is the key light. At night, deep blue (×0.16, 0.19, 0.32).

| # | Location | Fixed design (never changes) | AI prompt |
|---|---|---|---|
| E1 | **City skyline (aerial, late afternoon)** | Hazy golden-hour sky, three depth layers of towers with warm window grids, a street with traffic at the bottom | `Cinematic 2D illustrated aerial view of a large American city at late afternoon, hazy golden-orange sky fading to dusky navy, three layers of skyscrapers with grids of warm lit windows, central tall slender brick-brown residential tower with lighter vertical piers, setback crown, wooden rooftop water tank and antenna with red beacon, streets with tiny car lights, atmospheric haze, muted palette navy, charcoal, brown, orange, no text, vertical 9:16` |
| E2 | **Hero tower exterior** | 41 floors, brick-brown `#5C4030`, 6 window columns, pale piers every 60 px, crown with cornice, water tank on the left of the roof, antenna on the right, red blinking beacon. The hero's window is floor 41, column 3 | `Tall slender 41-story brick-brown apartment tower, 2D cartoon illustration, six columns of windows, light stone piers, setback crown with cornice, rooftop wooden water tank, thin antenna with red light, golden hour, no text` |
| E3 | **Living room (41st floor)** | Large left window with a cross mullion and slate-blue curtains. Striped beige wallpaper and a wall clock **showing 4:10**. Framed landscape picture, slate sofa with an **orange pillow**, floor lamp on the right. Coffee table with a mug, remote and an unlit candle. Red-brown rug, wooden floor, and a CRT TV back-on in the left foreground | `Cozy ordinary 2003 apartment living room, 2D cartoon background, large window on the left showing a city skyline, slate-blue curtains, beige striped wallpaper, round wall clock, framed landscape picture, slate grey sofa with orange pillow, floor lamp, wooden coffee table with mug, remote and candle, red rug, wooden floor, old CRT television in foreground seen from behind, warm lamp light, no people, no text, vertical 9:16` |
| E4 | **Kitchen** | Beige wall with tiles, wooden cabinets, grey counter with **three 4-litre water jugs** (= 12 L), cream fridge on the right | `Small apartment kitchen, 2D cartoon, wooden cabinets, beige tiles, grey counter with three large blue-capped water jugs, cream refrigerator, dark blackout lighting, no text` |
| E5 | **Apartment hallway / elevator** | One-point corridor, burgundy carpet, brown doors on both walls, steel elevator doors at the end, dark floor display, call buttons on the right, small battery emergency light above the elevator | `Long apartment-building corridor in one-point perspective, burgundy carpet, wooden apartment doors on both sides, brushed steel elevator doors at the end, dark floor indicator, small emergency light, almost dark, cold blue shadows, 2D cartoon, no text` |
| E6 | **Elevator call panel (close-up)** | Brushed-steel plate, unlit display, up/down round buttons | `Close-up of brushed steel elevator call panel with up and down round buttons, display dark, cold blue darkness, 2D illustration, no text` |
| E7 | **Staircase** | View down a concrete flight with **yellow safety nosings**, red handrail on the right, a landing with an emergency light, a dark turn going further down, a red EXIT glow | `View looking down a concrete emergency staircase in a high-rise, yellow safety edges on the steps, red metal handrail, dim emergency light on the landing, darkness at the turn below, red exit-sign glow, eerie, 2D cartoon, no text` |
| E8 | **Apartment entrance** | Short entry hall, brown front door with two panels, peephole and brass knob, cream door frame, coat hook with a green jacket, shoes on the floor | `Apartment entrance hallway at night, closed wooden front door with peephole and brass knob, cream frame, coat hook with green jacket, sneakers on the floor, very dark blue lighting, thin warm light under the door, 2D cartoon, no text` |
| E9 | **Historical map** | Simplified NE United States + SE Canada, Great Lakes, Atlantic coast, dashed border, dark navy land, orange affected area | (built as vector graphics; see §5 Scene 5) |
| E10 | **NYC skyline, night** | Dark silhouette skyline with Midtown spire towers, stars, a bright moon, no lit windows | `New York City skyline silhouette at night with every window dark, stars visible, bright moon, deep navy sky, river in front, 2D cinematic illustration, no text` |

---

## 4. Full scene-by-scene storyboard, shot list and camera

Times are absolute seconds in the final video. "u" = character units; positions are given in 1080 × 1920 frame pixels.

### SCENE 1 — THE CITY GOES DARK (0.00 – 11.37)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 1A | 0.00–10.47 | Aerial city at late afternoon, hero tower centred. Lights die in a wave from the outer edges toward the centre (1.6 s–7.8 s); each window flickers for 0.35 s before dying. Streetlights die. Traffic slows to a crawl (speed −50% from 3 s to 9 s). | Starts at full frame (zoom 1.0) centred on (700,1450) in a 1400 × 2490 world. Eases (smoothstep) to zoom 3.3 on the hero's 41st-floor window. Three parallax layers move at 0.3 / 0.6 / 1.0 of the camera move. | Red beacon blinks (sin(3t) > 0.4). Far layer hazed warm. Hero tower stays lit: the wave is "coming" toward it. |
| 1B | 10.47–11.37 | Push into the hero's lit window. | Zoom ×(1 + 7·easeIn), then the frame washes to warm cream. | Whoosh SFX, warm flash transitions into the room. |

On screen: **AUGUST 14, 2003** (Anton 112 px, y = 330) with **4:10 PM** in orange (Bebas 60 px), fading in at 0.25 s and out by 5.4 s.

### SCENE 2 — YOUR APARTMENT (11.37 – 21.92)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 2A | 11.37–15.87 | Warm living room. The hero sits centre-right on the sofa (feet at world (880,1800), 64 px/u), relaxed and watching TV. A flickering blue TV glow lights his face. The window shows a lit city. | Slow push: zoom 1.25 → 1.60, centre (820,1560) → (860,1500). | Blinks every ~3.8 s. Breathing (torso ±0.05 u, 2.2 rad/s). Eyes on the TV (pupils down-left). TV glow intensity follows noise ±30%. |
| 2B | 15.87–17.57 | Insert: CRT TV close-up with an abstract news picture (no text). At **16.57** the picture blinks red, collapses vertically to a line, then to a dot, and the afterglow fades. The red standby LED goes off. | Slow push +4% per second. | CRT collapse is 0.12 s vertical squash, then 0.18 s horizontal squash, then 0.7 s dot fade. The room goes blue-black. |
| 2C | 17.57–21.92 | The same room, **dark**: cold window light, the TV glow gone, the city outside still lit (it dies over the next 12 s). The hero turns his head toward the window (turn −0.75, 0.4–1.4 s). His brows rise into worry. He looks back, lifts his phone (2.4–3.4 s), and blue screen light hits his face. | Push to his face: zoom 1.6 → 2.6, centre → (880,1470). | Phone arm moves to the front layer once it is raised. The mouth changes flat → worried at 1.5 s. |

HUD appears at 11.87 with **DAY 1 · TIME 16:10 · FLOOR 41 · POWER ON · PHONE 82%**. At 16.57: **POWER OFF** (red, flashes 1.2 s).

### SCENE 3 — SOMETHING IS WRONG (21.92 – 32.01)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 3A | 21.92–25.32 | Back view: the hero walks from near the sofa to the window. He shrinks from 1.25× to 1.0× scale, with a cold blue rim light. | Follows from behind: zoom 1.3 → 1.9, centre (760,1450) → (420,1080). | Walk cycle 7 rad/s (leg lift 0.45 u, body bob 0.18 u, arm swing). He stops for the last 8%. |
| 3B | 25.32–29.42 | POV through the glass: the skyline from the 41st floor. About 45% of buildings died at 16.57; others die one by one between 21.6 and 29 s, and ~12% stay lit (generators). The traffic signals die at 21.6. Car lights slow and stop. A faint reflection of the worried hero is visible in the glass. | Slow push: view width 1100 → 860 px, slight drift right. Mullions parallax ±15 px. | Window lights flicker before dying. |
| 3C | 29.42–32.01 | Medium close-up: the hero, face lit blue, holds the phone near the lens. The phone screen cycles "CALLING… HOME" (1.0 s) → "CALL FAILED / NETWORK BUSY" (0.6 s). The signal shows one bar. | Gentle push (hero 150 → 175 px/u). Phone drifts up 30 px. | Worry increases. Breathing faster (3 rad/s). |

HUD: **TIME 16:25 · SIGNAL UNSTABLE · PHONE 74%** at 22.12.

### SCENE 4 — THE FIRST REAL PROBLEM (32.01 – 44.49)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 4A | 32.01–34.87 | Dark kitchen. The hero (left, 110 px/u, head turned right) raises his phone. The fridge door swings open (0.25–0.95 s) and no interior light comes on. The phone's light circle sweeps across the shelves (milk, juice, eggs, leftovers, bottles, vegetables). The three water jugs are visible on the counter. | Locked off, slight breathing. | Door front face narrows toward the hinge while the inner side swings out. A soft light cone runs from the phone to the shelf. |
| 4B | 34.87–36.57 | Hallway: back view, the hero walks toward the elevator at the end of the corridor (scale 78 → 46 px/u, feet 1880 → 1460). | Static one-point perspective. | Walk 6.5 rad/s. The emergency light flickers. Phone glow on the walls. |
| 4C | 36.57–37.77 | Close-up: the elevator panel. A finger enters from the lower right and presses ▼ at 0.6 s and again at 1.25 s. The button depresses, **nothing lights**, and the display stays black. | Push +5%/s. | Clicks on both presses. |
| 4D | 37.77–40.93 | Medium close-up of the hero in the hallway. He turns his head to his right (toward the stairwell, 0.6–1.4 s). A red EXIT glow rises on his face and the brows go fully worried. | Push 150 → 168 px/u. Background blurred. | Red rim light fades in. |
| 4E | 40.93–44.49 | The staircase reveal: the concrete flight descends to a landing with a dark turn going further down. EXIT sign, emergency light. | Tilt and push toward the dark turn: zoom 1.0 → 1.45, centre (540,960) → (470,820). | Light flickers ±15%. |

HUD: **TIME 17:05 · FOOD 6 DAYS · WATER 12 L · PHONE 63%** at 32.31.

### SCENE 5 — THE REAL HISTORICAL EVENT (44.49 – 59.46)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 5A | 44.49–55.66 | Glitch transition into a dark map (NE US + SE Canada). The orange **REAL HISTORICAL EVENT** badge appears. All cities are glowing. From 47.9 s the cities go dark one by one every 0.22 s, from Cleveland outward. An orange wash spreads from Ohio across the affected area (47.7–51.6 s). Montreal, Boston and Philadelphia stay lit. | Locked. | Labels: Detroit, Cleveland, Toronto, Ottawa, New York. Footer: "SIMPLIFIED MAP • APPROXIMATE AREA". |
| 5B | 55.66–59.46 | New York City skyline at night, every window dark, under stars and the moon. | Slow push zoom 1.05 → 1.2. | Crossfade in 0.4 s. |

On screen: **AUGUST 14, 2003** with "BLACKOUT BEGINS • 4:10 PM EDT" (45.1–50.7). This swaps to a counter **0 → 50,000,000** (ease-out over 1.6 s, from 50.7) with "PEOPLE (APPROX.)". **UNITED STATES + CANADA / 8 U.S. STATES + ONTARIO** appears at 53.5. Then **NEW YORK CITY / NIGHT OF AUGUST 14, 2003**. The HUD is hidden in this scene, which keeps history visually separate from the game-like fiction.

### SCENE 6 — NIGHT IS APPROACHING (59.46 – 70.09)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 6A | 59.46–64.19 | Glitch back into the apartment. The hero (back view, silhouette with a blue rim light) stands at the window. The sky goes from dusk (red horizon) to full night over 2.8 s. The city is almost black: a few generator-lit windows, blinking red beacons, a police flasher crawling along the street, and stars. | Push zoom 1.55 → 1.9. | Breathing. Phone glow at his hip. |
| 6B | 64.19–67.97 | Close-up: the phone in his dimly lit hand. The screen shows **7%** blinking red, "BATTERY LOW". Two low-battery beeps. | Push, slight handheld rotation (noise ±2°). | Battery icon red. |
| 6C | 67.97–70.09 | Medium close-up: the hero hears a shuffle and creak from the hallway. His eyes snap to the side and his head turns toward the door (0.5–1.6 s). Brows lift, eyes widen, mouth makes a small "o". | Push 160 → 190 px/u. | Blinking stops: he is frozen. |

HUD: **DAY 1 · TIME 22:48 · FOOD 5 DAYS · WATER 10 L · PHONE 7%** (the battery icon blinks red).

### SCENE 7 — SOMEONE IS OUTSIDE (70.09 – 78.77)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 7A | 70.09–73.43 | Entry hall, from behind the hero. He walks slowly toward the front door (scale 96 → 80 px/u). Warm light starts leaking under the door (a flashlight in the hallway) at 70.5. Three knocks at **71.34 / 71.74 / 72.14**: the door shakes ±3 px. He stops. | Slow push 1.0 → 1.25. | Walk 5.5 rad/s, stops at 71.0. |
| 7B | 73.43–76.13 | The door swings open (73.73–75.03). In the dark common hallway stands **the boy**, lit from below by his flashlight. A warm beam spills into the apartment and wobbles. The hero is at the right edge, his rim lit warm. | Push 1.25 → 1.45. | Door panel narrows toward the hinge (left) with perspective growth. |
| 7C | 76.13–78.77 | Close-up: the boy looks **up** at the hero, frightened, breathing fast (4 rad/s). The flashlight is in his left hand with a strong glow. The hold builds suspense. | Push 210 → 235 px/u. | Blinks. Body trembles ±3 px. |

HUD: TIME 22:51, then the HUD fades out at 76.13 so the cliffhanger is pure cinema.

### SCENE 8 — THE CLIFFHANGER (78.77 – 90.00)
| Shot | Time | Content | Camera | Animation |
|---|---|---|---|---|
| 8A | 78.77–81.25 | The boy slowly raises a small phone in front of himself (79.4–80.9). | Static close-up. | The arm moves to the front layer. Trembling. |
| 8B | 81.25–84.52 | Phone close-up in the boy's hand: "1 NEW MESSAGE", then the text **DO NOT GO / TO THE / FIRST FLOOR.** types on at 22 characters/s (the last line in dark red). Notification chime at 81.5. | Push 1.30 → 1.42, handheld tremble ±6 px. | Screen scanlines. |
| 8C | 84.52–88.08 | Extreme close-up of the hero. His eyes read left-right (1.0 s), then **widen**: brows up, mouth "o". At 86.1–86.9 his eyes and head turn toward the stairwell. A distant **metallic clang** echoes up through the building at 86.6, and a red rim light creeps onto his face. | Slow push 230 → 330 px/u. | No blinking. Breathing 4 rad/s. |
| 8D | 88.08–90.00 | **Hard cut to black** with a low boom and a clang tail. "TO BE CONTINUED..." fades in at 88.2, then **PART 2?** in large orange at 89.0. | — | Fade-in 0.4 s. |

---

## 5. Keyframes: composition + AI image prompts

Each keyframe states the composition, the characters and their positions, expressions, body positions, environment, light direction, background details and camera, followed by a copy-ready prompt. **Shared style suffix** (append to every prompt):
```
, cinematic 2D cartoon animation still, flat colors with soft cel shading and gentle gradients,
simple expressive cartoon characters with very large eyes, dark atmospheric lighting, muted palette
of dark navy, charcoal grey, muted brown, warm orange and soft yellow, subtle film grain, vertical
9:16 composition, main subject in the central safe area, no text, no letters, no logos, no watermark
```
**Shared negative prompt:** `text, letters, subtitles, watermark, logo, realistic photo, 3D render, anime, extra fingers, deformed hands, distorted face, asymmetrical eyes, changed outfit, smartphone, touchscreen phone, modern LED lights, bright saturated colors`

| KF | Time | Composition / characters / expression / body / light / camera | Prompt (+ style suffix) |
|---|---|---|---|
| K1 | 0.0 | Wide aerial. No characters. The hero tower is in the centre, foreground towers flank it, and a street with car lights runs along the bottom. Sun from the right, warm haze. Eye-level aerial, slight high angle. | `Wide aerial view of a large American city at 4 PM in late summer, hazy golden-orange sky, many skyscrapers with warm lit windows, a slender brick-brown 41-story residential tower in the exact center with water tank and antenna, street with traffic at the bottom` |
| K2 | 6.0 | Same framing pushed in 50%. The outer buildings are already dark, and the dark-window wave approaches the centre tower. | `Same city, closer, the outer buildings have lost power and their windows are black, buildings near the center still lit, streetlights off on the left, traffic slowing, ominous haze` |
| K3 | 10.4 | Close on the hero tower's crown and its top floor. One warm window is centred. | `Close view of the top floors of a brick-brown apartment tower with cornice, rooftop water tank and red antenna beacon, one warm lit window in the center, dusky sky` |
| K4 | 12.0 | Living room, warm. The hero is centre-right, seated on the sofa, relaxed: half-lidded eyes looking down-left at the TV, hands on his knees. Warm lamp key from the right, blue TV fill from the lower left. The window on the left shows the lit city. Camera at seated eye level, medium-wide. | `Young man in a yellow hoodie relaxing on a slate sofa watching TV in a cozy apartment, blue TV glow on his face, warm lamp light, window with city skyline, wall clock, coffee table with mug` |
| K5 | 16.0 | CRT TV close-up, frontal: an abstract newsroom image with a red lower bar. | `Close-up of an old CRT television showing an abstract news broadcast image with a red lower band, dark room, glowing screen` |
| K6 | 16.7 | Same TV: a thin bright horizontal line across a black screen. | `Old CRT television screen collapsing into a thin glowing white horizontal line on black, dark room` |
| K7 | 18.0 | Dark room. The hero turns his head left toward the window, confused, brows slightly raised. Cold blue window key from the left; no lamps. | `Same young man in yellow hoodie on sofa in a dark apartment after a power outage, head turned toward the window, confused expression, cold blue light from the window, TV off` |
| K8 | 21.0 | Close-up of the hero's face, worried, lit from below by the blue phone screen. | `Close-up of the same young man, worried face lit by the blue glow of an old candy-bar mobile phone held at chest height, dark room behind` |
| K9 | 23.0 | Back view: the hero walks toward the big window. The window frames the skyline. | `Back view of the young man in yellow hoodie walking toward a large apartment window, city skyline outside, dark room, cold rim light` |
| K10 | 27.0 | POV through the glass from the 41st floor: rooftops with water tanks below, skyscrapers above the horizon, about half the windows dark. Mullions in the foreground. | `View from a 41st-floor window over a city at late afternoon, rooftops with water tanks below, tall towers above the horizon, about half of the windows dark, traffic stopped on a street far below, window mullions in foreground` |
| K11 | 30.5 | Medium close-up: the hero, with the phone near the lens on the right. Worried, eyes on the screen. | `Young man in yellow hoodie looking anxiously at an old candy-bar phone, phone close to camera, blue screen light on his face, dark blurred apartment background` |
| K12 | 33.0 | Kitchen: the hero on the left, head turned right, arm extended with the glowing phone toward an open fridge whose interior is dark, food faintly visible in a cone of light. | `Young man in yellow hoodie in a dark kitchen holding up a glowing old phone toward an open refrigerator with no interior light, food on shelves faintly lit by the phone, three water jugs on counter` |
| K13 | 35.5 | Corridor, one-point perspective. The hero from behind, walking toward the elevator. | `Back view of the young man walking down a dark apartment corridor toward steel elevator doors, burgundy carpet, wooden doors on both sides, dim emergency light` |
| K14 | 37.2 | Elevator panel close-up with a finger pressing the down button, the display dark. | `Close-up of a finger pressing the down button on a brushed steel elevator panel, display completely dark, cold blue darkness` |
| K15 | 39.5 | Medium close-up: the hero, head turned to his right, worried, red light on one cheek. | `Young man in yellow hoodie in a dark hallway turning his head toward a red exit light, worried expression, phone in hand` |
| K16 | 42.5 | Looking down the staircase to the dark turn. | `Looking down a concrete emergency staircase with yellow safety edges and red handrail, dim landing light, the next flight disappearing into darkness, red exit glow` |
| K17 | 49.0 | Map (vector — see E9). | built in code |
| K18 | 57.0 | NYC skyline silhouette at night, all windows dark, moon top-right. | `New York City skyline silhouette at night during a total blackout, all windows dark, stars, bright moon, river in front` |
| K19 | 61.0 | The hero as a silhouette at the window at night. Stars, and red beacons on distant towers. | `Back view silhouette of the young man standing at a large apartment window at night, the whole city dark, stars visible, a few red aircraft beacons, distant red and blue emergency lights on a street` |
| K20 | 65.5 | Close-up of a hand holding a 2003 candy-bar phone, its screen glowing (the low-battery icon is added in the edit). | `Close-up of a hand holding an old grey candy-bar mobile phone with a glowing blank blue screen, dark night apartment` |
| K21 | 68.5 | Medium close-up of the hero turning toward the door, eyes wide, mouth slightly open. | `Young man in yellow hoodie in a dark room at night, suddenly turning his head toward the door, eyes wide, frozen, phone glow on his face` |
| K22 | 71.5 | Entry hall from behind the hero, the closed front door ahead, thin warm light under it. | `Back view of the young man facing a closed apartment front door at night, thin warm flashlight glow under the door, very dark hallway` |
| K23 | 74.5 | The door half-open. A small boy stands in the dark corridor with a flashlight, beam spilling inside. | `Apartment front door opening at night revealing a frightened small boy in a dark jacket holding a flashlight in a pitch-black corridor, warm beam spilling inside` |
| K24 | 77.0 | Close-up of the boy looking up, frightened, flashlight glow on his face. | `Close-up of a frightened 11-year-old boy with brown hair and dark jacket looking up, holding a small flashlight that lights his face from below, dark corridor` |
| K25 | 80.0 | The boy raising a small phone toward camera. | `The same boy raising a small grey old mobile phone toward the camera, scared, flashlight in other hand` |
| K26 | 82.5 | Phone close-up, screen glowing blank (the message is added in the edit). | `Close-up of a child's hand holding an old grey candy-bar phone toward the viewer, screen glowing blank light blue, dark background` |
| K27 | 86.0 | Extreme close-up of the hero: eyes wide with fear, a red rim light on the left. | `Extreme close-up of the young man's face, eyes wide with fear, eyebrows raised, small open mouth, warm flashlight from below and faint red light on one side, darkness` |

---

## 6. Animation prompts (image-to-video) for every shot

Use each keyframe as the start image, and the next KF (if listed) as the end frame. Duration = the shot length. Always add: *"keep character design, outfit and proportions identical to the reference; no morphing; subtle natural motion only"*.

| Shot | Start → End | Prompt |
|---|---|---|
| 1A | K1 → K2 → K3 | `Slow cinematic forward dolly over the city toward the central brick tower, building lights switch off one by one in a wave from the edges toward the center, some windows flicker before going dark, streetlights go out, car lights on the street slow down, haze drifts, red beacon blinks once per second` |
| 1B | K3 → white | `Fast push into the single lit window of the tower, motion blur, frame fills with warm light` |
| 2A | K4 | `Very slow push-in on the man on the sofa, he blinks naturally every 3–4 seconds, chest rises and falls softly, TV light flickers on his face, curtains still` |
| 2B | K5 → K6 | `Static close-up, TV picture flickers, then the CRT image collapses vertically to a thin bright line, then to a dot, then fades to black; room goes dark` |
| 2C | K7 → K8 | `In darkness the man slowly turns his head toward the window, eyebrows rise in confusion, he turns back, lifts an old phone to chest height, blue light illuminates his face; camera slowly pushes in to a close-up of his face` |
| 3A | K9 | `Camera follows behind the man as he walks slowly to the window, natural walk cycle, he stops in front of the glass, cold blue rim light` |
| 3B | K10 | `Slow push toward the city through the window, more building windows go dark one by one, traffic lights switch off, tiny car lights crawl and stop` |
| 3C | K11 | `Man holds the phone near the camera, glances at the screen, worry grows, eyebrows tighten, breathing visible, phone trembles slightly` |
| 4A | K12 | `Refrigerator door swings open, no interior light, the man raises the phone and sweeps its light slowly across the shelves from upper left to lower right` |
| 4B | K13 | `Man walks away from camera down the dark corridor toward the elevator, emergency light flickers slightly` |
| 4C | K14 | `Finger enters from lower right, presses the down button twice, button depresses but nothing lights up, display stays black` |
| 4D | K15 | `Man slowly turns his head to his right, eyes follow, red light grows on his cheek, worried expression deepens, slow push-in` |
| 4E | K16 | `Slow downward tilt and push toward the dark turn of the staircase, emergency light flickers, darkness at the bottom` |
| 5A | — | Motion-graphics shot (After Effects / code): see §5 Scene 5 |
| 5B | K18 | `Very slow push on the dark skyline, stars twinkle, no lights in the buildings` |
| 6A | K19 | `Sky transitions from dusk red to deep night, stars appear, distant red beacons blink, a red-blue emergency light crawls along the street, man breathes slowly` |
| 6B | K20 | `Slight handheld drift, phone held in a still hand, screen glow pulses` |
| 6C | K21 | `Man freezes, eyes snap sideways, head slowly turns toward the door, eyebrows lift, slow push-in` |
| 7A | K22 | `Camera follows behind as the man walks slowly toward the front door and stops; the door vibrates slightly with three knocks; light under the door flickers` |
| 7B | K22 → K23 | `The front door swings slowly open into the apartment, revealing a small boy with a flashlight in the black corridor, beam wobbles and spills into the room` |
| 7C | K24 | `The boy looks up, frightened, breathing fast, small trembling, flashlight beam shakes slightly, slow push-in, hold` |
| 8A | K24 → K25 | `The boy slowly raises a small old phone toward the camera with a trembling hand` |
| 8B | K26 | `Close-up of the phone in the trembling hand, slow push-in, screen glow` |
| 8C | K27 | `Extreme close-up, his eyes read left to right, then widen in fear, then turn slowly toward the left; red light grows on the side of his face; slow push-in; no blinking` |

**If your video model cannot do these moves** (e.g. it morphs faces, or ignores light changes): generate the shot as separate **layers** (background plate, character on green/alpha, light overlays) and animate them in After Effects, CapCut or DaVinci Fusion with keyframed transforms. That is exactly how this episode was built in code: parallax layers, a per-window "off time" map for lights, a puppet-rigged character (head turn, eyes, brows, mouth, blink and breathing as parameters), and glow overlays. Lip-sync is not needed because the narrator is off-screen.

---

## 7. Camera movement summary
- **Push-ins** (most shots): smoothstep easing, never linear, 5–35% scale change per shot.
- **Follow-from-behind**: 3A, 4B, 7A.
- **Tilt and push**: 4E (staircase).
- **Locked + micro-handheld**: 4A, 6B, 8B (noise-driven ±2° rotation / ±6 px tremble).
- **Rapid push + flash**: 1B only.
- **Parallax**: 1A (three layers), 3B (mullions vs skyline), 2A/2C (skyline behind the window moves at 0.25× the camera).

---

## 8. Voice-over timing
See §1. Lead-in silences before each scene: S1 0.6 s, S2 0.5 s, S3 0.3 s, S4 0.3 s, S5 0.5 s, S6 0.4 s, S7 0.3 s, S8 0.3 s. Pauses between lines run 0.2–1.3 s (×0.8 of the authored value). A long beat (0.88 s) sits after "someone knocks on your door" so the knocks land in silence, and a 1.3 s beat after "downstairs?" precedes the hard cut. Voice: Kokoro-82M `am_michael`, speed 1.12, with a high-pass at 70 Hz, a +2 dB presence lift at 2.5–5 kHz, an 8% small-room reverb, and lines peak-normalised.

---

## 9. Sound-effects list (all synthesized)

| Time | SFX | Build |
|---|---|---|
| 0–11.4 | City ambience (rumble, high air), two distant car horns (2.2, 5.6) | pink noise LP 700 Hz; two-tone square horn + 4.5 s reverb |
| 2.4 / 4.1 / 5.9 / 7.6 | Distant power-down thumps as districts die | pitch-dropping sine boom + big reverb |
| 10.4 | Whoosh into the window | swept band-pass noise |
| 11.4–16.6 | Fridge/electrical hum (60/120/180 Hz), TV murmur, CRT whine | sines; syllable-modulated band noise |
| **16.57** | **Electrical shutdown**: hum pitch-drop, relay clunk, CRT pop/static | 0.9 s pitch-down, click, low boom, noise burst |
| 22.0–25.0 | Footsteps to the window | filtered noise thumps, 0.42 s apart, room reverb |
| 25.3–29.4 | Distant city through glass, faint horn | LP pink noise |
| 29.4–32.0 | Phone key beep, ringback (440+480 Hz), **fast busy** (480+620 Hz, 0.25 s on/off) | band-limited 300–3400 Hz like a handset |
| 32.26 | Fridge door unlatch + suction thump | click + LP noise |
| 34.9–36.5 | Hallway footsteps | 2.6 s hall reverb |
| 37.17 / 37.82 | **Elevator button clicks** (nothing else happens) | sharp band-passed click |
| 40.6–44.5 | Stairwell air, distant drip | band noise + 4.5 s reverb |
| 44.49 / 59.46 | Glitch transitions | bit-crushed noise |
| 47.9–51.6 | Blip per city going dark (descending pitch) | 900 → 420 Hz square/sine beeps |
| 50.7–52.3 | Counter ticks + boom on 50,000,000 | clicks every 45 ms |
| 55.7– / 60– | Distant sirens | swept sine 400–1100 Hz, LP, big reverb |
| 64.5 | Low-battery double beep | 2.1 kHz beeps |
| 68.4–69.1 | Muffled shuffle + creak in the hallway | LP footstep, saw creak |
| 70.3–71.0 | Slow footsteps to the door | — |
| **71.34 / 71.74 / 72.14** | **Three knocks** | 120/240/410 Hz modal knock + noise |
| 73.63–74.9 | Latch click, door creak, hallway air | — |
| 81.50 / 81.61 | Message notification (two-tone chime) | 1568 + 2093 Hz |
| **86.6** | **Distant metallic clang echoing up the stairwell** | inharmonic modal partials + 4.5 s reverb, LP 2.5 kHz |
| **88.08** | **Cut-to-black impact** + clang tail | sub boom 90 → 30 Hz |

---

## 10. Music instructions
Original dark ambient score in **D minor**, synthesized:
- **Pad:** detuned additive voices on D2–A2–F3 (Bb in Scene 4 for unease, returning to Dm, then Bb/A tension from Scene 6), LP at 900 Hz, slow 0.11 Hz swell, and hall reverb.
- **Intensity curve:** S1 0.5 → S2 0.55 → **drops to silence at the blackout (16.6 s)** so the power-down hits hard → returns in S3 at 0.45 → S4 0.55 → S5 0.70 → S6 0.60 → S7 0.75 → S8 0.85–0.90 → **hard stop at the cut to black** → a faint drone under "PART 2?".
- **Heartbeat pulse** (lub-dub sine thumps) from Scene 3, accelerating from 62 to 92 BPM toward the end.
- **High tension cluster** (A5 + Bb5 + E6 tremolo) from Scene 5, peaking in Scene 8.
- **Riser** (sweeping tone + noise) over the final 3.5 s before the cut.
- **Ducking:** music and ambience duck by up to −7 dB under the narration (50 ms attack, 350 ms release). The narration always sits on top.
- No copyrighted material. Final loudness **−14 LUFS integrated, −1.5 dBTP** (platform standard).

---

## 11. Subtitles with timestamps
Style: **Anton**, 104 px, uppercase, white with a 9 px black stroke. **Key words in orange `#FF8C1A`.** At most 2 lines and 3 words per chunk, centred at y ≈ 1390 (above the TikTok caption area). Each chunk pops in with a 1.12 → 1.0 scale over 0.15 s. Chunk timing is proportional to character count within each recorded line. The full timestamped list is in `subtitles.srt` (key words are orange in the video). The final "To be continued" line is shown as the end card rather than a subtitle.

Orange-highlighted words: *entire city, lost electricity, no lights, no elevators, no internet, nobody knows, 41st floor, temporary, different, entire neighborhood, won't connect, much bigger, no power, completely dead, serious problem, entirely fictional, August 14, 2003, 50 million people, United States and Canada, suddenly stopped, isn't the darkness, uncertainty, how long, almost dead, someone knocks, little boy, alone, message, "Do not go to the first floor.", why?, downstairs?*

---

## 12. Survival interface (HUD) specification
- **Position:** top-left, x = 40, y = 190. That is below the platform top bar and away from the right-side action buttons. Width 360 px, row height 46 px.
- **Panel:** navy `#080C16` at 69% opacity, 14 px radius, 3 px orange border, a 6 px orange accent bar on the left edge.
- **Labels:** Bebas Neue 36 px, light grey. **Values:** Anton 34 px, white, right-aligned.
- **Changed values** flash orange 3× over 1.2 s. **POWER OFF** shows in red. **SIGNAL UNSTABLE** shows in orange. **PHONE** shows a battery icon: green ≥ 70%, orange < 70%, red and blinking < 15%.
- **Visibility:** fades in at 11.87, hides during the historical Scene 5 (44.4–59.8), returns at 59.8, and fades out at 76.1 for the cliffhanger.

| Time | DAY | TIME | FLOOR | POWER | SIGNAL | FOOD | WATER | PHONE |
|---|---|---|---|---|---|---|---|---|
| 11.87 | 1 | 16:10 | 41 | ON | — | — | — | 82% |
| 16.57 | | | | **OFF** | | | | |
| 22.12 | | 16:25 | | | UNSTABLE | | | 74% |
| 32.31 | | 17:05 | | | | 6 DAYS | 12 L | 63% |
| 59.76 | | 22:48 | | | | 5 DAYS | 10 L | **7%** |
| 70.29 | | 22:51 | | | | | | |

---

## 13. Editing timeline

| Track | Content |
|---|---|
| V1 | Shots 1A–8D (cuts per §4; crossfades 0.4 s at 2A, 3B, 4A, 5B; glitch cuts at 5A and 6A; hard cut to black at 88.08) |
| V2 | Global vignette (85%) + animated film grain (±5 levels, 6-frame cycle) |
| V3 | HUD (§12) |
| V4 | Titles: date card (S1), historical badge, date, counter and region (S5), NYC caption, end card |
| V5 | Subtitles (§11) |
| A1 | Narration (§1) |
| A2 | SFX (§9) |
| A3 | Music (§10), side-chain ducked by A1 |

**Retention beats (a new element every 5–8 s):** 0.3 date card · 2–8 lights dying · 11.4 new location + HUD · 16.6 TV dies + POWER OFF · 18 head turn · 21 phone light · 22 walk/HUD update · 25 POV reveal · 29 call fails · 32 fridge + new stats · 35 hallway · 37 dead elevator · 41 staircase · 44.5 glitch to history · 48 cities die · 51 50,000,000 · 55.7 NYC · 59.5 night + 7% · 64 battery close-up · 68 sound in the hallway · 71 knocks · 73.6 door opens · 76 boy close-up · 80 phone raised · 81.5 message · 85 reaction · 86.6 clang · 88 black · 89 PART 2?

---

## 14. Final export settings
- Container **MP4**, video **H.264 High**, 1080 × 1920, 30 fps constant, yuv420p, CRF 18 (≈ 8–12 Mbps). Add `+faststart`.
- Audio **AAC-LC 320 kbps, 48 kHz stereo**, loudness-normalised to −14 LUFS / −1.5 dBTP.
- Safe area: keep the key action inside x 60–960 and y 180–1500. The subtitles sit at y ≈ 1390 and the HUD at the top-left.
- Upload the same file to TikTok, YouTube Shorts and Instagram Reels (all accept 9:16, 90 s). Suggested caption: *"Day 1 without electricity… Based on the real 2003 blackout that hit 50 million people. Part 2?"*

---

## Files in this folder
| File | Purpose |
|---|---|
| `narration.py` | generates the voice-over lines and the master timing (`narration.json`) |
| `timeline.py` | shared beat timeline derived from the narration |
| `lib.py` | palette, helpers, and the two character rigs |
| `envs.py` | all reusable environments (city, skyline, room, kitchen, hallway, stairs, entry, map, NYC) |
| `render.py` | shot list, camera moves, HUD, subtitles, titles → frames → H.264 |
| `audio.py` | synthesized music + SFX, ducking, mix |
| `make_video.sh` | one-command rebuild |
| `subtitles.srt` | subtitle timestamps |
