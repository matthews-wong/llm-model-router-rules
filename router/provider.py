"""Provider seam: every model call goes through `complete(model, request)`."""

from dataclasses import dataclass
from typing import Protocol

from .errors import ProviderUnavailable


@dataclass(frozen=True)
class Request:
    prompt: str
    tags: frozenset[str] = frozenset()
    json_mode: bool = False


@dataclass(frozen=True)
class Response:
    text: str
    model: str


class Provider(Protocol):
    def complete(self, model: str, request: Request) -> Response: ...


class FakeProvider:
    """Deterministic provider; models listed in `down` always fail."""

    def __init__(self, down: frozenset[str] = frozenset()) -> None:
        self._down = down
        self.calls: list[str] = []

    def complete(self, model: str, request: Request) -> Response:
        self.calls.append(model)
        if model in self._down:
            raise ProviderUnavailable(f"model {model!r} is unavailable")
        return Response(text=f"{model}:ok", model=model)
