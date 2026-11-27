#!/usr/bin/env bash
# Rebuild "YOU WOKE UP IN A WORLD WITHOUT ELECTRICITY" episode 1 from scratch.
# Needs: python3 (numpy, pillow, scipy, soundfile, kokoro-onnx), ffmpeg, espeak-ng.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD="${BUILD:-/tmp/claude-0/build}"
KOKORO="${KOKORO:-/tmp/claude-0/kokoro}"   # must contain model.onnx + voices.npz
mkdir -p "$BUILD"
export FONT_DIR="$BUILD"

# fonts (SIL Open Font License)
if [ ! -f "$BUILD/Anton.ttf" ]; then
  curl -sL -o "$BUILD/Anton.ttf" https://fonts.gstatic.com/s/anton/v27/1Ptgg87LROyAm0K0.ttf
  curl -sL -o "$BUILD/Bebas.ttf" https://fonts.gstatic.com/s/bebasneue/v16/JTUSjIg69CK48gW7PXooxW4.ttf
fi

# voice model (Kokoro-82M, Apache-2.0): weights from npm package kokoro-q8-shards,
# voices from @beatsheet/voice-kokoro (see PRODUCTION_PLAN.md)
if [ ! -f "$KOKORO/model.onnx" ]; then
  mkdir -p "$KOKORO" && cd "$KOKORO"
  curl -sL -o shards.tgz https://registry.npmjs.org/kokoro-q8-shards/-/kokoro-q8-shards-1.0.0.tgz
  tar xzf shards.tgz && cat package/kokoro-q8.part{0..5}.bin > model.onnx
  echo "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478  model.onnx" | sha256sum -c
  curl -sL -o voices.tgz https://registry.npmjs.org/@beatsheet/voice-kokoro/-/voice-kokoro-0.3.0.tgz
  tar xzf voices.tgz package/voices
  python3 -c "
import numpy as np, glob, os
np.savez('voices.npz', **{os.path.basename(f)[:-4]: np.fromfile(f, dtype=np.float32).reshape(-1, 1, 256)
                         for f in glob.glob('package/voices/*.bin')})"
  cd "$HERE"
fi

cd "$HERE"
python3 narration.py "$KOKORO" "$BUILD"     # voice-over + master timing
python3 export_srt.py "$BUILD" subtitles.srt
python3 audio.py "$BUILD"                   # music + sfx + mix.wav
python3 render.py "$BUILD"                  # video_silent.mp4

ffmpeg -y -loglevel error -i "$BUILD/video_silent.mp4" -i "$BUILD/mix.wav" \
  -filter_complex "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 7500k -bufsize 15M -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$BUILD/you_woke_up_ep1.mp4"
echo "done: $BUILD/you_woke_up_ep1.mp4"

# ---------------- Part 2 (reuses Part 1's build for shared assets)
BUILD2="${BUILD2:-/tmp/claude-0/build2}"
mkdir -p "$BUILD2" && cp "$BUILD"/*.ttf "$BUILD2"/
export PART1_BUILD="$BUILD"
python3 narration2.py "$KOKORO" "$BUILD2"
python3 export_srt.py "$BUILD2" subtitles_part2.srt
python3 audio2.py "$BUILD2"
python3 render2.py "$BUILD2"
ffmpeg -y -loglevel error -i "$BUILD2/video_silent.mp4" -i "$BUILD2/mix.wav" \
  -filter_complex "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 7500k -bufsize 15M -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$BUILD2/you_woke_up_ep2.mp4"
echo "done: $BUILD2/you_woke_up_ep2.mp4"

# ---------------- Part 3 (reuses Parts 1-2)
BUILD3="${BUILD3:-/tmp/claude-0/build3}"
mkdir -p "$BUILD3" && cp "$BUILD"/*.ttf "$BUILD3"/
export PART2_BUILD="$BUILD2"
python3 narration3.py "$KOKORO" "$BUILD3"
python3 export_srt.py "$BUILD3" subtitles_part3.srt
python3 audio3.py "$BUILD3"
python3 render3.py "$BUILD3"
ffmpeg -y -loglevel error -i "$BUILD3/video_silent.mp4" -i "$BUILD3/mix.wav" \
  -filter_complex "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 7500k -bufsize 15M -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$BUILD3/you_woke_up_ep3.mp4"
echo "done: $BUILD3/you_woke_up_ep3.mp4"
