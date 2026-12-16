"""Альтернативна архітектура: координатор сам вирішує, кого з БД-експертів залучити.
На відміну від графа Workflow, маршрут тут обирає LLM під час виконання.
"""

from google.adk import Agent
from google.adk.models.base_llm import BaseLlm

from .agents import LANGUAGE


def build_coordinator(model: BaseLlm | str) -> Agent:
    def expert(name: str, description: str, focus: str) -> Agent:
        return Agent(
            name=name,
            model=model,
            description=description,
            mode="single_turn",
            instruction=(
                f"You are a {focus}. Answer the delegated request briefly "
                f"and concretely, max 8 bullet points. {LANGUAGE}"
            ),
        )

    experts = [
        expert(
            "modeling_expert",
            "Designs relational tables, columns, primary keys, and foreign keys.",
            "relational data modeler",
        ),
        expert(
            "normalization_expert",
            "Checks 1NF, 2NF, 3NF, BCNF, functional dependencies, and data anomalies.",
            "database normalization specialist",
        ),
        expert(
            "indexing_expert",
            "Designs secondary indexes (BTREE, GIN, UNIQUE) and optimizes SQL queries.",
            "database indexing and query performance engineer",
        ),
    ]

    return Agent(
        name="coordinator",
        model=model,
        instruction=f"""
You coordinate a team of database experts: modeling_expert, normalization_expert, indexing_expert.
For the user's request call only the experts whose competence is needed,
pass each of them a focused request, then merge their answers into one
consistent reply. Do not answer expert questions yourself. Call each expert at most once.
{LANGUAGE}
""",
        sub_agents=experts,
    )
