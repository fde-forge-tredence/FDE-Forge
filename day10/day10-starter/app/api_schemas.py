"""Day 10: the shapes of every request and response of the store API.

Pydantic checks each request before our code runs, and each response before it leaves.
FastAPI also uses these classes to draw the Swagger page at /docs.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator  # noqa: F401

from app.validate_input import MAX_QUESTION_CHARS  # noqa: F401


class HealthOut(BaseModel):
    """Given. The reply of GET /health."""
    status: str = Field(examples=["ok"])
    stores: int = Field(description="Number of stores in the data", examples=[62])
    rows: int = Field(description="Open store-days in the data", examples=[48115])


class StoreKpisOut(BaseModel):
    """Given. The reply of GET /store/{store_id}/kpis."""
    store: int = Field(examples=[1])
    start: str = Field(description="First day, YYYY-MM-DD", examples=["2015-01-01"])
    end: str = Field(description="Last day, YYYY-MM-DD", examples=["2015-07-31"])
    sales_per_day: int = Field(description="Average sales per open day, EUR", examples=[4527])
    customers_per_day: int = Field(examples=[531])
    sales_per_customer: float = Field(description="EUR", examples=[8.52])
    store_days: int = Field(description="Open days in the dates asked", examples=[175])
    change_vs_last_year: float | None = Field(
        description="% change in sales per day, last month asked vs same month a year before. null if no data",
        examples=[-1.1])


# ---------- Challenge B ----------

class AskIn(BaseModel):
    """B1. The body of POST /ask.

    Fields:
      question  text, required
      store_id  whole number, optional (default None)
    Give each field a description and an example, so Swagger shows them.

    Challenge 2 (V1) adds these rules:
      - question: strip spaces at both ends, then 3 to MAX_QUESTION_CHARS characters,
        and no control characters (any character with ord() below 32). Same rules as Day 7 QuestionIn.
      - store_id: if given, 1 to 1115.
      - Any field not listed here (for example a misspelt "qustion") is an error, not ignored.
    """
    # B1: replace this line with the two fields


class AskOut(BaseModel):
    """B1. The reply of POST /ask.

    Fields:
      answer    text: the answer, or the refusal or offline note
      refused   true or false
      sources   list of text: the source labels, empty when refused
    Give each field a description and an example, so Swagger shows them.
    """
    # B1: replace this line with the three fields
