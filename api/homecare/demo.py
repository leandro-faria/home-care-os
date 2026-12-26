"""Fictional fixtures and model requests. No files, external services or credentials."""

import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from .converse import reply, tool_config
from .tools import Scope

NOW = datetime(2026, 1, 10, 12, tzinfo=UTC)
NURSE = Scope("org-a", "example-1", "nurse")
TECH = Scope("org-a", "example-1", "technician")


def database() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE assignments (organization, patient, user, tool, active);
        CREATE TABLE sections (organization, patient, protocol, version, section,
                               page, excerpt, status, is_current);
        CREATE TABLE section_access (organization, patient, user, protocol, version, section);
        CREATE TABLE incidents (organization, patient, category, status, occurred_at);

        INSERT INTO assignments VALUES
            ('org-a','example-1','nurse','search_protocols',1),
            ('org-a','example-1','nurse','get_incident_summary',1),
            ('org-a','example-1','technician','search_protocols',1);
        INSERT INTO sections VALUES
            ('org-a','example-1','guide',2,'s3',1,'A ilustração A identifica o conector.','published',1),
            ('org-a','example-1','guide',2,'s4',2,'O conector aparece na figura B.','published',1);
        INSERT INTO section_access VALUES
            ('org-a','example-1','nurse','guide',2,'s3'),
            ('org-a','example-1','nurse','guide',2,'s4'),
            ('org-a','example-1','technician','guide',2,'s3');
    """)
    db.executemany(
        "INSERT INTO incidents VALUES ('org-a','example-1','bipap_alarm','confirmed',?)",
        [(NOW.timestamp() - hours * 3600,) for hours in (12, 48, 200)],
    )
    db.commit()
    db.execute("PRAGMA query_only = ON")
    return db


if __name__ == "__main__":
    requests = [
        {
            "toolUseId": "call_6",
            "name": "search_protocols",
            "input": {"query": "ilustracao conector"},
        },
        {
            "toolUseId": "call_7",
            "name": "get_incident_summary",
            "input": {"category": "bipap_alarm", "days": 7},
        },
    ]
    with closing(database()) as db:
        print(
            "Offered tools:",
            [
                t["toolSpec"]["name"]
                for t in tool_config(db, NURSE)["toolConfig"]["tools"]
            ],
        )
        for request in requests:
            print(json.dumps({"toolUse": request}, ensure_ascii=False))
            print(json.dumps(reply(db, NURSE, request, now=NOW), ensure_ascii=False))
