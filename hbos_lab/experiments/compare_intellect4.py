#!/usr/bin/env python3
"""Compare prime-intellect/intellect-4:free (OpenRouter, public data only) vs FreeLLMAPI v1.0.0."""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = LAB_DIR.parent
sys.path.insert(0, str(LAB_DIR / "benchmarks"))

import run_eval  # noqa: E402

BASELINE_FREELMMAPI_ET = 0.0
BASELINE_FREELMMAPI_LAT_MS = 3954.0
BASELINE_FREELMMAPI_IN = 460
BASELINE_FREELMMAPI_OUT = 459


def load_openrouter_key() -> tuple[str, str]:
    """Search .env, .env.local, .env.vercel for a valid-length key (>=20 chars)."""
    for fname in (".env", ".env.local", ".env.vercel"):
        fpath = REPO_ROOT / fname
        if not fpath.is_file():
            continue
        for raw in fpath.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if line.startswith("OPENROUTER_API_KEY="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if len(val) >= 20:
                    return val, fname
    return "", ""


def main() -> int:
    key, source_file = load_openrouter_key()
    if not key:
        print(json.dumps({"ok": False, "error": "No valid OPENROUTER_API_KEY (>=20 chars) found"}))
        return 1

    suite = json.loads((LAB_DIR / "benchmarks" / "suite_config.json").read_text(encoding="utf-8"))
    model = "prime-intellect/intellect-4:free"
    results = []
    total_score = 0.0
    total_lat = 0.0
    total_in = 0
    total_out = 0

    for spec in suite["benchmarks"]:
        body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": spec["prompt"]}],
            "max_tokens": int(spec["max_tokens_out"]),
            "temperature": 0.0,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=body,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                lat = round((time.perf_counter() - t0) * 1000, 1)
                text = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                tin = int(usage.get("prompt_tokens", 0))
                tout = int(usage.get("completion_tokens", 0))
                score, note = run_eval.score_benchmark(spec, text)
                status = "OK"
        except urllib.error.HTTPError as exc:
            lat = round((time.perf_counter() - t0) * 1000, 1)
            tin = tout = 0
            score = 0.0
            status = f"HTTP_{exc.code}"
            note = exc.read().decode("utf-8", errors="ignore")[:180]
        except Exception as exc:
            lat = round((time.perf_counter() - t0) * 1000, 1)
            tin = tout = 0
            score = 0.0
            status = "ERR"
            note = str(exc)[:180]

        total_score += score * float(spec.get("weight", 0.2))
        total_lat += lat
        total_in += tin
        total_out += tout
        results.append({
            "id": spec["id"],
            "status": status,
            "score": score,
            "tokens_in": tin,
            "tokens_out": tout,
            "latency_ms": lat,
            "note": note,
        })

    wpr = round(total_score, 4)
    et = round(1.0 - wpr, 4)
    ts = datetime.now(timezone.utc).isoformat()
    summary = {
        "model": model,
        "key_source_file": source_file,
        "sensitivity": "public_only",
        "ts": ts,
        "weighted_pass_rate": wpr,
        "e_t": et,
        "delta_e_vs_freellmapi_v1": round(et - BASELINE_FREELMMAPI_ET, 4),
        "total_latency_ms": round(total_lat, 1),
        "delta_latency_ms_vs_freellmapi_v1": round(total_lat - BASELINE_FREELMMAPI_LAT_MS, 1),
        "total_tokens_in": total_in,
        "total_tokens_out": total_out,
        "benchmarks": results,
    }

    out_json = LAB_DIR / "benchmarks" / "results" / "compare_intellect4_vs_freellmapi.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
