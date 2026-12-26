# HBOS Lab Postmortem — `<run_id>`

- **Date:** `YYYY-MM-DDTHH:MM:SSZ`
- **Provider / Model:** `freellmapi` / `<model>`
- **Sensitivity:** `public` (zero secrets)
- **Peak RAM (MB):** `<ram_peak_mb>` | **OS Free RAM (MB):** `<free_ram_mb>`
- **Total Tokens In / Out:** `<tokens_in>` / `<tokens_out>`

## Error Gradient

$$\Delta e = e_t - e_{t-1}$$

| Metric | Value |
|---|---|
| `e_{t-1}` (prior baseline) | `<e_prev>` |
| `e_t` (`1 - weighted_pass_rate`) | `<e_t>` |
| `Δe` (`< 0` improved / `>= 0` regressed) | `<delta_e>` |

## Per-Benchmark Breakdown

| Benchmark | Status | Score | Latency (ms) | Notes |
|---|---|---|---|---|
| `b1_compaction` | | | | |
| `b2_json` | | | | |
| `b3_rlm` | | | | |
| `b4_prompt_factorization` | | | | |
| `b5_tight_budget_recovery` | | | | |

## Root Cause Analysis
- **Primary failure mode:** `<concise cause>`
- **Gate interceptions triggered:** `<none / COMPACT_QDRANT / REROUTE_LIGHT / HALT>`

## Competing Alternatives & Merged Next Hypothesis
- **Alternative A:** `<option>`
- **Alternative B:** `<option>`
- **Next hypothesis (`H_{t+1}`):** `<single testable change targeting Δe < 0>`
