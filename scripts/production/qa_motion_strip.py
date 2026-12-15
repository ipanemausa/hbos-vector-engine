"""Extract 3-frame temporal motion strips (15%, 50%, 85%) and measure inter-frame pixel deltas (RULE_MOTION_QA_01)."""

import argparse
import json
import pathlib
import subprocess
import tempfile
import cv2
import numpy as np
from PIL import Image, ImageDraw


def probe_clip(path: pathlib.Path) -> dict:
    """Return width, height, fps, and duration for one video clip via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate",
            "-show_entries", "format=duration",
            "-of", "json", str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    stream = data["streams"][0]
    num, den = (int(x) for x in stream["r_frame_rate"].split("/"))
    return {
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": round(num / (den or 1), 2),
        "duration_s": round(float(data["format"]["duration"]), 3),
    }


def extract_frame(video_path: pathlib.Path, ts: float, out_jpg: pathlib.Path) -> np.ndarray:
    """Extract a single frame at timestamp ts and return its RGB uint8 array."""
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2", str(out_jpg),
        ],
        check=True,
    )
    arr = cv2.imread(str(out_jpg))
    if arr is None:
        raise RuntimeError(f"Failed to read extracted frame {out_jpg}")
    return cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)


def analyze_and_stitch(clips_dir: pathlib.Path, out_jpg: pathlib.Path, pattern: str, min_diff: float) -> list[dict]:
    """Build an N x 3 temporal motion contact sheet and return per-clip motion metrics."""
    clips = sorted(clips_dir.glob(pattern))
    if not clips:
        raise FileNotFoundError(f"No clips matched '{pattern}' in {clips_dir}")

    results = []
    tile_w, tile_h = 360, 640
    sheet = Image.new("RGB", (3 * tile_w, len(clips) * tile_h), (4, 13, 29))
    draw = ImageDraw.Draw(sheet)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        for row, clip in enumerate(clips):
            meta = probe_clip(clip)
            dur = meta["duration_s"]
            stamps = [max(0.1, round(dur * f, 2)) for f in (0.15, 0.50, 0.85)]
            frames = []
            for col, ts in enumerate(stamps):
                f_path = tmp_dir / f"{clip.stem}_{col}.jpg"
                frames.append(extract_frame(clip, ts, f_path))

            d12 = round(float(np.mean(np.abs(frames[1].astype(np.float32) - frames[0].astype(np.float32)))), 2)
            d23 = round(float(np.mean(np.abs(frames[2].astype(np.float32) - frames[1].astype(np.float32)))), 2)
            avg_diff = round((d12 + d23) / 2.0, 2)
            status = "PASS" if avg_diff >= min_diff else "STATIC_WARN"

            for col, (ts, arr) in enumerate(zip(stamps, frames)):
                x, y = col * tile_w, row * tile_h
                tile = Image.fromarray(arr).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
                sheet.paste(tile, (x, y))
                tag = f"{clip.name} | {ts:.2f}s" if col == 0 else f"t={ts:.2f}s | d={d12 if col == 1 else d23} ({status})"
                draw.rectangle([x + 6, y + 6, x + tile_w - 8, y + 32], fill=(4, 14, 34))
                color = (0, 229, 255) if status == "PASS" else (255, 90, 90)
                draw.text((x + 12, y + 11), tag, fill=color)

            results.append({
                "clip": clip.name,
                **meta,
                "stamps_s": stamps,
                "diff_15_50": d12,
                "diff_50_85": d23,
                "avg_diff": avg_diff,
                "motion_status": status,
            })

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, format="JPEG", quality=92)
    return results


def main():
    parser = argparse.ArgumentParser(description="RULE_MOTION_QA_01 3-frame motion verifier.")
    parser.add_argument("clips_dir", type=pathlib.Path)
    parser.add_argument("out_jpg", type=pathlib.Path)
    parser.add_argument("--glob", default="clip*.mp4")
    parser.add_argument("--min-diff", type=float, default=3.0)
    args = parser.parse_args()

    report = analyze_and_stitch(args.clips_dir, args.out_jpg, args.glob, args.min_diff)
    print(json.dumps({"qa_sheet": str(args.out_jpg), "clips": report}, indent=2))


if __name__ == "__main__":
    main()
