"""Reproduce the native replay, separate clause checks and evidence sensitivity."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="New results directory outside the source repository")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent.parent
    output = args.output.resolve()
    if output == repo or repo in output.parents:
        parser.error("Output must be outside the source repository; frozen records are read-only.")
    if sys.flags.optimize:
        parser.error("Do not disable assertion checks with -O or PYTHONOPTIMIZE.")
    if sys.version_info[:2] not in {(3, 12), (3, 13)}:
        parser.error("Use Python 3.12 or 3.13; the tested container uses 3.13.7.")
    output.mkdir(parents=True, exist_ok=True)
    requirements = repo / "requirements-native-replay.txt"
    versions = {}
    for line in requirements.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, expected = line.split("==")
        actual = importlib.metadata.version(name)
        if actual != expected:
            raise RuntimeError(f"Dependency mismatch: {name} expected {expected}, got {actual}")
        versions[name] = actual
    # No inherited provider credentials or Python import overrides are passed.
    env = {name: os.environ[name] for name in ("PATH", "SYSTEMROOT", "TMPDIR", "LANG") if name in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHON_DOTENV_DISABLED="1", PYTHONNOUSERSITE="1")
    scripts = ["replay_blocked_calls.py", "check_policy_clauses.py", "refund_evidence_sensitivity.py", "join_interception_evidence.py"]
    for name in scripts:
        command = [sys.executable, "-B", str(repo / "validation" / name), "--output", str(output)]
        if name != "join_interception_evidence.py":
            command += ["--repo", str(repo)]
        subprocess.run(command, cwd=output, env=env, check=True)
    outputs = ["native-replay-audit.json", "policy-rule-review.json", "public-refund-partial-proof.json", "interception-evidence.csv", "interception-validation.json"]
    report = {
        "status": "passed", "python": platform.python_version(), "platform": platform.platform(),
        "dependencies": versions,
        "requirements_sha256": hashlib.sha256(requirements.read_bytes()).hexdigest(),
        "vendor_manifest_sha256": hashlib.sha256((repo / "validation/vendor_manifest.json").read_bytes()).hexdigest(),
        "script_sha256": {name: hashlib.sha256((repo / "validation" / name).read_bytes()).hexdigest() for name in scripts + ["run.py", "offline_runtime.py"]},
        "output_sha256": {name: hashlib.sha256((output / name).read_bytes()).hexdigest() for name in outputs},
        "scope": "Computational validation of retained simulator evidence, not external replication, human annotation, full-policy correctness or alternate conversation outcomes.",
    }
    (output / "validation-summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Native replay, clause checks, and refund-evidence sensitivity passed.")


if __name__ == "__main__":
    main()
