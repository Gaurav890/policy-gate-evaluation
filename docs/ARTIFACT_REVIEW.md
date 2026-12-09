# Artifact review status

This artifact supports **Beyond Block Rates: Measuring Added Protection from Policy Gates in Tool-Using AI Agents**. Read the [main paper](../paper/combined_study/manuscript.pdf) with the [supporting material](../paper/combined_study/supporting_material.pdf), which contains all appendices. The artifact connects recorded proposals, native transition checks and observed conversation outcomes.

**Status:** no artifact DOI has been issued and no IEEE reproducibility badge has been awarded. Existing verification reports document checks performed within the project; they are not an independent replication or an IEEE review. The current check outcomes are recorded separately in `paper/combined_study/manuscript_verification.json`; historical native-replay reports retain their original scope and date.

## Separate IEEE Access artifact review

IEEE Access offers a separate reproducibility review for articles accepted or published in the journal. **Code Available** assesses whether code, data and documentation are sufficiently complete to support reproduction; **Code Reviewed** additionally requires execution producing the described outputs. Artifact submission requires the article, executable materials, instructions, a versioned repository and a persistent DOI. A repository link alone does not satisfy the DOI requirement, and providing an artifact does not guarantee a badge. See the [official reproducibility instructions](https://ieeeaccess.ieee.org/authors/reproducibility/).

Before requesting that review, archive the exact article and artifact version with a persistent DOI and complete the submission's hardware, setup and execution-time details. The current repository has no completed artifact-review submission. No DOI registration or external upload is performed by the reproduction commands.

## Run the two checks

From the repository root, reproduce the numerical results and verify the distributed-file inventory:

```sh
./verify.sh
```

This builds the pinned environment, then verifies saved records and regenerates results with networking disabled. The image build downloads dependencies. It requires no model credentials or new experiments. [REPRODUCING.md](REPRODUCING.md) documents platforms, setup, the native Python alternative and troubleshooting.

Native replay is a separate execution check. After configuring the environment in [NATIVE_REPLAY.md](NATIVE_REPLAY.md), run:

```sh
python -B validation/run.py --output /tmp/policy-native-replay-output
```

That guide also gives the isolated, read-only Docker command. Replay reconstructs the 147 conversations containing blocks and executes all 161 blocked proposals in copies of their preceding native states. It does not reconstruct all 1,152 assigned conversations or generate alternative continuations.

Exact manuscript-source regeneration is optional:

```sh
./verify.sh --check-manuscript
```

This adds a Pandoc 3.8.3 source-comparison check to result verification. PDF compilation is separate; see the [paper build guide](../paper/combined_study/README.md).

## Outputs and supported claims

Numerical outputs are written under `paper/combined_study/reproduced/`. Native outputs are written to the directory passed with `--output`.

| Output | What it supports |
| --- | --- |
| `reproduction.json`, `principal_tables.json`, `principal_tables.md` | Check outcomes and hashes; compact-study counts and retained missingness |
| `paired_effects.csv`, `exploratory_followup.json` | Actor, rule and scenario contrasts; missing-value bounds and explicitly exploratory tests |
| `supporting_tables.json` | Three earlier-study tables reproduced from saved records |
| `engineering_sensitivities.json`, `engineering_missing_assignments.csv` | Post hoc scenario/context tests over all missing-outcome assignments, ungated repeat variation and the block accounting cross-tab |
| `operational_evidence.json` | Observed live-gate model waiting times and response-reported costs, access dates and no-block loss categories |
| `native-replay-audit.json`, `interception-evidence.csv` | Immediate native effects of blocked calls, including 48 violating mutations and 26 native rejections |
| `policy-rule-review.json`, `interception-validation.json` | Separate selected-clause checks, boundary probes and the join from each interception to a changed field |
| `public-refund-partial-proof.json` | Sensitivity to a conservative public-evidence check; recorded gate decisions remain unchanged |
| `validation-summary.json` | Native-run dependency, source and output hashes |

The [evidence guide](ARTIFACT.md) locates inputs and provenance. The [results guide](RESULTS.md) explains denominators and inference limits. The four planned formal comparisons remain withheld, and 65 full-policy judgments remain unresolved. Reproducing the artifact checks the reported evidence; it does not establish general gate effectiveness, full-policy permission or that a particular block caused a completion loss.
