"""Part 2 voice-over. Reuses narration.py (same Kokoro voice/settings).

Usage: python3 narration2.py <kokoro_dir> <build2_dir>
"""
import sys

import narration

BOY = {"voice": "af_sky", "speed": 1.05, "fx": "boy_far"}       # pitched up + stairwell echo in audio2.py
SISTER = {"voice": "af_bella", "speed": 0.95, "fx": "muffled"}  # behind the glass door

narration.LINES = [
    (1, "You remember the message.", "You remember the *message.*", 0.25),
    (1, "Do not go to the first floor.", "*\"Do not go to the first floor.\"*", 0.45),
    (1, "But when you ask the boy why, he tells you something that makes you even more nervous.",
        "But when you ask the boy *why,* he tells you something that makes you even *more nervous.*", 0.5),
    (2, "He tells you that his sister went downstairs an hour ago.",
        "He tells you that his *sister* went *downstairs* an hour ago.", 0.3),
    (2, "She was supposed to come back.", "She was supposed to *come back.*", 0.35),
    (2, "But she never did.", "But she *never did.*", 1.4),
    (2, "Then, a metallic bang echoes up the stairwell.", "Then, a *metallic bang* echoes up the *stairwell.*", 0.6),
    (3, "You decide to investigate.", "You decide to *investigate.*", 0.35),
    (3, "Your flashlight is the only light you have.", "Your *flashlight* is the only light you have.", 0.35),
    (3, "You slowly walk down the staircase.", "You slowly walk *down the staircase.*", 0.4),
    (3, "But after a few floors, you notice something strange.",
        "But after a few floors, you notice something *strange.*", 0.5),
    (3, "Wet footprints. Leading down.", "*Wet footprints.* Leading *down.*", 0.8),
    (4, "The first floor is partially flooded.", "The first floor is *partially flooded.*", 0.35),
    (4, "An emergency generator is running nearby, and smoke is filling the lobby.",
        "An emergency *generator* is running nearby, and *smoke* is filling the lobby.", 0.35),
    (4, "Suddenly, you understand why someone sent that warning.",
        "Suddenly, you understand why someone sent that *warning.*", 0.6),
    (5, "Help!", "*\"HELP!\"*", 0.5, SISTER),
    (5, "Then you hear someone calling for help.", "Then you hear someone *calling for help.*", 0.3),
    (5, "Behind the security office door, you see the boy's sister.",
        "Behind the *security office* door, you see the boy's *sister.*", 0.35),
    (5, "She's still alive.", "She's *still alive.*", 0.5),
    (5, "Is she there?", "*\"IS SHE THERE?\"*", 0.8, BOY),
    (6, "You have almost no battery left.", "You have *almost no battery* left.", 0.3),
    (6, "The emergency call won't connect.", "The emergency call *won't connect.*", 0.35),
    (6, "There is a fire exit on the other side. But the water keeps spreading.",
        "There is a *fire exit* on the other side. But the *water keeps spreading.*", 0.4),
    (6, "You have found the girl, but you still don't know how to reach her safely.",
        "You have found the girl, but you still don't know how to *reach her safely.*", 0.8),
    (7, "But then, you receive another message.", "But then, you receive *another message.*", 1.9),
    (7, "And suddenly, you realize that the generator might not be the only thing you need to worry about.",
        "And suddenly you realize the generator might *not be the only thing* you need to *worry about.*", 0.5),
]
narration.SCENE_LEAD = {1: 0.5, 2: 0.4, 3: 0.4, 4: 0.4, 5: 0.5, 6: 0.4, 7: 0.4}

if __name__ == "__main__":
    narration.main()
