import unittest

from router import InvalidRuleError, Request
from router.rules import Rule

SHORT = Request(prompt="x" * 40)  # 10 estimated tokens
LONG = Request(prompt="x" * 4000)  # 1000 estimated tokens


class RuleTest(unittest.TestCase):
    def test_token_bounds_are_inclusive(self):
        rule = Rule("mid", "m", min_prompt_tokens=10, max_prompt_tokens=10)
        self.assertTrue(rule.matches(SHORT))
        self.assertFalse(rule.matches(LONG))

    def test_rule_without_conditions_matches_everything(self):
        self.assertTrue(Rule("any", "m").matches(LONG))

    def test_any_tags_needs_one_overlap(self):
        rule = Rule("t", "m", any_tags=frozenset({"classify", "extract"}))
        self.assertTrue(rule.matches(Request("p", tags=frozenset({"extract", "x"}))))
        self.assertFalse(rule.matches(Request("p", tags=frozenset({"chat"}))))
        self.assertFalse(rule.matches(Request("p")))

    def test_json_mode_condition(self):
        rule = Rule("j", "m", json_mode=True)
        self.assertTrue(rule.matches(Request("p", json_mode=True)))
        self.assertFalse(rule.matches(Request("p")))

    def test_invalid_rules_name_the_rule(self):
        bad = [
            dict(name="", model="m"),
            dict(name="a", model=""),
            dict(name="b", model="m", min_prompt_tokens=-1),
            dict(name="c", model="m", min_prompt_tokens=5, max_prompt_tokens=2),
            dict(name="d", model="m", fallbacks=("m",)),
        ]
        for kwargs in bad:
            with self.assertRaises(InvalidRuleError) as ctx:
                Rule(**kwargs)
            if kwargs["name"]:
                self.assertIn(repr(kwargs["name"]), str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
