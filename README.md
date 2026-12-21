# llm-model-router-rules

Rule-based model routing for an LLM gateway. Each request is matched against an
ordered list of rules (prompt size, tag, JSON mode) and sent to the first model
that fits, with a stated reason and a fallback chain. Stdlib Python, offline,
deterministic fake provider.

## Why rules

A cheap model is right for short classification calls and wrong for long
documents. Putting that choice in data, not in call sites, makes it reviewable
and testable.

## Usage

```python
from pathlib import Path
from router import Request
from router.config import load_router

router = load_router(Path("fixtures/rules.json"))
decision = router.decide(Request("Label this ticket", tags=frozenset({"classify"})))
print(decision.rule, decision.model, decision.fallbacks)
# result = router.complete(provider, request)   # walks the fallback chain
```

Rules are checked in order and the first match wins, so put narrow rules first.
Prompt size is estimated as one token per four characters; it is a routing
heuristic, not a billing figure. A model that raises `ProviderUnavailable` is
skipped for the next one in the rule's `fallbacks`. If nothing matches and the
config has no `default_model`, `decide` raises `NoRouteError` with the request's
size and tags.

## Rules file

`fixtures/rules.json` is the example. Keys per rule: `name`, `model`,
`fallbacks`, `min_prompt_tokens`, `max_prompt_tokens`, `any_tags` (one must be
present), `json_mode`. Unknown keys, duplicate names and bad bounds are rejected
with the rule's position in the error.

## Validate

```
make validate
```

Runs the unit tests and `scripts/route_report.py`, which routes the 14 requests
in `fixtures/requests.json` (synthetic, sized by character count):

```
rule                model   requests
classify-short      small          6
default             medium         3
long-context        large          2
structured-extract  medium         3
```

These counts show the rules behaving on fixtures; they say nothing about cost
or quality on real traffic.
