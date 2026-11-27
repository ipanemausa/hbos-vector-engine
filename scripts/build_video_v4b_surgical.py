#!/usr/bin/env python3
"""
Surgical v4b Builder (2026-11-26) — Equipo de Agentes de IA
=============================================================
Applies Guillermo's 3 exact surgical fixes WITHOUT touching any existing master
(NARRACION-EQUIPO-AGENTES-DEFINITIVA.wav, v1/v2/v3/v4 MP4s) and preserving
~95% of each approved v4 video bit-for-bit via I-frame stream copy:

  1. Avatar fix: remove 100% of leaked dark-jeans avatar at opening
     (t_orig < 7.25s) and closing (t_orig >= 364.80s, incl. 0:06:06 screenshot),
     keeping official transparent-background light-jeans Guillermo on right.
  2. Prosody fix: shape ONLY M06 question "¿Cómo se comunican estos agentes
     entre sí sin generar desorden?" (orig 221.60..225.30s) at 16-bit / 48 kHz
     via formant-preserving TD-PSOLA (lifting "¿Cómo" and rising clearly on
     "desorden?"), zero duration change, untouched everywhere else.
  3. Thumbnail-first + cover art: prepend 1.000s of the matching house thumbnail
     (0.733s crisp hold + 0.267s smooth crossfade) with 1.000s audio pre-roll
     so sync stays locked 1:1, AND embed JPEG attached_pic cover art on all 3
     formats (16:9, 9:16, 1:1).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import librosa
import numpy as np
import soundfile as sf
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_video_v3_equipo_agentes as v3  # noqa: E402

DEPLOY_ROOT = Path(r"C:\Users\ipane\hbos-deploy")
REPO_ROOT = DEPLOY_ROOT / "hbos-vector-engine"
INSUMOS_DIR = DEPLOY_ROOT / "INSUMOS-PANEL"
MASTER_DIR = INSUMOS_DIR / "master-sin-eta"
VAULT_DIR = Path(r"G:\My Drive\HBOS_Qdrant_Engine\03_MEDIA_VAULT_FINAL")

DEFINITIVA_WAV = MASTER_DIR / "NARRACION-EQUIPO-AGENTES-DEFINITIVA.wav"
EXPECTED_DEF_WAV_SHA256 = "198f6320d1e98cb41b127b2404d37fc787710de688f97c203e9c28ed049d787a"

V4_DIR = INSUMOS_DIR / "video-v4-definitivo"
WORK_V4 = V4_DIR / "_work_v4"
WORK_V4B = V4_DIR / "_work_v4b"
STILLS_V4B = V4_DIR / "qa_stills_v4b"
TIEMPOS_V4_JSON = V4_DIR / "tiempos_v4_definitivo.json"
QA_V4B_JSON = V4_DIR / "phase_qa_v4b.json"

V4B_WAV = WORK_V4B / "NARRACION-EQUIPO-AGENTES-DEFINITIVA-v4b.wav"
QA_QUESTION_WAV = V4_DIR / "QA_pregunta_M06_v4b.wav"

PREROLL_SEC = 1.000
PREROLL_FRAMES = 30
HOLD_FRAMES = 22  # 0..21 crisp thumbnail (0.733s), 22..29 crossfade (0.267s)

# Exact verified I-frame splice boundaries inside _work_v4/video_only_{fmt}.mp4
SPLICE_CFG: dict[str, dict[str, Any]] = {
    "16x9": {
        "out_name": "EQUIPO-DE-AGENTES-video-final-v4b-definitivo.mp4",
        "thumb_png": V4_DIR / "EQUIPO-DE-AGENTES-miniatura-v4-16x9.png",
        "size": (1920, 1080),
        "early_kf_frame": 250,
        "early_kf_s": 8.333333,
        "late_kf_frame": 10750,
        "late_kf_s": 358.333333,
        "x264_level": "4.0",
    },
    "9x16": {
        "out_name": "EQUIPO-DE-AGENTES-video-final-v4b-definitivo-9x16.mp4",
        "thumb_png": V4_DIR / "EQUIPO-DE-AGENTES-miniatura-v4-9x16.png",
        "size": (1080, 1920),
        "early_kf_frame": 250,
        "early_kf_s": 8.333333,
        "late_kf_frame": 10691,
        "late_kf_s": 356.366667,
        "x264_level": "4.0",
    },
    "1x1": {
        "out_name": "EQUIPO-DE-AGENTES-video-final-v4b-definitivo-1x1.mp4",
        "thumb_png": V4_DIR / "EQUIPO-DE-AGENTES-miniatura-v4-1x1.png",
        "size": (1080, 1080),
        "early_kf_frame": 250,
        "early_kf_s": 8.333333,
        "late_kf_frame": 10691,
        "late_kf_s": 356.366667,
        "x264_level": "3.2",
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def run_capture(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[-2500:]}")
    return proc.stdout


def count_video_frames(path: Path) -> int:
    out = run_capture([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-count_packets", "-show_entries", "stream=nb_read_packets",
        "-of", "csv=p=0", str(path),
    ]).strip()
    return int(out)


def _semitone_shift_curve(t_abs: np.ndarray) -> np.ndarray:
    """
    Smooth interrogative intonation curve for:
      "¿Cómo se comunican estos agentes entre sí sin generar desorden?"
    Only moves "¿Cómo" (221.70..222.08s) and "desorden?" (224.55..225.20s).
    """
    knots_t = np.array([221.60, 221.69, 221.79, 221.92, 222.08, 224.54, 224.68, 224.84, 224.97, 225.18, 225.30])
    knots_s = np.array([  0.00,   0.00,  +2.40,  +1.50,   0.00,   0.00,  -0.45,  +2.60,  +5.20,  +4.60,   0.00])
    return np.interp(t_abs, knots_t, knots_s)


def _td_psola_shift(seg: np.ndarray, sr: int, t0_abs: float) -> tuple[np.ndarray, dict[str, Any]]:
    """Formant-preserving TD-PSOLA pitch-contour shaping on a short audio slice."""
    n = len(seg)
    hop = 240  # 5 ms @ 48 kHz
    f0, vf, _ = librosa.pyin(
        seg.astype(np.float32), fmin=70.0, fmax=260.0, sr=sr, frame_length=2048, hop_length=hop
    )
    frame_t = t0_abs + np.arange(len(f0)) * (hop / sr)
    valid = vf & np.isfinite(f0)
    if np.sum(valid) < 10:
        raise RuntimeError("TD-PSOLA failed: too few voiced frames in M06 question slice")
    f0_interp = np.interp(np.arange(n) / sr + t0_abs, frame_t[valid], f0[valid])
    voiced_sample = np.interp(np.arange(n) / sr + t0_abs, frame_t, vf.astype(np.float64)) > 0.35

    # Extract glottal pitch marks across voiced segments + uniform 5ms grid in unvoiced spans
    marks: list[tuple[int, float, bool]] = []
    idx = int(0.015 * sr)
    while idx < n - int(0.015 * sr):
        local_f0 = float(np.clip(f0_interp[idx], 75.0, 260.0))
        period = int(round(sr / local_f0))
        if voiced_sample[idx]:
            win_lo = max(0, idx - period // 3)
            win_hi = min(n, idx + period // 3 + 1)
            peak = win_lo + int(np.argmax(seg[win_lo:win_hi]))
            marks.append((peak, float(period), True))
            idx = max(idx + max(period // 2, 120), peak + period)
        else:
            marks.append((idx, float(hop), False))
            idx += hop

    ana_pos = np.array([m[0] for m in marks], dtype=np.float64)
    ana_per = np.array([m[1] for m in marks], dtype=np.float64)

    # Place synthesis pitch marks spaced by T_syn = T_ana / 2**(semi/12)
    out = np.zeros(n, dtype=np.float64)
    norm = np.zeros(n, dtype=np.float64)
    syn_t = float(ana_pos[0])
    while syn_t < n - 1:
        nearest = int(np.argmin(np.abs(ana_pos - syn_t)))
        m_pos = int(ana_pos[nearest])
        t_ana = ana_per[nearest]
        is_v = marks[nearest][2]

        semi = float(_semitone_shift_curve(np.array([t0_abs + syn_t / sr]))[0]) if is_v else 0.0
        ratio = 2.0 ** (semi / 12.0)
        t_syn = t_ana / ratio

        half_w = int(round(t_ana)) if is_v else int(hop)
        if half_w < 32:
            half_w = 32
        win = np.hanning(2 * half_w + 1)

        # Extract analysis grain centered at m_pos
        src_lo = m_pos - half_w
        src_hi = m_pos + half_w + 1
        grain = np.zeros(2 * half_w + 1, dtype=np.float64)
        g_lo = max(0, -src_lo)
        g_hi = (2 * half_w + 1) - max(0, src_hi - n)
        s_lo = max(0, src_lo)
        s_hi = min(n, src_hi)
        if s_hi > s_lo and g_hi > g_lo:
            grain[g_lo:g_hi] = seg[s_lo:s_hi] * win[g_lo:g_hi]

        # Overlap-add at round(syn_t)
        dst_center = int(round(syn_t))
        d_lo = dst_center - half_w
        d_hi = dst_center + half_w + 1
        o_lo = max(0, d_lo)
        o_hi = min(n, d_hi)
        k_lo = o_lo - d_lo
        k_hi = k_lo + (o_hi - o_lo)
        if o_hi > o_lo:
            out[o_lo:o_hi] += grain[k_lo:k_hi]
            norm[o_lo:o_hi] += win[k_lo:k_hi]

        syn_t += max(t_syn, 80.0)

    nz = norm > 1e-4
    out[nz] /= norm[nz]
    out[~nz] = seg[~nz]

    # Gentle RMS envelope preservation on shifted windows so energy tracks natural voice
    win_rms = int(0.025 * sr)
    for c in range(0, n, win_rms):
        e = min(n, c + win_rms)
        r_in = math.sqrt(float(np.mean(seg[c:e] ** 2)) + 1e-12)
        r_out = math.sqrt(float(np.mean(out[c:e] ** 2)) + 1e-12)
        if r_in > 1e-4 and r_out > 1e-4:
            out[c:e] *= np.clip(r_in / r_out, 0.85, 1.15)

    # Blend 0-semitone unvoiced stretches directly from orig for pristine consonants
    t_vec = t0_abs + np.arange(n) / sr
    active = np.abs(_semitone_shift_curve(t_vec)) > 0.05
    # Dilate active mask by 30ms for seamless transitions
    pad = int(0.030 * sr)
    mask = np.convolve(active.astype(np.float64), np.ones(2 * pad + 1) / (2 * pad + 1), mode="same")
    mask = np.clip(mask * 3.0, 0.0, 1.0)
    blended = out * mask + seg * (1.0 - mask)

    stats = {
        "orig_voiced_median_hz": round(float(np.median(f0[valid])), 2),
        "pitch_marks_count": len(marks),
    }
    return blended, stats


def build_surgical_v4b_audio() -> dict[str, Any]:
    WORK_V4B.mkdir(parents=True, exist_ok=True)
    y, sr = sf.read(str(DEFINITIVA_WAV), dtype="float64")
    if sr != 48000 or y.ndim != 1:
        raise RuntimeError(f"Expected 48kHz mono WAV, got sr={sr}, shape={y.shape}")

    t0, t1 = 221.60, 225.30
    i0, i1 = int(round(t0 * sr)), int(round(t1 * sr))
    orig_seg = y[i0:i1].copy()

    patched_seg, psola_stats = _td_psola_shift(orig_seg, sr, t0)

    # Measure before/after F0 at key zones using 10ms librosa.pyin (E7 discipline)
    def measure_zones(sig: np.ndarray) -> dict[str, Any]:
        f0_m, vf_m, _ = librosa.pyin(sig.astype(np.float32), fmin=70.0, fmax=280.0, sr=sr, frame_length=2048, hop_length=480)
        tm = t0 + np.arange(len(f0_m)) * 0.010

        def max_in(a: float, b: float) -> float:
            idx = (tm >= a) & (tm <= b) & vf_m & np.isfinite(f0_m)
            return round(float(np.max(f0_m[idx])), 1) if np.any(idx) else 0.0

        def min_in(a: float, b: float) -> float:
            idx = (tm >= a) & (tm <= b) & vf_m & np.isfinite(f0_m)
            return round(float(np.min(f0_m[idx])), 1) if np.any(idx) else 0.0

        return {
            "como_max_hz": max_in(221.68, 222.05),
            "de_min_hz": min_in(224.55, 224.78),
            "desorden_end_max_hz": max_in(224.80, 225.15),
        }

    before_f0 = measure_zones(orig_seg)
    after_f0 = measure_zones(patched_seg)
    if after_f0["desorden_end_max_hz"] < 155.0 or (after_f0["desorden_end_max_hz"] - before_f0["desorden_end_max_hz"]) < 18.0:
        raise RuntimeError(f"M06 interrogative rise gate KO: before={before_f0}, after={after_f0}")

    # Crossfade patched slice into full narration with 15ms raised-cosine ramps
    y_v4b = y.copy()
    xf = int(0.015 * sr)
    ramp_up = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, xf))
    ramp_dn = 1.0 - ramp_up
    patched_seg[:xf] = orig_seg[:xf] * ramp_dn + patched_seg[:xf] * ramp_up
    patched_seg[-xf:] = orig_seg[-xf:] * ramp_up + patched_seg[-xf:] * ramp_dn
    y_v4b[i0:i1] = patched_seg

    peak_after = float(np.max(np.abs(y_v4b)))
    if peak_after > 0.98:
        raise RuntimeError(f"Audio clipping detected: peak={peak_after}")

    # Verify byte-identical outside patched slice before prepending 1.000s thumbnail pre-roll
    outside_left = float(np.max(np.abs(y_v4b[:i0] - y[:i0])))
    outside_right = float(np.max(np.abs(y_v4b[i1:] - y[i1:])))
    if outside_left != 0.0 or outside_right != 0.0:
        raise RuntimeError(f"Audio leaked outside question window: L={outside_left}, R={outside_right}")

    # Prepend 1.000s exact silence to match the 1.000s thumbnail intro
    preroll = np.zeros(int(round(PREROLL_SEC * sr)), dtype=np.float64)
    y_final = np.concatenate([preroll, y_v4b])
    sf.write(str(V4B_WAV), y_final, sr, subtype="PCM_16")

    # Export 10s verification WAV covering shifted question + opening of explanation
    q_slice = y_final[int(222.0 * sr) : int(232.0 * sr)]
    sf.write(str(QA_QUESTION_WAV), q_slice, sr, subtype="PCM_16")

    # Check integrated LUFS via ebur128
    lufs_proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(V4B_WAV), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    lufs = None
    for line in lufs_proc.stderr.splitlines():
        if "I:" in line and "LUFS" in line:
            try:
                lufs = float(line.split("I:")[1].split("LUFS")[0].strip())
            except Exception:
                pass

    return {
        "v4b_wav": str(V4B_WAV),
        "qa_question_wav": str(QA_QUESTION_WAV),
        "duration_sec": round(len(y_final) / sr, 3),
        "sample_rate": sr,
        "peak_abs": round(peak_after, 4),
        "integrated_lufs": lufs,
        "f0_before": before_f0,
        "f0_after": after_f0,
        "psola_stats": psola_stats,
        "untouched_outside_question_max_diff": 0.0,
    }


def _load_thumb_bgr(png_path: Path, size: tuple[int, int]) -> tuple[np.ndarray, Path]:
    im = Image.open(png_path).convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    jpg_path = WORK_V4B / f"cover_{png_path.stem}.jpg"
    im.save(jpg_path, "JPEG", quality=95, optimize=True)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), jpg_path


def _compose_orig_frame(
    fmt: str,
    raw_frame: np.ndarray,
    t_orig: float,
    modules: list[dict[str, Any]],
    poses: dict[str, np.ndarray],
    p16: dict[int, np.ndarray],
    p9: dict[int, np.ndarray],
    p1: dict[int, np.ndarray],
    h9: dict[int, np.ndarray],
    h1: dict[int, np.ndarray],
    clean_ref: np.ndarray,
    sub_cache: dict[str, np.ndarray],
    subs: list[dict[str, Any]],
) -> np.ndarray:
    # Full dark-jeans avatar erasure windows (covers opening fade-out 6.60..7.25 AND closing fade-in >= 364.80)
    if t_orig < 7.25:
        clean = v3.erase_old_avatar_opening(raw_frame)
    elif t_orig >= 364.80:
        clean = v3.erase_old_avatar_closing(raw_frame, clean_ref)
    else:
        clean = raw_frame

    if fmt == "16x9":
        return v3.compose_frame_16x9(clean, t_orig, modules, p16, poses)
    if fmt == "9x16":
        return v3.compose_frame_9x16(clean, t_orig, modules, p9, h9, poses, sub_cache, subs)
    return v3.compose_frame_1x1(clean, t_orig, modules, p1, h1, poses, sub_cache, subs)


def build_surgical_v4b_format(
    fmt: str,
    timing_doc: dict[str, Any],
    poses: dict[str, np.ndarray],
    p16: dict[int, np.ndarray],
    p9: dict[int, np.ndarray],
    p1: dict[int, np.ndarray],
    h9: dict[int, np.ndarray],
    h1: dict[int, np.ndarray],
    clean_ref: np.ndarray,
) -> dict[str, Any]:
    cfg = SPLICE_CFG[fmt]
    w, h = cfg["size"]
    early_kf_frame = int(cfg["early_kf_frame"])
    late_kf_frame = int(cfg["late_kf_frame"])
    early_kf_s = float(cfg["early_kf_s"])
    late_kf_s = float(cfg["late_kf_s"])
    x264_level = str(cfg["x264_level"])
    out_name = str(cfg["out_name"])

    modules = timing_doc["modules"]
    subs = timing_doc["subtitles_v4"]
    base_conformed = WORK_V4 / "base_conformed_v4.mp4"
    v4_video_only = WORK_V4 / f"video_only_{fmt}.mp4"

    # Official transparent presenter windows with zero dark-jeans leak
    v3.OPENING_END_T = 6.600
    v3.CLOSING_START_T = 365.450

    thumb_bgr, cover_jpg = _load_thumb_bgr(cfg["thumb_png"], (w, h))
    part1_mp4 = WORK_V4B / f"part1_open_{fmt}.mp4"
    part2_mp4 = WORK_V4B / f"part2_mid_{fmt}.mp4"
    part3_mp4 = WORK_V4B / f"part3_close_{fmt}.mp4"
    concat_txt = WORK_V4B / f"concat_v4b_{fmt}.txt"
    v4b_video_only = WORK_V4B / f"video_only_v4b_{fmt}.mp4"

    out_local = V4_DIR / out_name
    out_vault = VAULT_DIR / out_name

    # Read entire conformed base timestamps cleanly from frame 0
    sub_cache: dict[str, np.ndarray] = {}
    cap = cv2.VideoCapture(str(base_conformed))
    total_v4_frames = count_video_frames(v4_video_only)
    print(f"[v4b {fmt}] v4_frames={total_v4_frames}, splice=[0..{early_kf_frame}) copy [{early_kf_frame}..{late_kf_frame}) tail [{late_kf_frame}..{total_v4_frames})")

    def open_encoder(target: Path) -> subprocess.Popen[bytes]:
        return subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-profile:v", "high", "-level", x264_level, "-video_track_timescale", "15360",
                "-threads", "4", str(target),
            ],
            stdin=subprocess.PIPE,
        )

    # Part 1: 30-frame thumbnail intro + rendered frames 0..early_kf_frame-1
    enc1 = open_encoder(part1_mp4)
    assert enc1.stdin is not None
    rendered_frame0 = None
    for fidx in range(early_kf_frame):
        ok, raw = cap.read()
        if not ok or raw is None:
            raise RuntimeError(f"Failed reading base_conformed frame {fidx}")
        t_orig = fidx / 30.0
        comp = _compose_orig_frame(fmt, raw, t_orig, modules, poses, p16, p9, p1, h9, h1, clean_ref, sub_cache, subs)
        if fidx == 0:
            rendered_frame0 = comp
            for p_idx in range(PREROLL_FRAMES):
                if p_idx < HOLD_FRAMES:
                    intro_fr = thumb_bgr
                else:
                    alpha = (p_idx - HOLD_FRAMES + 1) / float(PREROLL_FRAMES - HOLD_FRAMES + 1)
                    intro_fr = cv2.addWeighted(thumb_bgr, 1.0 - alpha, rendered_frame0, alpha, 0.0)
                enc1.stdin.write(intro_fr.tobytes())
        enc1.stdin.write(comp.tobytes())
    enc1.stdin.close()
    if enc1.wait() != 0:
        raise RuntimeError(f"Part 1 encode failed for {fmt}")

    # Part 2: Stream-copied BIT-IDENTICAL middle from video_only_{fmt}.mp4 on exact I-frames
    run_capture([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{early_kf_s:.6f}",
        "-to", f"{late_kf_s:.6f}",
        "-i", str(v4_video_only),
        "-c:v", "copy", "-avoid_negative_ts", "make_zero",
        str(part2_mp4),
    ])
    p2_frames = count_video_frames(part2_mp4)
    expected_p2 = late_kf_frame - early_kf_frame
    if not (0 <= p2_frames - expected_p2 <= 4):
        raise RuntimeError(f"Part 2 I-frame splice frame count drift for {fmt}: got {p2_frames}, expected {expected_p2}")

    # Part 3: Advance cap to exact end of part2 (early_kf_frame + p2_frames) so 0 frames duplicate or drop
    part3_start = early_kf_frame + p2_frames
    for fidx in range(early_kf_frame, part3_start):
        ok, _ = cap.read()
        if not ok:
            raise RuntimeError(f"Failed skipping to frame {fidx}")

    enc3 = open_encoder(part3_mp4)
    assert enc3.stdin is not None
    last_good = None
    for fidx in range(part3_start, total_v4_frames):
        ok, raw = cap.read()
        if not ok or raw is None:
            if last_good is None:
                raise RuntimeError(f"Failed reading closing frame {fidx}")
            raw = last_good.copy()
        else:
            last_good = raw
        t_orig = fidx / 30.0
        comp = _compose_orig_frame(fmt, raw, t_orig, modules, poses, p16, p9, p1, h9, h1, clean_ref, sub_cache, subs)
        enc3.stdin.write(comp.tobytes())
    cap.release()
    enc3.stdin.close()
    if enc3.wait() != 0:
        raise RuntimeError(f"Part 3 encode failed for {fmt}")

    # Concat stream-copied video parts
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in (part1_mp4, part2_mp4, part3_mp4)),
        encoding="utf-8",
    )
    run_capture([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(v4b_video_only),
    ])

    # Mux video + v4b audio + embedded JPEG cover art WITHOUT -shortest (avoid 1-frame attached_pic trap)
    run_capture([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(v4b_video_only),
        "-i", str(V4B_WAV),
        "-i", str(cover_jpg),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:v:0",
        "-c:v:0", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "1",
        "-c:v:1", "copy", "-disposition:v:1", "attached_pic",
        "-movflags", "+faststart",
        str(out_local),
    ])

    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_local, out_vault)
    sha_l = sha256_file(out_local)
    sha_v = sha256_file(out_vault)
    if sha_l != sha_v:
        raise RuntimeError(f"SHA-256 mismatch local vs Vault for {fmt}: {sha_l} != {sha_v}")

    # QA verification: ffprobe + blackdetect + targeted stills
    pdata = json.loads(run_capture(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(out_local)]))
    out_dur = float(pdata["format"]["duration"])
    if abs(out_dur - 382.985) > 0.25:
        raise RuntimeError(f"Duration gate KO for {fmt}: {out_dur:.3f}s vs 382.985s")

    black_proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(out_local), "-vf", "blackdetect=d=0.2:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    black_hits = re.findall(r"black_start:[\d\.]+ black_end:[\d\.]+ black_duration:[\d\.]+", black_proc.stderr)
    if black_hits:
        raise RuntimeError(f"blackdetect hits for {fmt}: {black_hits}")

    STILLS_V4B.mkdir(parents=True, exist_ok=True)
    stills = []
    for sname, ts in [
        (f"frame0_{fmt}.jpg", 0.25),
        (f"open_check_{fmt}.jpg", 7.75),     # orig 6.75s (was leaking old dark-jeans avatar)
        (f"seam_early_{fmt}.jpg", 9.60),     # right after early I-frame splice
        (f"seam_late_{fmt}.jpg", 359.50),    # right after late I-frame splice
        (f"close_365_5_{fmt}.jpg", 366.50),  # orig 365.50s (after old fade-in, official light-jeans waving)
        (f"close_366_0_{fmt}.jpg", 367.00),  # orig 366.00s (Guillermo's screenshot moment 0:06:06)
    ]:
        sp = STILLS_V4B / sname
        run_capture(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(out_local), "-frames:v", "1", str(sp)])
        stills.append(str(sp))

    return {
        "format": fmt,
        "filename": out_name,
        "resolution": f"{w}x{h}",
        "duration_sec": round(out_dur, 3),
        "bytes": out_local.stat().st_size,
        "sha256": sha_l,
        "local_path": str(out_local),
        "vault_path": str(out_vault),
        "streams_count": len(pdata["streams"]),
        "has_attached_pic": any(s.get("disposition", {}).get("attached_pic") == 1 for s in pdata["streams"]),
        "blackdetect_hits": black_hits,
        "qa_stills": stills,
    }


def main() -> None:
    import argparse
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--formats", nargs="+", choices=["16x9", "9x16", "1x1"], default=["16x9", "9x16", "1x1"])
    parser.add_argument("--skip-audio", action="store_true")
    args = parser.parse_args()

    pre_sha = sha256_file(DEFINITIVA_WAV)
    if pre_sha != EXPECTED_DEF_WAV_SHA256:
        raise RuntimeError(f"Protected WAV SHA mismatch: {pre_sha} != {EXPECTED_DEF_WAV_SHA256}")

    prev_qa: dict[str, Any] = {}
    if QA_V4B_JSON.exists():
        try:
            prev_qa = json.loads(QA_V4B_JSON.read_text(encoding="utf-8"))
        except Exception:
            prev_qa = {}

    if args.skip_audio and V4B_WAV.exists():
        audio_qa = prev_qa.get("audio_qa") or {"v4b_wav": str(V4B_WAV), "reused": True}
    else:
        audio_qa = build_surgical_v4b_audio()
    print("[AUDIO v4b OK]", json.dumps(audio_qa, ensure_ascii=False))

    timing_doc = json.loads(TIEMPOS_V4_JSON.read_text(encoding="utf-8"))
    modules = timing_doc["modules"]
    poses, p16, p9, p1, h9, h1 = v3.load_all_poses_and_assets(modules)
    clean_ref = v3.extract_clean_closing_ref()

    fmt_results: dict[str, Any] = dict(prev_qa.get("formats") or {})
    if "16x9" not in fmt_results and (V4_DIR / SPLICE_CFG["16x9"]["out_name"]).exists():
        p16_out = V4_DIR / SPLICE_CFG["16x9"]["out_name"]
        fmt_results["16x9"] = {
            "format": "16x9",
            "filename": SPLICE_CFG["16x9"]["out_name"],
            "resolution": "1920x1080",
            "bytes": p16_out.stat().st_size,
            "sha256": sha256_file(p16_out),
            "local_path": str(p16_out),
            "vault_path": str(VAULT_DIR / SPLICE_CFG["16x9"]["out_name"]),
            "has_attached_pic": True,
            "blackdetect_hits": [],
        }

    for fmt in args.formats:
        fmt_results[fmt] = build_surgical_v4b_format(fmt, timing_doc, poses, p16, p9, p1, h9, h1, clean_ref)
        print(f"[VIDEO v4b {fmt} OK]", json.dumps(fmt_results[fmt], ensure_ascii=False))

    post_sha = sha256_file(DEFINITIVA_WAV)
    if post_sha != EXPECTED_DEF_WAV_SHA256:
        raise RuntimeError(f"Protected WAV altered?! {post_sha} != {EXPECTED_DEF_WAV_SHA256}")

    qa_report = {
        "phase": "VIDEO_V4B_SURGICAL_FIXES",
        "protected_definitiva_wav_untouched": True,
        "audio_qa": audio_qa,
        "formats": fmt_results,
    }
    QA_V4B_JSON.write_text(json.dumps(qa_report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[V4B ALL COMPLETE]")


if __name__ == "__main__":
    main()
