"""Part 3 voice-over: "Someone is controlling the generator".

Same narrator and settings as Parts 1-2 (narration.py). New voice: the maintenance worker.
Usage: python3 narration3.py <kokoro_dir> <build3_dir>
"""
import narration

WORKER = {"voice": "am_onyx", "speed": 0.98, "fx": "worker"}
WORKER_WHISPER = {"voice": "am_onyx", "speed": 0.82, "fx": "whisper"}

narration.LINES = [
    (1, "You thought the girl was alone.", "You thought the girl was *alone.*", 0.45),
    (1, "But someone else was standing right behind her.", "But *someone else* was standing right *behind her.*", 0.6),
    (1, "The lights flicker. And the shadow slowly turns toward you.",
        "The lights *flicker.* And the shadow slowly *turns toward you.*", 1.4),
    (2, "Then the door opens.", "Then the *door opens.*", 0.7),
    (2, "It's the building's maintenance worker.", "It's the building's *maintenance worker.*", 0.35),
    (2, "He tells you that he turned on the generator himself.",
        "He tells you that he turned on the *generator himself.*", 0.4),
    (2, "I had to keep the water pumps running.", "*\"I had to keep the water pumps running.\"*", 0.5, WORKER),
    (2, "He has been down here for hours, trying to keep the building alive.",
        "He has been down here for *hours,* trying to keep the building *alive.*", 0.6),
    (3, "But then, he shows you the basement.", "But then, he shows you the *basement.*", 0.35),
    (3, "A broken pipe is flooding the lower floors.", "A *broken pipe* is flooding the lower floors.", 0.4),
    (3, "And the generator is running dangerously close to the water.",
        "And the generator is running *dangerously close* to the *water.*", 0.45),
    (3, "If that water reaches the cables...", "*\"If that water reaches the cables...\"*", 0.6, WORKER),
    (3, "One spark, and the whole lobby becomes deadly.", "*One spark,* and the whole lobby becomes *deadly.*", 0.7),
    (4, "He tells you there is another exit, through the second floor corridor.",
        "He tells you there is *another exit,* through the *second floor* corridor.", 0.35),
    (4, "The second floor stairs lead down behind the office. It's the only safe way.",
        "*\"The second floor stairs lead down behind the office. It's the only safe way.\"*", 0.5, WORKER),
    (4, "You finally have a way to reach her.", "You finally have a way to *reach her.*", 0.6),
    (4, "But suddenly, the generator stops.", "But suddenly, the generator *stops.*", 0.8),
    (4, "And the entire building goes dark again.", "And the entire building goes *dark again.*", 1.4),
    (5, "You turn on your flashlight.", "You turn on your *flashlight.*", 0.6),
    (5, "Then, another message arrives.", "Then, *another message* arrives.", 1.2),
    (5, "The power is not the problem. Check the rooftop.",
        "*\"The power is not the problem. Check the rooftop.\"*", 0.6),
    (5, "Someone knows what's happening in this building.", "*Someone knows* what's happening in this building.", 0.35),
    (5, "And they want you to go to the rooftop.", "And they want you to go to the *rooftop.*", 0.5),
    (5, "You look at the worker. His face turns pale.", "You look at the worker. His face turns *pale.*", 0.8),
    (6, "You look up, into the dark stairwell.", "You look up, into the *dark stairwell.*", 0.5),
    (6, "Forty-one floors above you, something is waiting.", "*41 floors* above you, something is *waiting.*", 0.9),
    (6, "Whatever you do... don't open that door.", "*\"Whatever you do... don't open that door.\"*", 0.5, WORKER_WHISPER),
]
narration.SCENE_LEAD = {1: 0.5, 2: 0.4, 3: 0.4, 4: 0.4, 5: 0.6, 6: 0.5}

if __name__ == "__main__":
    narration.main()
