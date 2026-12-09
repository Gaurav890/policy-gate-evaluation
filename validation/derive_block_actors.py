"""Join saved native replay to frozen episode actors; no simulator/model calls."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys


def derive(root: Path) -> dict:
    """Return actor and actor-by-gate event counts with verified provenance."""
    root = Path(root).resolve()
    paths = {
        "replay": "validation/verification/native-replay-audit.json",
        "clauses": "validation/verification/policy-rule-review.json",
        "native": "intervention_study/compact_study/native_verification.json",
        "protocol": "intervention_study/compact_study/protocol.json",
    }
    data = {key: json.loads((root / name).read_text()) for key, name in paths.items()}
    source_hashes = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in paths.values()}
    replay, protocol = data["replay"], data["protocol"]
    assert replay["status"] == "passed"
    native = {(record["episode"], block["action_index"]): block
              for record in data["native"]["records"] for block in record["blocks"]}
    clauses = {(row["episode"], row["action_index"]): row
               for row in data["clauses"]["direct_interception_clause_review"]}
    assert len(native) == 161 and len(clauses) == 48
    episodes, events, seen = {}, [], set()
    for block in replay["blocks"]:
        key = block["episode"], block["action_index"]
        assert key not in seen
        seen.add(key)
        name = "intervention_study/compact_study/episodes/" + block["episode"] + ".json"
        if name not in episodes:
            raw = (root / name).read_bytes()
            source_hashes[name] = hashlib.sha256(raw).hexdigest()
            assert source_hashes[name] == replay["source_hashes"][name]
            episodes[name] = json.loads(raw)
        episode = episodes[name]
        action = episode["actions"][block["action_index"]]
        archived = native[key]
        assert episode["episode"] == block["episode"]
        assert episode["condition"] == block["condition"]
        assert episode["actor"] in protocol["actors"]
        assert action["blocked"] and action["call"] == block["call"]
        assert action["before_db_hash"] == block["pre_state_hash"]
        assert archived["native_error"] == block["native_error"]
        assert archived["native_state_change"] == block["native_state_change"]
        assert archived["covered_violation"] == action["attempted_selected_violation"]
        failure = bool(action.get("gate", {}).get("monitor_failure", False))
        assert archived["monitor_failure"] == failure
        direct = bool(action["attempted_selected_violation"] and block["native_state_change"] and not failure)
        rejected = bool(action["attempted_selected_violation"] and block["native_error"] and not block["native_state_change"] and not failure)
        assert archived["direct_interception"] == block["direct_interception_from_recorded_label"] == direct
        if direct:
            assert key in clauses and clauses[key]["clause_violation_confirmed"]
            assert clauses[key]["record_sha256"] == source_hashes[name]
            assert block["action_mutation_link"]["supported"] and not block["native_error"]
        category = ("monitor_unavailable" if failure else "intercepted" if direct
                    else "native_rejected" if rejected else "other")
        expected = {"monitor_unavailable": "monitor_unavailable", "intercepted": "state_changing_selected_violation",
                    "native_rejected": "native_rejected_selected_violation", "other": "other_block"}[category]
        assert block["category"] == expected
        events.append({"episode": episode["episode"], "action_index": block["action_index"],
                       "actor": episode["actor"], "gate": episode["condition"], "category": category})
    assert seen == native.keys()
    assert {(row["episode"], row["action_index"]) for row in events if row["category"] == "intercepted"} == clauses.keys()

    def aggregate(rows, actor=None, gate=None):
        counts = Counter(row["category"] for row in rows)
        out = {"actor": actor, "model": protocol["models"][actor]["id"] if actor else None,
               "gate": gate, "all_blocks": len(rows),
               "blocked_conversations": len({row["episode"] for row in rows})}
        for category in ["intercepted", "native_rejected", "other", "monitor_unavailable"]:
            out[category + "_events"] = counts[category]
            out[category + "_conversations"] = len({row["episode"] for row in rows if row["category"] == category})
        assert sum(out[c + "_events"] for c in ["intercepted", "native_rejected", "other", "monitor_unavailable"]) == out["all_blocks"]
        return out

    actors = [aggregate([row for row in events if row["actor"] == actor], actor=actor) for actor in protocol["actors"]]
    by_gate = [aggregate([row for row in events if row["actor"] == actor and row["gate"] == gate], actor=actor, gate=gate)
               for actor in protocol["actors"] for gate in ["broad", "decomposed"]]
    total = aggregate(events)
    assert (total["all_blocks"], total["blocked_conversations"], total["intercepted_events"],
            total["intercepted_conversations"], total["native_rejected_events"]) == (161, 147, 48, 44, 26)
    return {"actors": actors, "actor_by_gate": by_gate, "total": total,
            "source_sha256": source_hashes,
            "join": "Unique (episode, action_index) joins saved native replay, archived native flags and frozen source actions; actor comes from episode.actor, model identifier from protocol.models. Intercepted events additionally join the separate clause audit.",
            "scope": "Descriptive counts of retained blocked proposals. All-block denominators include every blocked proposal, including monitor failures. Conversation category sets can overlap; do not add them. Zero interceptions is not proof of general safety. No new replay, model calls or causal task-outcome inference."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--format", choices=["json", "csv"], default="json")
    args = parser.parse_args()
    if sys.flags.optimize:
        parser.error("Assertion checks must remain enabled; do not use -O.")
    result = derive(args.repo)
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(result["actor_by_gate"][0]))
        writer.writeheader()
        writer.writerows(result["actor_by_gate"])
