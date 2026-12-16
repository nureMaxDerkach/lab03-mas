"""Базова лінія: один агент виконує роботу всієї команди БД за один виклик."""

from google.adk import Agent
from google.adk.models.base_llm import BaseLlm
from pydantic import BaseModel

from .agents import LANGUAGE
from .schemas import DatabaseSchema, IndexReview, NormalizationReview


class SoloResult(BaseModel):
    db_schema: DatabaseSchema
    norm_review: NormalizationReview
    index_review: IndexReview


def build_solo_agent(model: BaseLlm | str) -> Agent:
    return Agent(
        name="solo",
        model=model,
        instruction=f"""
You are a whole database engineering team in one person. For the user's domain request:
1) as a data modeler, design a relational database schema with 2-10 tables (snake_case, PostgreSQL types),
   where EVERY table has at least one primary key (is_primary_key=true) and EVERY foreign key references
   an existing table and column in your schema; list assumptions;
2) as a normalization checker, rate normalization 1-5, list 0-5 concrete 1NF/2NF/3NF/BCNF issues with fixes,
   and give a brief summary;
3) as an index advisor, propose 2-6 concrete secondary indexes beyond primary keys and 1-4 query notes.
{LANGUAGE}
""",
        output_schema=SoloResult,
        output_key="solo",
    )
