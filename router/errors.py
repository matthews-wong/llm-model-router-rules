"""Failure classes the router distinguishes."""


class RouterError(Exception):
    """Base class for routing failures."""


class ProviderUnavailable(RouterError):
    """A model failed in a way another model may not."""


class NoRouteError(RouterError):
    """No rule matched and no default model is configured."""


class AllModelsFailed(RouterError):
    """The chosen model and every fallback failed."""


class InvalidRuleError(RouterError):
    """A rule definition is malformed."""
