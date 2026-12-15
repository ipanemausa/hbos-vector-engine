---
name: hbos-video-arbitrage-0cost
description: Strictly $0 multi-model video generation arbitrage (Google Flow Veo 3.1 Lite -> Chinese open-weight Wan 2.2 ZeroGPU -> Chinese daily-free Seedance/Kling/Hailuo -> NASA/DVIDS HD) with mandatory 3-frame temporal motion QA (RULE_MOTION_QA_01) and fast FFmpeg RGBA HUD compositing.
---

# HBOS `$0` Multi-Model Video Arbitrage & Motion QA (`video-engine-policy.json` v2.0.0)

## 1. Root Causes Fixed from Legacy V1/V2
1. **Three.js primitive stiffness:** Low-poly 3D primitives read as plastic prototypes for photorealistic subjects. Scope Three.js/HyperFrames strictly to `vector_motion_graphics_hud_banners_charts_credits_only`.
2. **`depthshot.js` UV warping/duplication:** Applying depth parallax to static 2D stills bends straight hangars/wings, duplicates horizon silhouettes, and leaves rotors/propellers frozen. **Banned** for vehicles, rotors, and architecture.
3. **Missing raw-clip temporal QA:** Never assemble final videos before inspecting `t=15%, 50%, 85%` motion strips (`RULE_MOTION_QA_01`).
4. **Slow Chromium `<video>` frame re-capture:** Render vector HUD banners, chapter progress bars, and transparent rolling credits as RGBA PNG overlays (`< 10s`), then composite over native 30fps MP4 clips via FFmpeg.
5. **Missing dedicated cover & closing credits shots:** Always allocate a dedicated Hero Cover/Poster shot and a dedicated lower-third Closing Credits shot (`MARITO` / brand stacked cleanly, transparent upward crawl).

## 2. 4-Tier `$0` Video Arbitrage Ladder
Route every shot through the highest-priority free tier available without ever clicking paid upgrades, trials, or credit purchases:
1. **Tier 1 (Primary) — Google Flow (`Veo 3.1 - Lite`):** `10 credits` per `8s` `720p` (`9:16` or `16:9`), `x1` output using existing free/included Flow allowance. Escalate single failed physics shots only once to `Omni 1.2 Flash` (`24 credits`).
2. **Tier 2 (Chinese Open-Weight `$0` API) — `Wan 2.2` / `LTX-Video` on HuggingFace ZeroGPU (`gradio_client`):** Watermark-free programmatic T2V/I2V fallback when Flow credits are exhausted or filtered.
3. **Tier 3 (Chinese Free Daily Web) — `Seedance` (Dreamina) / `Kling AI` / `Hailuo` (MiniMax):** Browser-subagent `$0` daily free-tier arbitrage when Tier 1 & Tier 2 are unavailable.
4. **Tier 4 (Public Domain Real HD) — NASA 4K ISS / U.S. Navy / DVIDS `.mil` / Wikimedia Commons:** Infinite `$0` real documentary footage.

### Tier 4 — Public-Domain NASA / U.S. Navy / DVIDS `.mil` REA Transformative Protocol
- **Legal & Policy Basis:** Works prepared by U.S. federal officers/employees (NASA, U.S. Navy, U.S. Army, USAF, DVIDS `.mil` public-domain assets without third-party contractor restriction) are public domain (`17 U.S.C. § 105`) and safe for `$0` documentary remixing when proper source attribution is shown and no official endorsement is implied.
- **REA Transformative Pipeline:** Analyze reference pacing/framing via `rea-video`, download verified `.mil` / NASA `.gov` HD sources directly, extract clean non-combat shots, apply transformative `9:16` reframing + neon cinema color grade + original HBOS/Marito narration (`-14.0 LUFS`), instrumental score, and transparent vector HUD banners/credits.
- **Automatic Fallback Trigger:** Use Tier 4 automatically whenever AI models struggle with complex real-world hardware geometry (e.g., flying-wing stealth contours, twin-tiltrotor mechanics, or submerged submarine hulls).

## 3. Mandatory `RULE_MOTION_QA_01` Workflow
Before assembling any final video:
```powershell
python C:\Users\ipane\hbos-deploy\hbos-vector-engine\scripts\production\qa_motion_strip.py <clips_dir> <out_jpg> --glob "clip*.mp4"
```
- Extracts `15%`, `50%`, `85%` frames per clip, verifies `ffprobe` (`width`, `height`, `fps`, `duration`), computes `mean_abs_diff` (`15%->50%` and `50%->85%`), and flags `STATIC_WARN` if `< 3.0`.
- Visually inspect `<out_jpg>` via `read_file` to verify real motion (spinning rotors, moving water/clouds/doors), zero deformed geometry, zero duplicated subjects, zero unintended text, and zero combat.
- Regenerate ONLY flagged clips before running FFmpeg `bt709` + `-14.0 LUFS` assembly.

## 4. Storage, Hygiene & Closeout Rules
- Move downloaded clips immediately out of `%USERPROFILE%\Downloads` into the active `production_media` work folder (`Downloads` residue = `0`).
- Enforce `Assert-RamFloor -FloorGb 0.75` and `Invoke-LayerPurge` (`C:\Users\ipane\hbos-deploy\sistema-pc\hbos-core-lib.ps1`) between stages.
- Strict brand isolation (`guiahoy` vs `marito_protocolo_hoyos`), `R30=0`, `PII=0`, `0` Docker, `auto_publish=false`.
