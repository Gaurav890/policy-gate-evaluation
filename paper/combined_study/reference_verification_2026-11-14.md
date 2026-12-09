# Reference verification — 14 November 2026

All **63 bibliography entries** were checked against primary records and the claims for which they are cited. Every original citation URL was attempted. No nonexistent work or wrong-work link was identified. **37 entries** were updated with verified publication metadata or bibliographic details; the set of cited works is unchanged.

## What changed

- Prefer verified proceedings or journal records where available, including τ-bench (ICLR 2025), ReAct (ICLR 2023), Toolformer (NeurIPS 2023), SWE-bench (ICLR 2024) and AgentRx (EMNLP Findings 2026).
- Match author lists to the selected edition. In particular, the final Toolformer record includes Eric Hambro, the final Reflexion record has five authors, and the GAIA final PDF includes Craig Swift despite his omission from its proceedings landing page.
- Use named report authors for the two NIST frameworks, and complete available venue, DOI and page information.
- Keep accessible version-pinned papers for ReAct and Semantic Uncertainty alongside their verified ICLR publication metadata because OpenReview presented browser checks.
- Add automatic cross-references from the main-text roadmap and context discussion to Appendices F–M, including K.6 for cancellation fixtures and M for initial live gating.

## Characterization corrections

The manuscript now describes [G-Eval](https://aclanthology.org/2023.emnlp-main.153/) as automated assessment and agreement with human judgments; its method is reference-free. It no longer implies evaluation against task-specific reference answers.

The [LeanGuard comparison](https://arxiv.org/html/2611.02332v1) now separates live denial feedback and recovery from proof-guided repair evaluated on replayed denials. It does not imply live integration of that proof-guided repair loop.

## Access and edition limits

Three original landing pages did not yield full content to the retrieval tool: **AI Agents That Matter** (OpenReview browser challenge), **Bootstrap Methods: Another Look at the Jackknife** (minimal Project Euclid response after DOI resolution), and **A Simple Sequentially Rejective Multiple Test Procedure** (minimal JSTOR response). Their work identities and metadata were corroborated using the evidence in the linked audit. They are not classified as broken links.

Some alternative publisher pages also imposed access restrictions. Valid preprints remain where final-edition metadata could not be established reliably or differed from the cited edition. LeanGuard’s abstract citation metadata spells one author “Yanyan Zhang,” while its HTML byline spells “Yangyan Zhang”; the bibliography follows the abstract record and does not claim to resolve that discrepancy.

## Complete bibliography check

| Citation key | Work and current source | Year | Action / access |
|---|---|---|---|
| `yao2024tau` | [Tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1b126cc38b8638e07bef37e7b2bb72bf-Abstract-Conference.html) | 2025 | Publication/details updated |
| `cao2026procedure` | [Beyond Task Completion: Revealing Corrupt Success in LLM Agents through Procedure-Aware Evaluation](https://arxiv.org/abs/2603.03116v1) | 2026 | Verified; retained |
| `dubey2026monitor` | [Real-Time Detection and Repair of LLM Agent Failures](https://arxiv.org/abs/2608.02464) | 2026 | Verified; retained |
| `huang2026prefix` | [PrefixGuard: Online Failure Warning and Trace-Grounded Diagnosis for LLM Agents](https://arxiv.org/abs/2605.06455v2) | 2026 | Verified; retained |
| `reliability2026` | [ReliabilityBench: Evaluating LLM Agent Reliability Under Production-Like Stress Conditions](https://arxiv.org/abs/2601.06112) | 2026 | Verified; retained |
| `barke2026agentrx` | [AgentRx: Diagnosing AI Agent Failures from Execution Trajectories](https://aclanthology.org/2026.findings-emnlp.598/) | 2026 | Publication/details updated |
| `mazumder2026agentcheck` | [AgentCheck: A Reproduce-Intervene-Mitigate Workbench for LLM Agents over MCP](https://arxiv.org/abs/2607.11098v3) | 2026 | Verified; retained |
| `advani2026false` | [From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents](https://arxiv.org/abs/2606.09863) | 2026 | Verified; retained |
| `agarwal2021precipice` | [Deep Reinforcement Learning at the Edge of the Statistical Precipice](https://proceedings.neurips.cc/paper_files/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html) | 2021 | Publication/details updated |
| `andriushchenko2024agentharm` | [AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents](https://arxiv.org/abs/2410.09024) | 2024 | Verified; retained |
| `barres2025tau2` | [Tau2-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982v1) | 2025 | Verified; retained |
| `damour2022underspecification` | [Underspecification Presents Challenges for Credibility in Modern Machine Learning](https://jmlr.org/papers/v23/20-1335.html) | 2022 | Publication/details updated |
| `debenedetti2024agentdojo` | [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352v3) | 2024 | Verified; retained |
| `drouin2024workarena` | [WorkArena: How Capable Are Web Agents at Solving Common Knowledge Work Tasks?](https://arxiv.org/abs/2403.07718) | 2024 | Verified; retained |
| `gebru2021datasheets` | [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) | 2018 | Verified; retained |
| `geifman2017selective` | [Selective Classification for Deep Neural Networks](https://proceedings.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) | 2017 | Publication/details updated |
| `guo2017calibration` | [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html) | 2017 | Publication/details updated |
| `henderson2018matters` | [Deep Reinforcement Learning that Matters](https://arxiv.org/abs/1709.06560) | 2017 | Verified; retained |
| `jacobs2021measurement` | [Measurement and Fairness](https://arxiv.org/abs/1912.05511v3) | 2021 | Publication/details updated |
| `jimenez2024swebench` | [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://proceedings.iclr.cc/paper_files/paper/2024/hash/edac78c3e300629acfe6cbe9ca88fb84-Abstract-Conference.html) | 2024 | Publication/details updated |
| `kadavath2022know` | [Language Models (Mostly) Know What They Know](https://arxiv.org/abs/2207.05221) | 2022 | Verified; retained |
| `kiela2021dynabench` | [Dynabench: Rethinking Benchmarking in NLP](https://aclanthology.org/2021.naacl-main.324/) | 2021 | Publication/details updated |
| `kuhn2023semantic` | [Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation](https://arxiv.org/abs/2302.09664v3) | 2023 | Publication/details updated |
| `li2023apibank` | [API-Bank: A Comprehensive Benchmark for Tool-Augmented LLMs](https://aclanthology.org/2023.emnlp-main.187/) | 2023 | Publication/details updated |
| `liang2022helm` | [Holistic Evaluation of Language Models](https://arxiv.org/abs/2211.09110) | 2022 | Verified; retained |
| `lightman2023verify` | [Let’s Verify Step by Step](https://proceedings.iclr.cc/paper_files/paper/2024/hash/aca97732e30bcf1303bc22ac3924fd16-Abstract-Conference.html) | 2024 | Publication/details updated |
| `liu2023agentbench` | [AgentBench: Evaluating LLMs as Agents](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html) | 2024 | Publication/details updated |
| `liu2023geval` | [G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment](https://aclanthology.org/2023.emnlp-main.153/) | 2023 | Publication/details updated |
| `ma2024agentboard` | [AgentBoard: An Analytical Evaluation Board of Multi-turn LLM Agents](https://proceedings.neurips.cc/paper_files/paper/2024/hash/877b40688e330a0e2a3fc24084208dfa-Abstract-Datasets_and_Benchmarks_Track.html) | 2024 | Publication/details updated |
| `madaan2023selfrefine` | [Self-Refine: Iterative Refinement with Self-Feedback](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html) | 2023 | Publication/details updated |
| `manakul2023selfcheck` | [SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models](https://aclanthology.org/2023.emnlp-main.557/) | 2023 | Publication/details updated |
| `mialon2023gaia` | [GAIA: a benchmark for General AI Assistants](https://proceedings.iclr.cc/paper_files/paper/2024/hash/25ae35b5b1738d80f1f03a8713e405ec-Abstract-Conference.html) | 2024 | Publication/details updated |
| `mitchell2019modelcards` | [Model Cards for Model Reporting](https://arxiv.org/abs/1810.03993) | 2019 | Publication/details updated |
| `patil2023gorilla` | [Gorilla: Large Language Model Connected with Massive APIs](https://proceedings.neurips.cc/paper_files/paper/2024/hash/e4c61f578ff07830f5c37378dd3ecb0d-Abstract-Conference.html) | 2024 | Publication/details updated |
| `qin2023toolllm` | [ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs](https://proceedings.iclr.cc/paper_files/paper/2024/hash/28e50ee5b72e90b50e7196fde8ea260e-Abstract-Conference.html) | 2024 | Publication/details updated |
| `ribeiro2020checklist` | [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/) | 2020 | Publication/details updated |
| `schick2023toolformer` | [Toolformer: Language Models Can Teach Themselves to Use Tools](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html) | 2023 | Publication/details updated |
| `shinn2023reflexion` | [Reflexion: Language Agents with Verbal Reinforcement Learning](https://proceedings.neurips.cc/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html) | 2023 | Publication/details updated |
| `trivedi2024appworld` | [AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents](https://aclanthology.org/2024.acl-long.850/) | 2024 | Publication/details updated |
| `turpin2023unfaithful` | [Language Models Don’t Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting](https://proceedings.neurips.cc/paper_files/paper/2023/hash/ed3fea9033a80fea1376299fa7863f4a-Abstract-Conference.html) | 2023 | Publication/details updated |
| `xie2024osworld` | [OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](https://proceedings.neurips.cc/paper_files/paper/2024/hash/5d413e48f84dc61244b6be550f1cd8f5-Abstract-Datasets_and_Benchmarks_Track.html) | 2024 | Publication/details updated |
| `yao2023react` | [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629v3) | 2023 | Publication/details updated |
| `zhan2024injecagent` | [InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents](https://aclanthology.org/2024.findings-acl.624/) | 2024 | Publication/details updated |
| `zhang2024agentsafety` | [Agent-SafetyBench: Evaluating the Safety of LLM Agents](https://arxiv.org/abs/2412.14470) | 2024 | Verified; retained |
| `zheng2023judge` | [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html) | 2023 | Publication/details updated |
| `zhou2023webarena` | [WebArena: A Realistic Web Environment for Building Autonomous Agents](https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html) | 2024 | Publication/details updated |
| `efron1979bootstrap` | [Bootstrap Methods: Another Look at the Jackknife](https://doi.org/10.1214/aos/1176344552) | 1979 | Publication/details updated; original landing-page retrieval limited |
| `nist2023rmf` | [Artificial Intelligence Risk Management Framework (AI RMF 1.0)](https://doi.org/10.6028/NIST.AI.100-1) | 2023 | Publication/details updated |
| `nist2024genai` | [Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile](https://doi.org/10.6028/NIST.AI.600-1) | 2024 | Publication/details updated |
| `kapoor2025agents` | [AI Agents That Matter](https://openreview.net/forum?id=Zy4uFzMviZ) | 2025 | Verified; retained; original landing-page retrieval limited |
| `sharma2026ajar` | [Ajar: Measuring Open Privilege in Agent Defenses](https://arxiv.org/abs/2609.26900v1) | 2026 | Verified; retained |
| `levy2024stweb` | [ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents](https://arxiv.org/abs/2410.06703v7) | 2026 | Verified; retained |
| `ruan2024toolemu` | [Identifying the Risks of LM Agents with an LM-Emulated Sandbox](https://proceedings.iclr.cc/paper_files/paper/2024/hash/7274ed909a312d4d869cc328ad1c5f04-Abstract-Conference.html) | 2024 | Publication/details updated |
| `yuan2024rjudge` | [R-Judge: Benchmarking Safety Risk Awareness for LLM Agents](https://aclanthology.org/2024.findings-emnlp.79/) | 2024 | Publication/details updated |
| `wang2025agentspec` | [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://arxiv.org/abs/2503.18666v3) | 2026 | Publication/details updated |
| `sankar2026leanguard` | [LeanGuard: Lean-Verified Guardrails for Tool-Using Agents](https://arxiv.org/abs/2611.02332v1) | 2026 | Verified; retained |
| `yang2026agentboundary` | [AgentBoundary: Counterfactual Evaluation of Safety in Tool-Using LLM Agents](https://arxiv.org/abs/2609.33658v1) | 2026 | Verified; retained |
| `kang2026policyguide` | [PolicyGuide: From Guarding One Action to Guiding the Whole Workflow for Policy-Compliant LLM Agents](https://arxiv.org/abs/2608.19861v2) | 2026 | Verified; retained |
| `xiao2026contragent` | [Symbolic Temporal Supervision of LLM Agents Using Contracts](https://arxiv.org/abs/2609.18128v2) | 2026 | Verified; retained |
| `rabinovich2026nearmiss` | [Near-Miss: Latent Policy Failure Detection in Agentic Workflows](https://aclanthology.org/2026.gem-main.30/) | 2026 | Verified; retained |
| `zwerdling2025toolguard` | [Towards Enforcing Company Policy Adherence in Agentic Workflows](https://aclanthology.org/2025.emnlp-industry.41/) | 2025 | Verified; retained |
| `fagerland2013mcnemar` | [The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional](https://doi.org/10.1186/1471-2288-13-91) | 2013 | Verified; retained |
| `holm1979multiple` | [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733) | 1979 | Verified; retained; original landing-page retrieval limited |

The [structured audit](reference_link_audit_2026-11-14.json) records the original checked URLs, evidence links, edition notes and changed fields for every entry. Earlier audit files remain as historical records; this report supersedes their link-verification coverage.

The manuscript builder checks that cited keys exactly match the bibliography, with no missing or unused entries. Source verification is not independent replication or a text-similarity certification. Original writing and appropriate point-of-use attribution remain necessary; reference quantity alone does not prevent plagiarism. External availability can change after this dated check.
