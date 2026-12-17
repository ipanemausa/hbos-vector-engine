---
name: hbos-daily-tech-grill
description: Daily Technology & Applied AI cinema video interview (/grill-me) and V3 full-motion execution standard ($0 arbitrage, mandatory custom 3D cyber-tunnel cover + closing credits, high-retention script hook, cue/exposure QA, AI Studio voice fallback, YouTube authenticity shield, transparent outline-only neon boxes, hollow neon text, Qdrant dedup, -14.0 LUFS, HITL gate).
---

# HBOS Daily Tech & Applied AI Cinema (`hbos-daily-tech-grill` · `v1.2.0`)

Daily standardized video production workflow for **Antigravity IDE (`2.10+`)** and **Antigravity App (`2.41.1+`)**, built on [video-engine-policy.json](file:///C:/Users/ipane/hbos-deploy/sistema-pc/video-engine-policy.json) (`v2.0.0`) and `hbos-video-arbitrage-0cost`.

## 1. Trigger (`/grill-me` Daily Command)
```text
/grill-me inicia el ciclo diario HBOS con la skill hbos-daily-tech-grill (pilar del día, fuentes verificadas, carátula 3D + créditos finales, estética neón transparente y compuerta Fase 1).
```

## 2. Five Daily Editorial Pillars (AI & Technology Only)
1. **Pillar 1 (Lunes) — IA en Seguridad y Defensa / Tecnología Militar:** DARPA, DoD/DVIDS `.mil`, RAND, CSIS, research labs.
2. **Pillar 2 (Martes) — IA en Medicina y Biotecnología:** **Google DeepMind** (AlphaFold, Med-Gemini), Google Research, NIH, Nature Medicine, FDA.
3. **Pillar 3 (Miércoles) — IA en Ciencia, Energía y Espacio:** NASA, ESA, CERN, Google Research, Nature, Science, YouTube técnico.
4. **Pillar 4 (Jueves) — IA en Ciberseguridad y Criptografía:** CISA, NIST, MITRE, OWASP, Google Threat Intelligence / DeepMind.
5. **Pillar 5 (Viernes–Domingo) — IA Aplicada, Agentes y Robótica:** Google DeepMind, arXiv, MIT, Stanford HAI, YouTube técnico.

## 3. Mandatory 8-Question `/grill-me` Interview (Spanish to User)
Before spending credits or generating media, run `Q1–Q8` (Phase 0 RAM & Qdrant `768d` dedup already verified):
- **Q1 (Tema y fuentes del día):** Presentar `3` candidatos frescos del pilar del día con fuentes verificadas y enlace/referencia; elegir uno.
- **Q2 (Formato y duración):** `Reels 9:16 < 90 s` estándar V3 (**carátula animada 3D específica con título del video + `10` planos full-motion + créditos finales de alto contraste** + WhatsApp `< 15 MB`) o `YouTube 16:9` (`8–10 min`).
- **Q3 (Idioma y voz):** `ES`, `EN` o `ES + EN` (frase final completa, pausa vocal `0.85–1.05 s` antes de créditos, `-14.0 LUFS`).
- **Q4 (Aislamiento de marca):** Confirmar identidad **Guía Hoy** (`SELLO-GUIA-HOY-OFICIAL-v7.webp`, avatar/voz Guía Hoy, 100 % aislada de proyectos externos).
- **Q5 (Ángulo y tono):** Divulgación ejecutiva, análisis técnico profundo, alerta estratégica o caso verificable.
- **Q6 (Estética visual + Carátula + Créditos obligatorios):** Confirmar 100 % video en movimiento real (`Veo 3.1 Lite` / arbitraje `$0`), **cajas compactas 100 % transparentes solo contorno neón**, **letras huecas/perfiladas traslúcidas**, **carátula 3D de túnel cibernético con destello neón/dorado y título exacto del episodio al inicio**, y **créditos metálicos/neón al cierre**.
- **Q7 (Rigor documental):** Distinguir claramente investigación/demostración de despliegue operativo real.
- **Q8 (Compuerta HITL):** `auto_publish=false`; aprobar Plan de Fase 1 (guion `10` segmentos + `12` planos) antes de ejecutar Fase 2.

## 4. High-Retention Script, Cover/Credits, Voice & Authenticity Contracts (`v1.2.0`)
1. **Mandatory Episode Cover & Closing Credits Lock (`RULE_COVER_CREDITS_DAILY_01`):**
   - **Opening Cover (`clip11` + custom 3D title HUD, `3.5–4.5 s`):** Dedicated 3D cyber-tunnel / neon-gold flythrough opening customized with the episode's exact title, **Guía Hoy** official seal (`SELLO-GUIA-HOY-OFICIAL-v7.webp`), and active motion from Frame 0.
   - **Closing Credits / Outro (`clip12` + metallic/neon overlay, `6.5–7.5 s`):** Dedicated lower-third motion shot displaying **Guía Hoy** identity, verified institutional sources, illustrative-recreation disclosure, and clean fade-out after the `0.85–1.05 s` pre-credits vocal breath.
   - **Strict Brand Separation:** Never inject external brand names or seals into Guía Hoy episodes.
2. **High-Retention Script Formula:**
   - **Action Hook (`< 15` words):** Start immediately with a person or technology in motion (ban `"¿Sabías que...?"`).
   - **Concrete Visual Anchor:** Anchor the narrative on 1 tangible object/system per story.
   - **Verified Figures (`<= 3`):** Keep at most 3 hard numbers and fact-check exact scientific/operational nuances against sources before approval.
   - **Final Twist + Quotable Close:** End with a genuine reveal and a short, self-contained, quotable closing sentence.
3. **Audio-Visual Cue & Exposure QA (`RULE_CUE_EXPOSURE_QA`):**
   - Verify that the exact object/system named in voiceover at second `t` actually appears on screen at second `t`.
   - Inspect strips for blown-out/overexposed highlights (`>245` luma) or clipped HUD overlays before final encode.
4. **`$0` Voice Fallback Ladder:**
   - Primary: `edge-tts` / `Guiahoy_MASTER_48k_menos14LUFS` / `Fish Audio` (preserving full natural vocal decay + `0.85–1.05 s` breathing pause before credits).
   - Fallback: **Google AI Studio (`Generate Speech`)** with prompt-directed documentary delivery at `$0`.
5. **YouTube Authenticity & Quota Split:**
   - Pair verified original research (DeepMind, DARPA, NASA, NIST, CISA) with unique **Guía Hoy** hollow-neon identity and genuine scene variety; always separate Phase 1 (`/grill-me` + script) from Phase 2 (heavy rendering) to protect free quotas.

## 5. Locked Hollow-Neon & Outline-Only CSS Standard (Playwright RGBA Overlays)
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

## 6. Factorized Master Execution Prompt (Emergent Force | Musk 5-Step + Karpathy Eval)
```markdown
# HBOS DAILY TECH & AI CINEMA PIPELINE (V3 STANDARD — FACTORIZED ENGLISH)
- ROLE: Autonomous HBOS Video Orchestrator (Emergent Resultant Force | Musk 5-Step + Karpathy Eval Loop).
- CONSTRAINTS: cost=$0 | docker=0 | ram_floor=0.75GB | auto_publish=false | R30=0 | PII=0 | brand_isolation=GUIA_HOY_STRICT.

## DAG (PHASE 0 -> CLOSEOUT)
- [N0_DEBUG_RAM]: Run Assert-RamFloor >= 0.75GB; query Qdrant 768d to prevent duplicate topics.
- [N1_GRILL_TOPIC]: Execute Q1-Q8 /grill-me alignment using verified official sources (.gov/.mil/DeepMind/Nature/NIST/CISA).
- [N2_SCRIPT_12SHOTS]: Write high-retention 10-segment narration (<15w action hook, 1 anchor object, <=3 figures, verified nuance, quotable close) + 12 full-motion shots (1 Custom 3D Cover with Episode Title + 10 Scenes + 1 Metallic/Neon Credits). HALT at HITL Gate.
- [N3_ARBITRAGE_0COST]: Produce 12 clips via 4-tier $0 ladder (Veo 3.1 Lite -> Wan 2.2 ZeroGPU -> Seedance/Kling/Hailuo -> NASA/DVIDS .mil REA). Zero static slideshows.
- [N4_MOTION_CUE_QA]: Run qa_motion_strip.py (15/50/85%, diff >= 3.0) + RULE_CUE_EXPOSURE_QA; regenerate ONLY flagged clips.
- [N5_AUDIO_MASTER]: Synthesize speech keeping full tail decay + 0.85-1.05s breath before credits; mix score; 2-pass loudnorm -14.0 LUFS; check tail RMS.
- [N6_FFMPEG_ASSEMBLE]: Splice Custom 3D Cover + 10 Segments + Metallic/Neon Credits using Playwright RGBA hollow-neon overlays & Guía Hoy seal + FFmpeg (1080x1920, 30fps, bt709, <90s) + WhatsApp (<15MB).
- [N7_REAL_QA]: Verify ffprobe (bt709, <90s), blackdetect=0, ebur128 (-14.0 +/-0.5), silencedetect=0, and 4-frame visual strip.
- [N8_VAULT_CLOSE]: Archive to G-Drive + SHA-256 + Qdrant 768d, clean temp/Downloads, GIT_DIRTY=0, RULE_AUTO_LAUNCH_01, Invoke-LayerPurge.
```
