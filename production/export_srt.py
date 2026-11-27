"""Write subtitles.srt from the same chunking the renderer burns in."""
import os
import sys

sys.argv = sys.argv[:2]
import importlib.util  # noqa: E402

from timeline import BUILD, LINES  # noqa: E402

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
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "subtitles.srt")
open(path, "w").write("\n".join(out))
print("wrote", path, len(chunks), "cues")
