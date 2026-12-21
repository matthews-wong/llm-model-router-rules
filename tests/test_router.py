import unittest

from router import AllModelsFailed, FakeProvider, NoRouteError, Request
from router.router import Router
from router.rules import Rule

RULES = [
    Rule("classify", "small", fallbacks=("large",), any_tags=frozenset({"classify"})),
    Rule("long", "large", min_prompt_tokens=500),
]


class RouterTest(unittest.TestCase):
    def test_first_matching_rule_wins(self):
        request = Request("x" * 4000, tags=frozenset({"classify"}))
        self.assertEqual(Router(RULES).decide(request).rule, "classify")

    def test_default_model_when_nothing_matches(self):
        decision = Router(RULES, default_model="medium").decide(Request("hi"))
        self.assertEqual((decision.rule, decision.model), ("default", "medium"))

    def test_no_match_and_no_default_names_the_request(self):
        with self.assertRaises(NoRouteError) as ctx:
            Router(RULES).decide(Request("hi", tags=frozenset({"chat"})))
        self.assertIn("['chat']", str(ctx.exception))

    def test_falls_back_when_primary_is_down(self):
        provider = FakeProvider(down=frozenset({"small"}))
        result = Router(RULES).complete(
            provider, Request("hi", tags=frozenset({"classify"}))
        )
        self.assertEqual(result.response.model, "large")
        self.assertEqual(result.tried, ("small", "large"))

    def test_all_models_failing_lists_the_chain(self):
        provider = FakeProvider(down=frozenset({"small", "large"}))
        with self.assertRaises(AllModelsFailed) as ctx:
            Router(RULES).complete(provider, Request("hi", tags=frozenset({"classify"})))
        self.assertIn("['small', 'large']", str(ctx.exception))

    def test_healthy_primary_makes_one_call(self):
        provider = FakeProvider()
        Router(RULES).complete(provider, Request("hi", tags=frozenset({"classify"})))
        self.assertEqual(provider.calls, ["small"])


if __name__ == "__main__":
    unittest.main()
