# Multi-Agent Research Governance (`AGENTS.md`)

This repository enforces a strict separation between **Evaluation Governance**
and **Method Iteration** so automated experiment loops cannot silently weaken
metrics, hide costs, or leak held-out test splits.

## 1. Directory Ownership & Write Boundaries

### Locked Paths — Architect / Auditor Agent ONLY (e.g., Antigravity / Claude Code)
- `AGENTS.md`
- `docs/EXPERIMENT_PLAN.md`
- `src/eval/` — Evaluation harness, billing/accounting logic, manifest & ledger writers
- `src/envs/` — Environment wrappers, action classification, ground-truth state extractors
- `analysis/` — Audit scripts, statistical tests, and publication figures
- `paper/` — LaTeX manuscript and Zotero-verified `.bib` files

### Experiment Paths — Experiment Runner Agent (e.g., Codex CLI)
- `src/baselines/` — Competing baseline implementations
- `src/methods/` — Candidate method implementations
- `configs/` — Method hyperparameters and run configs (must not alter split files)
- `runs/` — Immutable run artifacts (`manifest.json` + `ledger.jsonl`)

> **HARD RULE FOR EXPERIMENT RUNNERS**:
> Never edit files inside `src/eval/`, `src/envs/`, or `AGENTS.md`. If you find
> an environment or evaluator bug, stop and report it to the Architect/Auditor
> with a minimal reproduction so the lock hash updates cleanly for *all* methods.

## 2. Anti-Cheating & Protocol Gates

1. **Hash Parity**: Every table comparison requires identical `eval_code_sha256`,
   `task_list_sha256`, and `model_identifier` / `weight_sha256` across all runs.
2. **Split Hygiene (`dev` vs. `blind`)**:
   - All iterative debugging and hyperparameter tuning MUST occur on `dev` only.
   - Before running `blind`, tag the exact commit (`git tag vX.Y-frozen`).
   - Never tune on `blind` and re-report it as unseen generalization.
3. **Full-Cost Accounting**:
   - Every auxiliary action (probes, retries, verifiers, reflection calls,
     summarization tokens, packing/unpacking time) MUST be billed in `ledger.jsonl`.
4. **No Cross-Protocol Splicing**:
   - Never merge metrics from runs with different prompts, dtypes, step budgets,
     or evaluator versions into the same comparison table.
5. **Independent Sample Unit**:
   - Steps, attention heads, or repeated rollouts on the same task are NOT
     independent statistical samples. Report significance over independent tasks
     or prompt clusters.
6. **Zero Hallucinated Citations**:
   - Every citation in `paper/` MUST come from the verified Zotero BibTeX export.
