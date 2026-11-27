"""Tests for budget and monthly report endpoints."""


def test_create_budget_and_read_monthly_report(client):
    budget_data = {
        "year": 2026,
        "month": 11,
        "category": "Overall",
        "amount": 5000,
    }
    response = client.put("/budgets/", json=budget_data)
    assert response.status_code == 200
    assert response.json()["amount"] == 5000.0

    expense_data = {
        "date": "2026-11-10",
        "amount": 1200,
        "category": "Food",
        "description": "Groceries",
    }
    client.post("/expenses/", json=expense_data)

    response = client.get("/reports/monthly?year=2026&month=11")
    assert response.status_code == 200
    report = response.json()
    assert report["total_spent"] == 1200.0
    assert report["transaction_count"] == 1
    assert report["remaining_budget"] == 3800.0
    assert report["top_category"] == "Food"


def test_saving_same_month_and_category_updates_budget(client):
    first_budget = {
        "year": 2026,
        "month": 11,
        "category": "Food",
        "amount": 2000,
    }
    second_budget = {**first_budget, "amount": 3000}

    client.put("/budgets/", json=first_budget)
    response = client.put("/budgets/", json=second_budget)

    assert response.status_code == 200
    assert response.json()["amount"] == 3000.0

    response = client.get("/budgets/2026/11")
    assert len(response.json()) == 1


def test_monthly_report_shows_category_budget_balance(client):
    client.put(
        "/budgets/",
        json={
            "year": 2026,
            "month": 11,
            "category": "Food",
            "amount": 1000,
        },
    )
    client.post(
        "/expenses/",
        json={
            "date": "2026-11-10",
            "amount": 750,
            "category": "Food",
            "description": "Groceries",
        },
    )

    response = client.get("/reports/monthly?year=2026&month=11")
    assert response.status_code == 200
    food_summary = response.json()["category_breakdown"][0]
    assert food_summary["category"] == "Food"
    assert food_summary["budget"] == 1000.0
    assert food_summary["remaining_budget"] == 250.0
