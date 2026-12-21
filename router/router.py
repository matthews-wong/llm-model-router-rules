"""First-match routing with an ordered fallback chain."""

from dataclasses import dataclass

from .errors import AllModelsFailed, NoRouteError, ProviderUnavailable
from .provider import Provider, Request, Response
from .rules import Rule

DEFAULT_RULE_NAME = "default"


@dataclass(frozen=True)
class Decision:
    rule: str
    model: str
    fallbacks: tuple[str, ...]


@dataclass(frozen=True)
class RoutedResponse:
    response: Response
    decision: Decision
    tried: tuple[str, ...]


class Router:
    def __init__(self, rules: list[Rule], default_model: str | None = None) -> None:
        self._rules = tuple(rules)
        self._default = default_model

    def decide(self, request: Request) -> Decision:
        for rule in self._rules:
            if rule.matches(request):
                return Decision(rule.name, rule.model, rule.fallbacks)
        if self._default is None:
            raise NoRouteError(
                f"no rule matched a request of {len(request.prompt)} chars "
                f"with tags {sorted(request.tags)} and no default model is set"
            )
        return Decision(DEFAULT_RULE_NAME, self._default, ())

    def complete(self, provider: Provider, request: Request) -> RoutedResponse:
        decision = self.decide(request)
        chain = (decision.model, *decision.fallbacks)
        tried: list[str] = []
        errors: list[str] = []
        for model in chain:
            tried.append(model)
            try:
                response = provider.complete(model, request)
            except ProviderUnavailable as error:
                errors.append(str(error))
                continue
            return RoutedResponse(response, decision, tuple(tried))
        raise AllModelsFailed(
            f"rule {decision.rule!r}: all of {list(chain)} failed: {errors}"
        )
