"""Тести оркестрації графа на підмінній моделі без звернень до API."""

import asyncio
import copy

from app.agent import build_workflow
from app.nodes import MAX_DRAFTS
from run_cli import run_once
from tests.fixtures import APPROVE, GOOD_SCHEMA, INDEX_OK, NORM_OK, REQUEST
from tests.scripted import ScriptedLlm


def run(script: dict):
    model = ScriptedLlm(model="scripted", script=script)
    return asyncio.run(run_once(build_workflow(model), REQUEST)), model


def test_approved_on_first_round():
    result, model = run(
        {
            "data modeler": [GOOD_SCHEMA],
            "normalization checker": [NORM_OK],
            "index advisor": [INDEX_OK],
            "lead database reviewer": [APPROVE],
        }
    )
    state = result["state"]
    assert state["stop_reason"] == "approved"
    assert state["drafts"] == 1
    assert "## Перевірка нормалізації" in state["report"]
    assert "## Рекомендації щодо індексів" in state["report"]
    assert sorted(model.calls) == [
        "data modeler",
        "index advisor",
        "lead database reviewer",
        "normalization checker",
    ]


def test_revise_loop_then_approve():
    result, model = run(
        {
            "data modeler": [GOOD_SCHEMA, GOOD_SCHEMA],
            "normalization checker": [NORM_OK],
            "index advisor": [INDEX_OK],
            "lead database reviewer": [
                {"decision": "REVISE", "comments": ["Додай таблицю reviews для відгуків"]},
                APPROVE,
            ],
        }
    )
    assert result["state"]["stop_reason"] == "approved"
    assert result["state"]["drafts"] == 2
    assert model.calls.count("data modeler") == 2
    assert model.calls.count("lead database reviewer") == 2


def test_loop_is_bounded():
    result, model = run(
        {
            "data modeler": [GOOD_SCHEMA],
            "normalization checker": [NORM_OK],
            "index advisor": [INDEX_OK],
            "lead database reviewer": [
                {"decision": "REVISE", "comments": ["Потрібне ще доопрацювання"]}
            ],
        }
    )
    assert result["state"]["stop_reason"] == "max_drafts"
    assert result["state"]["drafts"] == MAX_DRAFTS
    assert model.calls.count("lead database reviewer") == MAX_DRAFTS


def test_bad_schema_goes_back_without_reviewers():
    # Ламаємо схему: прибираємо PK у таблиці readers і додаємо битий FK
    bad_schema = copy.deepcopy(GOOD_SCHEMA)
    bad_schema["tables"][0]["columns"][0]["is_primary_key"] = False
    bad_schema["tables"][2]["foreign_keys"][0]["ref_table"] = "ghost_table"

    result, model = run(
        {
            "data modeler": [bad_schema, GOOD_SCHEMA],
            "normalization checker": [NORM_OK],
            "index advisor": [INDEX_OK],
            "lead database reviewer": [APPROVE],
        }
    )
    assert model.calls[:2] == ["data modeler", "data modeler"]
    assert result["state"]["stop_reason"] == "approved"
    assert result["state"]["drafts"] == 2


def test_short_request_is_rejected_without_llm():
    model = ScriptedLlm(model="scripted", script={})
    result = asyncio.run(run_once(build_workflow(model), "бд"))
    assert model.calls == []
    assert any("Запит відхилено" in r["text"] for r in result["trace"])
