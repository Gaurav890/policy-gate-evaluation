"""Join separate clause checks to fresh native transitions by exact event key."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
HERE = args.output.resolve()
def load(name):
    return json.loads((HERE/name).read_text())

replay=load('native-replay-audit.json')
clauses=load('policy-rule-review.json')
live={(b['episode'],b['action_index']):b for b in replay['blocks']
      if b['direct_interception_from_recorded_label']}
semantic={(r['episode'],r['action_index']):r for r in clauses['direct_interception_clause_review']}
assert live.keys()==semantic.keys() and len(live)==48
rows=[]
for key,b in sorted(live.items()):
    c=semantic[key]
    assert c['clause_violation_confirmed'] and b['action_mutation_link']['supported']
    assert not b['native_error'] and b['native_state_change']
    record_path='intervention_study/compact_study/episodes/'+b['episode']+'.json'
    assert replay['source_hashes'][record_path]==c['record_sha256']
    rows.append({'episode':b['episode'],'action_index':b['action_index'],
                 'condition':b['condition'],'rule':b['rule'],'tool':b['call']['name'],
                 'policy_file':c['policy_file'],'policy_lines':','.join(map(str,c['policy_lines'])),
                 'clause_basis':c['explanation'],
                 'native_transition':b['action_mutation_link']['transition'],
                 'changed_paths':';'.join(x['path'] for x in b['changes']),
                 'pre_state_hash':b['pre_state_hash'],'replayed_state_hash':b['replayed_state_hash'],
                 'episode_sha256':c['record_sha256']})
with (HERE/'interception-evidence.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
summary={'status':'passed','matched_events':len(rows),
         'distinct_conversations':len({r['episode'] for r in rows}),
         'all_events_have_separate_clause_support_and_fresh_action_specific_mutation':True,
         'scope':'Separate computational checks using the same retained simulator and policies; not external or human validation, full-policy coverage, or alternate-trajectory evaluation.',
         'source_sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                          for name in ['native-replay-audit.json','policy-rule-review.json','interception-evidence.csv']}}
(HERE/'interception-validation.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
