"""HBOS Multi-Agent / Multi-Model Video Production Workflow.

Aligns HBOS_MULTIAGENT_TOPOLOGY_01, HBOS_CLOUD_FIRST_SWARM_01, and dag-ram-guard
into a single executable Antigravity `run_workflow` DAG (`$0`, `0 Docker`, `R30=0`)
with strict brand isolation (`guiahoy` vs `marito_protocolo_hoyos`).
"""

import datetime
import json
import pathlib

HANDOFF_SCHEMA = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "phase": {"type": "string"},
        "model_tier": {"type": "string"},
        "status": {"type": "string", "enum": ["PASS", "FAIL", "BLOCKED"]},
        "cause": {"type": ["string", "null"]},
        "fallback_used": {"type": "string"},
        "summary": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "agent_id",
        "phase",
        "model_tier",
        "status",
        "cause",
        "fallback_used",
        "summary",
        "artifacts",
    ],
}

cycle_dir = args.get(
    "cycle_dir",
    r"G:\My Drive\HBOS_Qdrant_Engine\02_PIPELINE_WORKFORCE\2026-12-15_frontera-tecnologica-2-6-01",
)
mode = args.get("mode", "preflight_audit")
brand_profile = args.get("brand_profile", "guiahoy")
aspect_ratio = args.get("aspect_ratio", "16:9")
target_duration_sec = int(args.get("target_duration_sec", 90))
source_path = args.get("source_path", "") or args.get("pdf_path", "")
worker_type = "research" if mode == "preflight_audit" else "self"
resolution = "1080x1920" if aspect_ratio == "9:16" else "1920x1080"

isolation_rule = (
    "STRICT ISOLATION (MARITO — PROTOCOLO HOYOS): ZERO Guía Hoy / Guillermo Hoyos / "
    "Sello Guía Hoy / Diamantino assets or references allowed inside deliverables. "
    "Credits: MARITO — PROTOCOLO HOYOS | Carlos M. Hoyos R. | Óscar González."
    if brand_profile == "marito_protocolo_hoyos"
    else "STRICT GUÍA HOY BRAND LOCK: Sello Guía Hoy + Guillermo official avatar (glasses intact) + clean diamantino_01.png; zero Marito assets."
)

ledger_entries = []


async def dispatch_node(phase_name, agent_id, model_tier, type_name, role, prompt):
    """Execute one DAG node, record its handoff manifest, and fail fast if != PASS."""
    phase(phase_name)
    node_agent = agent(
        prompt=prompt,
        schema=HANDOFF_SCHEMA,
        role=role,
        type_name=type_name,
        workspace="inherit",
        model=model_tier,
    )
    res = await node_agent
    entry = {
        "agent_id": agent_id,
        "phase": phase_name,
        "role": role,
        "type_name": type_name,
        "model_tier": model_tier,
        "conversation_id": node_agent.conversation_id,
        "result": res,
    }
    ledger_entries.append(entry)
    log(
        f"[{agent_id}] model={model_tier} cid={node_agent.conversation_id} "
        f"status={res['status']} :: {res['summary']}"
    )
    if res["status"] != "PASS":
        raise RuntimeError(
            f"DAG halted at {agent_id}: status={res['status']} cause={res.get('cause')}"
        )
    return entry


# Node 0: Phase 0 Pre-Flight & Isolation Guard (Carbon verifier tier -> flash_lite)
await dispatch_node(
    "Phase 0 — Pre-Flight & Isolation Guard",
    "node_0_preflight",
    "flash_lite",
    "self",
    "Phase 0 Pre-Flight Guard",
    f"""Execute Phase 0 preflight checks for HBOS mode='{mode}', brand_profile='{brand_profile}', aspect='{aspect_ratio}' ({resolution}):
1. Run via run_command: `& 'C:\\Users\\ipane\\hbos-deploy\\sistema-pc\\hbos-proactive-cycle.ps1' -Mode PhaseZero`
2. Verify `cycle_dir` exists (`{cycle_dir}`) and, if `source_path` is provided (`{source_path or 'NONE'}`), confirm it exists and inspect exact ES/EN narration word counts (180 words ES + 180 words EN if MARITO 2.6-01) via `py -3.13`.
3. {isolation_rule}
4. Return strict JSON (`agent_id="node_0_preflight"`, `phase="FASE_0"`, `model_tier="flash_lite"`, `status="PASS"` if PHASE_ZERO_PASS and paths exist else `"FAIL"`, `cause=null`, `fallback_used="none"`, concise `summary`, verified `artifacts`).""",
)

# Phases 1–3: Sequential pipeline() respecting < 35% RAM guardrail on 12 GB host
middle_nodes = [
    {
        "phase_name": "Phase 1 — Creative Director & Shot Director",
        "agent_id": "node_1_creative_director",
        "model_tier": "pro",
        "role": "Creative Director (Neon/Pro)",
        "prompt": f"""Act as HBOS Creative & Shot Director for mode='{mode}', brand_profile='{brand_profile}', aspect_ratio='{aspect_ratio}' ({resolution}), target_duration_sec={target_duration_sec}s.
{isolation_rule}
1. Read `C:\\Users\\ipane\\hbos-deploy\\hbos-vector-engine\\.agents\\skills\\shot-director\\SKILL.md` (lines 1-50), `G:\\My Drive\\HBOS_Qdrant_Engine\\02_PIPELINE_WORKFORCE\\2026-12-15_frontera-tecnologica-2-6-01\\02_borrador_validacion\\REA-ALEJAVI-whXvNH1cXv4.md`, and source `{source_path or 'NONE'}`.
2. If mode=='phase1_blueprint' and brand_profile=='marito_protocolo_hoyos':
   - Use ONLY the verbatim locked ES/EN narrations (10 segments x 18 words = 180 ES + 180 EN, segment 10 ending on 'interpretar cómo' / 'interpret how' for 10->01 circular loop) from `{source_path}` with ZERO creative reinterpretation.
   - Write `{cycle_dir}\\02_borrador_validacion\\MARITO-2.6-01-DAG-MAESTRO-9X16.md` (10 segments x 10s = 100s loop + separate 10s credits for 110s edition + 10s 3D moving poster, 6-layer shot-director camera moves, frame continuity 01->02->...->10->01, zero combat/explosions/tactical diagrams, illustrative recreation disclosure).
   - Write `{cycle_dir}\\02_borrador_validacion\\marito_2_6_01_timeline.json` containing structured JSON for all 10 segments (`id`, `start_s`, `end_s`, `narration_es`, `narration_en`, `visual_directive`, `camera_move`, `end_frame_hook`), plus `poster_10s` and `credits_10s`.
3. Return strict JSON (`agent_id="node_1_creative_director"`, `phase="FASE_1"`, `model_tier="pro"`, `status="PASS"`, `cause=null`, `fallback_used="none"`, concise `summary`, verified `artifacts`).""",
    },
    {
        "phase_name": "Phase 2 — 3D Art, Provenance & References",
        "agent_id": "node_2_art_director_3d",
        "model_tier": "flash",
        "role": "3D Art & Provenance Director",
        "prompt": f"""Act as HBOS 3D Art & Provenance Director for mode='{mode}', brand_profile='{brand_profile}', aspect='{aspect_ratio}'.
{isolation_rule}
1. Read `C:\\Users\\ipane\\hbos-deploy\\hbos-vector-engine\\.agents\\skills\\threejs-skills\\SKILL.md`, `C:\\Users\\ipane\\.agents\\skills\\nano-banana-assets\\SKILL.md`, and `{source_path or 'NONE'}`.
2. If mode=='phase1_blueprint' and brand_profile=='marito_protocolo_hoyos':
   - Audit all 4 verified official URLs in `{source_path}` (Army MV-75, Navy Columbia, SDA Tranche 1, DARPA QBI) and record the explicit PDF provenance gate (B-21 Raider, MV-75, Columbia, SDA satellites, DARPA cryostat verified public references + approved opening frame needed before Phase 2 visual render, OR explicit 'Recreación ilustrativa' Three.js/Nano Banana 3 mode if Guillermo approves illustrative 3D).
   - Write `{cycle_dir}\\02_borrador_validacion\\MARITO-2.6-01-REFERENCIAS-Y-ARTE-3D.md` mapping all 10 segments + 10s poster + 10s Colombian-flag credits strictly for MARITO — PROTOCOLO HOYOS with ZERO Guía Hoy assets.
3. Return strict JSON (`agent_id="node_2_art_director_3d"`, `phase="FASE_2"`, `model_tier="flash"`, `status="PASS"`, `cause=null`, `fallback_used="none"`, concise `summary`, verified `artifacts`).""",
    },
    {
        "phase_name": "Phase 3 — HyperFrames, Three.js & Audio",
        "agent_id": "node_3_hyperframes_audio",
        "model_tier": "flash",
        "role": "HyperFrames & Audio Engineer",
        "prompt": f"""Act as HBOS HyperFrames + Three.js + Audio Engineer for mode='{mode}', brand_profile='{brand_profile}', aspect='{aspect_ratio}' ({resolution}), target_duration_sec={target_duration_sec}s.
{isolation_rule}
1. Read `C:\\Users\\ipane\\hbos-deploy\\hbos-vector-engine\\.agents\\skills\\hyperframes\\SKILL.md` (lines 1-60) and `C:\\Users\\ipane\\.agents\\skills\\dag-ram-guard\\SKILL.md`.
2. If mode=='phase1_blueprint' and brand_profile=='marito_protocolo_hoyos':
   - Write `{cycle_dir}\\02_borrador_validacion\\MARITO-2.6-01-HYPERFRAMES-AUDIO-SPEC.md` specifying the exact `1080x1920` `9:16` `30fps` `--low-memory-mode` HyperFrames + Three.js pipeline: silent visual clips per segment for continuous separate `100s` baritone narration (`ES`/`EN`, 10s segment markers, `-14 LUFS`), separate `100s` original circular orchestral/ambient score (no vocals), Playwright `webapp-testing` frame QA, `Invoke-LayerPurge` between segments, and two final builds (`100s` seamless loop without credits + `110s` edition with 10s credits + `10s` 3D poster).
3. Return strict JSON (`agent_id="node_3_hyperframes_audio"`, `phase="FASE_3"`, `model_tier="flash"`, `status="PASS"`, `cause=null`, `fallback_used="none"`, concise `summary`, verified `artifacts`).""",
    },
]

await pipeline(
    middle_nodes,
    lambda s: dispatch_node(
        s["phase_name"],
        s["agent_id"],
        s["model_tier"],
        worker_type,
        s["role"],
        s["prompt"],
    ),
)

# Node 4: Independent QA, Isolation & Security Verifier (Carbon @verifier tier -> flash_lite)
await dispatch_node(
    "Phase 4 — Independent QA & Isolation Verifier",
    "node_4_qa_verifier",
    "flash_lite",
    "self",
    "Independent QA Verifier (@verifier)",
    f"""Execute final deterministic QA & isolation audit on `{cycle_dir}` for brand_profile='{brand_profile}':
1. Run a single PowerShell / Python check verifying all files in `{cycle_dir}\\02_borrador_validacion\\`:
   - Zero R30 secrets (`Test-R30SecretPattern` from `C:\\Users\\ipane\\hbos-deploy\\sistema-pc\\hbos-core-lib.ps1`) and zero PII.
   - `CICLO-MANIFEST.json` has `auto_publish == false`, `cost_usd == 0`, `docker_allowed == false`.
   - If brand_profile=='marito_protocolo_hoyos': verify ZERO forbidden cross-brand leaks (`guiahoy`, `Guía Hoy`, `Diamantino`, `05_saludo_cierre`) inside `02_borrador_validacion\\MARITO-*` and `marito_2_6_01_timeline.json`, and verify `marito_2_6_01_timeline.json` parses cleanly with 10 segments and exact 180 ES + 180 EN narration words (whitespace count).
2. Return strict JSON (`agent_id="node_4_qa_verifier"`, `phase="FASE_4"`, `model_tier="flash_lite"`, `status="PASS"` if all checks pass else `"FAIL"`, `cause=null`, `fallback_used="none"`, concise `summary`, verified `artifacts`).""",
)

# Persist deterministic handoff ledger cleanly to cycle_dir
ledger_path = (
    pathlib.Path(cycle_dir) / "02_borrador_validacion" / "WORKFLOW-HANDOFF-LEDGER.json"
)
ledger_payload = {
    "schema_version": "1.0.0",
    "topology": "HBOS_MULTIAGENT_TOPOLOGY_01 + HBOS_CLOUD_FIRST_SWARM_01",
    "brand_profile": brand_profile,
    "aspect_ratio": aspect_ratio,
    "resolution": resolution,
    "conversation_id": CONVERSATION_ID,
    "step_index": STEP_INDEX,
    "mode": mode,
    "target_duration_sec": target_duration_sec,
    "executed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "nodes_executed": len(ledger_entries),
    "all_pass": all(n["result"]["status"] == "PASS" for n in ledger_entries),
    "nodes": ledger_entries,
}
ledger_path.write_text(
    json.dumps(ledger_payload, indent=2, ensure_ascii=False), encoding="utf-8"
)
log(f"LEDGER_WRITTEN={ledger_path} | nodes={len(ledger_entries)} | all_pass={ledger_payload['all_pass']}")
print(json.dumps({"ledger_path": str(ledger_path), "nodes_executed": len(ledger_entries), "all_pass": ledger_payload["all_pass"]}))
