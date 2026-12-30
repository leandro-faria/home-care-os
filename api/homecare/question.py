"""Answer an incident-count question through the existing read-only tools."""

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from pydantic import Field

from .model import FinalAnswer, Model, ToolDescription, ToolRequest, ToolResult
from .tools import TOOLS, Scope, Summary, ToolError, execute, permitted

COUNT_TOOL = "get_incident_summary"
CATEGORY_LABELS = {
    "bipap_alarm": "alarmes do BiPAP",
    "other_equipment_alarm": "alarmes de outros equipamentos",
}


class IncidentEvidence(Summary):
    count: int = Field(ge=0)


@dataclass(frozen=True)
class Answer:
    text: str
    evidence: IncidentEvidence
    status: Literal["answer"] = "answer"


@dataclass(frozen=True)
class Unavailable:
    text: str = "Não foi possível verificar os registros solicitados."
    evidence: None = None
    status: Literal["unavailable"] = "unavailable"


def ask_question(
    question: str,
    scope: Scope,
    *,
    db: sqlite3.Connection,
    model: Model,
    now: datetime | None = None,
) -> Answer | Unavailable:
    """Offer a permitted count, perform one lookup and render verified facts."""
    try:
        allowed = permitted(db, scope)
    except sqlite3.Error:
        return Unavailable()

    if COUNT_TOOL not in allowed:
        return Unavailable()
    schema = TOOLS[COUNT_TOOL]
    tools = (
        ToolDescription(COUNT_TOOL, schema.__doc__ or "", schema.model_json_schema()),
    )

    request = model(question, tools).output
    if not isinstance(request, ToolRequest) or request.name != COUNT_TOOL:
        return Unavailable()

    try:
        data = execute(db, scope, request.name, request.arguments, now=now)
    except ToolError:
        return Unavailable()
    evidence = IncidentEvidence.model_validate(data)
    result = ToolResult(request.id, data)
    final = model(question, tools, (request, result)).output
    if not isinstance(final, FinalAnswer) or final.request_id != result.request_id:
        return Unavailable()

    period = (
        "No último dia" if evidence.days == 1 else f"Nos últimos {evidence.days} dias"
    )
    records = "registro confirmado" if evidence.count == 1 else "registros confirmados"
    category = CATEGORY_LABELS[evidence.category]
    return Answer(
        f"{period}, houve {evidence.count} {records} de {category}.", evidence
    )
