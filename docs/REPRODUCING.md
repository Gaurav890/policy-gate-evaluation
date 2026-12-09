# Reproducing the principal results

Read the [main paper](../paper/combined_study/manuscript.pdf) for the measurement method and principal results, and the [supporting material](../paper/combined_study/supporting_material.pdf) for all appendices. The [artifact review note](ARTIFACT_REVIEW.md) maps reproduction outputs to claims and records the status of a possible separate IEEE Access artifact review.

## Docker: one command

From the repository root:

```sh
./verify.sh
```

The script builds the pinned result environment and runs checksum verification followed by `paper/combined_study/reproduce_principal.py`. Dependencies are downloaded during the image build. Execution uses `--network none`, requires no credentials and cannot make model calls.

The result environment uses Python 3.13.7 and NumPy 2.3.5. It follows Docker's native platform, including x86-64 (`linux/amd64`) and Apple Silicon (`linux/arm64`); no ARM emulation is required on an x86-64 host. The Python image is pinned to a multi-architecture manifest digest. Pandoc is not installed or invoked for result verification, so a host installation of Pandoc 3.1.3, another version, or no Pandoc does not affect this command. Output is written to `paper/combined_study/reproduced/`, which is ignored by Git.

To select a platform explicitly:

```sh
./verify.sh --platform linux/amd64
```

Only selecting a platform different from the host requires corresponding Docker emulation or a remote builder/runner.

The command verifies 1,152 live records, 384 shadow source records, 6,625 sanitized compact receipts and the 121-file source freeze. It then rederives nine compact empirical tables, three earlier-study tables, 560 descriptive paired rows and four exploratory actor contrasts. All numerical comparisons and evidence-integrity checks run by default. Manuscript regeneration is a separate optional check below.

## Existing Python environment

Use Python 3.13.7 and the pinned numerical dependency:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-principal.txt
python release/verify_inventory.py
python paper/combined_study/reproduce_principal.py
```

Only dependency installation needs network access. Pandoc is not required. `paper/combined_study/reproduced/reproduction.json` records checks, output hashes, and whether manuscript sources were also checked. Running from a fresh checkout verifies the distributed inputs before regeneration. `./reproduce.sh` is a native compatibility wrapper for inventory and principal-result verification; `./verify.sh` runs those checks in the pinned Docker environment.

## Optional exact manuscript-source check

```sh
./verify.sh --check-manuscript
```

This runs all result checks and then compares regenerated manuscript sources with the distributed versions. It selects the separate `manuscript` Docker stage with Pandoc **3.8.3**; Linux amd64 and arm64 binaries are selected for the requested architecture and verified against their published [release asset digests](https://api.github.com/repos/jgm/pandoc/releases/tags/3.8.3). The default `results` stage contains no Pandoc. Platform selection can be combined with this option.

With Python 3.13.7, NumPy 2.3.5 and Pandoc 3.8.3 already installed:

```sh
python paper/combined_study/reproduce_principal.py --check-manuscript
```

The optional check rejects a missing or different Pandoc version with an explicit setup message. This preserves exact text-source comparison without making result reproduction depend on a document converter. It does not claim byte-identical PDF rendering.

## Paper rendering

The paper is distributed as two PDFs:

- [paper/combined_study/manuscript.pdf](../paper/combined_study/manuscript.pdf): main text, principal figures and references.
- [paper/combined_study/supporting_material.pdf](../paper/combined_study/supporting_material.pdf): all appendices, including execution details, additional analyses and earlier studies.

The [supporting-material wrapper](../paper/combined_study/supporting_material.tex) renders the same generated [manuscript_appendix.tex](../paper/combined_study/manuscript_appendix.tex) produced from the scientific source. The [build guide](../paper/combined_study/README.md) describes optional figure and PDF rendering. Plotting dependencies are separate in `requirements-figures.txt`. The official IEEE Access class requires pdfLaTeX and BibTeX; Tectonic/XeTeX cannot compile its pdfTeX-specific color commands. Numerical verification does not compile either PDF.

The public artifact excludes the 47 publisher-supplied class, bibliography, font and layout files. Install them only if rendering PDFs:

```sh
python paper/combined_study/fetch_ieee_template.py
```

This separate network step downloads the pinned official archive, verifies its checksum and all 47 member hashes, and retains matching local files without overwriting mismatches. Use `--archive /path/to/ACCESS_latex_template_20260513-1-1.zip` for an already downloaded copy. The [template manifest](../paper/combined_study/ieee_access_template.json) identifies the exact source and hashes; [RIGHTS.md](../RIGHTS.md) explains the separate publisher terms. Neither `./verify.sh` nor `--check-manuscript` downloads or requires these assets. Missing assets affect PDF compilation only; existing assets are checked for integrity during source regeneration.

## Troubleshooting

- Docker unavailable: start Docker or use the native Python instructions.
- Architecture error: omit `--platform` to use the host platform, or configure emulation for an explicitly selected foreign architecture.
- Pandoc missing or a different version: ordinary result verification still works. Use `./verify.sh --check-manuscript` for the pinned optional manuscript environment.
- Checksum failure: inspect local changes and retry from a fresh checkout. Do not regenerate checksums to conceal altered evidence.
- A prospective or collection script asks for credentials: use the offline reproduction entry point, `./verify.sh`.

New paid experiments require separate planning, credentials and funding. They are not needed to inspect or reproduce this artifact.

## Native transition validation

The principal checks recount saved results. To execute all 161 blocked proposals in reconstructed native states, use the separate [offline native replay instructions](NATIVE_REPLAY.md). The package includes a digest-pinned container, unmodified licensed native modules, source checksums, separate clause checks and the post hoc refund-evidence sensitivity. The fresh-container result is recorded in `validation/verification/container-run.json`. No new collection or model calls occur.

## Additional post hoc evidence

The default command also checks `build_engineering_sensitivities.py`, its independent exact-test validation, and `build_operational_evidence.py`. The outputs retain all 256 joint assignments of missing binary outcomes, the five discordant ungated repeat pairs, live-block policy/native cross-tabs, distinct proposals, completion after blocks, and live gate-model time/cost summaries. These analyses do not replace the original withheld tests or modify missing records. PDF compilation is separate from source regeneration and requires pdfLaTeX for the official IEEE Access class; see the [paper build instructions](../paper/combined_study/README.md).
