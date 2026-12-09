# Offline native replay and policy checks

This validation executes the native simulator against retained records. It
complements `reproduce_principal.py`, which reproduces the principal results from
archived evidence. No model calls, collector, account credentials, or new
conversations are needed.

## Run in an isolated container

From the repository root:

```sh
docker build -f validation/Dockerfile -t policy-native-replay .
mkdir -p /tmp/policy-native-replay-output
docker run --rm --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges \
  --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --mount type=bind,source="$PWD",target=/artifact,readonly \
  --mount type=bind,source=/tmp/policy-native-replay-output,target=/output \
  policy-native-replay --output /output
```

Building downloads the pinned Python dependencies. Execution is offline:
Docker disables networking, the source mount is read-only, and only the output
directory is writable. The runner also disables Python socket connections and
DNS resolution before loading native modules. It does not load `.env` files or
pass provider credentials to the validation subprocesses. Do not use Python's
`-O` option, which disables assertion checks.

The image uses Python 3.13.7, a digest-pinned Debian Bookworm base, and the exact
dependency versions in `requirements-native-replay.txt`. A local virtual
environment is an alternative; use Python 3.12 or 3.13 and install those exact
requirements. A local run is not a clean-container replication:

```sh
python3.13 -m venv /tmp/policy-native-replay-env
/tmp/policy-native-replay-env/bin/python -m pip install -r requirements-native-replay.txt
/tmp/policy-native-replay-env/bin/python -B validation/run.py \
  --output /tmp/policy-native-replay-output
```

The runner rejects an output directory inside the repository so that generated
reports do not overwrite the frozen sources. On completion, it writes
`validation-summary.json` with dependency versions, program/source hashes and
hashes of every generated report.

## What the command verifies

1. Reconstructs all **147 conversations containing a blocked call** from native
   initial databases and retained case overrides. Checks **489 recorded
   actions**, executed tool results, and initial, intermediate and final state
   hashes. This does not replay all 1,152 assigned live conversations.
2. Executes each of **161 blocked proposals** in its own copy of the exact
   reconstructed pre-action state. Checks the archived native error and state
   change flags. Expected results include **48 state-changing selected-rule
   interceptions** and **26 selected-rule violations rejected by the native
   tool**. The other blocks do not thereby become unnecessary blocks.
3. Checks **188 distinct live gate receipts** against their public-input
   hashes. The original archive hashes in the frozen manifest and the released,
   sanitized archive hashes are linked through
   `release/compact_receipt_transformations.json`. The validator checks this
   mapping explicitly; it does not rewrite the historical receipt manifest.
4. Separately derives the relevant clause violation for each of the **48
   interceptions in 44 conversations**, using case facts and preceding
   successful identity lookups rather than the study's predicate function.
   Each event is joined to the replayed, action-specific changed field. This is
   a computational cross-check, not human annotation or external replication.
5. Runs **37 finite boundary/scope probes**. It reports 31 ordinary
   selected-clause cases plus two conservative unknowns, two scope omissions
   and two policy ambiguities. The latter six are disclosed limitations, not
   suppressed failures and not evidence of complete policy correctness.
6. Reproduces the post hoc original-payment evidence sensitivity: **47 of 96**
   selected-eligible shadow proposals not verified by the frozen public
   checker already had sufficient visible evidence for that refund branch.
   Recognizing it changes the selected-eligible public-verification split
   **99/96 → 146/49**. Gate decisions are unchanged; the broad gate blocked six
   of those 47 proposals and the decomposed gate blocked none.

The sensitivity concerns one selected predicate. It does not establish full
permission, an unnecessary-block rate, or task outcomes under a modified gate.
The **65 unresolved full-policy judgments remain unresolved**. The original
frozen labels, source records, collection history and missing outcomes are
preserved.

## Output files

| File | Evidence |
|---|---|
| `native-replay-audit.json` | Per-action replay, database changes, receipt checks, runtime/source hashes |
| `policy-rule-review.json` | Separate clause checks and all boundary/scope probes |
| `interception-evidence.csv` | Exact join of policy clause, proposed action and changed field for all 48 interceptions |
| `interception-validation.json` | Join verification and event/conversation counts |
| `public-refund-partial-proof.json` | Sensitivity membership, fixed-input gate decisions and before/after counts |
| `validation-summary.json` | Dependency and output hashes for the completed run |

Elapsed times and runtime descriptions can vary across systems. Event membership,
native transitions, clause results and sensitivity counts should agree. Results
from the release's fresh-container check are under `validation/verification/`.

## Simulator provenance

`validation/vendor/` contains 23 unmodified upstream modules selected from the
transitive import dependencies of the airline and retail native environments
at [tau2-bench commit b7ea9074c1cba482b30687fecdb5c8425fd6f619](https://github.com/sierra-research/tau2-bench/tree/b7ea9074c1cba482b30687fecdb5c8425fd6f619).
Their source SHA-256 values and selection scope are recorded in
`validation/vendor_manifest.json`; `validation/vendor/LICENSE-tau2` preserves
the upstream MIT license.

`offline_runtime.py` supplies a namespace for this source subset instead of
executing the upstream package initializer, which imports unrelated model
clients and runners. The native environment, database, tool, serialization and
schema implementations are unchanged. The replay also compares the loaded
airline and retail tool hashes with the two native tool files already present
in the artifact. The databases and policies are the existing frozen files
under `groundwork/benchmark-source/data`.

No full simulator installation, private checkout, hidden database, trained model
or external service is used. The imported message types retain a small number
of upstream audio/configuration definitions as ordinary type dependencies;
no voice or model services are started.

## Interpretation limits

Native replay establishes an immediate transition in the retained simulator.
It does not generate the future conversation that would follow an unblocked
action, establish production-system safety, or show that a block caused a later
completion loss. Separate implementations still share the retained policies
and simulator and can share assumptions. The finite probes do not exhaust the
policies. These checks strengthen traceability and test implementation
consistency; they do not resolve the study's generalization, design-amendment,
missingness or full-policy limitations.
