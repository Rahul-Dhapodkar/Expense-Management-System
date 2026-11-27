"""Streamlit user interface for the Expense Management System."""

import calendar
import os
from datetime import date

import pandas as pd
import requests
import streamlit as st


st.set_page_config(
    page_title="Expense Management System",
    page_icon="💸",
    layout="wide",
)

API_URL = os.getenv("EXPENSE_API_URL", "http://127.0.0.1:8000").rstrip("/")
CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Health",
    "Education",
    "Entertainment",
    "Other",
]


class APIError(Exception):
    """An error returned by the backend API."""


def call_api(method, endpoint, **kwargs):
    """Send a request to FastAPI and return its JSON response."""
    url = f"{API_URL}{endpoint}"

    try:
        response = requests.request(method, url, timeout=15, **kwargs)
    except requests.RequestException as error:
        raise APIError(
            "Could not connect to the backend. Start FastAPI in another terminal "
            "and try again."
        ) from error

    if not response.ok:
        try:
            error_message = response.json().get("detail", response.text)
        except ValueError:
            error_message = response.text
        raise APIError(str(error_message))

    if response.status_code == 204:
        return None

    return response.json()


def show_api_error(error):
    st.error(str(error))


def get_expenses(start_date=None, end_date=None, category=None):
    """Get expense records, with optional filters."""
    params = {"limit": 5000}
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()
    if category and category != "All":
        params["category"] = category
    return call_api("GET", "/expenses/", params=params)


def get_month_dates(year, month):
    """Return the first and last date of a selected month."""
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    return first_day, last_day


def show_expense_table(expenses):
    """Show API expense data in a readable table."""
    if not expenses:
        st.info("No expenses found for this selection.")
        return

    table = pd.DataFrame(expenses)
    table["date"] = pd.to_datetime(table["date"]).dt.date
    table = table.rename(
        columns={
            "id": "ID",
            "date": "Date",
            "amount": "Amount (₹)",
            "category": "Category",
            "description": "Description",
        }
    )
    st.dataframe(table, use_container_width=True, hide_index=True)


def show_month_picker(key_prefix):
    """Display year and month controls and return their selected values."""
    today = date.today()
    col1, col2 = st.columns(2)
    with col1:
        year = st.number_input(
            "Year",
            min_value=2000,
            max_value=2100,
            value=today.year,
            step=1,
            key=f"{key_prefix}_year",
        )
    with col2:
        month = st.selectbox(
            "Month",
            options=list(range(1, 13)),
            index=today.month - 1,
            format_func=lambda value: calendar.month_name[value],
            key=f"{key_prefix}_month",
        )
    return int(year), int(month)


st.title("💸 Expense Management System")
st.caption("Track expenses, manage monthly budgets and understand your spending.")

with st.sidebar:
    st.header("Expense Manager")
    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Add Expense",
            "Manage Expenses",
            "Budgets",
            "Reports",
            "Import / Export",
        ],
    )
    st.divider()
    st.caption(f"Backend: {API_URL}")


# 1. OVERVIEW
if page == "Overview":
    st.subheader("Monthly overview")
    year, month = show_month_picker("overview")
    first_day, last_day = get_month_dates(year, month)

    try:
        report = call_api(
            "GET",
            "/reports/monthly",
            params={"year": year, "month": month},
        )
        expenses = get_expenses(first_day, last_day)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total spent", f"₹{report['total_spent']:,.2f}")
        col2.metric("Transactions", report["transaction_count"])
        col3.metric(
            "Average transaction",
            f"₹{report['average_transaction']:,.2f}",
        )

        col4, col5 = st.columns(2)
        col4.metric("Top spending category", report["top_category"] or "-")
        if report["overall_budget"] is None:
            col5.metric("Budget remaining", "Not set")
        else:
            col5.metric("Budget remaining", f"₹{report['remaining_budget']:,.2f}")

        st.divider()
        left, right = st.columns(2)

        with left:
            st.write("**Spending by category**")
            if report["category_breakdown"]:
                category_data = pd.DataFrame(report["category_breakdown"])
                category_data = category_data.set_index("category")
                st.bar_chart(category_data["amount"])
            else:
                st.info("Add an expense to see your category chart.")

        with right:
            st.write("**Recent expenses this month**")
            show_expense_table(expenses[:8])

    except APIError as error:
        show_api_error(error)


# 2. ADD EXPENSE
elif page == "Add Expense":
    st.subheader("Add a new expense")

    with st.form("add_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            expense_date = st.date_input("Expense date", value=date.today())
            amount = st.number_input(
                "Amount (₹)", min_value=0.01, value=100.0, step=10.0, format="%.2f"
            )
        with col2:
            category = st.selectbox("Category", CATEGORIES)
            description = st.text_input("Description", max_chars=250)

        submitted = st.form_submit_button("Save expense", type="primary")

    if submitted:
        expense_data = {
            "date": expense_date.isoformat(),
            "amount": amount,
            "category": category,
            "description": description,
        }
        try:
            call_api("POST", "/expenses/", json=expense_data)
            st.success("Expense saved.")
            st.rerun()
        except APIError as error:
            show_api_error(error)


# 3. MANAGE EXPENSES
elif page == "Manage Expenses":
    st.subheader("View, update or delete expenses")

    try:
        all_expenses = get_expenses()
        if not all_expenses:
            st.info("There are no expenses yet. Add your first expense to get started.")
        else:
            all_dates = [date.fromisoformat(item["date"]) for item in all_expenses]
            first_expense_date = min(all_dates)
            last_expense_date = max(all_dates)

            st.write("**Filter expenses**")
            filter_col1, filter_col2, filter_col3 = st.columns(3)
            with filter_col1:
                start_filter = st.date_input(
                    "From", value=first_expense_date, key="manage_start_date"
                )
            with filter_col2:
                end_filter = st.date_input(
                    "To", value=last_expense_date, key="manage_end_date"
                )
            with filter_col3:
                category_filter = st.selectbox(
                    "Category", ["All"] + CATEGORIES, key="manage_category"
                )

            if start_filter > end_filter:
                st.warning("The start date cannot be after the end date.")
                expenses = []
            else:
                expenses = get_expenses(
                    start_filter,
                    end_filter,
                    category_filter,
                )

            show_expense_table(expenses)
            if not expenses:
                st.stop()

            st.divider()
            expense_options = {f"#{item['id']} - {item['date']} - ₹{item['amount']}": item for item in expenses}
            selected_label = st.selectbox("Select an expense to edit", list(expense_options.keys()))
            selected_expense = expense_options[selected_label]

            st.write("**Edit selected expense**")
            with st.form("edit_expense_form"):
                col1, col2 = st.columns(2)
                with col1:
                    edit_date = st.date_input(
                        "Date",
                        value=date.fromisoformat(selected_expense["date"]),
                        key=f"edit_date_{selected_expense['id']}",
                    )
                    edit_amount = st.number_input(
                        "Amount (₹)",
                        min_value=0.01,
                        value=float(selected_expense["amount"]),
                        step=10.0,
                        format="%.2f",
                        key=f"edit_amount_{selected_expense['id']}",
                    )
                with col2:
                    edit_category = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=CATEGORIES.index(selected_expense["category"]),
                        key=f"edit_category_{selected_expense['id']}",
                    )
                    edit_description = st.text_input(
                        "Description",
                        value=selected_expense["description"],
                        max_chars=250,
                        key=f"edit_description_{selected_expense['id']}",
                    )
                update_clicked = st.form_submit_button("Update expense", type="primary")

            if update_clicked:
                updated_data = {
                    "date": edit_date.isoformat(),
                    "amount": edit_amount,
                    "category": edit_category,
                    "description": edit_description,
                }
                call_api("PUT", f"/expenses/{selected_expense['id']}", json=updated_data)
                st.success("Expense updated.")
                st.rerun()

            confirm_delete = st.checkbox("I understand that deleting this expense cannot be undone.")
            if st.button("Delete selected expense", disabled=not confirm_delete):
                call_api("DELETE", f"/expenses/{selected_expense['id']}")
                st.success("Expense deleted.")
                st.rerun()

    except APIError as error:
        show_api_error(error)


# 4. BUDGETS
elif page == "Budgets":
    st.subheader("Monthly budgets")
    year, month = show_month_picker("budget")

    try:
        budgets = call_api("GET", f"/budgets/{year}/{month}")
        if budgets:
            budget_table = pd.DataFrame(budgets).rename(
                columns={"category": "Category", "amount": "Budget (₹)"}
            )
            st.dataframe(
                budget_table[["Category", "Budget (₹)"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No budgets have been saved for this month.")

        st.divider()
        st.write("**Create or update a budget**")
        with st.form("budget_form"):
            budget_category = st.selectbox("Budget type", ["Overall"] + CATEGORIES)
            budget_amount = st.number_input(
                "Budget amount (₹)", min_value=0.01, value=10000.0, step=500.0
            )
            save_budget_clicked = st.form_submit_button("Save budget", type="primary")

        if save_budget_clicked:
            budget_data = {
                "year": year,
                "month": month,
                "category": budget_category,
                "amount": budget_amount,
            }
            call_api("PUT", "/budgets/", json=budget_data)
            st.success("Budget saved.")
            st.rerun()

        if budgets:
            st.divider()
            budget_to_delete = st.selectbox(
                "Budget to delete",
                budgets,
                format_func=lambda item: f"{item['category']} - ₹{item['amount']:,.2f}",
            )
            if st.button("Delete selected budget"):
                call_api("DELETE", f"/budgets/{budget_to_delete['id']}")
                st.success("Budget deleted.")
                st.rerun()

    except APIError as error:
        show_api_error(error)


# 5. REPORTS
elif page == "Reports":
    st.subheader("Monthly spending report")
    year, month = show_month_picker("reports")

    try:
        report = call_api(
            "GET",
            "/reports/monthly",
            params={"year": year, "month": month},
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Total spent", f"₹{report['total_spent']:,.2f}")
        col2.metric("Number of expenses", report["transaction_count"])
        col3.metric("Top category", report["top_category"] or "-")

        if report["overall_budget"] is not None:
            st.write(f"Overall budget: ₹{report['overall_budget']:,.2f}")
            st.write(f"Remaining: ₹{report['remaining_budget']:,.2f}")
            usage = report["total_spent"] / report["overall_budget"]
            st.progress(min(max(usage, 0.0), 1.0))
            st.caption(f"Budget used: {usage:.1%}")

        st.write("**Category breakdown**")
        if report["category_breakdown"]:
            category_data = pd.DataFrame(report["category_breakdown"])
            st.dataframe(category_data, use_container_width=True, hide_index=True)
            st.bar_chart(category_data.set_index("category")["amount"])
        else:
            st.info("No expenses were found for this month.")

    except APIError as error:
        show_api_error(error)


# 6. IMPORT AND EXPORT
elif page == "Import / Export":
    st.subheader("Import expenses from CSV")
    st.write("Required columns: Date, Amount and Category. Description is optional.")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file and st.button("Import CSV", type="primary"):
        try:
            result = call_api(
                "POST",
                "/expenses/import",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "text/csv",
                    )
                },
            )
            col1, col2, col3 = st.columns(3)
            col1.metric("Imported", result["imported"])
            col2.metric("Duplicates", result["duplicates"])
            col3.metric("Rejected", result["rejected"])

            if result["errors"]:
                st.write("**Rows that could not be imported**")
                st.dataframe(pd.DataFrame(result["errors"]), use_container_width=True)
            st.success("CSV import finished.")

        except APIError as error:
            show_api_error(error)

    st.divider()
    st.subheader("Download expenses")
    try:
        expenses = get_expenses()
        export_data = pd.DataFrame(expenses)
        if export_data.empty:
            st.info("There are no expenses to download.")
        else:
            export_data = export_data.rename(
                columns={
                    "id": "ID",
                    "date": "Date",
                    "amount": "Amount",
                    "category": "Category",
                    "description": "Description",
                }
            )
            csv_data = export_data.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download expenses as CSV",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv",
            )
    except APIError as error:
        show_api_error(error)
