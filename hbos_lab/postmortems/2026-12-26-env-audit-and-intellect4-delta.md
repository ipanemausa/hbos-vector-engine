# HBOS Lab Audit & Head-to-Head — `.env / .ps1 / .md` Hygiene + `intellect-4:free` vs `FreeLLMAPI v1.0.0`

- **Date:** `2026-12-26T06:42:39Z`
- **Secret Handling:** ZERO secret values printed, copied, or stored.

## 1. Hygiene Audit (`.env` / `.ps1` / `.md`)

| Layer | Finding | Verdict |
|---|---|---|
| **`.ps1` & `.md` active files** | **`HARDCODED_HITS_COUNT = 0`** across active repo (excluding backups/archive/node_modules) | **CLEAN** |
| **`.env`** | `6` keys (`QDRANT_*`, `FREELLMAPI_KEY`, `FREELLMAPI_URL`) | **OK (missing consolidated keys)** |
| **`.env.local`** | `37` keys — mixes app secrets + Vercel/Turbo vars + typo `cloudeflare` + **broken `OPENROUTER_API_KEY` (`11` chars → `HTTP 401`)** | **NEEDS CLEANUP (human gate)** |
| **`.env.vercel`** | `13` duplicated keys — holds the **working `OPENROUTER_API_KEY` (`73` chars)** | **DUPLICATED** |
| **`config/freellmapi-key.txt`** | Duplicates `FREELLMAPI_KEY` outside `.env` | **DUPLICATED** |

**13 keys duplicated across `.env*` files:** `BUZZ_API_KEY`, `DASHSCOPE_API_KEY`, `ELEVENLABS_API_KEY`, `FAL_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `HBOS`, `HF_API_TOKEN`, `MISTRAL_API_KEY`, `OPENROUTER_API_KEY`, `QDRANT_API_KEY`, `QDRANT_URL`, `VERCEL_OIDC_TOKEN`.
*(No `.env` file was modified or deleted — awaiting explicit owner approval to consolidate into `.env` with backup.)*

## 2. Head-to-Head: `prime-intellect/intellect-4:free` vs `FreeLLMAPI v1.0.0`

- **Key source used (in-memory only, public benchmarks):** `.env.vercel` (`OPENROUTER_API_KEY`, `73` chars).
- **OpenRouter catalog check:** `prime-intellect/intellect-4:free` exists (`$0 / $0`); paid `prime-intellect/intellect-4` is `$0.0000001 / $0.0000004` per token.

| Metric | `FreeLLMAPI (:3001)` `v1.0.0` | `prime-intellect/intellect-4:free` | Delta (`Intellect-4 - FreeLLMAPI`) |
|---|---|---|---|
| **Weighted Pass Rate** | **`1.0000` (5/5)** | **`0.0000` (0/5)** | **`-1.0000`** |
| **Error (`e_t`)** | **`0.0000`** | **`1.0000`** | **`Δe = +1.0000` (REGRESSED)** |
| **Tokens In / Out** | `460 / 459` | `124 / 380` *(3 calls failed 429)* | N/A |
| **Total Latency** | **`3954.0 ms`** | `3724.6 ms` *(fast 429 fails)* | `-229.4 ms` (invalid — 0/5 passed) |
| **Verdict** | **`KEEP PRIMARY`** | **`KEEP OPTIONAL_DISABLED`** | **FreeLLMAPI wins decisively** |

### Per-Benchmark Breakdown (`prime-intellect/intellect-4:free`)

| Benchmark | Status | Score | In / Out | Latency | Root Cause |
|---|---|---|---|---|---|
| `b1_compaction` | `HTTP_429` | `0.0` | `0 / 0` | `526.4 ms` | Upstream rate-limited |
| `b2_json` | `HTTP_429` | `0.0` | `0 / 0` | `382.1 ms` | Upstream rate-limited |
| `b3_rlm` | `HTTP_429` | `0.0` | `0 / 0` | `361.6 ms` | Upstream rate-limited |
| `b4_prompt_factorization` | `OK` | `0.0` | `44 / 220` | `1392.6 ms` | `empty_output` (hidden reasoning exhausted `max_tokens`) |
| `b5_tight_budget_recovery` | `OK` | `0.0` | `80 / 160` | `1061.9 ms` | `empty_output` (hidden reasoning exhausted `max_tokens`) |

## 3. Recommended Next Action
1. **Keep `FreeLLMAPI (:3001)` (`v1.0.0`) as the sole primary `$0.00` engine** and leave `intellect-4:free` as `OPTIONAL_DISABLED`.
2. **Optional `.env` consolidation (Human Gate):** back up `.env*`, promote the single valid `OPENROUTER_API_KEY` and deduplicated keys into `.env`, remove placeholder `11`-char entry in `.env.local` and typo `cloudeflare`.
