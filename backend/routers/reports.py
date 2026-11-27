"""Endpoints that calculate spending summaries."""

import calendar
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Budget, Expense


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/monthly")
def get_monthly_report(year: int, month: int, db: Session = Depends(get_db)):
    """Return totals and category breakdown for one calendar month."""
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12.")
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="Year must be between 2000 and 2100.")

    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    expenses = (
        db.query(Expense)
        .filter(Expense.date >= first_day, Expense.date <= last_day)
        .all()
    )

    total_spent = sum((expense.amount for expense in expenses), Decimal("0.00"))
    category_totals = {}

    for expense in expenses:
        category_totals[expense.category] = (
            category_totals.get(expense.category, Decimal("0.00")) + expense.amount
        )

    saved_category_budgets = {
        budget.category: budget.amount
        for budget in db.query(Budget)
        .filter(Budget.year == year, Budget.month == month)
        .all()
    }

    category_breakdown = []
    for category, amount in sorted(
        category_totals.items(), key=lambda item: item[1], reverse=True
    ):
        category_budget = saved_category_budgets.get(category)
        category_breakdown.append(
            {
                "category": category,
                "amount": float(amount),
                "budget": float(category_budget) if category_budget is not None else None,
                "remaining_budget": (
                    float(category_budget - amount)
                    if category_budget is not None
                    else None
                ),
            }
        )

    top_category = category_breakdown[0]["category"] if category_breakdown else None
    overall_budget = (
        db.query(Budget)
        .filter(
            Budget.year == year,
            Budget.month == month,
            Budget.category == "Overall",
        )
        .first()
    )

    budget_amount = overall_budget.amount if overall_budget else Decimal("0.00")
    remaining_budget = budget_amount - total_spent if overall_budget else None

    return {
        "year": year,
        "month": month,
        "total_spent": float(total_spent),
        "transaction_count": len(expenses),
        "average_transaction": float(total_spent / len(expenses)) if expenses else 0,
        "top_category": top_category,
        "category_breakdown": category_breakdown,
        "overall_budget": float(budget_amount) if overall_budget else None,
        "remaining_budget": float(remaining_budget) if overall_budget else None,
    }
