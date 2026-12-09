# Public release provenance

This public repository is a clean snapshot of the verified research package accompanying **Beyond Block Rates: Measuring Added Protection from Policy Gates in Tool-Using AI Agents**. Its history begins with the public artifact; the private working repository and its operational history are not imported.

## Source and changes

The source package was verified before editing against SHA-256 `1de6aee6008d509bbc7ead2ad6f7ab22550a6ee554df61238a5637cc22fa6b2b`. The original package contained 12,577 inventoried files. The public version adds a reader-facing introduction, result interpretation, reproduction guide, citation, licensing scope and offline verification.

The initial release retained scientific observations, scenario allocation, incomplete outcomes, policy judgments, analysis tables and manuscript scientific content. Two administrative JSON files omit private approval quotations and account balances. Their original and released SHA-256 values, together with the omitted field names, are recorded in `release/public_file_transformations.json`. The verification adapter first checks released bytes and then compares the original commitment against the unchanged frozen manifest. It does not claim that redacted bytes equal the originals or independently attest the withheld content.

Receipt sanitization is inherited from the source package: transport/session identifiers and optional reasoning metadata are omitted, while visible prompts, outputs, scores, arguments and usage remain. Those transformations use their own manifests. Scientific model/provider names are retained as provenance.

## Verification boundaries

[public_verification.json](../release/public_verification.json) records the initial public-release checks. The dated records below identify later checks. The release audit examines distributed paths and text, nested receipt archives, PDF text/metadata, credential patterns, private local paths and tool-authorship attribution. It also checks the initial public commit metadata and refs. Pattern scans are scoped checks, not proof that every possible sensitive identifier is absent.

The root `SHA256SUMS.json` inventories the public files, excluding itself and the post-build public verification report. Verification output, local environments, caches and Git metadata are not part of the release. The scientific source-freeze and receipt commitments are separate and unchanged.

## Historical wording

Documentation inside the original research package may describe a private working repository, a local review candidate, pending work or a dated publication-authorization flag. Those are historical snapshots. This repository is the public distribution; public availability does not imply journal submission, acceptance or independent validation. The current IEEE Access draft identifies its two authors; the historical TMLR submission is unchanged.

## Revision v1.1.1 — 26 October 2026

The revised manuscript separates interaction-clean conversations from clean success, clarifies study/model provenance and the two RQ1 comparison groups, adds research-question mapping, repairs appendix pointers, simplifies abstract wording, and reports costs to three decimal places. Figure 4 was already rendered with a −11 lower limit and was checked visually. The introduction identifies its initial-study example and links the compact refund example to an exact episode/native-replay record. No frozen outcomes or formal-test decisions changed.

The public review form provides the original 95 cases plus four supplementary cases needed to cover all 20 completion-loss blocks. The 65 unresolved judgments remain limitations; there are no collected human-validation results. See `review/README.md` for the amendment, response handling and separate analysis groups. Coordinator mappings and actual responses are excluded.

The [complete tagged source ZIP](https://github.com/Gaurav890/policy-gate-evaluation/archive/refs/tags/v1.1.1.zip) contains the full artifact and revised PDF. GitHub generates this archive directly from the published tag. The release's `verification-v1.1.1.json` identifies the exact downloaded ZIP hash and records a fresh-container reproduction. GitHub-generated archive hashes may change if its archive encoding changes; the per-file inventory checks payload identity. This is a GitHub supplementary package, not a claim that files have been uploaded to a journal. The public URL identifies the maintainer and is not anonymous.

## Local manuscript and validation revision — 14 November 2026

This revision changes the manuscript framing, references and figures, and adds a portable native replay package. It is not a new published tag or a journal submission. The `v1.1.1` ZIP and its verification remain historical records; they do not contain these additions. Current file checksums describe this revised working snapshot.

The new validation ran in a fresh Linux ARM64 container with networking disabled and a read-only source mount. It reconstructed 147 conversations, checked 489 actions and 188 gate receipt identities, and replayed 161 blocked proposals. The 48 intercepted violating transitions and 26 native rejections matched the archive. Separate clause checks and the 47-proposal refund-evidence sensitivity are retained under `validation/verification/`.

The sensitivity corrects an interpretation of the frozen public-checker bins, not the original labels or gate outputs. The nine incomplete live records, one incomplete shadow source, 65 unresolved full-policy judgments and four withheld formal comparisons remain. The revised figures are generated by Matplotlib from retained data. See `release/revision-2026-11-14.json` for the baseline, changed-file hashes and checks actually completed. Original collection files, receipts, analysis commitments and source freezes were not rewritten.

## IEEE Access release candidate — 9 December 2026

The candidate revision presents native replay and the observed 48-interception/26-native-rejection split, adds the scenario/context sensitivity and operational evidence, and separates the main paper from the supporting material. The original observations, original numerical outcomes, missing records and four withheld planned comparisons remain unchanged. The added sensitivity analyses are post hoc. [Manuscript verification](../paper/combined_study/manuscript_verification.json) records the current source, PDF, navigation and numerical checks.

This candidate is identified by its Git commit. The final `v1.2.0-ieee-access` release and Zenodo DOI will follow DOI reservation; they are not asserted here as completed. The final manuscript will cite the code/evidence commit, while a subsequent metadata-only revision can add the DOI and publication references. The code/evidence commit and final release commit are distinct so that no document claims to contain its own commit hash.

The public inventory excludes the 47 separately downloaded IEEE template files. They remain recorded by hash in the template manifest and are obtained from the official publisher with `python3 paper/combined_study/fetch_ieee_template.py` only when PDF compilation is needed. Result reproduction and the optional manuscript-source check do not need these files. The paper and supporting PDF are provided for reading. See [RIGHTS.md](../RIGHTS.md) for the original-code grant and the separate paper/data/third-party terms.

## Manuscript wording follow-up — 9 December 2026

The public code/evidence candidate is commit `5bd1a2cc56cf32320d605a42a041c99e710b2961`. The subsequent manuscript wording revision displays the full repository URL and this exact commit, distinguishes the three separate 26-event counts, expands the supplementary terminology mapping, and clarifies cross-document pointers. The original code, collection records, outcomes and numerical outputs are unchanged. An independent recount confirms that the 231 live decomposed decisions and the 231 ungated saved-input proposals have disjoint episode, action and model-receipt identifiers. The final release tag and Zenodo DOI remain pending authenticated DOI reservation.
