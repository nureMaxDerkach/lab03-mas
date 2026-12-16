"""Порівняння координатора на 3 запитах у 3 повторах (стабільність делегування та вартість).
Запуск: uv run python -m eval.run_coordinator_compare -> eval/coordinator_results.csv
"""

import asyncio
import csv
import json
from pathlib import Path

from dotenv import load_dotenv

from run_cli import run_once

HERE = Path(__file__).parent
CHECKPOINT = HERE / "coordinator_checkpoint.json"
EXPERTS = {"modeling_expert", "normalization_expert", "indexing_expert"}

QUERIES = [
    {
        "id": "C1",
        "request": "Які індекси потрібні для таблиці appointments(id, patient_id, doctor_id, appointment_time, status) для швидкого пошуку розкладу лікаря?",
    },
    {
        "id": "C2",
        "request": "У таблиці orders зберігаються client_name, client_phone і список товарів через кому. Які нормальні форми порушено і як це виправити?",
    },
    {
        "id": "C3",
        "request": "Спроєктуй схему БД для сервісу бронювання переговорних кімнат, перевір нормалізацію та запропонуй індекси.",
    },
]


async def run_with_retry(agent, request: str, max_attempts: int = 5) -> dict:
    for attempt in range(1, max_attempts + 1):
        try:
            return await run_once(agent, request)
        except Exception as exc:
            msg = str(exc)
            if attempt < max_attempts and any(
                c in msg for c in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED")
            ):
                wait = 15 * attempt
                print(f"  [retry {attempt}/{max_attempts}] waiting {wait}s...")
                await asyncio.sleep(wait)
                continue
            raise


async def run_compare(model, repeats: int = 3, pause: float = 4.0) -> list[dict]:
    from app.coordinator import build_coordinator

    cache = (
        json.loads(CHECKPOINT.read_text(encoding="utf-8"))
        if CHECKPOINT.exists()
        else {}
    )
    rows = []

    for q in QUERIES:
        for run_idx in range(1, repeats + 1):
            key = f"{q['id']}:{run_idx}"
            if key in cache:
                print(f"Skipping {key} (cached)")
                rows.append(cache[key])
                continue

            print(f"Running {q['id']} [repeat {run_idx}/{repeats}]...")
            result = await run_with_retry(build_coordinator(model), q["request"])
            called_experts = sorted(
                {s["author"] for s in result["trace"] if s["author"] in EXPERTS}
            )
            row = {
                "id": q["id"],
                "repeat": run_idx,
                "experts": ",".join(called_experts) or "none",
                "experts_count": len(called_experts),
                "llm_calls": sum(result["llm_calls"].values()),
                "tokens": sum(result["tokens"].values()),
                "seconds": result["seconds"],
            }
            cache[key] = row
            CHECKPOINT.write_text(
                json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            rows.append(row)
            await asyncio.sleep(pause)

    return rows


def main() -> None:
    load_dotenv()
    from google.adk.models import Gemini
    from google.genai import types
    from app.agent import MODEL

    model = Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=5))
    rows = asyncio.run(run_compare(model))

    out = HERE / "coordinator_results.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== Coordinator 3x3 results ===")
    for r in rows:
        print(r)
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
