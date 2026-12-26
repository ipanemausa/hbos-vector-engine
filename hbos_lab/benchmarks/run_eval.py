#!/usr/bin/env python3
"""HBOS Lab Eval Runner — 5 non-sensitive benchmarks routed through Gatekeeper."""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR / "phase_0_telemetry"))

import gatekeeper  # noqa: E402

SUITE_PATH = LAB_DIR / "benchmarks" / "suite_config.json"
RESULTS_DIR = LAB_DIR / "benchmarks" / "results"


def score_benchmark(spec: dict[str, Any], text: str) -> tuple[float, str]:
    if not text:
        return 0.0, "empty_output"
    if "expect_json" in spec:
        try:
            cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            parsed = json.loads(cleaned)
            expected = spec["expect_json"]
            ok = all(parsed.get(k) == v for k, v in expected.items())
            return (1.0, "json_exact_match") if ok else (0.0, "json_mismatch")
        except Exception:
            return 0.0, "invalid_json"
    must = spec.get("must_contain", [])
    upper = text.upper()
    hits = sum(1 for token in must if token.upper() in upper)
    ratio = round(hits / max(len(must), 1), 3)
    return ratio, f"hits={hits}/{len(must)}"


def load_previous_error() -> float | None:
    if not RESULTS_DIR.is_dir():
        return None
    files = sorted(RESULTS_DIR.glob("*.jsonl"))
    for fpath in reversed(files):
        last_lines = fpath.read_text(encoding="utf-8").splitlines()
        for line in reversed(last_lines):
            if not line.strip():
                continue
            obj = json.loads(line)
            if obj.get("record_type") == "summary" and obj.get("e_t") is not None:
                return float(obj["e_t"])
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="HBOS Lab 5-Benchmark Eval Runner")
    parser.add_argument("--dry-run", action="store_true", help="Check gates/RAM without calling LLM")
    parser.add_argument("--model", default=None, help="Override FreeLLMAPI model alias")
    args = parser.parse_args()

    suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    run_id = f"eval_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / f"{run_id}.jsonl"

    weighted_score = 0.0
    total_weight = 0.0
    total_latency_ms = 0.0
    total_tokens_in = 0
    total_tokens_out = 0
    records: list[dict[str, Any]] = []

    for spec in suite["benchmarks"]:
        res = gatekeeper.run_guarded_call(
            phase="benchmarks",
            agent="eval",
            prompt=spec["prompt"],
            model=args.model or spec.get("model"),
            requested_max_out=int(spec["max_tokens_out"]),
            sensitivity=suite.get("sensitivity", "public"),
            dry_run=args.dry_run,
            run_id=run_id,
        )
        if args.dry_run:
            score, note = (1.0 if res["status"] == "PASS" else 0.0), res["reason"]
        else:
            score, note = score_benchmark(spec, res["text"]) if res["status"] == "OK" else (0.0, res["reason"])

        w = float(spec.get("weight", 0.2))
        weighted_score += score * w
        total_weight += w
        total_latency_ms += float(res["latency_ms"])
        total_tokens_in += int(res["tokens_in"])
        total_tokens_out += int(res["tokens_out"])
        rec = {
            "record_type": "benchmark",
            "run_id": run_id,
            "benchmark_id": spec["id"],
            "status": res["status"],
            "score": score,
            "weight": w,
            "note": note,
            "model": res["model"],
            "tokens_in": res["tokens_in"],
            "tokens_out": res["tokens_out"],
            "latency_ms": res["latency_ms"],
        }
        records.append(rec)

    weighted_pass = round(weighted_score / max(total_weight, 1e-6), 4)
    e_t = round(1.0 - weighted_pass, 4) if not args.dry_run else None
    e_prev = load_previous_error()
    delta_e = round(e_t - e_prev, 4) if (e_t is not None and e_prev is not None) else None

    summary = {
        "record_type": "summary",
        "run_id": run_id,
        "dry_run": args.dry_run,
        "weighted_pass_rate": weighted_pass,
        "e_t": e_t,
        "e_prev": e_prev,
        "delta_e": delta_e,
        "total_latency_ms": round(total_latency_ms, 1),
        "total_tokens_in": total_tokens_in,
        "total_tokens_out": total_tokens_out,
        "results_file": str(out_path),
    }
    records.append(summary)

    with out_path.open("w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
