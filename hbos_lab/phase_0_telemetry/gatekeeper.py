#!/usr/bin/env python3
"""HBOS Lab Phase 0 Gatekeeper — pre-flight budgeting, FreeLLMAPI routing, JSONL telemetry.

Hard guarantees:
- Zero Docker, zero third-party deps (Python stdlib only).
- Primary zero-cost route: FreeLLMAPI (http://127.0.0.1:3001/v1).
- OpenRouter and NVIDIA NIM are OPTIONAL_DISABLED by default.
- Never prints, logs, or stores API keys or sensitive prompts.
"""
from __future__ import annotations

import argparse
import ctypes
import gc
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LAB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = LAB_DIR.parent
TELEMETRY_PATH = LAB_DIR / "phase_0_telemetry" / "telemetry.jsonl"
CONTRACT_PATH = LAB_DIR / "phase_0_telemetry" / "dag_contract.json"
CIRCUIT_STATE_PATH = LAB_DIR / "phase_0_telemetry" / "circuit_state.json"
CIRCUIT_COOLDOWN_S = 180


class _MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def get_os_ram_mb() -> tuple[float, float, float]:
    """Return (free_mb, total_mb, free_pct) on Windows via Win32 API."""
    if os.name == "nt":
        stat = _MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        free_mb = stat.ullAvailPhys / (1024 * 1024)
        total_mb = max(stat.ullTotalPhys / (1024 * 1024), 1.0)
        return round(free_mb, 2), round(total_mb, 2), round((free_mb / total_mb) * 100, 1)
    return 2048.0, 4096.0, 50.0


def get_process_rss_mb() -> float:
    """Best-effort current Python process RSS in MB without third-party packages."""
    if os.name == "nt":
        class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]
        counters = _PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS)
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
        handle = k32.GetCurrentProcess()
        if k32.K32GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return round(counters.WorkingSetSize / (1024 * 1024), 2)
    return 40.0


def _read_dotenv_value(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if val:
        return val
    env_path = REPO_ROOT / ".env"
    if env_path.is_file():
        for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == name:
                return v.strip().strip('"').strip("'")
    return ""


def load_freellmapi_config() -> tuple[str, str]:
    """Load FreeLLMAPI base URL and key without ever exposing the key value."""
    url = _read_dotenv_value("FREELLMAPI_URL") or "http://127.0.0.1:3001"
    url = url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    key = _read_dotenv_value("FREELLMAPI_KEY") or _read_dotenv_value("FREELLM_API_KEY")
    if not key:
        key_file = REPO_ROOT / "config" / "freellmapi-key.txt"
        if key_file.is_file():
            key = key_file.read_text(encoding="utf-8", errors="ignore").strip()
    return url, key


def load_contract() -> dict[str, Any]:
    return json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))


def estimate_preflight(prompt: str, agent: str, requested_max_out: int, contract: dict[str, Any]) -> dict[str, Any]:
    limits = contract["global_limits"]
    agent_cfg = contract["agents"].get(agent, {})
    chars_per_tok = float(limits.get("chars_per_token_est", 3.8))
    overhead_tok = int(limits.get("framing_overhead_tokens", 250))
    client_ram = float(limits.get("client_overhead_ram_mb", 120))

    est_tokens_in = math.ceil(len(prompt) / chars_per_tok) + overhead_tok
    agent_cap_out = int(agent_cfg.get("max_tokens_out", 1200))
    est_tokens_out = min(int(requested_max_out), agent_cap_out)
    payload_mb = len(prompt.encode("utf-8")) / (1024 * 1024)
    rss_mb = get_process_rss_mb()
    est_ram_mb = round(rss_mb + payload_mb + client_ram, 2)
    free_mb, total_mb, free_pct = get_os_ram_mb()

    return {
        "est_tokens_in": est_tokens_in,
        "est_tokens_out": est_tokens_out,
        "est_ram_mb": est_ram_mb,
        "process_rss_mb": rss_mb,
        "os_free_ram_mb": free_mb,
        "os_total_ram_mb": total_mb,
        "os_free_ram_pct": free_pct,
        "agent_max_tokens_in": int(agent_cfg.get("max_tokens_in", limits["preflight_max_tokens_in"])),
        "agent_max_ram_mb": float(agent_cfg.get("max_ram_mb", limits["preflight_max_ram_mb"])),
    }


def evaluate_gate(
    est: dict[str, Any],
    model: str,
    sensitivity: str,
    contract: dict[str, Any],
    human_gate_action: bool = False,
) -> tuple[str, str, str]:
    """Return (status, selected_model, reason)."""
    limits = contract["global_limits"]
    global_tok_cap = int(limits["preflight_max_tokens_in"])
    global_ram_cap = float(limits["preflight_max_ram_mb"])
    abort_floor_mb = float(limits["os_free_ram_abort_floor_mb"])

    if human_gate_action:
        return "HALT", model, "HUMAN_GATE: approval required before schema/external/delete action"
    if "openrouter" in model.lower() or "intellect-4" in model.lower():
        if sensitivity.lower() != "public":
            return "HALT", model, "SENSITIVITY_GUARD: non-public data blocked on public free route"
    if est["os_free_ram_mb"] < abort_floor_mb:
        return "HALT", model, f"RAM_ABORT_FLOOR: free_ram_mb={est['os_free_ram_mb']} < {abort_floor_mb}"
    if est["est_ram_mb"] > global_ram_cap:
        return "INTERCEPT_COMPACT", contract["light_fallback_model"], (
            f"PREFLIGHT_RAM_CAP: est_ram_mb={est['est_ram_mb']} > {global_ram_cap}"
        )
    if est["est_tokens_in"] > global_tok_cap:
        return "REROUTE_LIGHT", contract["light_fallback_model"], (
            f"PREFLIGHT_TOKEN_CAP: est_tokens_in={est['est_tokens_in']} > {global_tok_cap}"
        )
    return "PASS", model, "OK"


def _load_circuit_state() -> dict[str, float]:
    if not CIRCUIT_STATE_PATH.is_file():
        return {}
    try:
        return json.loads(CIRCUIT_STATE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _trip_circuit(model: str) -> None:
    state = _load_circuit_state()
    state[model] = time.time() + CIRCUIT_COOLDOWN_S
    CIRCUIT_STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _is_circuit_open(model: str) -> bool:
    state = _load_circuit_state()
    return float(state.get(model, 0.0)) > time.time()


def compact_via_qdrant(prompt: str, max_chars: int = 1800) -> tuple[bool, str]:
    """Read-only context compaction pulling top canonical notes from Qdrant Cloud."""
    q_url = _read_dotenv_value("QDRANT_URL").rstrip("/")
    q_key = _read_dotenv_value("QDRANT_API_KEY")
    if not q_url.startswith("https://") or not q_key:
        return False, prompt[:max_chars]
    body = json.dumps({"limit": 3, "with_payload": True, "with_vector": False}).encode("utf-8")
    req = urllib.request.Request(
        f"{q_url}/collections/hbos_directorio/points/scroll",
        data=body,
        headers={"api-key": q_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            pts = json.loads(resp.read().decode("utf-8")).get("result", {}).get("points", [])
            snippets = []
            for p in pts:
                pl = p.get("payload", {})
                title = pl.get("tipo") or pl.get("titulo") or pl.get("nombre") or str(p.get("id"))
                snippets.append(f"[{title}] {str(pl)[:220]}")
            header = "COMPACTED_VIA_QDRANT:\n" + "\n".join(snippets)
            compacted = f"{header}\n\nTASK_EXCERPT:\n{prompt[:max_chars]}"
            return True, compacted
    except Exception:
        return False, prompt[:max_chars]


def log_telemetry(row: dict[str, Any]) -> None:
    TELEMETRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = (
        "run_id", "ts", "phase", "agent", "model",
        "ram_peak_mb", "tokens_in", "tokens_out", "latency_ms", "status",
    )
    ordered = {k: row.get(k) for k in schema}
    with TELEMETRY_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(ordered, ensure_ascii=False) + "\n")


def probe_freellmapi_models(timeout_s: int = 5) -> dict[str, Any]:
    """Authenticated read-only health check against FreeLLMAPI :3001."""
    base_url, api_key = load_freellmapi_config()
    if not api_key:
        return {"ok": False, "error": "FREELLMAPI_KEY missing", "base_url": base_url, "models_count": 0}
    req = urllib.request.Request(
        f"{base_url}/models",
        headers={"Authorization": f"Bearer {api_key}"},
        method="GET",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            models = data.get("data", []) if isinstance(data, dict) else []
            return {
                "ok": True,
                "base_url": base_url,
                "models_count": len(models),
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
            }
    except urllib.error.HTTPError as exc:
        return {"ok": False, "base_url": base_url, "error": f"HTTP {exc.code}", "models_count": 0}
    except Exception as exc:
        return {"ok": False, "base_url": base_url, "error": str(exc), "models_count": 0}


def dispatch_freellmapi(
    prompt: str,
    model: str,
    max_tokens_out: int,
    timeout_s: int = 45,
    temperature: float = 0.0,
) -> tuple[bool, str, int, int, float]:
    """Send chat completion through FreeLLMAPI (:3001). Returns (ok, text, tok_in, tok_out, latency_ms)."""
    base_url, api_key = load_freellmapi_config()
    if not api_key:
        return False, "FREELLMAPI_KEY missing", 0, 0, 0.0
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens_out,
        "temperature": temperature,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            latency_ms = round((time.perf_counter() - t0) * 1000, 1)
            text = payload["choices"][0]["message"]["content"]
            usage = payload.get("usage", {})
            tok_in = int(usage.get("prompt_tokens", 0))
            tok_out = int(usage.get("completion_tokens", 0))
            return True, text, tok_in, tok_out, latency_ms
    except Exception as exc:
        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        return False, f"ERR: {exc}", 0, 0, latency_ms


def run_guarded_call(
    phase: str,
    agent: str,
    prompt: str,
    model: str | None = None,
    requested_max_out: int = 500,
    sensitivity: str = "public",
    dry_run: bool = False,
    run_id: str | None = None,
    timeout_s: int | None = None,
    fallback_model: str | None = None,
    temperature: float | None = None,
) -> dict[str, Any]:
    contract = load_contract()
    selected_model = model or contract["default_model"]
    eff_timeout = int(timeout_s if timeout_s is not None else contract.get("default_timeout_s", 8))
    eff_fallback = fallback_model if fallback_model is not None else contract.get("fallback_model")
    eff_temp = float(temperature if temperature is not None else contract.get("default_temperature", 0.0))
    rid = run_id or uuid.uuid4().hex[:12]
    ts = datetime.now(timezone.utc).isoformat()
    est = estimate_preflight(prompt, agent, requested_max_out, contract)
    status, target_model, reason = evaluate_gate(est, selected_model, sensitivity, contract)

    tok_in = est["est_tokens_in"]
    tok_out = 0
    latency_ms = 0.0
    output_text = ""

    if status == "REROUTE_LIGHT":
        compacted_ok, compacted_prompt = compact_via_qdrant(prompt)
        est_after = estimate_preflight(compacted_prompt, agent, requested_max_out, contract)
        if compacted_ok and est_after["est_tokens_in"] <= contract["global_limits"]["preflight_max_tokens_in"]:
            prompt = compacted_prompt
            est = est_after
            reason = f"COMPACTED_VIA_QDRANT:{est['est_tokens_in']}_tok"
            if not dry_run:
                status = "PASS"
            else:
                status = "INTERCEPT_COMPACT"

    if status == "PASS" and not dry_run:
        if _is_circuit_open(target_model) and eff_fallback and eff_fallback != target_model:
            target_model = eff_fallback
            reason = f"CIRCUIT_OPEN_REROUTE:{eff_fallback}"
        ok, output_text, real_in, real_out, latency_ms = dispatch_freellmapi(
            prompt=prompt,
            model=target_model,
            max_tokens_out=est["est_tokens_out"],
            timeout_s=eff_timeout,
            temperature=eff_temp,
        )
        tok_in = real_in or est["est_tokens_in"]
        tok_out = real_out
        if not ok and ("429" in output_text or "timed out" in output_text.lower()):
            _trip_circuit(target_model)
        if not ok and eff_fallback and eff_fallback != target_model:
            first_lat = latency_ms
            ok2, text2, in2, out2, lat2 = dispatch_freellmapi(
                prompt=prompt,
                model=eff_fallback,
                max_tokens_out=est["est_tokens_out"],
                timeout_s=eff_timeout,
                temperature=eff_temp,
            )
            target_model = eff_fallback
            ok = ok2
            output_text = text2
            tok_in = in2 or tok_in
            tok_out = out2
            latency_ms = round(first_lat + lat2, 1)
            reason = f"FALLBACK:{eff_fallback}" if ok else f"FALLBACK_ERR:{text2[:160]}"
        status = "OK" if ok else "ERR"
        if not ok and not reason.startswith("FALLBACK_ERR"):
            reason = output_text[:200]
    elif status == "PASS" and dry_run:
        status = "PASS"
        reason = "DRY_RUN_OK"

    ram_peak_mb = max(est["process_rss_mb"], get_process_rss_mb())
    log_telemetry({
        "run_id": rid,
        "ts": ts,
        "phase": phase,
        "agent": agent,
        "model": target_model,
        "ram_peak_mb": ram_peak_mb,
        "tokens_in": tok_in,
        "tokens_out": tok_out,
        "latency_ms": latency_ms,
        "status": status,
    })
    gc.collect()
    return {
        "run_id": rid,
        "status": status,
        "reason": reason,
        "model": target_model,
        "text": output_text,
        "est": est,
        "tokens_in": tok_in,
        "tokens_out": tok_out,
        "latency_ms": latency_ms,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="HBOS Lab Phase 0 Gatekeeper")
    parser.add_argument("--probe", action="store_true", help="Probe FreeLLMAPI :3001 health + OS RAM")
    parser.add_argument("--dry-run", action="store_true", help="Run pre-flight check without LLM call")
    parser.add_argument("--phase", default="phase_0_telemetry")
    parser.add_argument("--agent", default="gatekeeper")
    parser.add_argument("--model", default=None)
    parser.add_argument("--sensitivity", default="public")
    parser.add_argument("--prompt", default="Return strictly the JSON object: {\"ok\": true}")
    parser.add_argument("--max-out", type=int, default=200)
    args = parser.parse_args()

    if args.probe:
        free_mb, total_mb, free_pct = get_os_ram_mb()
        probe = probe_freellmapi_models()
        result = {
            "os_free_ram_mb": free_mb,
            "os_total_ram_mb": total_mb,
            "os_free_ram_pct": free_pct,
            "sequential_only": free_pct < 35.0,
            "freellmapi": probe,
        }
        print(json.dumps(result, indent=2))
        return 0 if probe.get("ok") else 1

    res = run_guarded_call(
        phase=args.phase,
        agent=args.agent,
        prompt=args.prompt,
        model=args.model,
        requested_max_out=args.max_out,
        sensitivity=args.sensitivity,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["status"] in ("PASS", "OK") else 2


if __name__ == "__main__":
    sys.exit(main())
