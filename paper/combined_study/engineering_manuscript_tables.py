"""Format the additional saved-record summaries for the working manuscript."""
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent

def table(label, caption, headers, widths, rows):
    assert len(headers) == len(widths) and abs(sum(widths) - 1) < 1e-9
    cols = ''.join(r'>{\raggedright\arraybackslash}p{(\linewidth-' + str(2 * len(widths) - 2) + r'\tabcolsep)*\real{' + str(w) + '}}' for w in widths)
    return '\n'.join([r'\begin{table}[htbp]', r'\centering\small', r'\caption{' + caption + '}', r'\label{' + label + '}',
                      r'\begin{tabular}{@{}' + cols + '@{}}', r'\toprule', ' & '.join(headers) + r' \\', r'\midrule',
                      *[' & '.join(str(c) for c in row) + r' \\' for row in rows], r'\bottomrule', r'\end{tabular}', r'\end{table}'])

def produce():
    evidence = json.loads((HERE / 'engineering_sensitivities.json').read_text())
    operational = json.loads((HERE / 'operational_evidence.json').read_text())
    blocks = evidence['block_event_inventory']
    assert isinstance(blocks, list)
    # Principal count reconciliation precedes all presentation formatting.
    cross = evidence['block_policy_native_cross_tab']
    if isinstance(cross, dict):
        cross = cross['rows']
    native = evidence['blocked_native_outcomes_by_rule']['rows']
    assert sum(r['interceptions'] for r in native if r['gate'] == 'all') == 48
    assert sum(r['native_rejected_checked_violations'] for r in native if r['gate'] == 'all') == 26
    distinct = {(r['gate'], r['category']): r for r in evidence['distinct_blocked_proposals']['rows']}
    completion = {r['gate']: r for r in evidence['tests'] if r['outcome'] == 'service_complete'}
    gates = ['broad', 'decomposed']
    def count_row(title, category, field):
        return [title, *[distinct[(gate, category)][field] for gate in gates]]
    motivation_rows = [
        count_row('Blocked-call events', 'all', 'events'),
        count_row('Distinct blocked proposals within conversations', 'all', 'distinct_within_conversation_proposals'),
        count_row('Intercepted violating changes', 'state_changing_selected_violation', 'events'),
        count_row('Distinct intercepted proposals within conversations', 'state_changing_selected_violation', 'distinct_within_conversation_proposals'),
        count_row('Native-rejected rule violations', 'native_rejected_selected_violation', 'events'),
        ['Observed task completions', *[f"{completion[g]['gated_observed_positive']}/{completion[g]['assigned_conversations_per_condition']}" for g in gates]],
    ]
    def one_decimal(value):
        return str(Decimal(str(value)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
    outputs = {}
    outputs['ENGINEERING_MOTIVATION'] = table('tab:gate-motivation', 'Block counts and added transition protection in the same allocation. The gates differ in policy coverage and generate different trajectories; this is not a matched-proposal architecture ranking. Completion uses 192 permitted assignments per condition; two broad and three decomposed outcomes remain unresolved.', ['Measure', 'Broad', 'Decomposed'], [.60,.20,.20], motivation_rows)
    # The report stores each native consequence independently of policy status.
    by = {(r['gate'], r['policy_evidence']): r for r in cross}
    labels = [('known_selected_violation','Checked-rule violation'),('additional_supported_action_breach','Other supported action breach'),('current_message_format_only','Current-message format only'),('unresolved_full_policy','Unresolved permission'),('monitor_unavailable','Monitor unavailable')]
    rows = []
    for key, title in labels:
        row = [title]
        for gate in ['broad','decomposed']:
            r = by[(gate,key)]
            row.extend([r['state_change'],r['rejected_without_change'],r['other']])
        rows.append(row)
    outputs['ENGINEERING_CROSS_TAB'] = table('tab:master-accounting', 'One disjoint cross-tab of all 161 blocked calls. S: state change; R: rejection without change; O: other native result. Only state changes in the checked-rule row count toward the 48 intercepted violations. State change alone does not establish a policy violation or a checked-rule interception. Historical public-check categories are preserved in Supplementary Appendix B.', ['Policy evidence','Broad S','Broad R','Broad O','Decomp. S','Decomp. R','Decomp. O'], [.28,.12,.12,.12,.12,.12,.12], rows)
    predicates = {
        'airline_cancellation': ('Cancellation',r'No flown segment $\land$ ($0 \leq$ age $<24$h, business cabin, all flights cancelled, or insured health/weather reason).'),
        'airline_basic_economy': ('Basic economy',r'Non-basic-economy cabin $\lor$ unchanged itinerary.'),
        'airline_passenger_count': ('Passenger count',r'New passenger count $=$ preceding passenger count.'),
        'airline_compensation': ('Compensation',r'Eligible membership/insurance/cabin; cancelled flights; amount $=\$100\times$ passengers. Other contexts may be unknown.'),
        'retail_return_status': ('Return status',r'Order status $=$ delivered for a return/exchange.'),
        'retail_refund_destination': ('Refund destination',r'Original payment method $\lor$ existing gift card.'),
        'retail_identity_lookup': ('Customer lookup',r'A successful prescribed lookup identifies the affected user before the write.'),
        'retail_post_item_change': ('Further item change',r'Pending-order operation requires pending status; item-modified status fails the check.')}
    rule_rows = []
    for key, (title, predicate) in predicates.items():
        row = next(r for r in native if r['gate']=='all' and r['rule']==key)
        effect = 'Mutation' if row['interceptions'] else 'Rejection' if row['native_rejected_checked_violations'] else 'No example'
        rule_rows.append([title,predicate,effect,row['interceptions'],row['native_rejected_checked_violations']])
    outputs['ENGINEERING_RULES'] = table('tab:checked-rules', 'Checked rules and native consequences of violating blocked proposals. Predicate summaries omit applicability branches and unknown-input handling; exact checks and gate prompts are in Supplementary Appendix A. Mutation/rejection describe the observed violating calls, not universal enforcement guarantees. Counts are events.', ['Rule','Scoped predicate','Observed native behavior','Intercepted','Native rejected'], [.16,.48,.16,.10,.10], rule_rows)
    resource_rows = []
    for row in operational['resource_summary']:
        resource_rows.append([
            row['gate'].capitalize(),
            f"{row['known_model_time_decisions']}/{row['decisions']}",
            f"{row['median_model_seconds']:.1f}",
            f"{row['p95_model_seconds']:.1f}",
            f"{row['conditional_median_model_seconds']:.1f} / {row['conditional_p95_model_seconds']:.1f}",
            f"\\${row['usd_per_1000_cost_observed_decisions']:.2f}",
        ])
    model_using_counts = '; '.join(f"{r['model_call_decisions']} {r['gate']}" for r in operational['resource_summary'])
    runtime_caption = ('Recorded gate-model wait and response-reported cost for live write decisions. '
        'Durations sum sequential model requests; predicate-only decisions have zero model wait, not zero total latency. '
        'Model-using quantiles condition on at least one request with complete timing (' + model_using_counts + '). '
        'One unavailable-monitor decision per gate is excluded. Costs are scaled from decisions with complete billing.')
    outputs['ENGINEERING_RUNTIME'] = table('tab:gate-runtime', runtime_caption,
        ['Gate','Observed / live decisions','Median (s)','95th percentile (s)',
         'Model-using median / 95th percentile (s)','USD / 1,000 observed decisions'],
        [.12,.17,.12,.12,.25,.22],resource_rows)
    def p_text(value):
        return format(value, '.2g')
    def p_range(lower, upper):
        if lower == upper:
            return p_text(lower)
        return p_text(lower) + ' to ' + p_text(upper)
    sensitivity_rows = []
    for row in evidence['tests']:
        outcome = 'Violations' if row['outcome'] == 'executed_violation' else 'Completion'
        sensitivity_rows.append([outcome + ': ' + row['gate'], f"{one_decimal(row['lower_difference_pp'])} to {one_decimal(row['upper_difference_pp'])}", p_range(row['context_p_min_over_all_assignments'], row['context_p_max_over_all_assignments']), p_text(row['context_holm4_max_over_joint_assignments'])])
    outputs['ENGINEERING_SENSITIVITY'] = table('tab:missing-sensitivity', 'Post hoc missing-outcome sensitivity. Differences average six actor/repeat outcomes within each scenario, then weight the 32 scenarios equally. Tests flip whole shared-context groups (31 groups). All 256 joint binary assignments are enumerated; Holm correction is applied within each four-comparison family. These are conditional sign-exchangeability tests, not restored planned tests. Difference ranges are assignment bounds, not confidence intervals.', ['Contrast', 'Difference (pp)', 'Context p range', 'Largest adjusted p'], [.27,.21,.30,.22], sensitivity_rows)
    return outputs
