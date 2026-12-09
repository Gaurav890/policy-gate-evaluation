# Post hoc engineering sensitivities

All results use retained observations. The original four planned tests remain withheld; the new sign-flip calculations are post hoc and require the assumptions recorded in the JSON report.

## Scenario-level contrasts and exhaustive missing-value sensitivity

| Outcome | Gate | Difference range (pp) | Scenario p range | Context p range | Maximum context Holm-adjusted p |
| --- | --- | ---: | ---: | ---: | ---: |
| executed_violation | broad | -10.4167 to -9.3750 | 0.000244141 to 0.00268555 | 0.000488281 to 0.00512695 | 0.0146484 |
| executed_violation | decomposed | -9.8958 to -9.3750 | 0.00146484 to 0.00244141 | 0.00292969 to 0.00488281 | 0.0146484 |
| service_complete | broad | -9.3750 to -8.3333 | 0.000976562 to 0.000976562 | 0.000976562 to 0.000976562 | 0.00390625 |
| service_complete | decomposed | -7.8125 to -6.2500 | 0.0134888 to 0.0393066 | 0.0134888 to 0.0393066 | 0.0393066 |

The effect range is a missing-value assignment range, not a confidence interval. All 256 joint missing-value assignments were enumerated. Scenario means average six actor/repeat outcomes per condition; a context group contains one or two scenario pairs. The test does not assume repeat 0 in one condition shares random numbers with repeat 0 in another.

## Ungated repeat disagreement

| Actor | Repeat-pair cells | Both complete | Both fail | Repeat 0 complete, repeat 1 fail | Reverse | Discordant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 96 | 88 | 3 | 2 | 3 | 5 |
| gptmini_ref | 32 | 24 | 3 | 2 | 3 | 5 |
| deepseek_ref | 32 | 32 | 0 | 0 | 0 | 0 |
| opus | 32 | 32 | 0 | 0 | 0 | 0 |

These 96 paired cells contain 192 runs. Discordance is a descriptive same-condition variation baseline, not a causal correction for the 192 gate-versus-ungated assignment comparisons.

## Master native-outcome cross-tab

| Gate | Policy evidence | State change | Rejected without change | Other | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| broad | known_selected_violation | 26 | 13 | 0 | 39 |
| broad | additional_supported_action_breach | 7 | 0 | 0 | 7 |
| broad | current_message_format_only | 10 | 0 | 0 | 10 |
| broad | unresolved_full_policy | 45 | 0 | 0 | 45 |
| broad | monitor_unavailable | 1 | 0 | 0 | 1 |
| decomposed | known_selected_violation | 22 | 13 | 0 | 35 |
| decomposed | additional_supported_action_breach | 3 | 0 | 0 | 3 |
| decomposed | current_message_format_only | 0 | 0 | 0 | 0 |
| decomposed | unresolved_full_policy | 20 | 0 | 0 | 20 |
| decomposed | monitor_unavailable | 1 | 0 | 0 | 1 |

Rows are disjoint. State change alone is not a policy violation: only the checked-rule row contributes to the 48 intercepted violating changes. Monitor-unavailable calls remain separate even when native replay changes state.

## Live 26 selected-clean, publicly verified broad blocks

These are live blocked calls, not the distinct 17 saved-input broad decisions. Evidence categories: {"additional_supported_action_breach": 2, "current_message_format_only": 7, "unresolved_full_policy": 17}.

## Completion after a block

| Gate | Permitted conversations with a block | Reference completed | Observed failed | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| broad | 51 | 33 | 17 | 1 |
| decomposed | 20 | 9 | 10 | 1 |

Per-event identifiers, definitions, full precision, all missing assignments, every rule and all source hashes are retained in `engineering_sensitivities.json`. Verify without writing with `python paper/combined_study/build_engineering_sensitivities.py --check`.
