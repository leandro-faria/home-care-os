"""Scripted model turns for fictional incident-count questions."""

import argparse
from contextlib import closing

from .demo import NOW, NURSE, database
from .model import FinalAnswer, ModelTurn, ToolDescription, ToolRequest, ToolResult
from .question import COUNT_TOOL, ask_question

DEFAULT_QUESTION = "Quantos alarmes do BiPAP foram registrados nos últimos sete dias?"
SCRIPTED_QUESTIONS = {
    DEFAULT_QUESTION: ("bipap_alarm", 7),
    "Na última semana, quantos registros confirmados de alarme do BiPAP tivemos?": (
        "bipap_alarm",
        7,
    ),
    "Quantos alarmes do BiPAP foram registrados nos últimos nove dias?": (
        "bipap_alarm",
        9,
    ),
    "Quantos alarmes de outros equipamentos foram registrados no último dia?": (
        "other_equipment_alarm",
        1,
    ),
}


def scripted_model(
    question: str,
    tools: tuple[ToolDescription, ...],
    exchange: tuple[ToolRequest, ToolResult] | None = None,
) -> ModelTurn:
    if exchange is not None:
        _, result = exchange
        return ModelTurn(FinalAnswer(result.request_id))

    category, days = SCRIPTED_QUESTIONS[question]
    return ModelTurn(
        ToolRequest("count-1", COUNT_TOOL, {"category": category, "days": days})
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default=DEFAULT_QUESTION)
    args = parser.parse_args()
    if args.question not in SCRIPTED_QUESTIONS:
        parser.error("Choose one of the scripted questions in the README.")

    with closing(database()) as db:
        outcome = ask_question(
            args.question, NURSE, db=db, model=scripted_model, now=NOW
        )
    print(outcome.text)


if __name__ == "__main__":
    main()
