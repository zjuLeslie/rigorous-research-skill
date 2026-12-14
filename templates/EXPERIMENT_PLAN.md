# Experiment Plan & Evidence Map

> Single source of truth for protocol design, information contracts, competing
> baselines, and traceable evidence claims.

## 1. Atomic Research Question
- **Observed Failure Phenomenon**: (Describe the concrete failure mode seen in real runs.)
- **Narrowed Technical Question**: (One sharp, falsifiable question — strip away unrelated system goals.)
- **Out of Scope (Explicitly Excluded)**: (List tempting side-quests deferred to future work.)

## 2. Information Contract & Cost Billing
Explicitly specify what every compared method is permitted to read and what costs are billed:

| Component | Allowed Inputs | Forbidden / Hidden Resources | Billed Cost Unit |
| :--- | :--- | :--- | :--- |
| Policy / Agent | Observation history $C_t$, allowed action space | Ground-truth hidden simulator state | Prompt + completion tokens, wall-clock seconds |
| Auxiliary / Sync Mechanism | (e.g., read-only probes, token logprobs, or frozen hidden states) | Oracle labels, future observations | Environment steps, extra forward passes, latency |

## 3. Dataset Splits & Leakage Firewall
- **Dev Split (`dev_N`)**: `configs/dev_ids.txt` ($N =$ TBD) — used for Phase 0 diagnosis and Phase 2 method iteration.
- **Blind Test Split (`blind_M`)**: `configs/blind_ids.txt` ($M =$ TBD) — strictly untouched until frozen Git tag `v1.0-frozen`.
- **Transfer Benchmark (Benchmark #2)**: (Name, split size, budget — verifies no single-benchmark regex overfitting.)
- **Controlled Synthetic Stress Test**: Sweeps key regime variables + realistic detector noise $\epsilon > 0$ and cost multipliers to locate **both winning and failing crossover regimes**.

## 4. Simple-Competitor-First Baseline Matrix
All methods MUST run under identical `eval_code_sha256`, `task_list_sha256`, and `model_identifier`:

| Method | Category | What Competing Explanation It Tests |
| :--- | :--- | :--- |
| `reactive` | Native Baseline | Default loop without intervention |
| `periodic` | Cheap Schedule | Does dumb fixed-interval intervention already explain most gains? |
| `uncertainty_gate` | Cheap Confidence Signal | Does standard output entropy / margin gating suffice? |
| `component_a_only` | Single-Mechanism Ablation | Isolates contribution of Mechanism A alone |
| `component_b_only` | Single-Mechanism Ablation | Isolates contribution of Mechanism B alone |
| `proposed_method` | Frozen Candidate (`v1.0-frozen`) | Combined mechanism under identical budget & contract |

## 5. Layered Success Criteria (L1–L4)

| Layer | Metric | What It Proves (and Does NOT Prove) |
| :--- | :--- | :--- |
| **L1 — State / Math Fidelity** | State accuracy / probe AUROC / exact error | Proves internal representation or prediction quality (≠ task success) |
| **L2 — Step Control** | Interception Precision / Recall / F1 | Proves gating accuracy at decision points (≠ net speedup) |
| **L3 — Task Outcome** | Success Rate, ΔWins, Regressions, McNemar $p$, 95% Bootstrap CI | Proves end-to-end effectiveness over independent tasks |
| **L4 — System Value & Boundary** | Same-input Paired Ratios (steps, tokens, wall-clock) & crossover regimes | Proves when the method is worth its overhead — and when it loses |

## 6. Evidence Traceability Map
Fill only from audited `runs/<run_id>/manifest.json` outputs:

| Paper Claim | Required Evidence | Run ID(s) | Git Tag / Commit | `eval_code_sha256` | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Claim 1 (Diagnosis) | Phase 0 error taxonomy on `dev_N` | — | — | — | Pending |
| Claim 2 (Main Blind Gain) | L1–L4 paired table on `blind_M` | — | — | — | Pending |
| Claim 3 (Ablations) | Component removal under identical lock | — | — | — | Pending |
| Claim 4 (Transfer) | Second public benchmark | — | — | — | Pending |
| Claim 5 (Failure Boundary) | Controlled sweep with crossover loss region | — | — | — | Pending |
