"""Database tables used by the application."""

from sqlalchemy import Column, Date, Integer, Numeric, String, UniqueConstraint

from backend.database import Base


class Expense(Base):
    """One expense record."""

    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    category = Column(String(30), nullable=False, index=True)
    description = Column(String(250), nullable=False, default="")


class Budget(Base):
    """A monthly budget for one category or for all expenses."""

    __tablename__ = "budgets"
    __table_args__ = (
        UniqueConstraint("year", "month", "category", name="uq_monthly_category_budget"),
    )

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    category = Column(String(30), nullable=False, default="Overall")
    amount = Column(Numeric(12, 2), nullable=False)
