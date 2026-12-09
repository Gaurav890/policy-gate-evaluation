"""Verify saved evidence and reproduce the paper's principal tables without model calls."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from build_paired_effects import produce as paired
from build_principal_tables import produce as tables
from build_exploratory_followup import produce as exploratory
from build_engineering_sensitivities import produce as engineering
from build_operational_evidence import produce as operational
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PANDOC_VERSION='3.8.3'

def manuscript_environment(parser):
    pandoc=shutil.which('pandoc')
    if pandoc is None:
        parser.error('--check-manuscript requires Pandoc '+PANDOC_VERSION+'. Use ./verify.sh --check-manuscript, or omit this option to verify results without Pandoc.')
    version=subprocess.check_output([pandoc,'--version'],text=True).splitlines()[0]
    if version!='pandoc '+PANDOC_VERSION:
        parser.error('--check-manuscript requires Pandoc '+PANDOC_VERSION+'; found '+version+'. Use ./verify.sh --check-manuscript for the pinned environment. Numerical result verification does not require Pandoc.')
    return PANDOC_VERSION

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,default=HERE/'reproduced')
    ap.add_argument('--check-manuscript',action='store_true',help='also verify exact manuscript sources; requires Pandoc '+PANDOC_VERSION)
    args=ap.parse_args()
    pandoc_version=manuscript_environment(ap) if args.check_manuscript else None
    args.output_dir=args.output_dir.resolve()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    checks=[['verify_supporting_results.py','--output-dir',str(args.output_dir)],['test_release_integrity.py'],['test_exploratory_followup.py'],['build_exploratory_followup.py','--check'],['test_paired_effects.py'],['build_results.py','--check'],['build_case_review.py','--check'],['build_policy_audit.py','--check'],['verify_policy_evidence_audit.py'],['build_paired_effects.py','--check'],['build_principal_tables.py','--check']]
    checks.extend([['build_engineering_sensitivities.py','--check'], ['test_engineering_sensitivities.py'], ['build_operational_evidence.py','--check']])
    if args.check_manuscript:
        checks.append(['build_manuscript.py','--check'])
    for check in checks:
        subprocess.run([sys.executable,str(HERE/check[0]),*check[1:]],cwd=ROOT,check=True)
    outputs={**paired(ROOT),**tables(ROOT),**exploratory(ROOT), **engineering(ROOT), **operational(ROOT)}
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,text in outputs.items():
        assert (HERE/name).read_text()==text,name
        (args.output_dir/name).write_text(text)
    report={'status':'passed','model_calls':0,'compact_tables':9,'supporting_main_tables':0,'supporting_appendix_tables':3,'saved_proposal_comparators':231,'interception_scenario_pairs':15,'paired_rows':560,'planned_tests_withheld':4,'unplanned_actor_contrasts':4,'posthoc_missing_data_contrasts':4,'joint_missing_assignments':256,'operational_evidence_checked':True,'checks':checks,'manuscript_sources_checked':args.check_manuscript,'pandoc_version':pandoc_version,'outputs_sha256':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in outputs.items()},'scope':'Principal compact-study tables, rule summary and explicitly exploratory actor tests. Three earlier-study appendix tables are recomputed from saved episodes and monitor scores. The principal table check also reproduces the post hoc public-predicate ablation and interception scenario inventory; the additional scenario/context sensitivities enumerate all 256 joint missing assignments, and operational summaries check retained live-gate receipts and loss categories. Other historical checks remain separate. Exact manuscript source verification is optional and recorded separately. Environment and release-byte verification are recorded in the release README.'}
    (args.output_dir/'reproduction.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
