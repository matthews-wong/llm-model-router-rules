import json
import unittest
from pathlib import Path

from router import Request
from router.config import load_router

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


class FixtureRoutingTest(unittest.TestCase):
    def test_fixture_requests_route_as_documented(self):
        router = load_router(FIXTURES / "rules.json")
        expected = {
            "cls-1": "classify-short",
            "cls-long": "default",
            "ext-1": "structured-extract",
            "doc-1": "long-context",
            "doc-2": "long-context",
            "chat-2": "default",
        }
        raw = {r["id"]: r for r in json.loads((FIXTURES / "requests.json").read_text())}
        for request_id, rule in expected.items():
            item = raw[request_id]
            request = Request(
                "x" * item["prompt_chars"], frozenset(item["tags"]), item["json_mode"]
            )
            self.assertEqual(router.decide(request).rule, rule, request_id)


if __name__ == "__main__":
    unittest.main()
