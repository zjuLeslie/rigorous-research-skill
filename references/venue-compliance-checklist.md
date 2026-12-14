# Top-Venue Submission Compliance Checklist

Verify every item below before uploading a camera-ready or review PDF to
ICML, NeurIPS, ICLR, or ACL Rolling Review (ARR).

## 1. Scientific Integrity & Reproducibility
- [ ] **Hash-Verified Tables**: Every number in main tables traces directly to an
      audited `manifest.json` + `ledger.jsonl` run with matching `eval_code_sha256`
      and `task_list_sha256`.
- [ ] **Zero Dev/Blind Leakage**: Any tasks used for iterative debugging/tuning
      (`dev_N`) are cleanly excluded from—or explicitly separated from—blind
      test metrics (`blind_M`).
- [ ] **Paired Statistics**: Primary comparisons report same-input paired ratios,
      win/loss/regression counts, and significance over independent task units
      (e.g., exact McNemar $p$-value, 95% Bootstrap CI).
- [ ] **Honest Failure Boundaries**: Negative results and crossover regimes where
      baselines outperform the proposed method are reported clearly.
- [ ] **Reproducible Plots**: All quantitative figures are generated directly
      from verified data files via code (Python/SVG/PDF); no AI-generated
      raster images are used for experimental results.

## 2. Bibliography & Zero-Hallucination Audit
- [ ] **100% Grounded `.bib`**: Every entry in `references.bib` was exported
      from Zotero / official publisher / arXiv metadata (zero LLM-synthesized
      citations).
- [ ] **Cross-Check Every Cited Claim**: All baselines, dataset sizes, and prior
      paper descriptions match the actual text of the cited PDFs.

## 3. Double-Blind Anonymity & Workplace Compliance
- [ ] **No Author/Org Leakage**: Removed author names, affiliations, grant IDs,
      personal GitHub usernames, local machine paths (e.g., `C:\Users\...`), and
      non-anonymized repo links from PDF, metadata, and supplementary ZIP.
- [ ] **No Proprietary Data**: 100% public benchmarks and open-license assets;
      zero employer/internal business data or proprietary prompts.

## 4. Venue-Specific Desk-Reject Prevention
- [ ] **ICML**:
  - Verify Abstract & Full Paper deadlines (AoE) and OpenReview profiles.
  - Check **Contribution Type** selection matches paper framing.
  - Include mandatory **Generative AI Disclosure** statement detailing how AI
    tools assisted coding/writing and how all results/citations were verified.
  - Include required **Impact Statement**; verify US Letter 8-page main body.
- [ ] **ACL / EMNLP (ARR)**:
  - Include dedicated **`Limitations`** section immediately after Conclusion
    (omitting it triggers automatic desk rejection).
  - Use **A4** two-column official `acl.sty` template (8 pages long / 4 pages short).
  - Complete the **Responsible NLP Checklist** honestly (including AI writing/code disclosure).
- [ ] **NeurIPS / ICLR**:
  - Complete the official Paper Checklist and verify exact page/margin limits.
