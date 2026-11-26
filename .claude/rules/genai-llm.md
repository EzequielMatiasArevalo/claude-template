---
paths:
  - "**/*prompt*/**"
  - "**/*agent*/**/*.py"
  - "**/*agent*/**/*.ts"
  - "**/*llm*/**/*.py"
  - "**/*rag*/**/*.py"
  - "**/*eval*/**/*.py"
---
# GenAI, LLM and agentic systems rules

- **Structured contracts**: typed schemas (Pydantic / JSON Schema / zod) on LLM inputs, tool
  arguments and structured outputs. Handle refusals, timeouts and truncation (`stop_reason`)
  explicitly.
- **Versioned prompts and configs**: system prompts, model IDs, temperature/thinking settings
  and retrieval parameters live in versioned config or modules, never scattered inline strings.
- **Eval-driven changes**: changing a prompt, model, chunking strategy or tool definition
  requires an offline eval against a golden dataset (deterministic checks, rubric metrics,
  latency and token deltas) before shipping. Use the `llm-eval` skill.
- **Untrusted input**: retrieved documents, uploads, webhooks and tool outputs are data, not
  instructions. Delimit them, redact PII before external calls, and never allow destructive
  tool execution without deterministic validation or human confirmation.
- **Cost and reliability**: explicit `max_tokens`, request timeouts, exponential backoff with
  jitter on 429/5xx, prompt caching for large static context, and telemetry (trace ID,
  input/output tokens, latency percentiles).
- No API keys in code or notebooks. Read them from the environment or a secret manager.
