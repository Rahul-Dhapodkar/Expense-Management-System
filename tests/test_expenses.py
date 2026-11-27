"""Tests for expense API endpoints."""


def test_create_read_update_and_delete_expense(client):
    expense_data = {
        "date": "2026-11-27",
        "amount": 250.50,
        "category": "Food",
        "description": "Lunch",
    }

    # Create an expense.
    response = client.post("/expenses/", json=expense_data)
    assert response.status_code == 201
    created_expense = response.json()
    expense_id = created_expense["id"]
    assert created_expense["amount"] == 250.5

    # Read the expense.
    response = client.get(f"/expenses/{expense_id}")
    assert response.status_code == 200
    assert response.json()["description"] == "Lunch"

    # Update the expense.
    updated_data = {
        "date": "2026-11-27",
        "amount": 300,
        "category": "Travel",
        "description": "Cab fare",
    }
    response = client.put(f"/expenses/{expense_id}", json=updated_data)
    assert response.status_code == 200
    assert response.json()["category"] == "Travel"
    assert response.json()["amount"] == 300.0

    # Delete the expense.
    response = client.delete(f"/expenses/{expense_id}")
    assert response.status_code == 204

    response = client.get(f"/expenses/{expense_id}")
    assert response.status_code == 404


def test_rejects_zero_or_negative_amount(client):
    expense_data = {
        "date": "2026-11-27",
        "amount": 0,
        "category": "Food",
        "description": "Invalid amount",
    }

    response = client.post("/expenses/", json=expense_data)
    assert response.status_code == 422


def test_rejects_unknown_category(client):
    expense_data = {
        "date": "2026-11-27",
        "amount": 100,
        "category": "Gaming",
        "description": "Test",
    }

    response = client.post("/expenses/", json=expense_data)
    assert response.status_code == 422
