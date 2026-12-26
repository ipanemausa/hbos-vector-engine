# HBOS Deep Pipeline Audit — Root Causes & Canonical Fix Plan (`2026-12-26`)

- **Host:** `DESKTOP-BUSONST` (`user=ipane`)
- **Secret Handling:** ZERO secret values printed or stored — lengths and URL schemes only.

## 1. The 5 Proven Structural Errors

| # | Root Cause | Hard Evidence (`2026-12-26`) | Impact |
|---|---|---|---|
| **1** | **Split-brain `QDRANT_URL` / `QDRANT_API_KEY`** | `.env` & `OS_USER` hold `QDRANT_URL=LOCALHOST:6333` (`PORT_6333_LISTENING=False`), while `.env` has `QDRANT_API_KEY=EMPTY (len=0)`. Real `HTTPS` URL (`len=75`) lives in `.env.local`/`.env.vercel`; real API key (`len=176`) lives in `OS_USER`. | Any script reading only `.env` or `OS_USER` fails to reach Qdrant Cloud. |
| **2** | **`56` active scripts hardcode `6333`** | `core/erp/rea_erp_engine.py`, `scripts/dag_768d/config.py`, `scripts/hbos_qdrant_archiver.py`, `scripts/hbos_master_e2e_pipeline.py`, etc. (`PORT_6333_LISTENING=False`). | Scripts silently fail or hit a dead port instead of the `49` live Cloud collections. |
| **3** | **Split-brain `OPENROUTER_API_KEY` + `13` duplicated keys** | `.env.local` holds a broken `11`-char placeholder (`HTTP 401`) shadowing the valid `73`-char key in `.env.vercel`; `13` keys duplicated across `.env*`. | Intermittent `401` errors and "key missing" false alarms. |
| **4** | **Dimension drift (`384d` vs `768d`) + `12` empty collections** | Live Qdrant Cloud has **`49` collections**: **`46` are `384d`** (incl. `hbos_directorio`, `registro_ecosistema=295`, `hbos_canon=85`), **`3` are `768d`** (`registro_ecosistema_r768=53`, `canon_video_hbos_r768=13`, `hbos_voz_768=1`), and **`12` have `0` points**. | Hardcoded `768d` writes fail with `HTTP 400` on `384d` collections. |
| **5** | **Uncrossed count sources (PC + Cloud)** | Live `:3001/v1/models` = **`287`**, PS1 banner = **`316`**, `freellmapi-inventory.json` (`op=315`) = `281` / `364`, Archer/Muse = **`304`** (not exported as IDs to Drive). | Contradictory reports across Antigravity, terminal, and Muse/Archer. |

## 2. Canonical Target Architecture (No Docker)

- **Local PC (`DESKTOP-BUSONST`):** Lightweight command console only — `FreeLLMAPI (:3001, LISTENING=True)`, `hbos_lab` (`~27 MB`), `Tailscale` (`PC ↔ iPhone`).
- **Cloud:** **Qdrant Cloud** (`HTTPS`, `49` live collections — single source of truth for memory/state, zero secrets), **Google Drive** (`HBOS_LAB_SYNC`), **GitHub** (`origin/main`), **Muse/Archer** (async via Drive).
- **Secrets:** **ONE single `.env`** + matching `OS_USER` vars (zero secrets in Git, Drive, Qdrant, `.md`, or `.ps1`).

## 3. Approved Fix Sequence (Human Gate)

1. **Back up** `.env`, `.env.local`, `.env.vercel` outside Git.
2. **Unify `.env` + `OS_USER`**: set `QDRANT_URL` → real Cloud `HTTPS` (`75` chars), `QDRANT_API_KEY` → real key (`176` chars), `OPENROUTER_API_KEY` → valid key (`73` chars), keep `FREELLMAPI_URL` (`:3001`) + `FREELLMAPI_KEY` (`59` chars).
3. **Eliminate `6333` hardcodes** starting with the top 3 shared modules (`scripts/dag_768d/config.py`, `scripts/hbos_qdrant_archiver.py`, `core/erp/rea_erp_engine.py`).
4. **Update PS1 startup banner** to query/print live truth instead of hardcoded `Modelos: 316`.
5. **Re-verify:** 1 single check proving `FreeLLMAPI :3001` (`OK`), `Qdrant Cloud` (`49` collections `OK`), `Drive` (`OK`), `Git` (`0` dirty).
