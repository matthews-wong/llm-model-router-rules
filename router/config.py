"""Load rules from JSON; the file is data and is validated field by field."""

import json
from pathlib import Path
from typing import Any

from .errors import InvalidRuleError
from .router import Router
from .rules import Rule

KNOWN_RULE_KEYS = frozenset(
    {"name", "model", "fallbacks", "min_prompt_tokens", "max_prompt_tokens",
     "any_tags", "json_mode"}
)


def _rule_from_dict(index: int, raw: Any) -> Rule:
    if not isinstance(raw, dict):
        raise InvalidRuleError(f"rules[{index}] must be an object, got {type(raw).__name__}")
    unknown = sorted(set(raw) - KNOWN_RULE_KEYS)
    if unknown:
        raise InvalidRuleError(f"rules[{index}] has unknown keys {unknown}")
    for key in ("name", "model"):
        if not isinstance(raw.get(key), str):
            raise InvalidRuleError(f"rules[{index}].{key} must be a string")
    return Rule(
        name=raw["name"],
        model=raw["model"],
        fallbacks=tuple(raw.get("fallbacks", ())),
        min_prompt_tokens=raw.get("min_prompt_tokens", 0),
        max_prompt_tokens=raw.get("max_prompt_tokens"),
        any_tags=frozenset(raw.get("any_tags", ())),
        json_mode=raw.get("json_mode"),
    )


def router_from_dict(data: Any) -> Router:
    if not isinstance(data, dict) or not isinstance(data.get("rules"), list):
        raise InvalidRuleError("config must be an object with a 'rules' list")
    rules = [_rule_from_dict(i, raw) for i, raw in enumerate(data["rules"])]
    names = [rule.name for rule in rules]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        raise InvalidRuleError(f"duplicate rule names: {duplicates}")
    return Router(rules, default_model=data.get("default_model"))


def load_router(path: Path) -> Router:
    return router_from_dict(json.loads(path.read_text(encoding="utf-8")))
