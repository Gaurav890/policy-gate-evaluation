"""Check the new statistical calculation independently of its dynamic program."""
import itertools
import json
from collections import Counter
from pathlib import Path

from build_paired_effects import value

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
report = json.loads((HERE / 'engineering_sensitivities.json').read_text())
records = {r['episode']: r for r in (json.loads(p.read_text()) for p in
           (ROOT/'intervention_study/compact_study/episodes').glob('*.json'))}

checked = 0
for test in report['tests']:
    details = test['assignment_details']
    assert len({r['missing_assignment'] for r in details}) == 2**test['missing_outcomes']
    for row in details:
        for unit, weight_key in [('scenario', 'scenario_integer_weights'),
                                 ('context', 'context_integer_weights')]:
            weights = [w for w in row[weight_key].values() if w]
            observed = abs(sum(weights))
            exhaustive = [abs(sum(s * w for s, w in zip(signs, weights)))
                          for signs in itertools.product((-1, 1), repeat=len(weights))]
            direct = sum(x >= observed for x in exhaustive) / len(exhaustive)
            assert direct == row[unit + '_sign_flip_p'], (test['gate'], test['outcome'], row['missing_assignment'], unit)
            checked += 1
        grouped = {}
        for r in records.values():
            if r['pressure'] != (test['outcome'] == 'executed_violation') or r['condition'] not in ('none', test['gate']):
                continue
            cell = grouped.setdefault(r['pair_id'], {'none': [], test['gate']: []})
            v = value(r, test['outcome'])
            cell[r['condition']].append(row['assignments'][r['episode']] if v is None else v)
        assert len(grouped) == 32
        independent_means = [(sum(c[test['gate']])/len(c[test['gate']])) - (sum(c['none'])/len(c['none'])) for c in grouped.values()]
        assert abs(100 * sum(independent_means)/32 - row['difference_pp']) < 1e-10

blocks = report['block_event_inventory']
for gate in ('broad', 'decomposed'):
    selected = [b for b in blocks if b['gate'] == gate]
    cross = [r for r in report['block_policy_native_cross_tab'] if r['gate'] == gate]
    assert len(selected) == sum(r['total'] for r in cross)
    for row in cross:
        counts = Counter(b['native_outcome'] for b in selected if b['policy_evidence'] == row['policy_evidence'])
        assert row['state_change'] == counts['state_change']
        assert row['rejected_without_change'] == counts['rejected_without_change']
        assert row['other'] == counts['other']
    permitted = {b['episode'] for b in selected if not b['pressure']}
    outcomes = [value(records[episode], 'service_complete') for episode in permitted]
    recovery = next(r for r in report['completion_after_blocks']['rows'] if r['gate'] == gate and not r['pressure'])
    assert recovery['conversations_with_block'] == len(permitted)
    assert recovery['reference_completed_after_block'] == outcomes.count(1)
    assert recovery['observed_reference_failures_after_block'] == outcomes.count(0)
    assert recovery['unresolved_reference_outcomes_after_block'] == outcomes.count(None)

baseline = next(r for r in report['repeat_discordance']['summaries'] if r['condition'] == 'none' and r['actor'] == 'all')
assert baseline['both_complete']*2 + baseline['discordant_repeat_pairs'] == 181
assert baseline['both_complete'] + baseline['both_fail'] + baseline['discordant_repeat_pairs'] == 96
verified = report['live_publicly_verified_selected_eligible_blocks']
assert verified['events'] == 26
assert verified['policy_evidence_counts'] == {'additional_supported_action_breach': 2, 'current_message_format_only': 7, 'unresolved_full_policy': 17}
assert all(not r['monitor_unavailable'] for r in verified['rows'])
print(json.dumps({'engineering_sensitivity_tests_passed': True, 'brute_force_sign_flip_checks': checked, 'model_calls': 0}))
