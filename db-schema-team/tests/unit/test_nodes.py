"""Модульні тести детермінованих функцій перевірки схеми БД і формування звіту."""

import copy

from app.nodes import render_report, schema_issues
from tests.fixtures import APPROVE, GOOD_SCHEMA, INDEX_OK, NORM_OK


def test_valid_schema_has_no_issues():
    assert schema_issues(GOOD_SCHEMA) == []


def test_missing_primary_key_detected():
    bad = copy.deepcopy(GOOD_SCHEMA)
    bad["tables"][0]["columns"][0]["is_primary_key"] = False
    issues = schema_issues(bad)
    assert any("первинного ключа" in i for i in issues)


def test_broken_fk_table_detected():
    bad = copy.deepcopy(GOOD_SCHEMA)
    bad["tables"][2]["foreign_keys"][0]["ref_table"] = "non_existent"
    issues = schema_issues(bad)
    assert any("неіснуючу таблицю 'non_existent'" in i for i in issues)


def test_broken_fk_column_detected():
    bad = copy.deepcopy(GOOD_SCHEMA)
    bad["tables"][2]["foreign_keys"][0]["ref_column"] = "missing_col"
    issues = schema_issues(bad)
    assert any("немає колонки 'missing_col'" in i for i in issues)


def test_render_report_contains_all_sections():
    report = render_report(
        {
            "db_schema": GOOD_SCHEMA,
            "norm_review": NORM_OK,
            "index_review": INDEX_OK,
            "verdict": APPROVE,
            "drafts": 1,
            "stop_reason": "approved",
        }
    )
    assert "# Онлайн-бібліотека" in report
    assert "### `readers`" in report
    assert "## Перевірка нормалізації (оцінка 5/5)" in report
    assert "## Рекомендації щодо індексів" in report
    assert "APPROVE після 1 чернеток" in report
