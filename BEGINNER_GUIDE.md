# Beginner Guide: Understanding the Project

Read this after you have installed the packages and started the application once.

## 1. Understand the two applications

This project runs as two separate programs:

- FastAPI runs at `http://127.0.0.1:8000`. It is responsible for the data and the rules.
- Streamlit usually runs at `http://localhost:8501`. It displays forms, tables and charts.

They communicate through HTTP requests. For example, when you save an expense, Streamlit sends a `POST` request to FastAPI. FastAPI validates the details and stores them in SQLite.

## 2. Follow one expense from the screen to the database

When you add an expense, these files are involved:

1. `frontend/app.py` collects the date, amount, category and description.
2. `frontend/app.py` calls `call_api("POST", "/expenses/", json=expense_data)`.
3. `backend/main.py` has registered the expense router, so FastAPI sends the request to `backend/routers/expenses.py`.
4. `backend/schemas.py` checks the incoming values. For example, the amount must be greater than zero and the category must be supported.
5. `backend/models.py` defines the `Expense` database table.
6. `backend/routers/expenses.py` creates an `Expense` object and saves it using the database session.
7. `backend/database.py` provides that database session.
8. FastAPI sends the saved expense back as JSON. Streamlit then refreshes the page.

Try tracing these files in that order. It is a useful way to understand a small backend application.

## 3. What is the difference between a model and a schema?

These two files may look similar, but they have different jobs.

- A **model** in `backend/models.py` describes how information is stored in the database. The `Expense` model has an ID, date, amount, category and description.
- A **schema** in `backend/schemas.py` describes what data the API accepts or returns. It also checks values before they reach the database.

For example, the database model says an expense has an amount column. The Pydantic schema makes sure the amount is greater than zero before the API saves it.

## 4. What does a database session do?

A database session is the connection used for a group of database operations. The `get_db()` function in `backend/database.py` creates a session for an API request and closes it when the request is finished.

In the expense route:

```python
new_expense = Expense(**expense_data.model_dump())
db.add(new_expense)
db.commit()
db.refresh(new_expense)
```

- `model_dump()` turns the validated Pydantic object into a dictionary.
- `Expense(...)` creates a database object.
- `db.add()` stages it for saving.
- `db.commit()` saves the change.
- `db.refresh()` reads the saved values back, including the generated ID.

## 5. What do the HTTP methods mean?

- `GET` reads information.
- `POST` creates information.
- `PUT` updates an existing record.
- `DELETE` removes a record.

Open `http://127.0.0.1:8000/docs` while the backend is running. Expand the expense endpoints and try them with sample values. Swagger UI builds the HTTP request for you.

## 6. How to practise instead of only copying the project

Make one small change at a time:

1. Add a new category in `CATEGORIES` inside `backend/schemas.py` and in the matching list in `frontend/app.py`.
2. Add a new expense field. Update the Pydantic schema, SQLAlchemy model and frontend form. Then test create and update operations.
3. Add a new API filter, such as a minimum or maximum amount.
4. Write a Pytest test for the new behaviour before changing the code.
5. Break a rule on purpose, such as sending a negative amount, and observe the validation response in `/docs`.

After every change, run:

```bash
python -m pytest -q
```

## 7. Questions you should be able to answer in an interview

Before putting this project on your resume, make sure you can explain these without reading the source code:

- Why did you use FastAPI instead of putting all the logic inside Streamlit?
- What is a REST API?
- What is the difference between `GET`, `POST`, `PUT` and `DELETE`?
- What is Pydantic validating in this project?
- What is the difference between a SQLAlchemy model and a Pydantic schema?
- Why does each API request need a database session?
- What happens when an expense ID does not exist?
- How does the CSV import handle invalid rows and duplicates?
- What does each Pytest test verify?

Do not claim that you independently designed or understand a feature until you can explain how it works and make a small change to it yourself.
