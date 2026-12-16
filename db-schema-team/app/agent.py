"""Мультиагентна система «Проєктування схеми реляційної БД» на графі ADK 2.x."""

import os
from dotenv import load_dotenv
from google.adk import Workflow
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import JoinNode
from google.genai import types

from .agents import build_agents
from .nodes import format_check, gate, intake, publish, reject

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def build_workflow(model: BaseLlm | str) -> Workflow:
    a = build_agents(model)
    reviews = JoinNode(name="reviews")

    return Workflow(
        name="db_schema_team",
        max_concurrency=2,
        edges=[
            ("START", intake),
            (intake, {"ok": a["data_modeler"], "reject": reject}),
            (a["data_modeler"], format_check),
            (
                format_check,
                {
                    "ok": (a["normalization_checker"], a["index_advisor"]),
                    "fix": a["data_modeler"],
                },
            ),
            (a["normalization_checker"], reviews),
            (a["index_advisor"], reviews),
            (reviews, a["db_reviewer"], gate),
            (gate, {"revise": a["data_modeler"], "publish": publish}),
        ],
    )


root_agent = build_workflow(
    Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=3))
)
app = App(root_agent=root_agent, name="app")
