"""Write an .srt from the same chunking the renderer burns in.

Usage: python3 export_srt.py <build_dir> [out_name.srt]
"""
import os
import sys

import json  # noqa: E402

BUILD = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/build"
OUT = sys.argv[2] if len(sys.argv) > 2 else "subtitles.srt"
LINES = json.load(open(os.path.join(BUILD, "narration.json")))["lines"]

# reuse the renderer's chunker without building any artwork
src = open(os.path.join(os.path.dirname(__file__), "render.py")).read()
start = src.index("def parse_words(sub):")
end = src.index("CHUNKS = build_chunks()")
ns = {"LINES": LINES}
exec(src[start:end], ns)
chunks = ns["build_chunks"]()


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


out = []
for i, c in enumerate(chunks, 1):
    text = " ".join(w for w, _ in c["words"])
    out.append(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{text}\n")
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT)
open(path, "w").write("\n".join(out))
print("wrote", path, len(chunks), "cues")
