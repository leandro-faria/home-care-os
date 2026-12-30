import re
from contextlib import closing

import pytest

from homecare.ask_demo import scripted_model
from homecare.demo import NOW, NURSE, TECH, database
from homecare.model import FinalAnswer, ModelTurn, ToolRequest, ToolResult, Usage
from homecare.question import ask_question

COUNT = "get_incident_summary"
WEEK_QUESTION = "Quantos alarmes do BiPAP foram registrados nos últimos sete dias?"
OTHER_QUESTION = (
    "Quantos alarmes de outros equipamentos foram registrados no último dia?"
)


@pytest.fixture
def db():
    with closing(database()) as connection:
        yield connection


def test_answers_a_portuguese_question_with_verified_reports(db):
    request = ToolRequest("count-7", COUNT, {"category": "bipap_alarm", "days": 7})

    def model(question, tools, exchange=None):
        assert question == WEEK_QUESTION
        assert [tool.name for tool in tools] == [COUNT]
        assert set(tools[0].input_schema["properties"]) == {"category", "days"}
        assert tools[0].input_schema["additionalProperties"] is False
        if exchange is None:
            return ModelTurn(request, usage=Usage(input_tokens=50, output_tokens=12))
        assert exchange == (
            request,
            ToolResult("count-7", {"category": "bipap_alarm", "days": 7, "count": 2}),
        )
        return ModelTurn(FinalAnswer(request_id="count-7"))

    outcome = ask_question(WEEK_QUESTION, NURSE, db=db, model=model, now=NOW)

    assert outcome.status == "answer"
    assert outcome.evidence is not None
    assert outcome.evidence.model_dump() == {
        "category": "bipap_alarm",
        "days": 7,
        "count": 2,
    }
    assert "BiPAP" in outcome.text
    assert "7 dias" in outcome.text
    assert re.search(r"\b2\b.*registros confirmados", outcome.text)


def test_nine_day_question_uses_the_longer_window(db):
    outcome = ask_question(
        "Quantos alarmes do BiPAP foram registrados nos últimos nove dias?",
        NURSE,
        db=db,
        model=scripted_model,
        now=NOW,
    )

    assert outcome.evidence is not None
    assert outcome.evidence.model_dump() == {
        "category": "bipap_alarm",
        "days": 9,
        "count": 3,
    }
    assert "9 dias" in outcome.text
    assert re.search(r"\b3\b.*registros confirmados", outcome.text)


def test_portuguese_paraphrase_returns_the_same_verified_facts(db):
    original = ask_question(WEEK_QUESTION, NURSE, db=db, model=scripted_model, now=NOW)
    paraphrase = ask_question(
        "Na última semana, quantos registros confirmados de alarme do BiPAP tivemos?",
        NURSE,
        db=db,
        model=scripted_model,
        now=NOW,
    )

    assert original.evidence is not None
    assert original.evidence.count == 2
    assert paraphrase.evidence == original.evidence


def test_one_day_of_other_equipment_alarms_has_a_verified_zero(db):
    outcome = ask_question(OTHER_QUESTION, NURSE, db=db, model=scripted_model, now=NOW)

    assert outcome.status == "answer"
    assert outcome.evidence is not None
    assert outcome.evidence.model_dump() == {
        "category": "other_equipment_alarm",
        "days": 1,
        "count": 0,
    }
    assert "último dia" in outcome.text
    assert "alarmes de outros equipamentos" in outcome.text
    assert re.search(r"\b0\b.*registros confirmados", outcome.text)


@pytest.mark.parametrize("close_before_offer", [True, False])
def test_storage_failure_returns_unavailable_without_a_count(db, close_before_offer):
    if close_before_offer:
        db.close()

    def model(question, tools, exchange=None):
        assert not close_before_offer
        assert exchange is None
        db.close()
        return scripted_model(question, tools, exchange)

    outcome = ask_question(OTHER_QUESTION, NURSE, db=db, model=model, now=NOW)

    assert outcome.status == "unavailable"
    assert outcome.evidence is None
    assert "verificar" in outcome.text
    assert not any(character.isdigit() for character in outcome.text)


def test_an_answer_cannot_reference_a_different_lookup(db):
    def model(question, tools, exchange=None):
        if exchange is None:
            return scripted_model(question, tools)
        return ModelTurn(FinalAnswer("unrelated-count"))

    outcome = ask_question(WEEK_QUESTION, NURSE, db=db, model=model, now=NOW)

    assert outcome.status == "unavailable"
    assert outcome.evidence is None


def test_scope_without_count_permission_cannot_get_an_answer(db):
    def model(question, tools, exchange=None):
        pytest.fail("There is no incident lookup to offer this scope")

    outcome = ask_question(WEEK_QUESTION, TECH, db=db, model=model, now=NOW)

    assert outcome.status == "unavailable"
    assert outcome.evidence is None
