"""Pydantic schemas validate data coming into and leaving the API."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator


CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Health",
    "Education",
    "Entertainment",
    "Other",
]


class ExpenseCreate(BaseModel):
    """Fields required when a user creates or updates an expense."""

    date: date
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    category: str = Field(min_length=1, max_length=30)
    description: str = Field(default="", max_length=250)

    @field_validator("category")
    @classmethod
    def check_category(cls, value: str) -> str:
        value = value.strip().title()
        if value not in CATEGORIES:
            allowed = ", ".join(CATEGORIES)
            raise ValueError(f"Choose a category from: {allowed}")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        return value.strip()


class ExpenseResponse(BaseModel):
    """Shape of an expense returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    date: date
    amount: Decimal
    category: str
    description: str

    @field_serializer("amount")
    def amount_as_number(self, value: Decimal) -> float:
        # Send a JSON number to the Streamlit frontend.
        return float(value)


class BudgetCreate(BaseModel):
    """Fields required to create or change a monthly budget."""

    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    category: str = Field(default="Overall", min_length=1, max_length=30)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    @field_validator("category")
    @classmethod
    def check_budget_category(cls, value: str) -> str:
        value = value.strip().title()
        if value != "Overall" and value not in CATEGORIES:
            allowed = ", ".join(["Overall"] + CATEGORIES)
            raise ValueError(f"Choose a category from: {allowed}")
        return value


class BudgetResponse(BaseModel):
    """Shape of a budget returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    year: int
    month: int
    category: str
    amount: Decimal

    @field_serializer("amount")
    def amount_as_number(self, value: Decimal) -> float:
        return float(value)
