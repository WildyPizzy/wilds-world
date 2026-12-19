"""Local, seeded SD1.5 and AnimateDiff CUDA inference on the same prompt."""
import argparse
import gc
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cache/local-ai/python"))
import psutil
import torch
from diffusers import (AnimateDiffPipeline, AnimateDiffVideoToVideoPipeline, DDIMScheduler, MotionAdapter, StableDiffusionPipeline)
from PIL import Image

PROMPT = ("cinematic hand painted graphic novel background, lone traveler in a muted rust raincoat "
          "at a deserted futuristic tram shelter at night, a small jade green radio beacon, "
          "wet dark pavement, fine rain, amber roof light and cold blue twilight, quiet suspense, "
          "original indie animation concept art, carefully composed")
NEGATIVE = "text, watermark, logo, distorted face, extra fingers, low quality, oversaturated"
MODEL_ROOT = ROOT / "models/local-ai"
BASE = MODEL_ROOT / "stable-diffusion-v1-5"
ADAPTER = MODEL_ROOT / "animatediff-motion-adapter-v1-5-2"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=["image", "video"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=131)
    parser.add_argument("--prompt", default=PROMPT)
    parser.add_argument("--steps", type=int)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--guidance", type=float, default=7.0)
    parser.add_argument("--checkpoint", type=Path, help="Optional SD1.5 safetensors checkpoint for the video model")
    parser.add_argument("--source", type=Path, help="Optional source folder of 24 fps pilot PNGs for video-to-video")
    parser.add_argument("--source-start", type=int, default=193)
    parser.add_argument("--strength", type=float, default=0.25)
    args = parser.parse_args()
    width = args.width if args.width is not None else (512 if args.kind == "image" else 384)
    height = args.height if args.height is not None else (512 if args.kind == "image" else 256)
    steps = args.steps if args.steps is not None else (20 if args.kind == "image" else 12)
    if width <= 0 or height <= 0 or width % 8 or height % 8 or steps <= 0:
        parser.error("Use positive dimensions divisible by eight and positive steps")
    if args.checkpoint and (args.kind != "video" or not args.checkpoint.is_file()):
        parser.error("--checkpoint requires a local video base checkpoint")
    if args.source and (args.kind != "video" or args.checkpoint or not args.source.is_dir() or not 0 < args.strength <= 1):
        parser.error("--source requires a pilot frame folder, video mode and strength from 0 to 1")
    args.output.mkdir(parents=True, exist_ok=False)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    options = dict(torch_dtype=torch.float16, variant="fp16", use_safetensors=True,
                   local_files_only=True)
    generator = torch.Generator(device="cpu").manual_seed(args.seed)
    if args.kind == "image":
        pipeline = StableDiffusionPipeline.from_pretrained(BASE, **options)
        pipeline.enable_model_cpu_offload()
        pipeline.enable_vae_slicing()
        loaded = time.perf_counter()
        result = pipeline(args.prompt, negative_prompt=NEGATIVE, width=width, height=height,
                          num_inference_steps=steps, guidance_scale=args.guidance, generator=generator)
        result.images[0].save(args.output / "concept.png")
        count = 1
    else:
        adapter = MotionAdapter.from_pretrained(ADAPTER, **options)
        if args.checkpoint:
            still = StableDiffusionPipeline.from_single_file(
                str(args.checkpoint), config=str(BASE), torch_dtype=torch.float16,
                local_files_only=True, safety_checker=None, requires_safety_checker=False)
            components = dict(vae=still.vae, text_encoder=still.text_encoder,
                              tokenizer=still.tokenizer, unet=still.unet,
                              scheduler=still.scheduler, feature_extractor=still.feature_extractor)
            del still
            pipeline = AnimateDiffPipeline(motion_adapter=adapter, **components)
            del components
            gc.collect()
        else:
            pipeline_class = AnimateDiffVideoToVideoPipeline if args.source else AnimateDiffPipeline
            pipeline = pipeline_class.from_pretrained(BASE, motion_adapter=adapter, **options)
        pipeline.scheduler = DDIMScheduler.from_config(pipeline.scheduler.config,
                                                       clip_sample=False, timestep_spacing="linspace",
                                                       beta_schedule="linear", steps_offset=1)
        pipeline.enable_model_cpu_offload()
        pipeline.enable_vae_slicing()
        loaded = time.perf_counter()
        count = 16
        generation = dict(prompt=args.prompt, negative_prompt=NEGATIVE, width=width, height=height,
                          num_inference_steps=steps, guidance_scale=args.guidance, generator=generator)
        if args.source:
            source_frames = []
            for number in range(args.source_start, args.source_start + count*3, 3):
                with Image.open(args.source / f"frame-{number:04}.png") as frame:
                    source_frames.append(frame.convert("RGB").resize((width, height), Image.Resampling.LANCZOS))
            frames = pipeline(video=source_frames, strength=args.strength, **generation).frames[0]
        else:
            frames = pipeline(num_frames=count, **generation).frames[0]
        for number, frame in enumerate(frames, 1):
            frame.save(args.output / f"frame-{number:04}.png")
        ffmpeg = ROOT / "cache/imageio-ffmpeg/imageio_ffmpeg/binaries/ffmpeg.exe"
        subprocess.run([str(ffmpeg), "-hide_banner", "-loglevel", "error", "-framerate", "8",
                        "-start_number", "1", "-i", str(args.output / "frame-%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(args.output / "motion.mp4")],
                       check=True)
    torch.cuda.synchronize()
    result = dict(kind=args.kind, model=args.checkpoint.name if args.checkpoint else BASE.name, adapter=ADAPTER.name if args.kind == "video" else None,
                  torch=torch.__version__, cuda=torch.version.cuda, device=torch.cuda.get_device_name(0),
                  seed=args.seed, prompt=args.prompt, negativePrompt=NEGATIVE, width=width, height=height,
                  frames=count, steps=steps, guidanceScale=args.guidance, loadSeconds=round(loaded-start, 2),
                  wallSeconds=round(time.perf_counter()-start, 2),
                  source=args.source.name if args.source else None, sourceStart=args.source_start if args.source else None,
                  strength=args.strength if args.source else None,
                  torchPeakAllocatedMiB=round(torch.cuda.max_memory_allocated()/2**20),
                  torchPeakReservedMiB=round(torch.cuda.max_memory_reserved()/2**20),
                  processPeakRAMMiB=round(psutil.Process().memory_info().peak_wset/2**20))
    (args.output / "benchmark.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
