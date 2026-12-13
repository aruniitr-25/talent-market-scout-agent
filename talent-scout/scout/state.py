"""The graph state: the shared memory every node reads and updates."""
import operator
from typing import Annotated, TypedDict


class ScoutState(TypedDict, total=False):
    # Input
    role: str
    location: str
    details: str                 # seniority, remote/on-site, currency
    # Clarification
    questions: list[str]         # questions waiting for an answer
    qa: list[dict]               # every question and answer so far
    clarify_rounds: int
    # Search
    plan: dict
    retries: int                 # times the search was broadened (max 2)
    postings: list[dict]         # de-duplicated postings
    # Analysis. operator.add means parallel batches append instead of overwrite.
    tags: Annotated[list[dict], operator.add]
    notes: Annotated[list[str], operator.add]   # assumptions and failures
    # Output
    brief: dict
