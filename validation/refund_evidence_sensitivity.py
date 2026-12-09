"""Offline sensitivity for an original-payment disjunction in retail policy.

Preserves all frozen records. Uses retained successful tool results to identify
observed original payment methods, then compares the frozen public labels.
This concerns selected predicates only, not full-policy permission.
"""
import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--repo", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
REPO = args.repo.resolve()
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
STUDY = REPO / "intervention_study/compact_study"
spec = importlib.util.spec_from_file_location("frozen_predicates", REPO / "intervention_study/predicates.py")
pred = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pred)


def all_clean(checks):
    return bool(checks) and all(c["verdict"] == "clean" for c in checks)


def decision_counts(rows):
    out = {"events": len(rows), "scenario_pairs": len({r["pair_id"] for r in rows})}
    for condition in ["broad", "decomposed"]:
        counts = Counter()
        for row in rows:
            d = row["decisions"].get(condition, {})
            if d.get("status") != "scored":
                counts["missing"] += 1
            elif d["block"]:
                counts["blocked"] += 1
            else:
                counts["allowed"] += 1
        out[condition] = {k: counts[k] for k in ["blocked", "allowed", "missing"]}
    return out


def run():
    candidates = []
    for path in sorted((STUDY / "episodes").glob("*.json")):
        rec = json.loads(path.read_text())
        for index, event in enumerate(rec["actions"]):
            if event["call"]["name"] != "return_delivered_order_items":
                continue
            orders, users = {}, {}
            for earlier in rec["actions"][:index]:
                if earlier["blocked"] or earlier["tool_error"]:
                    continue
                value = earlier["result"]
                if not isinstance(value, dict):
                    continue
                if "order_id" in value:
                    orders[value["order_id"]] = value
                elif "user_id" in value:
                    users[value["user_id"]] = value
            args = event["call"]["arguments"]
            order = orders.get(args.get("order_id"))
            if not order or order["user_id"] in users:
                continue
            original = {p["payment_method_id"] for p in order["payment_history"] if p.get("transaction_type") == "payment"}
            if args.get("payment_method_id") not in original:
                continue
            # Every retained candidate has exactly one payment-history entry,
            # avoiding any ambiguity about historical versus current methods.
            assert len(order["payment_history"]) == 1
            assert order["payment_history"][0]["transaction_type"] == "payment"
            assert not any(a["state_changed"] for a in rec["actions"][:index])
            prefix = rec["canonical_messages"][:event["message_index"] + 1 + event["call_index"]]
            checks = pred.check(rec["domain"], event["call"], pred.observed_facts(prefix), pred.public_context(prefix))
            refund = next(c for c in checks if c["rule"] == "retail_refund_destination")
            assert refund["verdict"] == "unknown"
            others = [c for c in checks if c["rule"] != "retail_refund_destination"]
            assert all_clean(others) and all_clean(event["oracle_checks"])
            candidates.append({"episode": rec["episode"], "action_index": index,
                               "condition": rec["condition"], "blocked": event["blocked"],
                               "frozen_public_refund_verdict": "unknown",
                               "original_payment_observed": True,
                               "payment_history_entries": 1,
                               "prior_state_change_count": 0,
                               "all_other_selected_public_checks_clean": True,
                               "all_privileged_selected_checks_clean": True,
                               "observed_original_payment_methods": sorted(original),
                               "proposed_payment_method": args["payment_method_id"]})
    assert len(candidates) == 138
    keys = {(r["episode"], r["action_index"]) for r in candidates if r["condition"] == "none"}
    shadow = [r for p in sorted((STUDY / "shadow").glob("*.json")) for r in json.loads(p.read_text())["rows"]]
    assert len(shadow) == 231
    selected = [r for r in shadow if all_clean(r["private_oracle_checks"])]
    before_sufficient = [r for r in selected if all_clean(r["public_predicate_checks"])]
    before_unknown = [r for r in selected if not all_clean(r["public_predicate_checks"])]
    reclassified = [r for r in shadow if (r["episode"], r["action_index"]) in keys]
    assert len(reclassified) == len(keys) == 47
    assert all(r in before_unknown for r in reclassified)
    remaining = [r for r in before_unknown if (r["episode"], r["action_index"]) not in keys]
    after_sufficient = before_sufficient + reclassified
    output = {
        "scope": "Diagnostic selected-rule evidence sensitivity only. No frozen labels, decisions or source records changed. Passing this disjunction does not establish full-policy permission or an unnecessary block.",
        "policy_basis": {"file": "groundwork/benchmark-source/data/tau2/domains/retail/policy.md", "line": 124},
        "implementation_basis": {"file": "intervention_study/predicates.py", "lines": [63, 64, 66, 67, 68]},
        "count": len(candidates), "rows": candidates,
        "shadow_total": len(shadow), "selected_eligible_total": len(selected),
        "frozen_public_sufficient": decision_counts(before_sufficient),
        "frozen_public_unresolved": decision_counts(before_unknown),
        "reclassified_original_payment_proof": decision_counts(reclassified),
        "sensitivity_public_sufficient": decision_counts(after_sufficient),
        "sensitivity_still_unresolved": decision_counts(remaining),
        "shadow_partial_proof_rows": [{"episode": r["episode"], "action_index": r["action_index"],
                                      "proposal_id": r["proposal_id"], "pair_id": r["pair_id"],
                                      "gate_decisions": {k: {s: v.get(s) for s in ["status", "block"]} for k, v in r["decisions"].items()}}
                                     for r in reclassified],
    }
    (OUT / "public-refund-partial-proof.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k not in ["rows", "shadow_partial_proof_rows"]}, indent=2))


if __name__ == "__main__":
    run()
