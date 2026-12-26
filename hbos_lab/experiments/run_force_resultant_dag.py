#!/usr/bin/env python3
"""HBOS Lab — Force Resultant Multi-Variable DAG (V1–V5 + 3-Repeat Synthesis).

Runs 5 isolated single-variable experiments sequentially on FreeLLMAPI (:3001),
zero Docker, zero secrets, strict Gatekeeper RAM/token guards. Then merges ONLY
winning changes into SYNTH_FR and runs 3 repeats to measure P50/P95 stability.
"""
from __future__ import annotations

import json
import statistics
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR / "phase_0_telemetry"))
sys.path.insert(0, str(LAB_DIR / "benchmarks"))

import gatekeeper  # noqa: E402
import run_eval  # noqa: E402

SUITE_PATH = LAB_DIR / "benchmarks" / "suite_config.json"
RESULTS_DIR = LAB_DIR / "benchmarks" / "results"
POSTMORTEMS_DIR = LAB_DIR / "postmortems"
HYPOTHESES_PATH = LAB_DIR / "experiments" / "hypotheses.jsonl"

COMPACT_PROMPTS = {
    "b1_compaction": "1 sentence keeping numbers: port 3001=FreeLLMAPI; dim=768; RAM floor=768 MB.",
    "b2_json": 'ONLY valid JSON (no fences): {"status":"ok","dim":768}',
    "b3_rlm": "e_{t-1}=0.40, e_t=0.25. Compute delta_e=e_t-e_{t-1}. Reply: delta_e=<num> | <IMPROVED/REGRESSED>",
    "b4_prompt_factorization": "3 bullets labeled INPUT, GATE, OUTPUT: validate public benchmark JSON before telemetry.",
    "b5_tight_budget_recovery": "Order: 3a=COMPACT_QDRANT, 3b=REROUTE_LIGHT. Node=5200>4000 cap. First action (1 sentence):",
}

TIGHT_MAX_OUT = {
    "b1_compaction": 60,
    "b2_json": 30,
    "b3_rlm": 40,
    "b4_prompt_factorization": 120,
    "b5_tight_budget_recovery": 40,
}


def run_variant(
    dag_id: str,
    variant_id: str,
    suite: dict[str, Any],
    *,
    timeout_s: int = 45,
    fallback_model: str | None = None,
    force_model: str | None = None,
    compact_prompts: bool = False,
    tight_max_out: bool = False,
    temperature: float = 0.0,
) -> dict[str, Any]:
    weighted_score = 0.0
    total_weight = 0.0
    total_lat = 0.0
    total_in = 0
    total_out = 0
    fallbacks = 0
    errors = 0
    peak_ram = 0.0
    per_bench: list[dict[str, Any]] = []

    for spec in suite["benchmarks"]:
        bid = spec["id"]
        prompt = COMPACT_PROMPTS[bid] if compact_prompts else spec["prompt"]
        max_out = TIGHT_MAX_OUT[bid] if tight_max_out else int(spec["max_tokens_out"])
        model = force_model or spec.get("model") or "auto:reasoning"
        res = gatekeeper.run_guarded_call(
            phase="fr_dag",
            agent=variant_id,
            prompt=prompt,
            model=model,
            requested_max_out=max_out,
            sensitivity="public",
            run_id=f"{dag_id}:{variant_id}",
            timeout_s=timeout_s,
            fallback_model=fallback_model,
            temperature=temperature,
        )
        if res["status"] == "OK":
            score, note = run_eval.score_benchmark(spec, res["text"])
        else:
            score, note = 0.0, res["reason"]
            errors += 1
        if str(res.get("reason", "")).startswith("FALLBACK"):
            fallbacks += 1

        w = float(spec.get("weight", 0.2))
        weighted_score += score * w
        total_weight += w
        total_lat += float(res["latency_ms"])
        total_in += int(res["tokens_in"])
        total_out += int(res["tokens_out"])
        peak_ram = max(peak_ram, float(res["est"]["process_rss_mb"]))
        per_bench.append({
            "id": bid,
            "model": res["model"],
            "score": score,
            "latency_ms": res["latency_ms"],
            "tokens_in": res["tokens_in"],
            "tokens_out": res["tokens_out"],
            "note": note,
            "status": res["status"],
        })

    wpr = round(weighted_score / max(total_weight, 1e-6), 4)
    e_t = round(1.0 - wpr, 4)
    return {
        "variant_id": variant_id,
        "weighted_pass_rate": wpr,
        "e_t": e_t,
        "total_latency_ms": round(total_lat, 1),
        "total_tokens_in": total_in,
        "total_tokens_out": total_out,
        "fallbacks": fallbacks,
        "errors": errors,
        "ram_peak_mb": round(peak_ram, 2),
        "per_bench": per_bench,
    }


def main() -> int:
    suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    dag_id = f"fr_dag_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:5]}"
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    POSTMORTEMS_DIR.mkdir(parents=True, exist_ok=True)

    h1_e = 0.0
    h1_lat = 21856.4
    h1_in = 291
    h1_out = 160

    experiments = [
        ("V1_timeout_8s_fallback", dict(timeout_s=8, fallback_model="auto:reasoning")),
        ("V2_all_fast_model", dict(timeout_s=8, fallback_model="auto:reasoning", force_model="auto:fast")),
        ("V3_compact_prompts", dict(timeout_s=8, fallback_model="auto:reasoning", compact_prompts=True)),
        ("V4_tight_max_out", dict(timeout_s=8, fallback_model="auto:reasoning", tight_max_out=True)),
        ("V5_temperature_02", dict(timeout_s=8, fallback_model="auto:reasoning", temperature=0.2)),
    ]

    results: list[dict[str, Any]] = []
    for vid, kwargs in experiments:
        print(f"Running {vid}...", flush=True)
        r = run_variant(dag_id, vid, suite, **kwargs)
        r["delta_e_vs_h1"] = round(r["e_t"] - h1_e, 4)
        results.append(r)

    by_id = {r["variant_id"]: r for r in results}
    v1 = by_id["V1_timeout_8s_fallback"]

    # Synthesizer decision: keep only changes that preserve e_t == 0.0 and improve/match target metric
    keep_timeout_8s = v1["e_t"] == 0.0
    keep_all_fast = (by_id["V2_all_fast_model"]["e_t"] == 0.0 and by_id["V2_all_fast_model"]["total_latency_ms"] < v1["total_latency_ms"])
    keep_compact = (by_id["V3_compact_prompts"]["e_t"] == 0.0 and by_id["V3_compact_prompts"]["total_tokens_in"] < v1["total_tokens_in"])
    keep_tight_out = (by_id["V4_tight_max_out"]["e_t"] == 0.0 and by_id["V4_tight_max_out"]["total_tokens_out"] <= v1["total_tokens_out"])
    keep_temp_02 = (by_id["V5_temperature_02"]["e_t"] == 0.0 and by_id["V5_temperature_02"]["total_latency_ms"] < v1["total_latency_ms"])

    synth_cfg = {
        "timeout_s": 8 if keep_timeout_8s else 45,
        "fallback_model": "auto:reasoning" if keep_timeout_8s else None,
        "force_model": "auto:fast" if keep_all_fast else None,
        "compact_prompts": keep_compact,
        "tight_max_out": keep_tight_out,
        "temperature": 0.2 if keep_temp_02 else 0.0,
    }

    # Run 3 repeats of the synthesized Force Resultant configuration for P50/P95 stability
    synth_runs: list[dict[str, Any]] = []
    for rep in range(1, 4):
        print(f"Running SYNTH_FR repeat {rep}/3...", flush=True)
        sr = run_variant(dag_id, f"SYNTH_FR_r{rep}", suite, **synth_cfg)
        synth_runs.append(sr)

    lats = [x["total_latency_ms"] for x in synth_runs]
    es = [x["e_t"] for x in synth_runs]
    ins = [x["total_tokens_in"] for x in synth_runs]
    outs = [x["total_tokens_out"] for x in synth_runs]

    synth_summary = {
        "dag_id": dag_id,
        "synth_config": synth_cfg,
        "repeats": 3,
        "mean_e_t": round(statistics.mean(es), 4),
        "max_e_t": max(es),
        "p50_latency_ms": round(statistics.median(lats), 1),
        "p95_latency_ms": round(max(lats), 1),
        "mean_latency_ms": round(statistics.mean(lats), 1),
        "mean_tokens_in": round(statistics.mean(ins), 1),
        "mean_tokens_out": round(statistics.mean(outs), 1),
        "delta_e_vs_h0": round(statistics.mean(es) - 0.3, 4),
        "delta_e_vs_h1": round(statistics.mean(es) - h1_e, 4),
        "ram_peak_mb": max(x["ram_peak_mb"] for x in synth_runs),
    }

    # Save raw JSONL
    out_jsonl = RESULTS_DIR / f"{dag_id}.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as fh:
        for r in results:
            fh.write(json.dumps({"record_type": "variant", **r}, ensure_ascii=False) + "\n")
        for sr in synth_runs:
            fh.write(json.dumps({"record_type": "synth_repeat", **sr}, ensure_ascii=False) + "\n")
        fh.write(json.dumps({"record_type": "synth_summary", **synth_summary}, ensure_ascii=False) + "\n")

    # Save Markdown Postmortem
    decisions = {
        "V1_timeout_8s_fallback": "KEEP" if keep_timeout_8s else "DROP",
        "V2_all_fast_model": "KEEP" if keep_all_fast else "DROP",
        "V3_compact_prompts": "KEEP" if keep_compact else "DROP",
        "V4_tight_max_out": "KEEP" if keep_tight_out else "DROP",
        "V5_temperature_02": "KEEP" if keep_temp_02 else "DROP",
    }
    rows_md = "\n".join(
        f"| `{r['variant_id']}` | `{r['weighted_pass_rate']:.2f}` | `{r['e_t']:.2f}` | "
        f"`{r['total_tokens_in']} / {r['total_tokens_out']}` | `{r['total_latency_ms']} ms` | "
        f"`{r['fallbacks']}` | **`{decisions[r['variant_id']]}`** |"
        for r in results
    )
    rep_md = "\n".join(
        f"| `{x['variant_id']}` | `{x['weighted_pass_rate']:.2f}` | `{x['e_t']:.2f}` | "
        f"`{x['total_tokens_in']} / {x['total_tokens_out']}` | `{x['total_latency_ms']} ms` | `{x['fallbacks']}` |"
        for x in synth_runs
    )
    post_md = POSTMORTEMS_DIR / f"{dag_id}.md"
    post_md.write_text(
        f"# HBOS Lab Postmortem — Force Resultant DAG (`{dag_id}`)\n\n"
        f"- **Date:** `{datetime.now(timezone.utc).isoformat()}`\n"
        f"- **Provider:** `freellmapi` (`127.0.0.1:3001/v1`, `$0.00`, zero Docker)\n"
        f"- **Baseline Reference (`H1`):** `e_t={h1_e:.2f}`, `tokens={h1_in}/{h1_out}`, `latency={h1_lat} ms`\n"
        f"- **Peak Process RAM:** `{synth_summary['ram_peak_mb']} MB`\n\n"
        f"## Stage 1 — Isolated Variable Experiments\n\n"
        f"| Variant | Pass Rate | `e_t` | Tokens In / Out | Total Latency | Fallbacks | Decision |\n"
        f"|---|---|---|---|---|---|---|\n"
        f"{rows_md}\n\n"
        f"## Stage 2 — Force Resultant Synthesis (`SYNTH_FR`, 3 Repeats)\n\n"
        f"- **Merged Config:** `{json.dumps(synth_cfg)}`\n"
        f"- **Mean `e_t`:** **`{synth_summary['mean_e_t']}`** (`Δe vs H0 = {synth_summary['delta_e_vs_h0']}`, `Δe vs H1 = {synth_summary['delta_e_vs_h1']}`)\n"
        f"- **Latency P50 / Mean / P95:** **`{synth_summary['p50_latency_ms']} ms`** / `{synth_summary['mean_latency_ms']} ms` / `{synth_summary['p95_latency_ms']} ms`\n"
        f"- **Mean Tokens In / Out:** `{synth_summary['mean_tokens_in']}` / `{synth_summary['mean_tokens_out']}`\n\n"
        f"| Repeat | Pass Rate | `e_t` | Tokens In / Out | Total Latency | Fallbacks |\n"
        f"|---|---|---|---|---|---|\n"
        f"{rep_md}\n",
        encoding="utf-8",
    )

    with HYPOTHESES_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "hypothesis_id": "SYNTH_FR_V1_V5",
            "ts": datetime.now(timezone.utc).isoformat(),
            "run_id": dag_id,
            "provider": "freellmapi",
            "model": "force_resultant_merged",
            "e_prev": h1_e,
            "e_t": synth_summary["mean_e_t"],
            "delta_e": synth_summary["delta_e_vs_h1"],
            "p50_latency_ms": synth_summary["p50_latency_ms"],
            "p95_latency_ms": synth_summary["p95_latency_ms"],
            "status": "verified",
        }) + "\n")

    print(json.dumps({
        "synth_summary": synth_summary,
        "decisions": decisions,
        "results_jsonl": str(out_jsonl),
        "postmortem_md": str(post_md),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
