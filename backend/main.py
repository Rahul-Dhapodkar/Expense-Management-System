"""Start point for the FastAPI application."""

from fastapi import FastAPI

from backend.database import Base, engine
from backend import models  # Import models before creating the tables.
from backend.routers import budgets, expenses, reports


# Create the SQLite tables the first time the application starts.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Management API",
    description="A beginner-friendly expense tracker backend built with FastAPI and SQLite.",
    version="1.0.0",
)

app.include_router(expenses.router)
app.include_router(budgets.router)
app.include_router(reports.router)


@app.get("/", tags=["General"])
def home():
    return {"message": "Expense Management API is running. Open /docs to explore the API."}


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "ok"}
