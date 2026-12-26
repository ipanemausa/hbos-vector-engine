# HBOS Lab Refinement — `v1 → v2 → v3` (Musk + `Δe`, `2026-12-26`)

- **Host:** `DESKTOP-BUSONST` | **Provider:** `FreeLLMAPI (:3001)` (`287` live models, probe **`39.7 ms`**)
- **RAM Libre:** `2.64 GB` (`22.4%`) | **Costo:** `$0.00` | **Docker:** NO se usa

| Versión | Run ID | Cambio | Pass Rate | `e_t` | `Δe` | Latencia Total (5) | Tokens In / Out |
|---|---|---|---|---|---|---|---|
| `v1` (mañana) | `eval_20261226_144122_11087f` | `b1,b2,b4=auto:fast` | `93.34%` | `0.0666` | `+0.0666` | `3,493.1 ms` | `460 / 427` |
| `v2` | `eval_20261226_144522_78108f` | `b4` → `auto:reasoning` + cap `260` + formato 1 línea | **`100.0%`** | **`0.0000`** | **`-0.0666`** | `2,103.7 ms` (`-39.8%`) | `408 / 256` (`-40.0%`) |
| **`v3` (`WINNER`)** | `eval_20261226_144537_a7f147` | `b1,b2` → `auto:reasoning` (pool unificado) | **`100.0%`** | **`0.0000`** | **`0.0000`** | **`1,793.0 ms` (`-48.7%` vs `v1`, `-91.8%` vs `H1`)** | **`298 / 105` (`-75.4%` out)** |

## Decisión Fijada (`hbos_lab v1.1.0`)
- **`default_model`:** `"auto:reasoning"` *(en `FreeLLMAPI :3001`, resultó **más rápido AND 4× más conciso** que `auto:fast`!)*
- **`fallback_model`:** `"auto:fast"` *(solo ante `429` o timeout `8 s` con circuit breaker `180 s`)*
