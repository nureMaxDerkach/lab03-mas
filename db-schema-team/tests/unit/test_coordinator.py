"""Тест координатора: перевірка вибіркового делегування без звернень до API."""

import asyncio
from collections.abc import AsyncGenerator

from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from app.coordinator import build_coordinator
from run_cli import run_once


class CallingLlm(BaseLlm):
    """Координатор викликає indexing_expert, експерт відповідає, координатор підсумовує."""

    turn: int = 0

    async def generate_content_async(
        self, req, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        instruction = str(req.config.system_instruction or "")
        if "indexing and query performance engineer" in instruction:
            part = types.Part(text="- Додати BTREE-індекс на loans(reader_id, return_date)")
        elif self.turn == 0:
            self.turn += 1
            part = types.Part(
                function_call=types.FunctionCall(
                    name="indexing_expert",
                    args={"request": "Які індекси потрібні для таблиці loans?"},
                )
            )
        else:
            part = types.Part(
                text="Підсумок: для прискорення пошуку видач додати BTREE-індекс на loans(reader_id, return_date)."
            )
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


def test_coordinator_delegates_to_one_expert():
    result = asyncio.run(
        run_once(
            build_coordinator(CallingLlm(model="scripted")),
            "Які індекси потрібні для прискорення запитів до таблиці loans?",
        )
    )
    authors = [s["author"] for s in result["trace"]]
    assert "indexing_expert" in authors
    assert "modeling_expert" not in authors
    assert "normalization_expert" not in authors
    assert result["trace"][-1]["text"].startswith("Підсумок")
