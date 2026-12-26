"""Two bounded reads. Only the tool name and arguments come from a model."""

import re
import sqlite3
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


@dataclass(frozen=True)
class Scope:
    organization: str
    patient: str
    user: str


def words(text: str) -> set[str]:
    normalized = unicodedata.normalize("NFD", text.casefold())
    plain = "".join(c for c in normalized if not unicodedata.combining(c))
    return set(re.findall(r"[^\W_]+", plain))


class Arguments(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)


class Search(Arguments):
    """Find current approved sections using a few Portuguese keywords."""

    query: str = Field(min_length=2, max_length=120)

    @field_validator("query")
    @classmethod
    def require_keywords(cls, query: str) -> str:
        if not words(query):
            raise ValueError("Missing keywords")
        return query


class Summary(Arguments):
    """Count confirmed incident records in the past N rolling 24-hour periods."""

    category: Literal["bipap_alarm", "other_equipment_alarm"]
    days: int = Field(ge=1, le=30)


TOOLS = {"search_protocols": Search, "get_incident_summary": Summary}


class ToolError(Exception):
    """Only these short codes cross the model boundary."""


def permitted(db: sqlite3.Connection, scope: Scope) -> set[str]:
    rows = db.execute(
        """SELECT tool FROM assignments
           WHERE organization = ? AND patient = ? AND user = ? AND active = 1""",
        (scope.organization, scope.patient, scope.user),
    )
    return {row[0] for row in rows}


def search_protocols(db: sqlite3.Connection, scope: Scope, args: Search) -> dict:
    sections = db.execute(
        """SELECT s.protocol, s.version, s.section, s.page, s.excerpt
           FROM sections s
           JOIN section_access a USING (organization, patient, protocol, version, section)
           WHERE s.organization = ? AND s.patient = ? AND a.user = ?
             AND s.status = 'published' AND s.is_current = 1
           ORDER BY s.protocol, s.section""",
        (scope.organization, scope.patient, scope.user),
    )
    keywords = words(args.query)
    hits = []
    for protocol, version, section, page, excerpt in sections:
        if keywords <= words(excerpt):
            hits.append(
                {
                    "protocol": protocol,
                    "version": version,
                    "section": section,
                    "page": page,
                    "excerpt": excerpt,
                }
            )
            if len(hits) == 3:
                break
    return {"matches": hits}


def get_incident_summary(
    db: sqlite3.Connection, scope: Scope, args: Summary, now: datetime
) -> dict:
    end = now.astimezone(UTC)
    start = end - timedelta(days=args.days)
    (count,) = db.execute(
        """SELECT COUNT(*) FROM incidents
           WHERE organization = ? AND patient = ? AND category = ?
             AND status = 'confirmed' AND occurred_at >= ? AND occurred_at <= ?""",
        (
            scope.organization,
            scope.patient,
            args.category,
            start.timestamp(),
            end.timestamp(),
        ),
    ).fetchone()
    return {"category": args.category, "days": args.days, "count": count}


def execute(
    db: sqlite3.Connection,
    scope: Scope,
    name: str,
    arguments: object,
    *,
    now: datetime | None = None,
) -> dict:
    """Recheck each call against one read snapshot, even if already offered."""
    schema = TOOLS.get(name)
    if schema is None:
        raise ToolError("unknown_tool")
    try:
        args = schema.model_validate(arguments)
    except ValidationError:
        raise ToolError("invalid_arguments") from None

    try:
        if db.in_transaction:
            raise ToolError("unavailable")
        with db:
            db.execute("BEGIN")
            if name not in permitted(db, scope):
                raise ToolError("access_denied")
            if isinstance(args, Search):
                return search_protocols(db, scope, args)
            return get_incident_summary(db, scope, args, now or datetime.now(UTC))
    except sqlite3.Error:
        raise ToolError("unavailable") from None
