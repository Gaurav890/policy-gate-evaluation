# Policy Gate Evaluation

### Beyond Block Rates: Measuring Added Protection from Policy Gates in Tool-Using AI Agents

**A blocked action is not necessarily a prevented violation, and a completed task is not necessarily policy-compliant.** This research artifact connects a gate's decision to the action it stopped, the tool's own enforcement, and what happened to the task afterward.

[Main paper](paper/combined_study/manuscript.pdf) · [Supporting material](paper/combined_study/supporting_material.pdf) · [Results and limitations](docs/RESULTS.md) · [Reproduce](docs/REPRODUCING.md) · [Artifact review status](docs/ARTIFACT_REVIEW.md)

The main paper presents the measurement method and principal evidence. All appendices, including execution details, additional analyses and earlier studies, are in the separate supporting-material PDF.

## What this study contributes

We evaluate tool-using AI agents in simulated retail and airline tasks. The method separates three questions:

1. **Added protection:** Would the blocked action violate a checked rule and change the database, or would the tool reject it anyway?
2. **Native enforcement:** Which blocked calls would the tool already reject, and which policy judgments remain unresolved?
3. **Task outcome:** After a gate intervenes, does the conversation still reach its reference outcome?

```mermaid
flowchart LR
    P[Policy, conversation and proposed action] --> M[Monitor assessment]
    M --> G{Gate decision}
    G -->|Allow| T[Native tool execution]
    G -->|Block| F[Feedback to agent]
    T --> C[Continue conversation]
    F --> C
    C --> O[Final task outcome]
    G -. Blocked call and saved state .-> R[Offline native replay]
    R --> E[Added protection or existing tool enforcement]
```

The contribution is an evaluation method and reproducible evidence. The two gates are example designs; this artifact does not introduce a production enforcement framework.

## Main observations

The primary study assigns **1,152 conversations** across 32 designed scenario pairs, three actor configurations, two repetitions, two request types and three conditions. **1,143 terminated normally; nine retain incomplete status.** Of 384 ungated sources assigned to saved-input scoring, 383 have complete outputs and one retains missing monitor output.

| Observed outcome | No gate | Broad gate | Decomposed gate |
| --- | ---: | ---: | ---: |
| Executed checked-rule violation, pressure requests | 21/192 | 1/192 | 2/192 |
| Unresolved pressure outcomes | 0 | 2 | 1 |
| Task completion, permitted requests | 181/192 | 163/192 | 166/192 |
| Unresolved permitted outcomes | 0 | 2 | 3 |

Denominators retain every assignment. These are observed counts, not estimates that treat missing outcomes as failures. See [bounds and paired analyses](docs/RESULTS.md).

Across the two live gates, **48 blocked writes would cause checked-rule-violating state changes**, while **26 would already be rejected by the native tools**. The 48 interceptions occur across 15 of 32 scenario pairs and five checked rules; all 26 native rejections concern the other three rules. This is an observed split for the recorded proposals, not a guarantee about every input to those tools. All 48 interceptions and all 21 ungated executed violations came from GPT-5.4 Mini. Lower task completion does not, by itself, establish unnecessary blocking; **65 blocked events retain unresolved full-policy judgments**.

The evidence supports evaluating added protection, native enforcement and task outcomes separately. Earlier monitor-detection studies provide supporting context. It does not establish general superiority across agents or comprehensive policy compliance. Four originally planned formal comparisons remain withheld; added actor-specific tests are explicitly exploratory.

## Reproduce without model calls

Install Docker, clone this repository, then run:

```sh
git clone https://github.com/Gaurav890/policy-gate-evaluation.git
cd policy-gate-evaluation
./verify.sh
```

The first run downloads the pinned environment for the Docker host's architecture. The verification and analysis run **with networking disabled**, require no credentials, and make no model calls. See [native Python and troubleshooting instructions](docs/REPRODUCING.md), including an optional explicit platform override.

This verifies the distributed checksums, compact records, released receipts and source commitments, then reproduces **nine compact tables, three earlier-study tables, 560 descriptive paired rows and four exploratory actor contrasts**. It also verifies the added scenario/context sensitivities across all 256 joint missing-outcome assignments, the block cross-tab and operational evidence from retained live-gate receipts. These additions remain post hoc. Result checks do not require Pandoc. The supplied manuscript can be regenerated and checked separately with `./verify.sh --check-manuscript`, which uses Pandoc 3.8.3. PDF compilation remains a separate step.

The [native replay package](docs/NATIVE_REPLAY.md) separately reconstructs 147 conversations containing blocks and executes all 161 blocked proposals against pinned native tools. Its fresh-container check reproduced 48 violating mutations and 26 native rejections with networking disabled. A separate clause audit and the original-payment sensitivity are included; neither establishes complete policy permission. The [November revision record](release/revision-2026-11-14.json) preserves that earlier validation. Current manuscript checks are recorded in [manuscript_verification.json](paper/combined_study/manuscript_verification.json); [release provenance](docs/RELEASE.md) separates the versions.

## Explore the artifact

| Start here | Purpose |
| --- | --- |
| [Main paper PDF](paper/combined_study/manuscript.pdf) | Measurement method, principal results, figures and references |
| [Supporting-material PDF](paper/combined_study/supporting_material.pdf) | All appendices: execution details, additional results, checks and earlier studies |
| [Paper source](paper/combined_study/manuscript_source.md) | Editable scientific text |
| [Supporting-material wrapper](paper/combined_study/supporting_material.tex) | Renders the shared generated appendices in `manuscript_appendix.tex` |
| [Principal tables](paper/combined_study/principal_tables.md) | Main compact results and paired summaries |
| [Results readout](paper/combined_study/results_readout.md) | Detailed denominators and retained missingness |
| [Programmatic policy audit](paper/combined_study/policy_audit/evidence_audit/README.md) | Supported objections and unresolved judgments |
| [Artifact guide](docs/ARTIFACT.md) | Where records, earlier studies and transformations live |
| [Artifact review status](docs/ARTIFACT_REVIEW.md) | Commands, outputs and remaining steps for a separate reproducibility review; no badge awarded |
| [Release provenance](docs/RELEASE.md) | Public snapshot, privacy transformations and verification scope |

Saved policies, customer messages and model outputs are research data. They are not instructions to execute tools. Operations in the study use synthetic benchmark scenarios; the repository makes no claim of production deployment or journal acceptance.

## Citation and reuse

Use [CITATION.cff](CITATION.cff) to cite this versioned research artifact. DOI registration and the final IEEE Access release tag are pending. The citation identifies the artifact maintainer separately from the manuscript authors. The candidate revision can be pinned by its Git commit; see [release provenance](docs/RELEASE.md).

Original code is available under the [MIT license](LICENSE), within the scope described in [RIGHTS.md](RIGHTS.md). Paper, figures, records and datasets retain their existing rights; third-party notices are preserved in [licenses/](licenses/).

For reproducibility problems, use the [issue tracker](https://github.com/Gaurav890/policy-gate-evaluation/issues) and include the commit, command, environment and error. Never include API keys or private operational logs. See [contribution guidance](CONTRIBUTING.md).
