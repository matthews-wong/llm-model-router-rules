import unittest

from router import InvalidRuleError, Request
from router.config import router_from_dict

VALID = {
    "default_model": "medium",
    "rules": [
        {"name": "short", "model": "small", "max_prompt_tokens": 50, "fallbacks": ["medium"]},
        {"name": "json", "model": "large", "json_mode": True, "any_tags": ["extract"]},
    ],
}


class ConfigTest(unittest.TestCase):
    def test_valid_config_routes(self):
        router = router_from_dict(VALID)
        self.assertEqual(router.decide(Request("hi")).model, "small")
        self.assertEqual(router.decide(Request("x" * 4000)).model, "medium")

    def test_rejects_bad_shapes_with_location(self):
        cases = {
            "rules[0] must be an object": {"rules": ["nope"]},
            "unknown keys ['colour']": {"rules": [{"name": "a", "model": "m", "colour": 1}]},
            "rules[0].model must be a string": {"rules": [{"name": "a", "model": 3}]},
            "duplicate rule names: ['a']": {
                "rules": [{"name": "a", "model": "m"}, {"name": "a", "model": "n"}]
            },
            "'rules' list": [],
        }
        for message, data in cases.items():
            with self.assertRaises(InvalidRuleError) as ctx:
                router_from_dict(data)
            self.assertIn(message, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
