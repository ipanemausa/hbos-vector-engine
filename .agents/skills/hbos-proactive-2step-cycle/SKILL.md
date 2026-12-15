---
name: hbos-proactive-2step-cycle
description: Execute the $0 HBOS 2-step proactive cycle (Draft/Validate -> Human Approval -> Vault/Registry/Skill Distillation) synced across PC, Phone/Cloud, Google Drive, and Qdrant 768d.
---

# HBOS Proactive 2-Step Cycle Skill

Use this skill whenever launching or resuming a proactive/creative HBOS deliverable across `DESKTOP-BUSONST`, Google Drive (`gdrive` MCP / `rclone` / `G:\My Drive`), and mobile/cloud Antigravity sessions.

## Non-Negotiable Guardrails
- **Cost & Stack:** Strictly `$0` operational cost. NEVER install or start `Docker`, `n8n`, `n8n-io/nod`, or `nousresearch/hermes-agent`.
- **Safety & Privacy:** Enforce `R30=0` (`Test-R30SecretPattern`), `PII=0` (never write document digits or credentials), and `auto_publish=false` (`Human-in-the-Loop` approval required before any external publishing, email send, or Vault promotion).
- **Brand & Isolation:** For Guía Hoy deliverables, use Guillermo's approved avatar with glasses intact and NEVER use retired pose `05_saludo_cierre`. Keep Marito and OpenClaw assets strictly isolated.
- **Canonical Reference:** Read [CREATIVE-NODE-AGENT.md](file:///G:/My%20Drive/HBOS_Qdrant_Engine/00_CORE_BIBLIAS/CREATIVE-NODE-AGENT.md) and [HBOS-PROACTIVE-AGENTS-MASTER-PROMPT-v1.md](file:///G:/My%20Drive/HBOS_Qdrant_Engine/00_CORE_BIBLIAS/HBOS-PROACTIVE-AGENTS-MASTER-PROMPT-v1.md).

## Phase 0 — Pre-Flight Debug & RAM Weighing
Run before creating or editing deliverables:
```powershell
& 'C:\Users\ipane\hbos-deploy\sistema-pc\hbos-proactive-cycle.ps1' -Mode PhaseZero
```
Verify free RAM (`FreeGB >= 0.75`), `127.0.0.1:3001/health` (`200`), `rclone listremotes` (`gdrive:`, `hbos_qdrant_engine:`, `hbos_creative:`), and clean Drive workspace.

## Step 1 — Initialize & Validate Draft (Zero-Risk Stage)
1. Initialize the standard 2-step cycle folder in Drive (`02_PIPELINE_WORKFORCE\<YYYY-MM-DD>_<slug>`):
```powershell
& 'C:\Users\ipane\hbos-deploy\sistema-pc\hbos-proactive-cycle.ps1' -Mode InitCycle -Slug '<slug>' -Topic '<topic>'
```
2. Place inputs in `01_insumos/` and draft script/EDL/preview artifacts in `02_borrador_validacion/`.
3. Run deterministic validation (`R30=0`, JSON manifest check, `auto_publish=false`, zero `05_saludo_cierre`):
```powershell
& 'C:\Users\ipane\hbos-deploy\sistema-pc\hbos-proactive-cycle.ps1' -Mode ValidateDraft -CycleDir 'G:\My Drive\HBOS_Qdrant_Engine\02_PIPELINE_WORKFORCE\<YYYY-MM-DD>_<slug>'
```
4. **STOP at Human Gate:** Present the draft checklist (`BORRADOR-CHECKLIST.md`) to Guillermo (PC or Phone) and wait for explicit approval. Calling `FinalizeAndDistill` without `-ApprovedByGuillermo` fails closed (`HALT_AWAITING_GUILLERMO_APPROVAL`, exit code `2`).

## Step 2 — Finalize, Archive to Vault, Sync Qdrant & Distill Skill (Approved Only)
1. After Guillermo explicitly approves, run:
```powershell
& 'C:\Users\ipane\hbos-deploy\sistema-pc\hbos-proactive-cycle.ps1' -Mode FinalizeAndDistill -CycleDir 'G:\My Drive\HBOS_Qdrant_Engine\02_PIPELINE_WORKFORCE\<YYYY-MM-DD>_<slug>' -ApprovedByGuillermo
```
2. This deterministically:
   - Archives final assets to `G:\My Drive\HBOS_Qdrant_Engine\03_MEDIA_VAULT_FINAL\<cycle>\` with `SHA256-MANIFEST.txt`.
   - Logs completion to `G:\My Drive\SISTEMA-PC\MEMORY.md` and stages `G:\My Drive\SISTEMA-PC\REGISTRO\<cycle>.json` (`matrix_ingestion: "READY"` for `casos_uso_hbos`).
   - Generates `03_paquete_publicacion\SKILL-DISTILLATION-DRAFT.md` so validated improvements become reusable skills.
3. Finish by running `creative-node-preflight.ps1 -Mode SyncState`, `sync-tablero-universal.ps1` (preserving `<!-- ARCHER_BLOCK_START -->...<!-- ARCHER_BLOCK_END -->`), and `hbos-gate.ps1 -Fase POST`.

## Multi-Agent / Multi-Model Workflow (`run_workflow`)
- **Executable Script:** `scripts/workflows/hbos_multiagent_video_workflow.py` (mirrored in `G:\My Drive\HBOS_Qdrant_Engine\02_PIPELINE_WORKFORCE\_WORKFLOWS\hbos_multiagent_video_workflow.py`).
- **Dual Brand Profiles (Strict Isolation):** `brand_profile = "guiahoy" | "marito_protocolo_hoyos"`, `aspect_ratio = "16:9" | "9:16"`, `mode = "preflight_audit" | "phase1_blueprint" | "full_production"`.
- **Mandatory Visual Engine (2026-12-15 Permanent Rule):** `full_motion_3d_threejs_hyperframes` — build true 3D WebGL (`Three.js` + `HyperFrames` `hf-seek`) scenes with animated geometry & 3D camera flight, NEVER static 2D plate slideshows.
- **5-Node Sequential Multi-Model Topology (`HBOS_MULTIAGENT_TOPOLOGY_01` + `dag-ram-guard`):**
  1. `node_0_preflight` (`flash_lite`) — PhaseZero RAM (`>= 0.75 GB`), gateway `:3001`, source & isolation gate.
  2. `node_1_creative_director` (`pro`) — Beat-grid script, verbatim narration lock & `shot-director` timeline JSON.
  3. `node_2_art_director_3d` (`flash`) — Brand asset & official `.gov`/`.mil`/Vault provenance + Nano Banana / Three.js layer audit.
  4. `node_3_hyperframes_audio` (`flash`) — `HyperFrames` (`--low-memory-mode`) + `Three.js` + `-14 LUFS` audio + Playwright `webapp-testing` spec.
  5. `node_4_qa_verifier` (`flash_lite`) — Deterministic `@verifier` audit (`R30=0`, `PII=0`, `auto_publish=false`, zero cross-brand leaks) -> writes `02_borrador_validacion\WORKFLOW-HANDOFF-LEDGER.json`.
