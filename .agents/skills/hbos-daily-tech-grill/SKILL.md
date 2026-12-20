---
name: hbos-daily-tech-grill
description: Daily Technology & Applied AI cinema video interview (/grill-me) and V3 full-motion execution standard ($0 arbitrage, mandatory custom 3D cover front + rolling closing credits, solid 2-color editorial typography inside transparent boxes, ZERO third-party logos, ZERO comment baiting, bilingual voice fallback, YouTube authenticity & Meta CMP shield, Qdrant dedup, -14.0 LUFS, pilot-before-scale & blocker-first gates).
---

# HBOS Daily Tech & Applied AI Cinema (`hbos-daily-tech-grill` · `v1.4.0`)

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
- **Q6 (Estética visual + Carátula + Créditos obligatorios):** Confirmar 100 % video en movimiento real (`Veo 3.1 Lite` / arbitraje `$0`), **cajas compactas 100 % transparentes con borde fino neutro** (**sin logos de terceros** en portada ni interior), **tipografía sólida rellena en 2 colores** (`#FFFFFF` + `#4ADE80` solo en nombres de modelos, o perfil neón según marca), **carátula 3D animada completa adelante**, y **créditos rodantes transparentes atrás**.
- **Q7 (Rigor documental):** Distinguir claramente investigación/demostración de despliegue operativo real.
- **Q8 (Compuerta HITL):** `auto_publish=false`; aprobar Plan de Fase 1 (guion `10` segmentos + `12` planos) antes de ejecutar Fase 2.

## 4. High-Retention Script, Cover/Credits, Voice & Authenticity Contracts (`v1.2.0`)
1. **Mandatory Episode Cover & Closing Credits Lock (`RULE_COVER_CREDITS_DAILY_01` · `v1.4.0`):**
   - **NO-REPEAT-COVER (Hard Rule):** NEVER reuse `"FRONTERA TECNOLÓGICA"` or any identical intro video across episodes. Every episode opens immediately at **`t = 0.00 s`** (`4.0–4.5 s`) on a unique episode-specific 3D background (`clip11`, NEVER horizontally flipped on cover) displaying that **episode's exact title** (e.g., `IA FÍSICA` in ES / `PHYSICAL AI` in EN) plus its featured model name in a distinct accent color.
   - **MODEL-ENGLISH-VOICE (Hard Rule):** Every model/lab name (e.g., `Gemini Robotics 2.5`, `Gemini 4 Argon`, `Google DeepMind`) MUST be pronounced in **clear native English** in BOTH ES and EN editions using a **Multilingual Neural voice** (e.g., `en-US-BrianMultilingualNeural` for ES, `en-US-AndrewMultilingualNeural` for EN) with natural pauses — NEVER monolingual Spanish phonetics and NEVER mid-sentence voice splices.
   - **MODEL-COLOR-HIGHLIGHT (Hard Rule):** Inside every character generator / overlay caption, model/system names MUST appear in a **distinct high-contrast solid color** (`#4ADE80` mint on ES, `#38BDF8` sky-cyan on EN) against solid `#FFFFFF` body text inside 100% transparent thin-bordered boxes.
   - **Closing Credits / Outro (`clip12` + transparent rolling overlay, `6.0–7.0 s`):** Dedicated lower-third motion shot displaying episode identity, verified institutional sources, illustrative-recreation disclosure, and clean fade-out after the `0.85–1.05 s` pre-credits vocal breath.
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
   - Pair verified original research (DeepMind, DARPA, NASA, NIST, CISA) with unique brand identity and genuine scene variety; always separate Phase 1 (`/grill-me` + script) from Phase 2 (heavy rendering) to protect free quotas.

6. **Archer 5-Point Operational & Monetization Shield (`v1.3.0` Mandatory):**
   - **Blocker-First Order:** Before scaling video volume for any creator/channel, identify and clear the single active gate blocking payouts or publishing (e.g., Tax/W-9 wizard dead-end on Facebook Payouts) first.
   - **Pilot Before Scale:** For multi-block plans (e.g., Block 1 / 2 / 3), run **Block 1 alone** as a pilot, measure real performance at **`30 min`**, **`24 h`**, and **`7 d`**, and scale only if the pilot moves the needle.
   - **Verify Before Asserting:** Every platform rule or numeric cap (topics, hashtags, eligibility, cooldowns) must cite a same-day **official** platform source URL (`facebook.com`, `support.google.com`, etc.); anything from secondary guides or unconfirmed tools MUST be explicitly labeled `"sin verificar"` — never stated as fact.
   - **Fixed Publication Shield Checklist (Default, Not Per-Piece):**
     - **ZERO third-party company/model logos** in covers, thumbnails, or inside videos (solid editorial text names only + original 3D visuals).
     - **`AI info` disclosure label ON** on Meta/YouTube when using synthetic voice/video.
     - **Closed captions `.srt`** matching the spoken language + **3–5** targeted hashtags + Composer Topics (matching platform UI).
     - **ZERO Comment Baiting:** Ban repetitive keyword prompts (*"Comenta CIBER"* / *"Escribe SÍ"*). Close with an authentic open-ended question + native bio/pinned link to Broadcast or WhatsApp Channel.
   - **Platform-Real Automation Only:** Match automation architecture strictly to account capabilities (e.g., Personal Profile in Professional Mode -> manual/pinned native Channel links; Meta Graph API Webhooks/`private_replies` -> verified Facebook Page only, never promise Page APIs on a Personal Profile).

## 5. Visual Overlay & Clean Transparency Standard (Playwright RGBA Overlays)
Every HUD box and caption must keep background footage unobstructed (`CERO` solid dark cards, `CERO` third-party logos).
- **V3 Editorial Solid Standard (Default for High Contrast & Mobile Clarity):** Solid white (`#FFFFFF`) + accent mint-green (`#4ADE80`) exclusively on model/system names, inside 100% transparent thin-bordered boxes (`border: 1.6px solid rgba(255,255,255,0.56)`), dark cinema drop-shadow (`0 3px 12px rgba(0,0,0,0.96)`), and fluent bilingual speech (`es-US-AlonsoNeural` / `AndrewMultilingualNeural` with zero `...` breaks).
- **Optional Outline-Only Neon CSS (when neon aesthetic is explicitly selected):**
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
