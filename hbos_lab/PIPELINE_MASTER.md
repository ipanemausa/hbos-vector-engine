# HBOS PIPELINE MASTER — PC + Nube (Fuente Única de Arquitectura)

- **Versión:** `1.0.0` (`2026-12-26`)
- **Fuente Única de Verdad (Memoria / Estado):** **Qdrant Cloud** (`hbos_directorio`, `384d`, `HTTP 200`, punto `b8f4d2e0-2026-4c00-9f00-ab051ab00001`) — *cero secretos*.
- **Espejo Compartido (Antigravity ↔ Muse/Archer):** `G:\My Drive\SISTEMA-PC\RESULTADOS\HBOS_LAB_SYNC`
- **Bóveda de Claves (Fuera de Git y fuera de Qdrant):** `.env` *(nota: consolidación pendiente de `.env.local` y `.env.vercel` bajo aprobación)*
- **Docker:** **NO se usa** en la arquitectura HBOS.

---

## 1. Workforce Unificado (Local PC + Nube)

| Capa | Sistema / Servicio | Rol Exacto | Estado Verificado (`2026-12-26`) |
|---|---|---|---|
| **Local PC** | **`FreeLLMAPI` (`127.0.0.1:3001/v1`)** | Única puerta local de enrutamiento de modelos (`$0.00`) | **VIVO — `287` modelos únicos** (`125–167 ms` probe) |
| **Local PC** | **`hbos_lab/` (`gatekeeper.py`, `run_eval.py`, `run_lab.ps1`)** | Pre-flight RAM/tokens, timeout `8 s` + fallback, telemetría JSONL y cálculo `Δe` | **ACTIVO — `5/5`, `e_t=0.0`, `3.95 s`, `27 MB` RAM** |
| **Local PC** | **`Tailscale` (`100.102.102.52`)** | Puente privado **PC ↔ iPhone** (`DESKTOP-BUSONST`) | **ACTIVO** *(no cambia país VPN)* |
| **Nube** | **Qdrant Cloud (`hbos_directorio`, `384d`)** | Única fuente de verdad de estado, memoria y resultados (sin secretos) | **ACTIVO (`HTTP 200`)** |
| **Nube** | **Google Drive (`SISTEMA-PC/RESULTADOS/HBOS_LAB_SYNC`)** | Memoria compartida asíncrona entre **Antigravity** y **Muse/Archer** | **ACTIVO (`ok: true`, sync automático)** |
| **Nube** | **GitHub (`origin/main`)** | Control de versiones de código, contratos y postmortems | **ACTIVO (`git status = 0`)** |
| **Nube** | **OpenRouter (`OPENROUTER_API_KEY` en `.env.vercel`)** | Acceso nube a `nvidia/nemotron-3-super-120b-a12b:free` (histórico) y `prime-intellect/intellect-4:free` | **`OPTIONAL_DISABLED`** (`intellect-4:free` dio `0/5` / `HTTP 429`) |
| **Nube** | **Meta Ecosystem (Muse / Archer)** | Auditorías, radar y agentes nube (reporta `304` agentes en su inventario propio) | **ASÍNCRONO vía Drive** *(sin API HTTP pública)* |
| **Nube** | **Google AI Studio / Antigravity Cloud** | `hbos-qve-studio-demo-center.ai.studio` + delegación de subagentes | **ACTIVO** |

---

## 2. Pipeline & Workflow (Ciclo Único Cerrado)

```text
1. Pre-Flight Gate (`gatekeeper.py`)
   - Verifica RAM libre OS (abort floor 768 MB; secuencial si < 35%)
   - Estima `est_tokens_in` (cap 4000) y `est_ram_mb` (cap 1500 MB)
   - Enruta a `auto:fast` (timeout 8 s, fallback `auto:reasoning`, temp 0.0)
        ↓
2. Ejecución ($0.00)
   - Local/Router: `FreeLLMAPI (:3001)` (`287` modelos vivos)
   - Nube (solo cuando aplique y esté aprobado): OpenRouter / Google AI Studio / Muse async
        ↓
3. Evaluación & Gradiente de Error (`run_eval.py` / `run_force_resultant_dag.py`)
   - 5 benchmarks no sensibles → `e_t = 1 - weighted_pass_rate`
   - Calcula `Δe = e_t - e_{t-1}` (`< 0` mejora / `>= 0` regresión)
   - Telemetría JSONL (`run_id | ts | phase | agent | model | ram_peak_mb | tokens_in | tokens_out | latency_ms | status`)
        ↓
4. Sincronización Única (`sync_lab_unified.py`)
   - Copia `provider_readiness.json`, `dag_contract.json`, `hypotheses.jsonl`, `postmortems/*.md` → Drive `HBOS_LAB_SYNC`
   - Upsert de estado (sin secretos) → Qdrant Cloud `hbos_directorio` (`384d`)
   - `git commit` + `git push origin main`
```

---

## 3. Reglas Duras del Pipeline

1. **Nunca evaluar una sola fuente ni solo el PC:** siempre cruzar **PC vivo (`:3001`) + Nube (`Qdrant Cloud`, `Drive`, `OpenRouter`, `Muse`)**.
2. **Cero secretos en Qdrant, Drive, chat, `.md` o `.ps1`.**
3. **Un solo cambio medido por hipótesis**; solo entra lo que demuestre `Δe < 0` o mejora real de latencia sin degradar `e_t`.
4. **Cruce de conteos (`287` vs `304` vs `364`):** `287` es el conteo neto vivo verificado por IDs en `:3001/v1/models`; los `304` de Archer/Muse se cruzarán por ID apenas su lista se exporte a Drive `HBOS_LAB_SYNC/`.
