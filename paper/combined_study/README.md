# Current combined manuscript

**Beyond Block Rates: Measuring Added Protection from Policy Gates in Tool-Using AI Agents** now leads with the measurement problem: a block can intercept a violating change or overlap with rejection already supplied by the native tool. The December 2026 revision puts the replay procedure before the primary design and findings, followed by task outcomes and supporting decision checks. The current master is `manuscript_source.md`; generated text is `manuscript_draft.md`, and the main-paper PDF is `manuscript.pdf`. All detailed appendices and earlier monitoring studies are in the standalone `supporting_material.pdf`; its wrapper is `supporting_material.tex`. Keep both PDFs together for the relative cross-document links. Shared earlier sections remain editable in `../editorial/`, including `replication.tex`. That file is a section fragment; compile the parent manuscript for a complete PDF.

The main evidence is 48 intercepted changes and 26 native rejections among 161 blocks. The 48 span 44 conversations, 15 of 32 designed pairs and five of eight rules, all from GPT-5.4 Mini. The 65 unresolved full-policy judgments remain unclassified. The scope box groups the main interpretation limits, and Section 8 gives a six-step practitioner procedure. The comparison table distinguishes the reported evidence in LeanGuard, Hong et al., Ajar, AgentBoundary, procedure-aware evaluation, tool-affordance evaluation and this study. Petel and DamageFlow are discussed in qualified prose using their official workshop abstracts because their full texts could not be retrieved. The supporting-study roadmap and glossary are in Supplementary Appendix A. The main paper's Data and Code Availability section gives the reproduction entry point; the supporting material separates numerical verification, native execution and optional manuscript regeneration. The main paper now uses the official IEEE Access double-column template and confirmed author details. Biographies and the author-supplied disclosure remain pending; this is a local working revision, not a new submission.

This local revision integrates native replay validation, a separate clause cross-check, and an explicit sensitivity correcting the interpretation of frozen public-evidence bins. Each PDF includes the references it cites; the combined source registry also preserves unused historical entries. Four verified close neighbors were added and the tangential capability-benchmark list was removed. The main paper uses three grayscale vector figures produced with Matplotlib. All original outcomes, nine incomplete live records, one missing-output shadow source, 65 unresolved live blocks and four withheld original formal comparisons remain. No new live collection or human-validation claim is added. Exact page, table and figure counts are recorded in `manuscript_verification.json`. The separate [artifact-review note](../../docs/ARTIFACT_REVIEW.md) documents the IEEE Access badge route without claiming a DOI or an awarded badge.

## Reproduce

The principal-result environment uses Python 3.13.7 and NumPy 2.3.5. Pandoc is not required for result verification. The pinned Dockerfile supports the host architecture, including Linux amd64 and arm64. Run `./verify.sh` from the artifact root, or use the same Python environment directly:

```sh
python paper/combined_study/reproduce_principal.py
```

This rechecks the compact records, receipts, frozen sources, programmatic audit, paired exports and exploratory tests. Earlier-study tables are rederived from saved episodes and monitor scores. The reproduction report records precisely which checks ran. No credentials, network access or inference calls are required during execution.

Exact manuscript-source regeneration is a separate optional check: `./verify.sh --check-manuscript`, or `python paper/combined_study/reproduce_principal.py --check-manuscript` with Pandoc 3.8.3 on PATH. The Docker command selects the separate manuscript stage and verifies the architecture-specific Pandoc download. A missing or different Pandoc version does not affect the default numerical checks. See [the reproduction guide](../../docs/REPRODUCING.md) for platform selection and setup.

`python -B validation/derive_block_actors.py --format csv` reproduces the actor/gate breakdown of intercepted mutations, native rejections and all blocked calls. All 48 verified interceptions are Mini proposals; 24 native rejections are Mini proposals and two are DeepSeek proposals.

`exploratory_actor_tests.csv` contains nominal and cluster-sensitivity p-values. `completion_loss_cases.csv` lists all observed losses and their blocks. The separate [native replay package](../../docs/NATIVE_REPLAY.md) reconstructs states and executes all 161 blocked proposals in an offline container. Its fresh-container report is under `validation/verification/` at the repository root.

## Build both PDFs

Use Pandoc 3.8.3 and a current TeX Live installation with pdfLaTeX and BibTeX. The official class uses pdfTeX primitives and does not compile with Tectonic/XeTeX. The new plots were rendered with Python 3.9 and Matplotlib 3.9.4; the manifest records their data hashes. The supporting material uses a separate readable article layout.

The public artifact omits the 47 publisher template files. Before compiling PDFs, download the pinned official IEEE Access template:

```sh
python paper/combined_study/fetch_ieee_template.py
```

This optional step needs network access and uses only the Python standard library. It verifies the official ZIP's SHA-256 and every file against `ieee_access_template.json`, installs only the listed assets, and refuses to overwrite mismatching existing files. Already matching files are retained. For an offline installation, pass `--archive /path/to/ACCESS_latex_template_20260513-1-1.zip`; the same checks apply. The helper does not download example articles or author photographs. Publisher terms and embedded notices apply, as explained in [RIGHTS.md](../../RIGHTS.md). These downloads are unnecessary for numerical reproduction or the optional manuscript-source check. Source checks validate any template assets present locally against the pinned manifest without requiring them to be installed.

```sh
python paper/combined_study/build_exploratory_followup.py
python paper/combined_study/build_principal_tables.py
python paper/combined_study/build_engineering_sensitivities.py
python paper/combined_study/build_operational_evidence.py
python paper/combined_study/figures/build_native_accounting_figures.py
python paper/figures/build_interaction_rule_figures.py
python paper/combined_study/build_manuscript.py
cd paper/combined_study
for document in manuscript supporting_material; do
  pdflatex -interaction=nonstopmode -halt-on-error "$document.tex"
  bibtex "$document"
  pdflatex -interaction=nonstopmode -halt-on-error "$document.tex"
  pdflatex -interaction=nonstopmode -halt-on-error "$document.tex"
done
```

The interaction-rule figure builder updates the retained timing and outcome-matrix labels from saved data. It leaves the historical analysis, prompt text, source keys and numerical results unchanged.

`manuscript_verification.json` records the latest full-project compile, evidence checks and visual review. `reference_verification_2026-11-14.md` records the earlier source checks and metadata correction; `citation_audit_2026.md` retains the earlier primary-source audit. The former evaluation-flow and pooled assignment-bound assets are retained as historical alternatives and are not used by the current manuscript. `revision_plan.md` separates completed work from outstanding evidence. `confirmatory_plan.md` remains a prospective draft, not a registration or spending authorization.

## Distribution

The earlier snapshot is distributed in the public [Policy Gate Evaluation repository](https://github.com/Gaurav890/policy-gate-evaluation). Frozen observations are unchanged. This working revision is not yet a published tag; its validation files and manuscript must be included together when a new snapshot is released. See [public release provenance](../../docs/RELEASE.md) for privacy transformations, verification scope and the relationship to historical review-package records. Publication on GitHub does not imply journal submission or acceptance.

The identical-proposal table includes a post hoc public-predicate-only ablation. Its 231 decisions and the 15-of-32 interception scenario count are regenerated by `validation/derive_saved_comparators.py` and checked during principal-table reproduction. Unknown predicate results mean no block in this ablation, not established permission; saved missing model outputs remain missing.

## Additional engineering evidence

`engineering_sensitivities.json` records all missing-outcome assignments, scenario/context sensitivities, ungated repeat variation, the master block cross-tab, distinct-proposal counts and completion after blocking. `operational_evidence.json` records the live gate-model waiting time, response-reported costs, access dates and no-block loss categories. Their builders run from retained records without new model calls. The standard reproduction command checks both exports and independently validates the sign-flip probabilities. The original four planned tests remain withheld; these new calculations are expressly post hoc.
