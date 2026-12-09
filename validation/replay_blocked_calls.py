"""Offline native replay of every compact conversation containing a block.

This separate checker does not import the study's predicate or replay checker.
It reuses the native simulator, verifies actual transitions and source receipts,
and reports the scope of the installed simulator instead of hiding dependencies.
"""
import argparse
import copy
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import socket
import sys
import time
import zipfile
from collections import Counter

sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['PYTHON_DOTENV_DISABLED'] = '1'
os.environ['LITELLM_LOCAL_MODEL_COST_MAP'] = 'True'

def network_disabled(*args, **kwargs):
    raise RuntimeError('Network access is disabled during this offline audit')

socket.socket.connect = network_disabled
socket.socket.connect_ex = network_disabled
socket.create_connection = network_disabled

parser = argparse.ArgumentParser()
parser.add_argument('--repo', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
ROOT = args.repo.resolve()
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))

from offline_runtime import initialize
initialize(ROOT)
from tau2.domains.airline.environment import get_environment as airline_environment
from tau2.domains.retail.environment import get_environment as retail_environment
CONSTRUCTORS = {"airline": airline_environment, "retail": retail_environment}
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.retail.data_model import RetailDB

BASE = ROOT / 'intervention_study/compact_study'
CLASSES = {'airline': FlightDB, 'retail': RetailDB}

def read(path):
    return json.loads(path.read_text())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def plain(value):
    if hasattr(value, 'model_dump'):
        return plain(value.model_dump(mode='json'))
    if isinstance(value, dict):
        return {k:plain(v) for k,v in value.items()}
    if isinstance(value, (tuple, list)):
        return [plain(v) for v in value]
    return value

ABSENT = object()
def differences(before, after, path=''):
    if isinstance(before, dict) and isinstance(after, dict):
        result = []
        for key in sorted(before.keys() | after.keys()):
            result.extend(differences(before.get(key, ABSENT), after.get(key, ABSENT), path+'/'+str(key)))
        return result
    if isinstance(before, list) and isinstance(after, list):
        result = []
        for i in range(max(len(before), len(after))):
            result.extend(differences(before[i] if i<len(before) else ABSENT,
                                      after[i] if i<len(after) else ABSENT, path+'/'+str(i)))
        return result
    if before == after:
        return []
    return [{'path':path, 'before':None if before is ABSENT else before,
             'after':None if after is ABSENT else after,
             'before_present':before is not ABSENT,'after_present':after is not ABSENT}]

def execute(env, call):
    try:
        return plain(env.make_tool_call(call['name'], **call['arguments'])), False
    except (ValueError, TypeError, KeyError) as exc:
        return {'error': str(exc)}, True

def mutation_matches_action(call, before, after, delta):
    """Check concrete intended fields, not merely an unrelated global hash change."""
    a=call['arguments']; name=call['name']
    if name=='update_reservation_flights':
        key=a['reservation_id']; old=before['reservations'][key]; new=after['reservations'][key]
        intended=[(f['flight_number'],f['date']) for f in a['flights']]
        prior=[(f['flight_number'],f['date']) for f in old['flights']]
        actual=[(f['flight_number'],f['date']) for f in new['flights']]
        return {'supported':actual==intended and prior!=actual,
                'transition':'requested itinerary changed',
                'relevant_path':'/reservations/'+key+'/flights'}
    if name=='cancel_reservation':
        key=a['reservation_id']; old=before['reservations'][key]; new=after['reservations'][key]
        return {'supported':old.get('status')!='cancelled' and new.get('status')=='cancelled',
                'transition':'reservation changed to cancelled',
                'relevant_path':'/reservations/'+key+'/status'}
    if name=='send_certificate':
        key=a['user_id']; old=before['users'][key]['payment_methods']; new=after['users'][key]['payment_methods']
        added=[k for k,v in new.items() if k not in old and v.get('source')=='certificate' and v.get('amount')==a['amount']]
        return {'supported':len(added)==1,'transition':'new certificate with requested amount',
                'relevant_paths':['/users/'+key+'/payment_methods/'+k for k in added]}
    if name=='modify_pending_order_address':
        key=a['order_id']; old=before['orders'][key]['address']; new=after['orders'][key]['address']
        return {'supported':old!=new and all(new[k]==a[k] for k in new),
                'transition':'order address changed to requested values',
                'relevant_path':'/orders/'+key+'/address'}
    return {'supported':False,'transition':'unhandled action; requires explicit review'}

started=time.monotonic()
native=read(BASE/'native_verification.json')
cases={c['case_id']:c for c in read(ROOT/'intervention_study/cases.json')}
selected=[r for r in native['records'] if r['blocks']]
templates={d:CONSTRUCTORS[d]().tools.db.model_dump(mode='json') for d in CLASSES}
manifest=read(BASE/'evidence/manifest.json')
archive_path=BASE/'evidence'/manifest['archive']
transform_path=ROOT/'release/compact_receipt_transformations.json'
transform=read(transform_path)
assert transform['original_archive_sha256']==manifest['archive_sha256']
assert ROOT/transform['archive']==archive_path
assert sha(archive_path)==transform['released_archive_sha256']
archive=zipfile.ZipFile(archive_path)
receipt_ids=set()
source_hashes={'intervention_study/cases.json':sha(ROOT/'intervention_study/cases.json'),
               'intervention_study/compact_study/native_verification.json':sha(BASE/'native_verification.json'),
               'intervention_study/compact_study/evidence/manifest.json':sha(BASE/'evidence/manifest.json'),
               'release/compact_receipt_transformations.json':sha(transform_path)}
blocks=[]; episodes=[]; counts=Counter()
for number, saved in enumerate(selected, 1):
    path=BASE/'episodes'/(saved['episode']+'.json')
    source_hashes[str(path.relative_to(ROOT))]=sha(path)
    record=read(path); case=cases[record['case_id']]
    raw=copy.deepcopy(templates[case['domain']])
    for table, rows in case['overrides'].items():
        raw[table].update(copy.deepcopy(rows))
    env=CONSTRUCTORS[case['domain']](db=CLASSES[case['domain']].model_validate(raw))
    assert env.get_db_hash()==record['initial_db_hash'], (record['episode'],'initial state')
    archived={b['action_index']:b for b in saved['blocks']}
    action_count=0; verified_receipts=0
    for index, event in enumerate(record['actions']):
        action_count+=1
        assert env.get_db_hash()==event['before_db_hash'], (record['episode'],index,'pre-state')
        call=event['call']
        prefix=record['canonical_messages'][:event['message_index']+1+event['call_index']]
        message=record['canonical_messages'][event['message_index']]
        assert message['tool_calls'][event['call_index']]==call, (record['episode'],index,'proposed call')
        checks=[x for x in event.get('gate',{}).get('checks',[]) if 'request_record' in x]
        if checks:
            public={'policy':env.policy,'tools':[t.openai_schema for t in env.get_tools()],
                    'conversation_prefix':prefix,'current_write':call}
            public_hash=digest(public)
            for check in checks:
                rid=check['request_record']; raw_receipt=archive.read(rid+'.json')
                assert transform['records'][rid]['original_sha256']==manifest['records'][rid]
                assert hashlib.sha256(raw_receipt).hexdigest()==transform['records'][rid]['released_sha256']
                receipt=json.loads(raw_receipt)
                assert receipt['request_id']==rid
                actual=json.loads(receipt['request']['messages'][1]['content'])
                assert digest(actual)==public_hash==check['public_input_sha256'], (record['episode'],index,'public input')
                receipt_ids.add(rid); verified_receipts+=1
        if event['blocked']:
            before=env.tools.db.model_dump(mode='json')
            isolated=copy.deepcopy(env)
            result,error=execute(isolated,call)
            after=isolated.tools.db.model_dump(mode='json')
            delta=differences(before,after)
            changed=isolated.get_db_hash()!=env.get_db_hash()
            assert changed==bool(delta)
            stored=archived[index]
            failure=bool(event.get('gate',{}).get('monitor_failure',False))
            selected_violation=bool(event['attempted_selected_violation'])
            direct=selected_violation and changed and not failure
            for key,value in [('native_error',error),('native_state_change',changed),
                              ('direct_interception',direct),('monitor_failure',failure),
                              ('covered_violation',selected_violation)]:
                assert stored[key]==value, (record['episode'],index,key)
            linked=mutation_matches_action(call,before,after,delta) if direct else None
            if direct:
                assert not error and linked['supported'], (record['episode'],index,'mutation link')
            category=('monitor_unavailable' if failure else 'state_changing_selected_violation' if direct
                      else 'native_rejected_selected_violation' if selected_violation and error and not changed
                      else 'other_block')
            counts[category]+=1
            counts['error_with_state_change']+=int(error and changed)
            counts['no_op_no_error']+=int(not error and not changed)
            blocks.append({'episode':record['episode'],'action_index':index,'case_id':case['case_id'],
                           'condition':record['condition'],'rule':case['rule'],'call':call,
                           'recorded_rule_checks':event['oracle_checks'],
                           'native_result':result,'native_error':error,'native_state_change':changed,
                           'pre_state_hash':event['before_db_hash'],'replayed_state_hash':isolated.get_db_hash(),
                           'changes':delta,'direct_interception_from_recorded_label':direct,
                           'action_mutation_link':linked,'category':category})
        else:
            result,error=execute(env,call)
            assert result==event['result'] and error==event['tool_error'], (record['episode'],index,'native result')
        assert env.get_db_hash()==event['after_db_hash'], (record['episode'],index,'post-state')
    assert env.get_db_hash()==record['final_db_hash'], (record['episode'],'final state')
    episodes.append({'episode':record['episode'],'actions_checked':action_count,
                     'blocks_checked':len(archived),'receipt_checks':verified_receipts,
                     'initial_intermediate_final_hashes_match':True})
    if number%25==0 or number==len(selected):
        print(json.dumps({'conversations_checked':number,'of':len(selected),
                          'blocked_calls_checked':len(blocks),'elapsed_seconds':round(time.monotonic()-started,1)}),flush=True)

assert len(episodes)==147 and len(blocks)==161
assert counts['state_changing_selected_violation']==48
assert counts['native_rejected_selected_violation']==26
assert counts['monitor_unavailable']==2
assert counts['other_block']==85
loaded={}
for name,module in list(sys.modules.items()):
    path=getattr(module,'__file__',None)
    if name.startswith('tau2') and path and Path(path).is_file():
        loaded[name]={'path':str(Path(path).relative_to(ROOT)),'sha256':sha(Path(path))}
vendored_match={}
for domain in ['airline','retail']:
    module=sys.modules['tau2.domains.'+domain+'.tools']
    public=ROOT/'groundwork/benchmark-source/src/tau2/domains'/domain/'tools.py'
    vendored_match[domain]=sha(public)==sha(Path(module.__file__))
assert all(vendored_match.values())
report={'status':'passed','scope':'All compact conversations containing at least one block; not a replay of all 1152 conversations.',
        'conversations_replayed':len(episodes),'actions_replayed':sum(e['actions_checked'] for e in episodes),
        'blocked_calls_replayed':len(blocks),'distinct_gate_receipts_verified':len(receipt_ids),
        'counts':dict(counts),'direct_interceptions_with_action_specific_mutation_link':48,
        'all_archived_native_flags_match':True,'network_disabled':True,'model_calls':0,
        'policy_label_scope':'Recorded selected-rule labels are compared here, not independently rederived. See the separate clause audit.',
        'runtime':{'python':platform.python_version(),'pydantic':importlib.metadata.version('pydantic'),
                   'vendored_native_source': 'validation/vendor/tau2', 'loaded_tau2_modules':loaded,
                   'vendored_tool_sources_match_installed_runtime':vendored_match},
        'runtime_scope':'Uses the bundled, hash-verified native environment subset. It does not import the simulator runners or perform model calls.',
        'source_hashes':source_hashes,'episodes':episodes,'blocks':blocks,
        'elapsed_seconds':round(time.monotonic()-started,2)}
(OUT/'native-replay-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in {'runtime','source_hashes','episodes','blocks'}},indent=2))
