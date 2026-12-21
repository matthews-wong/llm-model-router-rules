"""Route the fixture requests and print how many land on each rule and model."""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from router import Request  # noqa: E402
from router.config import load_router  # noqa: E402


def main() -> int:
    router = load_router(ROOT / "fixtures" / "rules.json")
    raw = json.loads((ROOT / "fixtures" / "requests.json").read_text(encoding="utf-8"))
    by_rule: Counter[tuple[str, str]] = Counter()
    for item in raw:
        request = Request(
            prompt="x" * item["prompt_chars"],
            tags=frozenset(item["tags"]),
            json_mode=item["json_mode"],
        )
        decision = router.decide(request)
        by_rule[(decision.rule, decision.model)] += 1
    print(f"fixture requests: {len(raw)}")
    print(f"{'rule':<20}{'model':<8}{'requests':>8}")
    for (rule, model), count in sorted(by_rule.items()):
        print(f"{rule:<20}{model:<8}{count:>8}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
