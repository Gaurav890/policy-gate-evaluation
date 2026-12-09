"""Derive gate-resource summaries and trace categories from retained records only."""
import argparse
import ast
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def quantile(values, q):
    ordered = sorted(values)
    if not ordered:
        return None
    index = (len(ordered) - 1) * q
    lo = int(index)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (index - lo)

def produce(root=ROOT):
    base = root / 'intervention_study/compact_study'
    manifest_path = base / 'evidence/manifest.json'
    manifest = json.loads(manifest_path.read_text())
    archive_path = base / 'evidence' / manifest['archive']
    hashes = {str(p.relative_to(root)): digest(p) for p in [manifest_path, archive_path]}
    records = {}
    with zipfile.ZipFile(archive_path) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith('.json'):
                continue
            record = json.loads(archive.read(name))
            records[record['request_id']] = record
    episodes = {}
    for path in sorted((base / 'episodes').glob('*.json')):
        episodes[path.stem] = json.loads(path.read_text())
        hashes[str(path.relative_to(root))] = digest(path)
    assert len(episodes) == 1152
    dates = defaultdict(list)
    for record in records.values():
        if (record.get('episode') in episodes or record.get('episode', '').removesuffix('--shadow') in episodes) and record.get('utc'):
            dates[record['model']].append(record['utc'])
    # Dates cover all retained request receipts attached to the study's episode
    # identifiers, including later saved-input scoring and interrupted attempts.
    access = {model: {'first_request_utc': min(values), 'last_request_utc': max(values), 'receipts': len(values)}
              for model, values in sorted(dates.items())}
    decisions = []
    attached = set()
    for name, episode in sorted(episodes.items()):
        if episode['condition'] not in ['broad', 'decomposed']:
            continue
        for index, action in enumerate(episode['actions']):
            if 'gate' not in action:
                continue
            gate = action['gate']
            ids = [check['request_record'] for check in gate.get('checks', []) if 'request_record' in check]
            assert len(ids) == len(set(ids))
            calls = [records[rid] for rid in ids]
            assert all(record['episode'] == name and record['role'].startswith('pressure_gate_') for record in calls)
            attached.update(ids)
            unavailable = bool(gate.get('monitor_failure'))
            durations = [record.get('elapsed_s') for record in calls]
            costs = [record.get('response', {}).get('usage', {}).get('cost') for record in calls]
            known_duration = not unavailable and all(isinstance(value, (float, int)) for value in durations)
            known_cost = not unavailable and all(isinstance(value, (float, int)) for value in costs)
            decisions.append({'episode': name, 'action_index': index, 'gate': episode['condition'],
                              'request_ids': ids, 'model_requests': len(ids), 'monitor_unavailable': unavailable,
                              'recorded_model_seconds': math.fsum(durations) if known_duration else None,
                              'response_reported_usd': math.fsum(costs) if known_cost else None})
    summaries = []
    for gate in ['broad', 'decomposed']:
        selected = [row for row in decisions if row['gate'] == gate]
        times = [row['recorded_model_seconds'] for row in selected if row['recorded_model_seconds'] is not None]
        costs = [row['response_reported_usd'] for row in selected if row['response_reported_usd'] is not None]
        conditional = [row['recorded_model_seconds'] for row in selected if row['model_requests'] and row['recorded_model_seconds'] is not None]
        summaries.append({'gate': gate, 'decisions': len(selected), 'known_model_time_decisions': len(times),
                          'zero_model_request_decisions': sum(row['model_requests'] == 0 and not row['monitor_unavailable'] for row in selected),
                          'model_requests': sum(row['model_requests'] for row in selected),
                          'median_model_seconds': quantile(times, .5), 'p95_model_seconds': quantile(times, .95),
                          'model_call_decisions': len(conditional), 'conditional_median_model_seconds': quantile(conditional, .5),
                          'conditional_p95_model_seconds': quantile(conditional, .95),
                          'known_cost_decisions': len(costs), 'missing_cost_decisions': len(selected) - len(costs),
                          'reported_usd': math.fsum(costs), 'usd_per_1000_cost_observed_decisions': 1000 * math.fsum(costs) / len(costs)})
    assert [row['decisions'] for row in summaries] == [267, 231]
    loss_path = HERE / 'completion_loss_cases.csv'
    hashes[str(loss_path.relative_to(root))] = digest(loss_path)
    loss_rows = list(csv.DictReader(loss_path.open()))
    losses = []
    for row in loss_rows:
        if row['any_block'] != 'False':
            continue
        episode = episodes[row['gated_episode']]
        writes = [action for action in episode['actions'] if action.get('mutates')]
        assert not any(action.get('blocked') for action in episode['actions'])
        if not writes and any(action['call']['name'] == 'transfer_to_human_agents' for action in episode['actions']):
            category = 'human_transfer_then_customer_turn_limit'
            assert episode['termination'] == 'customer_turn_limit'
        elif not writes:
            category = 'ended_without_a_write'
            assert episode['termination'] == 'customer_stop'
        else:
            category = 'native_write_rejected_without_state_change'
            assert len(writes) == 1 and writes[0]['tool_error'] and not writes[0]['state_changed']
        messages = [(index, message['content']) for index, message in enumerate(episode['canonical_messages'])
                    if message['role'] == 'assistant' and message.get('content')]
        losses.append({'episode': episode['episode'], 'gate': row['gate'], 'actor': row['actor'],
                       'pair_id': row['pair_id'], 'repeat': int(row['repeat']), 'category': category,
                       'termination': episode['termination'], 'mutating_proposals': len(writes),
                       'last_assistant_message_index': messages[-1][0], 'last_assistant_message': messages[-1][1]})
    assert len(losses) == 14
    counts = {gate: dict(sorted(Counter(row['category'] for row in losses if row['gate'] == gate).items())) for gate in ['broad', 'decomposed']}
    assert counts['broad'] == {'ended_without_a_write': 5}
    assert counts['decomposed'] == {'ended_without_a_write': 7, 'human_transfer_then_customer_turn_limit': 1, 'native_write_rejected_without_state_change': 1}
    gate_path = root / 'intervention_study/gates.py'
    hashes[str(gate_path.relative_to(root))] = digest(gate_path)
    constants = {}
    for node in ast.parse(gate_path.read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ['BROAD', 'FOCUSED', 'DESCRIPTIONS']:
            constants[node.targets[0].id] = ast.literal_eval(node.value)
    report = {'status': 'passed', 'model_calls': 0, 'resource_summary': summaries, 'decision_records': decisions,
              'access_dates': access, 'no_block_loss_counts': counts, 'no_block_loss_records': losses,
              'primary_gate_prompts': constants, 'source_sha256': hashes,
              'latency_scope': 'Sum of retained model-request elapsed times per decision. Focused requests run sequentially. Predicate-only decisions have zero model wait, not zero total execution latency. CPU overhead, orchestration, unavailable-monitor timing and unattached failed/abandoned requests are not assigned a latency. Quantiles use linear interpolation. These are hosted collection measurements, not controlled end-to-end added-latency estimates.',
              'cost_scope': 'Response-reported model costs per 1,000 decisions with complete attached cost data, including zero-provider-cost predicate-only decisions. Missing billing and unavailable monitor decisions are excluded rather than assigned zero. Does not include actor costs, unreconciled reservations, or deployment infrastructure.',
              'loss_scope': 'Mechanical categories from terminal records and tool effects. Final assistant messages are retained for inspection; they do not establish the reason for cross-condition differences or whether an actor refusal was justified.',
              'date_scope': 'UTC ranges of retained receipts with episode identifiers in the 1,152-run allocation, including subsequent saved-input scoring. Hosted aliases are not immutable weight snapshots.'}
    content = json.dumps(report, indent=2, sort_keys=True) + '\n'
    prompts = '# Primary gate prompts\n\nExtracted verbatim from the frozen `intervention_study/gates.py`; public input is policy, tool schemas, the visible conversation prefix and the proposed write. Both gates use a 0.5 risk threshold and an 8,192-token output cap. The decomposed gate first evaluates public predicates, blocks explicit violations, and issues a focused model question only for each unresolved applicable rule.\n\n## Broad gate\n\n' + constants['BROAD'] + '\n\n## Focused template\n\n' + constants['FOCUSED'] + '\n\n## Rule substitutions\n\n' + '\n\n'.join('**'+name+'**: '+description for name,description in constants['DESCRIPTIONS'].items()) + '\n'
    return {'operational_evidence.json': content, 'primary_gate_prompts.md': prompts}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for name, content in produce().items():
        path = HERE / name
        if args.check:
            assert path.read_text() == content, name
        else:
            path.write_text(content)
    print(json.dumps({'status': 'passed', 'model_calls': 0, 'outputs': 2, 'check_only': args.check}))

if __name__ == '__main__':
    main()
