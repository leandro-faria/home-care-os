"""Application-owned contract for a model turn and its optional lookup."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ToolDescription:
    name: str
    description: str
    input_schema: dict[str, object]


@dataclass(frozen=True)
class ToolRequest:
    id: str
    name: str
    arguments: dict[str, object]


@dataclass(frozen=True)
class ToolResult:
    request_id: str
    data: dict[str, object]


@dataclass(frozen=True)
class FinalAnswer:
    request_id: str


@dataclass(frozen=True)
class Usage:
    input_tokens: int | None = None
    output_tokens: int | None = None


@dataclass(frozen=True)
class ModelTurn:
    output: ToolRequest | FinalAnswer
    usage: Usage | None = None


class Model(Protocol):
    def __call__(
        self,
        question: str,
        tools: tuple[ToolDescription, ...],
        exchange: tuple[ToolRequest, ToolResult] | None = None,
    ) -> ModelTurn: ...
