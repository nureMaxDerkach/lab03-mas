"""Експеримент: команда агентів проти одного агента на 5 запитах.
Запуск: uv run python -m eval.run_experiment -> eval/results.csv
Підтримує checkpoint.json (продовження після збоїв 503/429) і повторні спроби.
"""

import asyncio
import csv
import json
import random
from pathlib import Path

from dotenv import load_dotenv

from app.nodes import render_report, schema_issues
from run_cli import run_once

HERE = Path(__file__).parent
CHECKPOINT = HERE / "checkpoint.json"


def metrics(state: dict, result: dict) -> dict:
    """Детерміновані ознаки якості схеми БД + вартість запуску."""
    schema = state.get("db_schema") or {}
    norm = state.get("norm_review") or {}
    idx = state.get("index_review") or {}
    tables = schema.get("tables", [])

    return {
        "tables": len(tables),
        "schema_issues": len(schema_issues(schema)) if schema else None,
        "norm_score": norm.get("score"),
        "norm_issues": len(norm.get("issues", [])),
        "index_recs": len(idx.get("recommendations", [])),
        "drafts": state.get("drafts", 1),
        "stop_reason": state.get("stop_reason", "single call"),
        "llm_calls": sum(result["llm_calls"].values()),
        "tokens": sum(result["tokens"].values()),
        "seconds": result["seconds"],
    }


def strip_verdict(report: str) -> str:
    """Прибирає розділ '## Рішення', щоб оцінювач не бачив кількість чернеток."""
    marker = "\n## Рішення"
    return report.split(marker)[0].strip() if marker in report else report.strip()


async def run_with_retry(agent, request: str, max_attempts: int = 5) -> dict:
    for attempt in range(1, max_attempts + 1):
        try:
            return await run_once(agent, request)
        except Exception as exc:
            msg = str(exc)
            if attempt < max_attempts and any(code in msg for code in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                wait = 15 * attempt
                print(f"  [retry {attempt}/{max_attempts}] API busy ({msg[:80]}...), waiting {wait}s...")
                await asyncio.sleep(wait)
                continue
            raise


def load_checkpoint() -> dict:
    if CHECKPOINT.exists():
        return json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    return {}


def save_checkpoint(data: dict) -> None:
    CHECKPOINT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


async def experiment(team, solo, requests: list[dict], pause: float = 5.0) -> tuple[list[dict], list[dict]]:
    cache = load_checkpoint()
    rows = []
    blind_items = []

    for item in requests:
        for system, agent in (("team", team), ("solo", solo)):
            key = f"{item['id']}:{system}"
            if key in cache:
                print(f"Skipping {item['id']} [{system}] (cached)")
                rows.append(cache[key]["row"])
                blind_items.append(cache[key]["blind"])
                continue

            print(f"Running {item['id']} [{system}]...")
            result = await run_with_retry(agent, item["request"])
            state = result["state"]
            if system == "solo":
                state = {**(state.get("solo") or {}), "drafts": 1, "stop_reason": "single call"}

            row = {"id": item["id"], "system": system, **metrics(state, result)}
            report = state.get("report") or render_report(state)
            blind = {
                "id": item["id"],
                "system": system,
                "request": item["request"],
                "blind_report": strip_verdict(report),
            }

            cache[key] = {"row": row, "blind": blind}
            save_checkpoint(cache)
            rows.append(row)
            blind_items.append(blind)

            await asyncio.sleep(pause)

    return rows, blind_items


def save_blind_pack(blind_items: list[dict]) -> None:
    rng = random.Random(42)
    shuffled = list(blind_items)
    rng.shuffle(shuffled)

    key = []
    md_parts = ["# Сліпе оцінювання звітів (0 — погано, 1 — задовільно, 2 — добре)\n"]
    for idx, item in enumerate(shuffled, 1):
        label = f"SAMPLE_{idx:02d}"
        key.append({"label": label, "id": item["id"], "system": item["system"]})
        md_parts.append(
            f"---\n## {label} (Запит {item['id']})\n"
            f"> {item['request']}\n\n"
            f"{item['blind_report']}\n"
        )

    (HERE / "blind_eval.md").write_text("\n".join(md_parts), encoding="utf-8")
    (HERE / "blind_key.json").write_text(
        json.dumps(key, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> None:
    load_dotenv()
    from google.adk.models import Gemini
    from google.genai import types
    from app.agent import MODEL, build_workflow
    from app.baseline import build_solo_agent

    model = Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=5))
    requests = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))
    rows, blind_items = asyncio.run(
        experiment(build_workflow(model), build_solo_agent(model), requests)
    )

    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    save_blind_pack(blind_items)

    for row in rows:
        print(row)
    print(f"\nSaved: {HERE / 'results.csv'}, {HERE / 'blind_eval.md'}, {HERE / 'blind_key.json'}")


if __name__ == "__main__":
    main()
