# Expense Management System

A beginner-friendly Python project for recording expenses, managing monthly budgets and viewing spending reports.

The project has two separate parts:

- **FastAPI backend:** handles requests, validates data and saves information in SQLite.
- **Streamlit frontend:** provides the screens that a user works with.

The frontend talks to the backend through HTTP API requests. The database is created automatically the first time the backend starts.

## Features

- Add, view, edit and delete expenses.
- Store expense records in an SQLite database.
- Filter expenses by date and category in the interface and through the API.
- Set an overall monthly budget or a budget for an individual category.
- View monthly totals, average transaction amount and category-wise spending.
- Import a CSV file and get a report of imported, duplicate and rejected rows.
- Export expense records to CSV.
- Validate amounts, dates, categories and other input fields.
- Run automated backend tests with Pytest.
- Explore and test the API through FastAPI's Swagger documentation.

## Technology used

| Technology | Why it is used |
|---|---|
| Python | Main programming language |
| FastAPI | Builds the backend REST API |
| Pydantic | Validates API input and output data |
| SQLAlchemy | Connects Python code to the database |
| SQLite | Stores expenses and budgets |
| Streamlit | Builds the user interface |
| Pandas | Displays and prepares tabular data |
| Requests | Sends API calls from Streamlit to FastAPI |
| Pytest | Tests the backend endpoints |

## Project structure

```text
Expense-Management-System/
│
├── backend/
│   ├── __init__.py
│   ├── main.py                 # Starts the FastAPI application
│   ├── database.py             # Database connection and sessions
│   ├── models.py               # SQLite table definitions
│   ├── schemas.py              # Pydantic validation rules
│   └── routers/
│       ├── __init__.py
│       ├── expenses.py          # Expense and CSV endpoints
│       ├── budgets.py           # Budget endpoints
│       └── reports.py           # Monthly report endpoint
│
├── frontend/
│   └── app.py                  # Streamlit user interface
│
├── tests/
│   ├── conftest.py              # Temporary test database
│   ├── test_expenses.py
│   ├── test_budgets_and_reports.py
│   └── test_csv_import.py
│
├── requirements.txt
├── sample_expenses.csv
├── BEGINNER_GUIDE.md
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer.
- Internet access for the first installation, so pip can download the required packages.
- Windows PowerShell, Command Prompt, macOS Terminal or Linux Terminal.

You do not need to install SQLite separately. Python's SQLite support is included with standard Python installations.

## Run the project on Windows

Open PowerShell in the project folder. The folder should be the one containing `requirements.txt` and the `backend` folder.

### 1. Create a virtual environment

```powershell
py -m venv .venv
```

### 2. Activate it

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this command in the same PowerShell window and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 3. Install the packages

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Start the backend

Keep the first terminal open and run:

```powershell
python -m uvicorn backend.main:app --reload
```

You should see Uvicorn report that it is running at `http://127.0.0.1:8000`.

Open this address in your browser to check the API:

- API home: http://127.0.0.1:8000/
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Do not close the backend terminal while using the Streamlit app.

### 5. Start the frontend

Open a **second PowerShell window**. Go to the same project folder and activate the virtual environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

Then run:

```powershell
python -m streamlit run frontend/app.py
```

Streamlit should open the application in your browser. The usual local address is `http://localhost:8501`.

Both terminals need to stay open while you use the application: one runs FastAPI and the other runs Streamlit.

## Run the project on macOS or Linux

From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the backend in the first terminal:

```bash
python -m uvicorn backend.main:app --reload
```

Start the frontend in a second terminal, after activating the same virtual environment:

```bash
python -m streamlit run frontend/app.py
```

## Run the automated tests

With the virtual environment activated, and from the main project folder, run:

```bash
python -m pytest -q
```

The tests use a temporary SQLite database. They do not use or delete the expense records in your normal project database.

## Try the CSV import

Use the included `sample_expenses.csv` file from the **Import / Export** page.

The required CSV column names are:

```text
Date,Amount,Category
```

The optional column is:

```text
Description
```

The column matching is case-insensitive. For example, `date` and `Date` both work. Dates should use a format such as `2026-11-27`. Amounts must be greater than zero and may have up to two decimal places. Categories must be one of:

- Food
- Travel
- Shopping
- Bills
- Health
- Education
- Entertainment
- Other

An exact repeat of a transaction (same date, amount, category and description) is treated as a duplicate during CSV import.

## Main API endpoints

All endpoints are available to try through http://127.0.0.1:8000/docs.

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/health` | Checks whether the API is running |
| POST | `/expenses/` | Creates an expense |
| GET | `/expenses/` | Lists expenses; can filter by dates and category |
| GET | `/expenses/{expense_id}` | Gets one expense |
| PUT | `/expenses/{expense_id}` | Updates an expense |
| DELETE | `/expenses/{expense_id}` | Deletes an expense |
| POST | `/expenses/import` | Imports a CSV file |
| GET | `/budgets/{year}/{month}` | Lists budgets for a month |
| PUT | `/budgets/` | Creates or updates a budget |
| DELETE | `/budgets/{budget_id}` | Deletes a budget |
| GET | `/reports/monthly?year=2026&month=11` | Returns a monthly spending report |

## How the application works

1. A user enters an expense in the Streamlit screen.
2. Streamlit sends the expense details to the FastAPI endpoint as JSON.
3. FastAPI checks the data using the Pydantic schema.
4. The route saves the record through SQLAlchemy.
5. SQLAlchemy stores the record in the SQLite database.
6. FastAPI sends the result back to Streamlit, which refreshes the screen.

The report endpoint reads records from SQLite and calculates the totals and category breakdown for the selected month.

## Understanding the code

A useful order for reading the project is listed below. The separate `BEGINNER_GUIDE.md` file also follows one expense from the Streamlit screen through FastAPI and into SQLite, and explains the main concepts in plain language.

1. `backend/schemas.py` — understand which input values are accepted.
2. `backend/models.py` — see how expense and budget records are stored.
3. `backend/database.py` — understand how a database session is created.
4. `backend/routers/expenses.py` — follow one complete create, read, update and delete flow.
5. `backend/routers/budgets.py` and `reports.py` — see how budgets and summaries work.
6. `frontend/app.py` — see how the interface calls the backend.
7. `tests/` — check how the API behaviour is verified.

## Notes and current limitations

- This is a portfolio/learning application, not a production finance service.
- It does not have user accounts or login. All records in the local database belong to the same local installation.
- The default database is `expense_manager.db` in the project folder. Do not delete this file unless you intend to remove the saved data.
- The project uses SQLite for a simple local setup. A deployed multi-user version would need a production database, authentication, authorization, backups and deployment configuration.
- The CSV import skips exact duplicates. It does not try to guess whether two similar-looking transactions are actually the same purchase.

## Suggested next improvements

After understanding and running the current version, good next steps are pagination for large expense lists, database migrations with Alembic, logging, authentication and deployment. Add these only when you understand the current flow and can explain the reason for each change.
