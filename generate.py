import json
import os
import subprocess
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

facts = json.loads(
    (BASE / "facts.json").read_text(encoding="utf-8")
)

index = int(os.environ.get("FACT_INDEX", "0")) % len(facts)
fact = facts[index]

title = fact["title"]
script = " ".join([fact["hook"]] + fact["lines"])

(OUT / "narration.txt").write_text(
    script,
    encoding="utf-8"
)

metadata = {
    "title": title + " #Shorts",
    "description": (
        "Original 3D educational animation.\n"
        + "Learn more: "
        + fact["source"]
    ),
    "fact_id": fact["id"]
}

(OUT / "metadata.json").write_text(
    json.dumps(metadata, indent=2),
    encoding="utf-8"
)

# =====================================
# NATURAL ENGLISH VOICE
# =====================================

voice_file = OUT / "voice.mp3"

print("Generating neural English voice...")

subprocess.run(
    [
        sys.executable,
        "-m",
        "edge_tts",
        "--voice",
        "en-US-AndrewNeural",
        "--rate=-5%",
        "--text",
        script,
        "--write-media",
        str(voice_file)
    ],
    check=True
)

if not voice_file.exists() or voice_file.stat().st_size == 0:
    raise RuntimeError("Voice generation failed.")

# =====================================
# CHECK AUDIO DURATION
# =====================================

result = subprocess.run(
    [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(voice_file)
    ],
    capture_output=True,
    text=True,
    check=True
)

audio_duration = float(result.stdout.strip())

if audio_duration <= 0:
    raise RuntimeError("Invalid audio duration.")

# Minimum 15 seconds
video_duration = max(15, audio_duration + 1.5)

print(f"Audio duration: {audio_duration:.2f} seconds")
print(f"Video duration: {video_duration:.2f} seconds")

# =====================================
# GENERATE 3D ANIMATION
# =====================================

if not shutil.which("blender"):
    raise RuntimeError("Blender is not installed.")

print("Rendering 3D animation...")

subprocess.run(
    [
        "blender",
        "-b",
        "-t",
        "2",
        "--python",
        str(BASE / "scene.py"),
        "--",
        fact["scene"],
        str(OUT)
    ],
    check=True
)

# =====================================
# COMBINE VIDEO AND AUDIO
# =====================================

frames = OUT / "frames" / "frame_%04d.png"

output_video = OUT / (fact["id"] + ".mp4")

print("Combining animation and narration...")

subprocess.run(
    [
        "ffmpeg",
        "-y",

        "-stream_loop",
        "-1",

        "-framerate",
        "24",

        "-i",
        str(frames),

        "-i",
        str(voice_file),

        "-map",
        "0:v:0",

        "-map",
        "1:a:0",

        "-t",
        str(video_duration),

        "-c:v",
        "libx264",

        "-preset",
        "veryfast",

        "-crf",
        "20",

        "-pix_fmt",
        "yuv420p",

        "-c:a",
        "aac",

        "-b:a",
        "192k",

        "-movflags",
        "+faststart",

        str(output_video)
    ],
    check=True
)

print("Video generated successfully!")
print("Output:", output_video)
