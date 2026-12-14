---
name: rigorous-ai-research
description: >
  End-to-end empirical AI/ML/NLP research workflow for solo or dual-agent
  setups (e.g., Antigravity IDE + Codex CLI + Web LLM advisor) targeting top
  venues (ICML, NeurIPS, ICLR, ACL). Enforces phase-gated experimentation,
  information contracts, simple-competitor-first baselines, read-only evaluation
  locks, hash-verified evidence ledgers, paired-ratio cost accounting, honest
  failure-boundary mapping, and zero-hallucination Zotero citation grounding.
---

# Rigorous AI Research Workflow (`rigorous-ai-research`)

A disciplined, audit-gated research operating system for empirical AI, LLM Agent,
and ML Systems papers — designed for small-compute setups (single consumer GPU
or API budget) and multi-agent collaboration (Architect/Auditor + Experiment
Runner + Adversarial Advisor).

## Core Philosophy

1. **Shrink to a sharp atomic question.** Start from a real failure phenomenon,
   then strip away system bloat until one clean, testable technical problem remains.
2. **Define the information contract before the algorithm.** Explicitly state
   what each method is allowed to observe, what is missing, and what costs must
   be billed (steps, tokens, latency, memory). Never hide required inputs inside
   "free" resources.
3. **Simple-competitor first.** Before inventing V2/V3 complexity, build the
   simplest cheap alternative a knowledgeable engineer would write under the
   exact same information contract. Every claim must beat that competitor on
   **same-input paired ratios**.
4. **Separate success layers.** Never substitute an easy proxy metric for a
   harder claim:
   - **L1 (State / Mathematical Fidelity)**: Internal state accuracy or analytical validity
   - **L2 (Step / Decision Control)**: Action interception, calibration, or precision/recall F1
   - **L3 (End-to-End Task Outcome)**: Task success rate, ΔWins, and zero-regression check
   - **L4 (Full System Cost & Boundary)**: Total steps, tokens, wall-clock latency, and crossover/failure regimes
5. **Use negative results to narrow scope, not inflate methods.** Honest failure
   boundaries make top-venue papers stronger than universal SOTA claims.
6. **Evidence traceability.** Every sentence in the paper must trace back to a
   specific protocol, immutable manifest hash, and per-item ledger.
7. **Adversarial AI review, never score chasing.** Use LLMs to propose strong
   competing explanations and audit blind spots; never optimize for noisy LLM
   numerical review scores (e.g., "4 vs 6").

---

## Multi-Agent Role Split & Anti-Cheating Governance

When pairing an IDE Architect Agent (e.g., Antigravity / Claude Code) with an
autonomous Experiment Runner (e.g., Codex CLI), enforce strict directory
ownership via `AGENTS.md` (see `templates/AGENTS.md`):

| Role | Owned Paths (Writable) | Forbidden Paths (Read-Only) | Responsibilities |
| :--- | :--- | :--- | :--- |
| **Architect & Auditor** | `docs/`, `src/envs/`, `src/eval/`, `analysis/`, `paper/`, `AGENTS.md` | — | Lock evaluation & billing code, enforce split hygiene, run statistical audits, generate vector figures & Zotero-verified LaTeX |
| **Experiment Runner** | `src/methods/`, `src/baselines/`, `configs/`, `runs/` | **`src/eval/`**, **`src/envs/`**, **`AGENTS.md`** | Implement baselines & candidate methods, run controlled sweeps, emit hash-verified manifests & ledgers |
| **Adversarial Advisor** | Review & planning only | Codebase | Generate simple competing hypotheses, triage critiques into 4 buckets, gate phase transitions |

**Hard Gate**: Every official run in `runs/<run_id>/` MUST log `eval_code_sha256`,
`task_list_sha256`, and `model_identifier` (or `weight_sha256`). Any mismatch
across compared methods invalidates the comparison table.

---

## Literature & Zero-Hallucination Citation Workflow

Do **not** rely on agent web scraping or LLM memory to build a bibliography.

1. **Discover** with dedicated academic search engines (`Undermind.ai`, `Elicit`,
   `Connected Papers`, `Semantic Scholar`).
2. **Curate** 10–20 anchor papers from the exact target sub-field into **Zotero**.
3. **Ground** the coding/writing agent via `zotero-mcp` so every `.bib` entry
   and factual claim is read from real Zotero metadata/PDFs.
4. **Rule**: Zero hand-typed BibTeX from memory. Run citation verification before
   submission.

---

## Phase-Gated Execution Protocol

Execute phases **strictly in order**. Do not jump to complex method iteration
before Phase 0 and Phase 1 gates pass.

### Phase 0: Repository Setup & Failure Diagnosis (No New Method Yet)
1. Scaffold the repo using `scripts/init_research_repo.py` (or match its layout).
2. Lock `src/eval/` and `src/envs/` with deterministic task splits:
   - Explicitly partition **`dev_N`** (small diagnostic/iteration set) vs.
     **`blind_M`** (held-out evaluation split). **Never tune on `blind_M`.**
3. Run the simplest native baseline (e.g., `Reactive`) on `dev_N`.
4. Inspect real failures and quantify the error taxonomy (e.g., missing external
   information vs. internal context/state retention loss, high-confidence vs.
   low-confidence errors) before designing any new mechanism.

### Phase 1: Information Contract & Simple-Competitor Baselines
1. Fill out `docs/EXPERIMENT_PLAN.md` (see `templates/EXPERIMENT_PLAN.md`):
   - Exact information contract & cost billing rules
   - L1–L4 metrics
   - Full list of simple competing baselines under identical contract
2. Implement and run **all simple competitors** on `dev_N` under identical
   `eval_code_sha256` and `task_list_sha256`:
   - Native reactive baseline
   - Fixed-schedule / periodic baseline
   - Uncertainty / token-entropy gated baseline
   - Single-mechanism ablations (isolating each proposed component)

### Phase 2: Disciplined Method Iteration on `dev_N`
1. Iterate `src/methods/` on `dev_N` only. Keep changes small and hypothesis-driven.
2. Check for **benchmark overfitting**:
   - Reject brittle dataset-specific regex hacks; abstract interfaces cleanly so
     the method transfers to a second benchmark without re-engineering.
   - Check runaway failure modes (e.g., infinite retries/probes) and enforce
     explicit budget caps *before* freezing.
3. Audit paired comparisons via `scripts/verify_ledger.py`.
4. **Freeze Gate**: Once stable on `dev_N`, commit and tag the exact code
   (e.g., `git tag v1.0-frozen`). **Zero tuning after inspecting `blind_M`.**

### Phase 3: Full Blind Evaluation, Ablations & Statistical Testing
1. Run all compared methods from the frozen tag on `blind_M` (and report `dev_N`
   separately if ever shown alongside full-split numbers).
2. Run `scripts/verify_ledger.py` to audit hash equality and compute:
   - L1–L4 summary table
   - Same-input **Paired Ratios** (steps, tokens, wall-clock latency)
   - Win/Loss/Tie breakdown (`ΔWins`, regressions)
   - **Exact McNemar's test** ($p$-value) for paired binary task success
   - **95% Bootstrap Confidence Intervals** over independent task clusters
3. Run component ablations (`w/o component A`, `w/o component B`) under the same
   frozen harness.
4. Validate transfer on a **second public benchmark** (or second model scale).

### Phase 4: Failure Boundaries, Mechanistic Evidence & Submission Polish
1. **Honest Failure-Boundary Sweep**:
   - In synthetic/controlled stress tests, **never stop at 100% toy perfection**.
     Inject realistic imperfections (detector error rate $\epsilon > 0$, high
     action/probe cost multipliers, tight budgets) to map the exact **crossover
     boundary** where the method loses to simpler baselines.
2. **Mechanistic Support (When Applicable)**:
   - Use lightweight frozen probes (e.g., cross-task K-fold linear probes on
     hidden states/representations) rather than hand-wavy post-hoc stories.
   - Never treat steps, heads, or repeated rollouts as independent samples.
3. **Reproducible Vector Figures**:
   - Generate all data figures directly from verified ledger JSON/CSV files via
     Python/SVG scripts (never use image generators for quantitative plots).
4. **Critique Triage & Venue Compliance**:
   - Classify every review/advisor critique using `references/socratic-review-rubric.md`:
     1. *Factual misread* → verify & clarify
     2. *Unclear presentation* → rewrite/reorganize
     3. *Existing data undelivered* → surface into main text/table
     4. *Genuinely missing measurement* → **only this triggers a new experiment**
   - Complete `references/venue-compliance-checklist.md` (Limitations, AI
     Disclosure, double-blind check, verified BibTeX).

---

## Bundled Scripts & References

- `scripts/init_research_repo.py` — Scaffolds a governed research repository with `AGENTS.md`, `docs/EXPERIMENT_PLAN.md`, and locked `src/eval/` starter schema.
- `scripts/verify_ledger.py` — Audits manifest hashes across runs, detects dev/blind overlap, and computes L1–L4 metrics, paired ratios, exact McNemar $p$-values, and 95% Bootstrap CIs.
- `templates/AGENTS.md` — Drop-in governance file separating Architect/Auditor vs. Experiment Runner permissions.
- `templates/EXPERIMENT_PLAN.md` — Structured experiment protocol and evidence map template.
- `references/socratic-review-rubric.md` — Socratic idea stress-testing prompts and 4-bucket critique triage protocol.
- `references/venue-compliance-checklist.md` — ICML / NeurIPS / ICLR / ACL ARR submission compliance checklist.
