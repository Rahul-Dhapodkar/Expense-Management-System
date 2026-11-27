"""Tests for the CSV import feature."""


def test_csv_import_adds_valid_rows_and_skips_invalid_rows(client):
    csv_content = (
        "Date,Amount,Category,Description\n"
        "2026-11-01,250,Food,Lunch\n"
        "2026-11-02,-50,Travel,Invalid negative amount\n"
        "2026-11-01,250,Food,Lunch\n"
    )

    response = client.post(
        "/expenses/import",
        files={"file": ("expenses.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["imported"] == 1
    assert result["duplicates"] == 1
    assert result["rejected"] == 1

    expenses_response = client.get("/expenses/")
    assert len(expenses_response.json()) == 1
