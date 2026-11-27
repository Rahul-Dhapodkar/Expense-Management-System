"""Endpoints for creating, viewing, editing, deleting and importing expenses."""

import csv
import io
from datetime import date

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Expense
from backend.schemas import ExpenseCreate, ExpenseResponse


router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.post("/", response_model=ExpenseResponse, status_code=201)
def create_expense(expense_data: ExpenseCreate, db: Session = Depends(get_db)):
    """Save a new expense."""
    new_expense = Expense(**expense_data.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense


@router.get("/", response_model=list[ExpenseResponse])
def get_expenses(
    start_date: date | None = None,
    end_date: date | None = None,
    category: str | None = None,
    limit: int = Query(default=500, ge=1, le=5000),
    db: Session = Depends(get_db),
):
    """Return expenses, with optional date and category filters."""
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date.")

    query = db.query(Expense)

    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    if category:
        query = query.filter(Expense.category == category)

    return query.order_by(Expense.date.desc(), Expense.id.desc()).limit(limit).all()


@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    """Return one expense by its ID."""
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    return expense


@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    expense_data: ExpenseCreate,
    db: Session = Depends(get_db),
):
    """Replace the editable fields of an existing expense."""
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")

    for field, value in expense_data.model_dump().items():
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    """Delete an expense."""
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")

    db.delete(expense)
    db.commit()
    return None


@router.post("/import", tags=["CSV Import"])
async def import_expenses(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Import valid rows from a CSV file and report invalid or duplicate rows."""
    if file.filename and not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file.")

    file_content = await file.read()
    try:
        csv_text = file_content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="The file must use UTF-8 encoding.")

    reader = csv.DictReader(io.StringIO(csv_text))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="The CSV file is empty or has no header row.")

    # Make column matching case-insensitive, so Date and date both work.
    column_names = {name.strip().lower(): name for name in reader.fieldnames if name}
    required_columns = ["date", "amount", "category"]
    missing_columns = [name for name in required_columns if name not in column_names]
    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {', '.join(missing_columns)}",
        )

    imported = 0
    duplicates = 0
    errors = []
    rows_to_save = []
    seen_rows = set()

    for row_number, row in enumerate(reader, start=2):
        try:
            expense_data = ExpenseCreate(
                date=row.get(column_names["date"], ""),
                amount=row.get(column_names["amount"], ""),
                category=row.get(column_names["category"], ""),
                description=row.get(column_names.get("description", ""), "") if "description" in column_names else "",
            )
        except ValidationError as error:
            reason = "; ".join(item["msg"] for item in error.errors())
            errors.append({"row": row_number, "reason": reason})
            continue

        # Avoid importing the same transaction twice.
        row_key = (
            expense_data.date,
            expense_data.amount,
            expense_data.category,
            expense_data.description,
        )

        if row_key in seen_rows:
            duplicates += 1
            continue
        seen_rows.add(row_key)

        existing_expense = (
            db.query(Expense)
            .filter(
                Expense.date == expense_data.date,
                Expense.amount == expense_data.amount,
                Expense.category == expense_data.category,
                Expense.description == expense_data.description,
            )
            .first()
        )

        if existing_expense:
            duplicates += 1
            continue

        rows_to_save.append(Expense(**expense_data.model_dump()))

    if rows_to_save:
        db.add_all(rows_to_save)
        db.commit()
        imported = len(rows_to_save)

    return {
        "imported": imported,
        "duplicates": duplicates,
        "rejected": len(errors),
        "errors": errors,
    }
