# 2026 reference-link follow-up audit

Checked: 2026-11-14T22:56:05.835701+00:00.

This report supplements the earlier reference audit. It covers all 15 entries dated 2026 in `manuscript_references.json` and `manuscript_references.bib`, including their three stored DOI links. Every exact citation URL was retrieved and identified the cited work. No broken citation URL or wrong title/year was found. Publication years follow the cited versions or proceedings, not the year embedded in a citation key.

The two ACL DOI links resolve to the matching public records. AgentSpec’s DOI resolves to ACM, whose destination returned HTTP 403; the cited arXiv page remains accessible and confirms the ICSE 2026 publication, pages and DOI. This is a publisher-access limitation, not evidence of an invalid citation.

One source-metadata conflict remains: the [LeanGuard arXiv record](https://arxiv.org/abs/2611.02332v1) lists **Yanyan Zhang**, while its [v1 PDF](https://arxiv.org/pdf/2611.02332v1), page 1, spells the name **Yangyan Zhang**. The bibliography retains the canonical arXiv spelling. Neither spelling is claimed to agree across both surfaces.

## Citation results

| Key | Citation URL | Inspected version/date | Result |
| --- | --- | --- | --- |
| `cao2026procedure` | [Beyond Task Completion: Revealing Corrupt Success in LLM Agents through Procedure-Aware Evaluation](https://arxiv.org/abs/2603.03116v1) | v1; 2026-03-03 | Accessible; metadata verified |
| `dubey2026monitor` | [Real-Time Detection and Repair of LLM Agent Failures](https://arxiv.org/abs/2608.02464) | v1; 2026-08-03 | Accessible; metadata verified |
| `huang2026prefix` | [PrefixGuard: Online Failure Warning and Trace-Grounded Diagnosis for LLM Agents](https://arxiv.org/abs/2605.06455v2) | v2; 2026-09-27 | Accessible; metadata verified |
| `reliability2026` | [ReliabilityBench: Evaluating LLM Agent Reliability Under Production-Like Stress Conditions](https://arxiv.org/abs/2601.06112) | v1; 2026-01-03 | Accessible; metadata verified |
| `barke2026agentrx` | [AgentRx: Diagnosing AI Agent Failures from Execution Trajectories](https://aclanthology.org/2026.findings-emnlp.598/) | published proceedings; 2026-10 | Accessible; metadata verified |
| `mazumder2026agentcheck` | [AgentCheck: A Reproduce-Intervene-Mitigate Workbench for LLM Agents over MCP](https://arxiv.org/abs/2607.11098v3) | v3; 2026-07-15 | Accessible; metadata verified |
| `advani2026false` | [From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents](https://arxiv.org/abs/2606.09863) | v1; 2026-06-01 | Accessible; metadata verified |
| `sharma2026ajar` | [Ajar: Measuring Open Privilege in Agent Defenses](https://arxiv.org/abs/2609.26900v1) | v1; 2026-09-22 | Accessible; metadata verified |
| `levy2024stweb` | [ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents](https://arxiv.org/abs/2410.06703v7) | v7 / ICLR 2026; 2026-06-04 | Accessible; metadata verified |
| `wang2025agentspec` | [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://arxiv.org/abs/2503.18666v3) | v3 / ICSE 2026; 2025-07-31 | Accessible; metadata verified |
| `sankar2026leanguard` | [LeanGuard: Lean-Verified Guardrails for Tool-Using Agents](https://arxiv.org/abs/2611.02332v1) | v1; 2026-11-02 | Accessible; author spelling conflict disclosed |
| `yang2026agentboundary` | [AgentBoundary: Counterfactual Evaluation of Safety in Tool-Using LLM Agents](https://arxiv.org/abs/2609.33658v1) | v1; 2026-09-27 | Accessible; metadata verified |
| `kang2026policyguide` | [PolicyGuide: From Guarding One Action to Guiding the Whole Workflow for Policy-Compliant LLM Agents](https://arxiv.org/abs/2608.19861v2) | v2; 2026-11-09 | Accessible; metadata verified |
| `xiao2026contragent` | [Symbolic Temporal Supervision of LLM Agents Using Contracts](https://arxiv.org/abs/2609.18128v2) | v2; 2026-11-07 | Accessible; metadata verified |
| `rabinovich2026nearmiss` | [Near-Miss: Latent Policy Failure Detection in Agentic Workflows](https://aclanthology.org/2026.gem-main.30/) | published proceedings; 2026-07 | Accessible; metadata verified |

The [machine-readable record](reference_link_followup_2026-11-14.json) contains author lists, years, dates, source URLs, DOI results, source hashes and characterization findings. Existing valid unversioned links are retained; no bibliography metadata was changed by this follow-up.

## LeanGuard evidence and comparison boundaries

The review used [LeanGuard v1](https://arxiv.org/pdf/2611.02332v1), a 21-page paper. Relevant complete pages were read, with full-page visual inspection of pages 1, 7, 8, 14, 15, 20 and 21. The reviewed document checksum is recorded in the companion JSON.

### Unguarded calls that violate the Lean policy and executed with state changes

At least 33 distinct unguarded calls across 28 episodes executed and changed state although the Lean policy would deny them. They were not stopped by a live guard. Category counts are 14 state, 17 temporal and 3 prohibition; one call fails both state and temporal, leaving 33 distinct calls. Consent is unavailable offline and stricter-than-benchmark rules are excluded.

Source: Section 3 RQ2; Appendix F, Table 7; Appendix G, metric description for Table 13; PDF pages 6, 14, 15.

### Native execution of retained blocked guarded proposals

The guarded-call tables report actual non-dispatch; Lean replay reproduces admission decisions and searches for admissible edits. The paper does not report executing every stopped guarded proposal in a cloned native pre-state to partition native rejection from violating state change. However it does check real unguarded execution consequences and matches DTap transcripts to the first would-stop call for 82.8% of pairs.

Source: Section 2.6 Scope; Section 3 RQ2/RQ4; Appendix F Tables 7-8; Appendix G; Appendix H; PDF pages 4, 6, 7, 14, 15, 21.

### Rule-and-hint feedback, repeated denials and recovered actions

The feedback condition combines failed-rule/evidence information with a natural-language hint. Blocked calls are 983 versus 719; distinct denied actions are 620 versus 526; recovered actions are 34 versus 48 (5.5% versus 9.1%). Same-call repeated denials are 30% versus 22% of policy denials. Overall task success is 68.9% versus 70.9%, p=0.13; four of five model point estimates improve. Arms can diverge before denial; do not infer a universal significant task-success benefit or isolate the hint alone as the causal ingredient.

Source: Section 2.5; Section 3 RQ3; Table 2; Appendix H Figure 5 and Table 23; PDF pages 4, 7, 8, 18, 20, 21.

### Proof-guided repair is replayed on denials

The study replays journals in Lean and checks admission decisions. The search proves admissible edits for 88/252 argument-value denials, drawn from 1,613 policy denials. Search happens after episodes; agents never receive these repairs. The proof is policy admissibility for a fixed context, not observed native execution or measured live benefit of delivered repairs.

Source: Figure 2 caption; Section 2.6 Scope; Section 3 RQ4; Conclusion; Limitations; Appendix H Tables 24-25; PDF pages 3, 4, 7, 8, 9, 21.

## Interpretation

LeanGuard already studies executed policy violations, live recovery and offline repair. The comparison in `manuscript_source.md` concerns a narrower measurement: executing retained proposals blocked during guarded runs in isolated native pre-states, to distinguish native rejection from a violating mutation that the tool would accept. This does not establish that replay or recovery is new, that a blocked call is unnecessary, or that a complete alternative conversation has been reconstructed.

The formal guarantee is relative to the encoded policy and trusted evidence. A proof that the admission procedure implements its policy semantics is not a proof that the natural-language policy was formalized completely or correctly.

Ajar’s full text supports its required/permitted/excess distinctions and reference-plan decision points; it also executes alternative valid call orders. AgentBoundary’s title and internal framework name (AgentBound) differ in the source itself. The manuscript’s existing concise characterizations of the other cited 2026 works are supported by their primary abstracts or full text.

This audit verifies attribution, links and reported scope. It does not independently reproduce the cited experiments, and link availability can change.
