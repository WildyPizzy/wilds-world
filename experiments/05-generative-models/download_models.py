"""Download or verify the exact pinned FP16 files used by the experiment."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
MODEL_ROOT = HERE.parents[1] / "models/local-ai"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    repository = manifest["id"]
    revision = manifest["revision"]
    folder = MODEL_ROOT / repository.split("/")[-1]
    for record in manifest["files"]:
        path = folder / record["file"]
        if path.exists():
            if path.stat().st_size != record["size"] or digest(path) != record["sha256"]:
                raise ValueError(f"Existing model file differs from manifest: {path}")
            print(f"Verified {path}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        url = f"https://huggingface.co/{repository}/resolve/{revision}/{record['file']}"
        subprocess.run(["curl.exe", "-fL", "--retry", "3", "-o", str(temporary), url], check=True)
        if temporary.stat().st_size != record["size"] or digest(temporary) != record["sha256"]:
            raise ValueError(f"Downloaded file differs from manifest: {temporary}")
        temporary.replace(path)
        print(f"Downloaded and verified {path}")


if __name__ == "__main__":
    for manifest in ("sd15-manifest.json", "animatediff-manifest.json", "realistic-vision-manifest.json"):
        fetch(HERE / manifest)
