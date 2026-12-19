"""Encode the same completed Blender frames with either preview grade."""
import argparse
from pathlib import Path
import subprocess

from audio import synthesize

parser = argparse.ArgumentParser()
parser.add_argument("frames", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--retro", action="store_true")
args = parser.parse_args()
frames = args.frames.resolve()
missing = [number for number in range(1, 73) if not (frames / f"frame-{number:04}.png").is_file()]
if missing:
    parser.error(f"Missing frame numbers: {missing}")
soundtrack = frames / "ambience.wav"
synthesize(str(soundtrack))
grade = "eq=contrast=1.04:saturation=1.08"
if args.retro:
    grade = "scale=iw/2:ih/2:flags=area,scale=iw*2:ih*2:flags=neighbor,eq=contrast=1.08:saturation=0.86"
subprocess.run([
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-framerate", "24",
    "-start_number", "1", "-i", str(frames / "frame-%04d.png"), "-i", str(soundtrack),
    "-vf", grade, "-frames:v", "72", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(args.output),
], check=True)
