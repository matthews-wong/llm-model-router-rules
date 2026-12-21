# llm-model-router-rules

Rule-based model routing for an LLM gateway. Each request is matched against an
ordered list of rules (prompt size, tag, JSON mode) and sent to the first model
that fits, with a stated reason and a fallback chain. Stdlib Python, offline,
deterministic fake provider.

## Why rules

A cheap model is right for short classification calls and wrong for long
documents. Putting that choice in data, not in call sites, makes it reviewable
and testable.
