"""A routing rule: conditions on a request and the model that serves it."""

from dataclasses import dataclass

from .errors import InvalidRuleError
from .provider import Request
from .tokens import estimate_tokens


@dataclass(frozen=True)
class Rule:
    name: str
    model: str
    fallbacks: tuple[str, ...] = ()
    min_prompt_tokens: int = 0
    max_prompt_tokens: int | None = None
    any_tags: frozenset[str] = frozenset()
    json_mode: bool | None = None

    def __post_init__(self) -> None:
        if not self.name:
            raise InvalidRuleError("rule name must not be empty")
        if not self.model:
            raise InvalidRuleError(f"rule {self.name!r}: model must not be empty")
        if self.min_prompt_tokens < 0:
            raise InvalidRuleError(
                f"rule {self.name!r}: min_prompt_tokens must be >= 0, "
                f"got {self.min_prompt_tokens}"
            )
        if (
            self.max_prompt_tokens is not None
            and self.max_prompt_tokens < self.min_prompt_tokens
        ):
            raise InvalidRuleError(
                f"rule {self.name!r}: max_prompt_tokens {self.max_prompt_tokens} "
                f"is below min_prompt_tokens {self.min_prompt_tokens}"
            )
        if self.model in self.fallbacks:
            raise InvalidRuleError(
                f"rule {self.name!r}: fallback list repeats model {self.model!r}"
            )

    def matches(self, request: Request) -> bool:
        tokens = estimate_tokens(request.prompt)
        if tokens < self.min_prompt_tokens:
            return False
        if self.max_prompt_tokens is not None and tokens > self.max_prompt_tokens:
            return False
        if self.any_tags and not (self.any_tags & request.tags):
            return False
        return self.json_mode is None or self.json_mode == request.json_mode
