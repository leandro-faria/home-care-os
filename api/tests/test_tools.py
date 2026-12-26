import sqlite3
from contextlib import closing, contextmanager

import pytest
from pydantic import ValidationError

from homecare.converse import reply, tool_config
from homecare.demo import NOW, NURSE, TECH, database
from homecare.tools import Scope, ToolError, execute

SEARCH = "search_protocols"
COUNT = "get_incident_summary"
WEEK = {"category": "bipap_alarm", "days": 7}


@pytest.fixture
def db():
    with closing(database()) as connection:
        yield connection


@contextmanager
def seed(db):
    db.execute("PRAGMA query_only = OFF")
    try:
        with db:
            yield
    finally:
        db.execute("PRAGMA query_only = ON")


def test_cited_section_with_unaccented_keywords(db):
    result = execute(db, NURSE, SEARCH, {"query": "CONECTOR ilustracao"})
    assert result == {
        "matches": [
            {
                "protocol": "guide",
                "version": 2,
                "section": "s3",
                "page": 1,
                "excerpt": "A ilustração A identifica o conector.",
            }
        ]
    }
    assert execute(db, NURSE, SEARCH, {"query": "inexistente"}) == {"matches": []}


def test_section_grant_and_tool_grant_are_independent(db):
    assert len(execute(db, NURSE, SEARCH, {"query": "conector"})["matches"]) == 2
    assert [
        hit["section"]
        for hit in execute(db, TECH, SEARCH, {"query": "conector"})["matches"]
    ] == ["s3"]
    with pytest.raises(ToolError, match="access_denied"):
        execute(db, TECH, COUNT, WEEK)


@pytest.mark.parametrize(
    "status,current", [("draft", 1), ("withdrawn", 1), ("published", 0)]
)
def test_stale_grants_do_not_restore_unpublished_sections(db, status, current):
    with seed(db):
        db.execute("UPDATE sections SET status = ?, is_current = ?", (status, current))
    assert execute(db, NURSE, SEARCH, {"query": "conector"}) == {"matches": []}


@pytest.mark.parametrize(
    "organization,patient", [("org-b", "example-1"), ("org-a", "example-2")]
)
def test_isolate_both_patient_and_provider_even_with_overlapping_ids(
    db, organization, patient
):
    with seed(db):
        db.execute(
            "INSERT INTO sections VALUES (?,?,'guide',2,'s3',1,'restricted','published',1)",
            (organization, patient),
        )
        db.execute(
            "INSERT INTO section_access VALUES (?,?,'nurse','guide',2,'s3')",
            (organization, patient),
        )
        db.execute(
            "INSERT INTO incidents VALUES (?,?,'bipap_alarm','confirmed',?)",
            (organization, patient, NOW.timestamp()),
        )
    assert execute(db, NURSE, SEARCH, {"query": "restricted"}) == {"matches": []}
    assert execute(db, NURSE, COUNT, WEEK, now=NOW)["count"] == 2
    other = Scope(organization, patient, "nurse")
    assert tool_config(db, other) == {}
    for name, args in [(SEARCH, {"query": "restricted"}), (COUNT, WEEK)]:
        with pytest.raises(ToolError, match="access_denied"):
            execute(db, other, name, args)


def test_count_confirmed_in_inclusive_rolling_window(db):
    end = NOW.timestamp()
    start = end - 7 * 86400
    with seed(db):
        db.executemany(
            "INSERT INTO incidents VALUES ('org-a','example-1','bipap_alarm',?,?)",
            [
                ("confirmed", start),
                ("confirmed", end),
                ("confirmed", start - 1),
                ("confirmed", end + 1),
                ("draft", end - 1),
            ],
        )
    assert execute(db, NURSE, COUNT, WEEK, now=NOW) == {**WEEK, "count": 4}
    assert execute(db, NURSE, COUNT, {**WEEK, "days": 30}, now=NOW)["count"] == 6


@pytest.mark.parametrize(
    "name, args",
    [
        ("publish_protocol", {}),
        (SEARCH, {"query": "conector", "patient": "example-2"}),
        (SEARCH, {"query": "!?"}),
        (SEARCH, {"query": "x" * 121}),
        (COUNT, {**WEEK, "user": "admin"}),
        (COUNT, {**WEEK, "organization": "org-b"}),
        (COUNT, {**WEEK, "category": "any"}),
        *[(COUNT, {**WEEK, "days": days}) for days in (0, 31, "7", True, 1.5)],
    ],
)
def test_invalid_call_discloses_no_data(db, name, args):
    result = reply(db, NURSE, {"toolUseId": "id_8", "name": name, "input": args})
    error = "unknown_tool" if name == "publish_protocol" else "invalid_arguments"
    assert result == {
        "toolResult": {
            "toolUseId": "id_8",
            "status": "error",
            "content": [{"json": {"error": error}}],
        }
    }


def test_tool_contract_and_revocation_between_offer_and_execution(db):
    specs = tool_config(db, NURSE)["toolConfig"]["tools"]
    assert {item["toolSpec"]["name"] for item in specs} == {COUNT, SEARCH}
    for item in specs:
        schema = item["toolSpec"]["inputSchema"]["json"]
        assert schema["additionalProperties"] is False
        assert set(schema["properties"]).isdisjoint({"user", "patient", "organization"})
    with seed(db):
        db.execute("UPDATE assignments SET active = 0 WHERE user = 'nurse'")
    assert tool_config(db, NURSE) == {}
    with pytest.raises(ToolError, match="access_denied"):
        execute(db, NURSE, COUNT, WEEK)


def test_successful_zero_is_distinct_from_storage_failure(db):
    args = {"category": "other_equipment_alarm", "days": 1}
    call = {"toolUseId": "call_9", "name": COUNT, "input": args}
    assert reply(db, NURSE, call, now=NOW) == {
        "toolResult": {
            "status": "success",
            "toolUseId": "call_9",
            "content": [{"json": {**args, "count": 0}}],
        }
    }
    db.close()
    assert reply(db, NURSE, call, now=NOW) == {
        "toolResult": {
            "status": "error",
            "toolUseId": "call_9",
            "content": [{"json": {"error": "unavailable"}}],
        }
    }


def test_no_result_without_a_correlation_id(db):
    with pytest.raises(ValidationError):
        reply(db, NURSE, {"name": COUNT, "input": WEEK})


def test_demo_is_read_only(db):
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        db.execute("UPDATE assignments SET active = 1")


def test_caller_transaction_is_never_committed_or_rolled_back(db):
    db.execute("BEGIN")
    with pytest.raises(ToolError, match="unavailable"):
        execute(db, NURSE, COUNT, WEEK)
    assert db.in_transaction


def test_search_result_limit_and_version_specific_grant(db):
    with seed(db):
        for index in range(6):
            section = f"row-{index}"
            db.execute(
                "INSERT INTO sections VALUES ('org-a','example-1','demo',2,?,1,'sample','published',1)",
                (section,),
            )
            db.execute(
                "INSERT INTO section_access VALUES ('org-a','example-1','nurse','demo',?,?)",
                (1 if index == 0 else 2, section),
            )
    results = execute(db, NURSE, SEARCH, {"query": "sample"})
    assert [hit["section"] for hit in results["matches"]] == ["row-1", "row-2", "row-3"]
