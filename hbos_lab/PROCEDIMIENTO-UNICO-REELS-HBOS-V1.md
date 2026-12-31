# PROCEDIMIENTO ÚNICO DIARIO — Reels Cinemáticos `HBOS / Guía Hoy` (`v1.0.0`, `2026-12-29`)

> Copia canónica en repo de `G:\My Drive\SISTEMA-PC\REGISTRO\PROCEDIMIENTO-UNICO-REELS-HBOS-V1.md`.
> Sincronizado con `hbos_directorio` (`e5a1b2c3-2026-4d00-9a00-000000000501`) y `hbos_lab/hbos_daily_reel_pipeline.ps1`.

- **Video:** `Veo 3.1 Lite` (`9:16`, `100 %` movimiento real, `0` avatares/mascota falsos, `0` logos de terceros) → híbrido `C -O3 / FFmpeg 8.1` (`$0` adicional bajo `Google AI Pro 5 TB`).
- **Audio:** `edge-tts` (`es-CO-GonzaloNeural`) con fonética inglesa + `loudnorm=-14 LUFS` + `silenceremove` + `afade-in 0.08 s`.
- **Karaoke `.ass`:** 1 sola línea abajo (`Fontsize=78`, `#FFE600` sobre `#FFFFFF`, `Outline=6`, `MarginV=240`).
- **Canales verificados (`ΔE=0.00`):** Facebook `Guía Hoy` (`1378792438655305`), YouTube `HBOS Quadrant` (`UCWfhfFmXyZHTOPyG6HVT6Kg`), TikTok `@guia.hoy`, LinkedIn `https://www.linkedin.com/in/guillermo-alonso-hoyos-1458183aa/`, Instagram `guillermoh356` (iPhone `5G`).
- **Publicación:** `AI-info = ON` antes de publicar; **un canal caído no frena a los demás**.
- **Nota de subida automática (`2026-12-29`):** `chrome_devtools` MCP `upload_file` exige agregar la carpeta del Vault a sus `workspace roots` (o migrar a APIs oficiales) — **cero bypass**.
- **`REEL INDEPENDENCE LAW` (`2026-12-29`):** cada Reel es 100 % independiente (fecha, tema, guion, carpeta, archivo, metadata y URLs propias; `Phase 0` valida vs día anterior o `HALT`; temporales previos borrados).
- **`THUMBNAIL LAW` (`2026-12-29`):** todo video/Short en **cada red** DEBE llevar una portada/miniatura Nano Banana `9:16` dedicada (referencia: `GUIAHOY_2026-12-29_DeepMind_3_Frenos_THUMBNAIL_9x16.jpg`) con:
  1. **Badge de tema** arriba (`#FFE600`), **título grande legible en móvil** (ortografía verificada), **imagen central Neon 3D de alto impacto** (`0` logos, `0` avatares/mascota falsos) y **footer de marca/modelos**.
  2. **Cero flash frame / cero `fade-in` desde negro:** la portada se inserta **`1.5 s` en el fotograma 1** con corte directo al primer clip en movimiento, y además se sube en el campo de portada/miniatura de cada plataforma/API (`YT thumbnail`, `FB cover`, `TikTok cover`, `LinkedIn`, `IG cover`).
  3. **Generada en fase de producción**, validada en QA y medida en tabla `ΔE` (`thumbnail` por red = `0.00` con evidencia o punto de corte exacto).
- **`BRAND SEAL LAW` (`Guía Hoy`, `2026-12-29`):** todo video/Short DEBE llevar visible el **sello oficial de `Guía Hoy`**: `G:\My Drive\HBOS_Qdrant_Engine\MARCA_GUIA_HOY\SELLO-GUIA-HOY-OFICIAL-v7.webp` (PNG en `RESPALDOS-DIA-2026-12-03\reel-3-movimiento\sello-v7.png`).
- **`BILINGUAL SCHEDULE LAW` (`ES + EN`, `2026-12-30`):** cada día se publican **2 versiones del mismo reel** a distintas horas del día — **1 en español (`ES`)** y **1 en inglés (`EN`)**, con **2 portadas Nano Banana SEPARADAS** (nunca reusar portada `ES` en `EN`), **2 voces (`es-CO-GonzaloNeural` y `en-US-GuyNeural`)**, **2 karaokes `#FFE600`**, y **5 hashtags paraguas SEPARADOS por idioma**:
  - `ES`: `#InteligenciaArtificial #<Tema> #EducacionYEmpresa #InnovacionPublica #GuiaHoy`
  - `EN`: `#ArtificialIntelligence #<Tema> #EducationAndBusiness #PublicInnovation #HBOSQuadrant`
- **`LONG-FORM YOUTUBE LAW` (`~10 min`, `2026-12-29`):** además de los Reels/Shorts `9:16` para los **5 canales**, en **YouTube (`HBOS Quadrant`)** se produce y publica una **versión larga ampliada (`~10 min`, `16:9`)** profundizando en el tema del día.
- **`MASTER VIDEO PROMPT` (`PERMANENTE`, `2026-12-30`):**
  1. **Fase 0:** leer Master Memory, `RAM/load` (secuencial si `< 2 GB`), verificar independencia (`ID/fecha/tema != ayer`).
  2. **Fase 1 (Guion + Voz):** rankear temas por `ΔE` (`nemotron-3-ultra-550b` en `:3001`, `$0.00`); voz `edge-tts` a **`rate="-2%"`** con **pausa natural antes del cierre**, **fonética inglesa exacta** (`HBOS Quadrant`, `Nvidia`, `Nemotron 3 Ultra`, `OpenAI`, `Anthropic`, `DGX Cloud`), duración exacta (**prohibido `-shortest`**), `-14 LUFS`, **karaoke 1 sola línea abajo** con cambio de color de alto contraste (`#FFE600` sobre `#FFFFFF`, `Fontsize=78`, `Outline=6`, `MarginV=240`).
  3. **Fase 2 (Visuales):** **5 placas Neon 3D distintas de Nano Banana (`1080×1920`)**, sin logos/avatares/mascota, convertidas a **clips con movimiento real (`100 %` movimiento, nunca imagen estática ni Ken Burns)**. **Portada dedicada `1.5 s` fotograma 1** con título legible en móvil.
  4. **Fase 3 (QA ciego):** verificar movimiento, audio completo, karaoke, portada, `AI-info ON` y `R30=0`. Mostrar a Guillermo en pantalla antes de subir cuando lo pida.
  5. **Fase 4 (Publicación):** APIs oficiales `$0` (`YT`, `FB`, `TikTok`, `LinkedIn`, `IG`), URLs en vivo abiertas en Chrome `Profile 22`.
- **Reglas anti-interferencia (`2026-12-29`):** cero `OpenClaw` (solo proyecto GCP **`hbos-quadrant`** en `C:\Users\ipane\.hbos_secrets\`); abrir siempre URLs de canales HBOS con **`chrome.exe --profile-directory="Profile 22"`** (nunca Edge por defecto).
- **TikTok Developer App (`R30=0`, `2026-12-31`):** App `HBOS Quadrant`, ID público `7724766948634937352`, URL `https://developers.tiktok.com/app/7724766948634937352/pending`, estado `Draft` (cero claves/secretos en repo ni Drive).
  - Productos requeridos: `Login Kit` (`user.info.basic`) + `Content Posting API` (`video.upload`).
  - Campos fijos: `Terms` `https://ipanemausa.github.io/hbos-vector-engine/terms.html` | `Privacy` `https://ipanemausa.github.io/hbos-vector-engine/privacy.html` | `Platforms`: `Desktop` | `Description`: `Automated short-form technology and applied AI educational video publishing tool for HBOS Quadrant and Guia Hoy channels`.
  - Archivos listos en `Downloads\`: `sello-guia-hoy-1024.png` (`1024x1024`) + `tiktok_demo_hbos.mp4` (`2.53 MB`). Pendiente `Category` + subida manual de ambos archivos + `App Review` de TikTok.
