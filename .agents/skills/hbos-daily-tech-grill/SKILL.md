---
name: hbos-daily-tech-grill
description: Daily Technology & Applied AI cinema video interview (/grill-me) and V3 full-motion execution standard ($0 arbitrage, transparent outline-only neon boxes, hollow neon text, Qdrant dedup, -14.0 LUFS, HITL gate).
---

# HBOS Daily Tech & Applied AI Cinema (`hbos-daily-tech-grill`)

Daily standardized video production workflow for **Antigravity IDE (`2.10+`)** and **Antigravity App (`2.41.1+`)**, built on [video-engine-policy.json](file:///C:/Users/ipane/hbos-deploy/sistema-pc/video-engine-policy.json) (`v2.0.0`) and `hbos-video-arbitrage-0cost`.

## 1. Trigger (`/grill-me` Daily Command)
```text
/grill-me inicia el ciclo diario HBOS con la skill hbos-daily-tech-grill (pilar del día, fuentes verificadas, estética neón transparente y compuerta Fase 1).
```

## 2. Five Daily Editorial Pillars (AI & Technology Only)
1. **Pillar 1 (Lunes) — IA en Seguridad y Defensa / Tecnología Militar:** DARPA, DoD/DVIDS `.mil`, RAND, CSIS, research labs.
2. **Pillar 2 (Martes) — IA en Medicina y Biotecnología:** **Google DeepMind** (AlphaFold, Med-Gemini), Google Research, NIH, Nature Medicine, FDA.
3. **Pillar 3 (Miércoles) — IA en Ciencia, Energía y Espacio:** NASA, ESA, CERN, Google Research, Nature, Science, YouTube técnico.
4. **Pillar 4 (Jueves) — IA en Ciberseguridad y Criptografía:** CISA, NIST, MITRE, OWASP, Google Threat Intelligence.
5. **Pillar 5 (Viernes–Domingo) — IA Aplicada, Agentes y Robótica:** Google DeepMind, arXiv, MIT, Stanford HAI, YouTube técnico.

## 3. Mandatory 8-Question `/grill-me` Interview (Spanish to User)
Before spending credits or generating media, run `Q1–Q8` (Phase 0 RAM & Qdrant `768d` dedup already verified):
- **Q1 (Tema y fuentes del día):** Presentar `3` candidatos frescos del pilar del día con fuentes verificadas y enlace/referencia; elegir uno.
- **Q2 (Formato y duración):** `Reels 9:16 < 90 s` estándar V3 (`3.0 s` carátula animada + `10` planos full-motion + `6.8 s` créditos cine + WhatsApp `< 15 MB`) o `YouTube 16:9` (`8–10 min`).
- **Q3 (Idioma y voz):** `ES`, `EN` o `ES + EN` (frase final completa, pausa vocal `0.85–1.05 s` antes de créditos, `-14.0 LUFS`).
- **Q4 (Aislamiento de marca):** Confirmar identidad `Guía Hoy` (100 % aislada de `AYUDA_INDEPENDIENTE_MARITO` o proyectos externos).
- **Q5 (Ángulo y tono):** Divulgación ejecutiva, análisis técnico profundo, alerta estratégica o caso verificable.
- **Q6 (Estética visual neón transparente):** Confirmar 100 % video en movimiento real (`Veo 3.1 Lite` / arbitraje `$0`), cajas compactas 100 % transparentes solo contorno neón y letras huecas/perfiladas traslúcidas.
- **Q7 (Rigor documental):** Distinguir claramente investigación/demostración de despliegue operativo real.
- **Q8 (Compuerta HITL):** `auto_publish=false`; aprobar Plan de Fase 1 (guion `10` segmentos + `12` planos) antes de ejecutar Fase 2.

## 4. Locked Hollow-Neon & Outline-Only CSS Standard (Playwright RGBA Overlays)
Every HUD box and caption must keep background footage unobstructed:
```css
.neon-box {
  display: inline-block;
  width: fit-content;
  background: transparent;
  border: 1.5px solid rgba(0, 229, 255, 0.85);
  box-shadow: 0 0 12px rgba(0, 229, 255, 0.45), inset 0 0 8px rgba(0, 229, 255, 0.15);
  border-radius: 14px;
  padding: 10px 18px;
}
.hollow-neon-text {
  color: rgba(255, 255, 255, 0.10);
  -webkit-text-stroke: 2px #00e5ff;
  text-shadow: 0 0 14px rgba(0, 229, 255, 0.90);
}
.hollow-neon-gold {
  color: rgba(255, 215, 64, 0.12);
  -webkit-text-stroke: 1.8px #ffd740;
  text-shadow: 0 0 12px rgba(255, 215, 64, 0.85);
}
```

## 5. Factorized Master Execution Prompt (Emergent Force | Musk 5-Step + Karpathy Eval)
```markdown
# HBOS DAILY TECH & AI CINEMA PIPELINE (V3 STANDARD — FACTORIZED ENGLISH)
- ROLE: Autonomous HBOS Video Orchestrator (Emergent Resultant Force | Musk 5-Step + Karpathy Eval Loop).
- CONSTRAINTS: cost=$0 | docker=0 | ram_floor=0.75GB | auto_publish=false | R30=0 | PII=0 | brand_isolation=STRICT.

## DAG (PHASE 0 -> CLOSEOUT)
- [N0_DEBUG_RAM]: Run Assert-RamFloor >= 0.75GB; query Qdrant 768d to prevent duplicate topics.
- [N1_GRILL_TOPIC]: Execute Q1-Q8 /grill-me alignment using verified official sources (.gov/.mil/DeepMind/Nature/NIST).
- [N2_SCRIPT_12SHOTS]: Write 10-segment narration (complete closing sentence) + 12 full-motion shots (1 Hero Cover + 10 Scenes + 1 Credits). HALT at HITL Gate.
- [N3_ARBITRAGE_0COST]: Produce 12 clips via 4-tier $0 ladder (Veo 3.1 Lite -> Wan 2.2 ZeroGPU -> Seedance/Kling/Hailuo -> NASA/DVIDS .mil REA). Zero static slideshows.
- [N4_MOTION_QA]: Run qa_motion_strip.py (15/50/85%, diff >= 3.0) + visual check; regenerate ONLY flagged clips.
- [N5_AUDIO_MASTER]: Synthesize speech keeping full tail decay + 0.85-1.05s breath before credits swell; mix score; 2-pass loudnorm -14.0 LUFS; check tail RMS.
- [N6_FFMPEG_ASSEMBLE]: Splice 3.0s Cover + 10 Segments + 6.8s Transparent Credits using Playwright RGBA hollow-neon overlays + FFmpeg (1080x1920, 30fps, bt709, <90s) + WhatsApp (<15MB).
- [N7_REAL_QA]: Verify ffprobe (bt709, <90s), blackdetect=0, ebur128 (-14.0 +/-0.5), and 4-frame visual strip.
- [N8_VAULT_CLOSE]: Archive to G-Drive + SHA-256 + Qdrant 768d, clean temp/Downloads, GIT_DIRTY=0, RULE_AUTO_LAUNCH_01, Invoke-LayerPurge.
```
