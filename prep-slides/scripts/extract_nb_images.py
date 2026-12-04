#!/usr/bin/env python3
"""Extract image outputs (PNG/JPEG) from local or GitHub Jupyter notebooks."""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path


def github_blob_to_raw(url: str) -> str:
    """Convert a GitHub blob URL to a raw.githubusercontent.com URL."""
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+)/blob/(.+)$", url.strip())
    if m:
        owner, repo, rest = m.groups()
        return f"https://raw.githubusercontent.com/{owner}/{repo}/{rest}"
    return url.strip()


def load_notebook(source: str) -> tuple[str, dict]:
    """Load notebook JSON from a local path or URL."""
    if source.startswith(("http://", "https://")):
        raw_url = github_blob_to_raw(source)
        name = Path(raw_url.split("?")[0]).stem
        with urllib.request.urlopen(raw_url, timeout=30) as resp:
            return name, json.loads(resp.read().decode("utf-8"))
    path = Path(source).expanduser().resolve()
    with open(path, "r", encoding="utf-8") as f:
        return path.stem, json.load(f)


def extract_images(sources: list[str], out_dir: str) -> list[str]:
    """Extract all image/png and image/jpeg cell outputs into out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    saved: list[str] = []

    for nb_idx, src in enumerate(sources):
        nb_name, nb = load_notebook(src)
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", nb_name)
        img_counter = 0

        for cell in nb.get("cells", []):
            for output in cell.get("outputs", []):
                data = output.get("data", {})
                for mime, ext in (("image/png", "png"), ("image/jpeg", "jpg")):
                    if mime not in data:
                        continue
                    raw = data[mime]
                    if isinstance(raw, list):
                        raw = "".join(raw)
                    img_bytes = base64.b64decode(raw)
                    img_counter += 1
                    out_path = os.path.join(
                        out_dir, f"{nb_idx:02d}_{safe_name}_{img_counter:03d}.{ext}"
                    )
                    with open(out_path, "wb") as f:
                        f.write(img_bytes)
                    crop_black_border(out_path)
                    saved.append(out_path)
                    break  # prefer png if both present

    return saved


def crop_black_border(img_path: str) -> None:
    """Trim black/near-black outer outlines from an image using ImageMagick if available."""
    magick = shutil.which("magick") or shutil.which("convert")
    if not magick:
        return
    subprocess.run(
        [
            magick,
            img_path,
            "-bordercolor",
            "black",
            "-border",
            "1x1",
            "-fuzz",
            "15%",
            "-trim",
            "+repage",
            img_path,
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebooks", nargs="+", help="Local .ipynb paths or GitHub URLs")
    parser.add_argument("--out-dir", default="/tmp/prep_slides_imgs", help="Output directory")
    args = parser.parse_args()

    saved = extract_images(args.notebooks, args.out_dir)
    for p in saved:
        print(p)
    if not saved:
        print("No PNG/JPEG cell outputs found.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
