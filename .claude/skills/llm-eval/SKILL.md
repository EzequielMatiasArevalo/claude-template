---
name: llm-eval
description: Design, run and analyze reproducible evaluations for GenAI, LLM, RAG or agent workflows using golden and adversarial datasets, deterministic graders, calibrated rubric judges, and latency/token-cost comparison against a baseline. Use before changing prompts, models, retrieval or agent tools.
argument-hint: <component under test> [repo-name]
---
# GenAI / LLM / agent evaluation

Target: `$ARGUMENTS`. Delegate harness code to `ai-agent-engineer` and metric analysis to
`data-scientist`. Follow `.claude/rules/genai-llm.md`.

1. **Contract**: which step is under test (prompt, RAG retrieval, generation, tool-using
   agent); deployment constraints (p95 latency budget, cost per 1k calls); what failures cost.
2. **Dataset** (versioned JSONL/Parquet in the repo, no real PII):
   - **Golden core**: 20–100 representative cases with expected outputs or facts
   - **Edge cases**: ambiguous queries, missing context, long inputs, multilingual/unicode
   - **Adversarial cases**: prompt injection inside retrieved docs, jailbreak strings,
     unauthorized tool-call attempts
3. **Graders** (prefer deterministic):
   - Tier 1, deterministic: schema validity, required fields, citation presence and span match,
     forbidden strings and PII leaks, expected tool-call sequence.
   - Tier 2, reference-based: exact/fuzzy field match, retrieval recall@k and MRR.
   - Tier 3, LLM rubric (only for open-ended quality or faithfulness): binary or 1–5 with explicit
     pass criteria, checked against a small human-labeled slice before trusting it.
4. **Run baseline vs candidate**: fixed seeds or temperature 0 where possible, several runs to
   gauge variance. Log prompt/config hash, model ID, git commit, pass rate per slice, p50/p95
   latency, input/output tokens and estimated cost.
5. **Decide**: inspect and categorize failures before tweaking prompts. Ship only if no slice
   regresses beyond tolerance. Promote fast deterministic checks into CI (`pytest`), and save
   durable findings with `remember`.
