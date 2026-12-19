"""Encode the same completed Blender frames with either preview grade."""
import argparse
from pathlib import Path
import subprocess

from audio import synthesize

parser = argparse.ArgumentParser()
parser.add_argument("frames", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--retro", action="store_true")
parser.add_argument("--frames", dest="frame_count", type=int, default=72)
parser.add_argument("--signal-at", type=float, default=1.50)
args = parser.parse_args()
if args.frame_count <= 0:
    parser.error("Frame count must be positive")
duration = args.frame_count / 24
if not 0 <= args.signal_at < duration:
    parser.error("Signal time must fall within the video")
frames = args.frames.resolve()
missing = [number for number in range(1, args.frame_count + 1) if not (frames / f"frame-{number:04}.png").is_file()]
if missing:
    parser.error(f"Missing frame numbers: {missing}")
soundtrack = frames / "ambience.wav"
synthesize(str(soundtrack), duration=duration, signal_at=args.signal_at)
grade = "eq=contrast=1.04:saturation=1.08"
if args.retro:
    grade = "scale=iw/2:ih/2:flags=area,scale=iw*2:ih*2:flags=neighbor,eq=contrast=1.08:saturation=0.86"
subprocess.run([
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-framerate", "24",
    "-start_number", "1", "-i", str(frames / "frame-%04d.png"), "-i", str(soundtrack),
    "-vf", grade, "-frames:v", str(args.frame_count), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(args.output),
], check=True)
