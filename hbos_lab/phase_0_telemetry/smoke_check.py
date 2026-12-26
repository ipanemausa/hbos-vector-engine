#!/usr/bin/env python3
"""HBOS Lab Smoke Check — 3-second automated anti-drift guard (ZERO secrets printed)."""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = LAB_DIR.parent
DRIVE_SYNC_DIR = Path(r"G:\My Drive\SISTEMA-PC\RESULTADOS\HBOS_LAB_SYNC")


def read_dotenv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for raw in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def main() -> int:
    env = read_dotenv(REPO_ROOT / ".env")
    q_url = env.get("QDRANT_URL", "").rstrip("/")
    q_key = env.get("QDRANT_API_KEY", "")
    fl_url = env.get("FREELLMAPI_URL", "http://127.0.0.1:3001").rstrip("/")
    fl_key = env.get("FREELLMAPI_KEY", "")
    or_key = env.get("OPENROUTER_API_KEY", "")

    checks: dict[str, dict] = {}
    ok_all = True

    # 1. Key presence / format checks (lengths only, never values)
    checks["env_canonical"] = {
        "ok": q_url.startswith("https://") and len(q_key) >= 40 and len(fl_key) >= 20 and len(or_key) >= 40,
        "qdrant_https": q_url.startswith("https://"),
        "qdrant_key_len": len(q_key),
        "freellmapi_key_len": len(fl_key),
        "openrouter_key_len": len(or_key),
    }
    ok_all &= checks["env_canonical"]["ok"]

    # 2. FreeLLMAPI (:3001) live check
    try:
        base = fl_url if fl_url.endswith("/v1") else f"{fl_url}/v1"
        req = urllib.request.Request(f"{base}/models", headers={"Authorization": f"Bearer {fl_key}"})
        with urllib.request.urlopen(req, timeout=5) as r:
            models = json.loads(r.read().decode("utf-8")).get("data", [])
            checks["freellmapi_3001"] = {"ok": r.status == 200 and len(models) > 0, "models_count": len(models)}
    except Exception as exc:
        checks["freellmapi_3001"] = {"ok": False, "error": str(exc)[:120]}
    ok_all &= checks["freellmapi_3001"]["ok"]

    # 3. Qdrant Cloud live check (collections count)
    try:
        req = urllib.request.Request(f"{q_url}/collections", headers={"api-key": q_key})
        with urllib.request.urlopen(req, timeout=8) as r:
            cols = json.loads(r.read().decode("utf-8")).get("result", {}).get("collections", [])
            checks["qdrant_cloud"] = {"ok": r.status == 200 and len(cols) > 0, "collections_count": len(cols)}
    except Exception as exc:
        checks["qdrant_cloud"] = {"ok": False, "error": str(exc)[:120]}
    ok_all &= checks["qdrant_cloud"]["ok"]

    # 4. Google Drive mirror accessible
    checks["drive_sync"] = {"ok": DRIVE_SYNC_DIR.is_dir(), "target": str(DRIVE_SYNC_DIR)}
    ok_all &= checks["drive_sync"]["ok"]

    print(json.dumps({"ok": ok_all, "checks": checks}, indent=2, ensure_ascii=False))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
