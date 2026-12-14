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
