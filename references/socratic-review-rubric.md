# Socratic Idea Stress-Testing & Critique Triage Rubric

Use this rubric with your Web LLM Advisor or during internal paper reviews.
**Core Principle**: Do NOT treat simulated LLM review scores ("4/5/6") as an
objective measurement. Use LLMs to expand the space of **strong competing
hypotheses** and **audit questions**, then let verifiable evidence decide.

---

## Part 1: Socratic Idea Stress-Test (Before Writing Complex Code)

Read 10–20 anchor papers in the target subfield first, then answer these 6
adversarial questions honestly:

1. **Minimal Core Proposition**: If a skeptical reviewer only believes *one*
   sentence from this paper, what is that minimal falsifiable claim?
2. **The 10-Line Competitor**: Suppose a smart engineer understands this exact
   problem but refuses to use your main mechanism. What is the simplest 10-line
   baseline they would write? Have you run it under the exact same contract?
3. **Hidden Resource Audit**: Is your method secretly relying on extra context,
   extra forward passes, dataset-specific regexes, or unbilled steps that the
   baseline doesn't get?
4. **Metric Substitution Check**: Are you claiming task-level or system-level
   wins using only proxy metrics (e.g., byte reduction ≠ wall-clock speedup;
   first-token match ≠ long-horizon match; step accuracy ≠ net task gain)?
5. **Explicit Failure Regime**: Under what concrete conditions (noise level,
   budget, horizon length, bandwidth, environment stationarity) does your
   method *lose* to the simplest baseline?
6. **Generalization Stress**: If you remove benchmark-specific string parsing
   and move to a second environment, does the core abstraction still hold?

---

## Part 2: Four-Bucket Critique Triage (Stopping Endless Experiment Creep)

Whenever a human reviewer, co-author, or AI critique raises a concern, classify
it into **exactly one** of these four buckets before touching any code:

| Bucket | Definition | Required Action | New Experiment? |
| :--- | :--- | :--- | :--- |
| **1. Factual Misread** | The critic misread an existing table, appendix, or protocol detail. | Verify against ledger; clarify wording in rebuttal or main text. | **No** |
| **2. Presentation Unclear** | The evidence exists and is sound, but buried in an appendix or poorly framed. | Move key definition/table forward; tighten narrative structure. | **No** |
| **3. Undelivered Existing Data** | The measurement was already logged in `ledger.jsonl` / `runs/`, just never summarized. | Write an analysis script to compute the exact breakdown from existing logs. | **No** |
| **4. Genuinely Missing Measurement** | The critique proposes a valid competing explanation or untested boundary that existing logs cannot settle. | Update `EXPERIMENT_PLAN.md` and run a targeted, hash-locked control experiment. | **Yes** |

> **Discipline Rule**: Never launch a new GPU run for Buckets 1–3. Only Bucket 4
> justifies spending compute or touching a frozen protocol.
