"""Endpoints for monthly and category-wise budgets."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Budget
from backend.schemas import BudgetCreate, BudgetResponse


router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get("/{year}/{month}", response_model=list[BudgetResponse])
def get_budgets(year: int, month: int, db: Session = Depends(get_db)):
    """Return all budgets for a selected month."""
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12.")
    return (
        db.query(Budget)
        .filter(Budget.year == year, Budget.month == month)
        .order_by(Budget.category)
        .all()
    )


@router.put("/", response_model=BudgetResponse)
def save_budget(budget_data: BudgetCreate, db: Session = Depends(get_db)):
    """Create a budget or update it when the same month/category already exists."""
    budget = (
        db.query(Budget)
        .filter(
            Budget.year == budget_data.year,
            Budget.month == budget_data.month,
            Budget.category == budget_data.category,
        )
        .first()
    )

    if budget:
        budget.amount = budget_data.amount
    else:
        budget = Budget(**budget_data.model_dump())
        db.add(budget)

    db.commit()
    db.refresh(budget)
    return budget


@router.delete("/{budget_id}", status_code=204)
def delete_budget(budget_id: int, db: Session = Depends(get_db)):
    """Delete a saved budget."""
    budget = db.get(Budget, budget_id)
    if budget is None:
        raise HTTPException(status_code=404, detail="Budget not found.")

    db.delete(budget)
    db.commit()
    return None
