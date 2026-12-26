"""Offline adapter for a single Bedrock Converse toolUse block."""

import sqlite3
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .tools import TOOLS, Scope, ToolError, execute, permitted


class ToolUse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    toolUseId: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    name: str = Field(min_length=1, max_length=64)
    input: dict


def tool_config(db: sqlite3.Connection, scope: Scope) -> dict:
    allowed = permitted(db, scope)
    specs = [
        {
            "toolSpec": {
                "name": name,
                "description": schema.__doc__,
                "inputSchema": {"json": schema.model_json_schema()},
            }
        }
        for name, schema in TOOLS.items()
        if name in allowed
    ]
    return {"toolConfig": {"tools": specs}} if specs else {}


def reply(
    db: sqlite3.Connection, scope: Scope, block: dict, *, now: datetime | None = None
) -> dict:
    # A malformed envelope has no trustworthy correlation ID. Abort that turn.
    call = ToolUse.model_validate(block)
    try:
        data = execute(db, scope, call.name, call.input, now=now)
        status = "success"
    except ToolError as error:
        data = {"error": str(error)}
        status = "error"
    return {
        "toolResult": {
            "toolUseId": call.toolUseId,
            "status": status,
            "content": [{"json": data}],
        }
    }
