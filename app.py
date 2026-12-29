from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    add_expense,
    create_table,
    delete_expense,
    get_monthly_budget,
    load_expenses,
    set_monthly_budget,
    update_expense,
)

# -----------------------------
# 1. App configuration
# -----------------------------
st.set_page_config(
    page_title="SpendWise | Expense Tracker",
    page_icon="💸",
    layout="wide",
)

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Entertainment",
    "Bills",
    "Health",
    "Other",
]

# App start hote hi database tables ensure karo
create_table()


# -----------------------------
# 2. Sidebar & Budget Setting
# -----------------------------
st.sidebar.title("💸 SpendWise")
st.sidebar.caption("Your personal expense companion")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Add Expense", "Manage Expenses"],
)

st.sidebar.divider()
st.sidebar.subheader("🎯 Monthly Budget")
current_budget = get_monthly_budget(default_budget=10000.0)
new_budget = st.sidebar.number_input(
    "Budget limit (₹)",
    min_value=100.0,
    value=float(current_budget),
    step=500.0,
    format="%.2f",
)
if st.sidebar.button("Save budget", use_container_width=True):
    set_monthly_budget(new_budget)
    st.sidebar.success("Budget saved!")
    st.rerun()

st.sidebar.divider()
st.sidebar.info("Your expenses are stored locally in a SQLite database on this computer.")


# -----------------------------
# 3. Load data
# -----------------------------
expenses = load_expenses()

if not expenses.empty:
    expenses["expense_date"] = pd.to_datetime(expenses["expense_date"])
    expenses["amount"] = pd.to_numeric(expenses["amount"])


# -----------------------------
# 4. Dashboard page
# -----------------------------
if page == "Dashboard":
    st.title("📊 Expense Dashboard")
    st.write("Understand where your money goes.")

    if expenses.empty:
        st.info("No expenses yet. Open **Add Expense** from the sidebar to record your first expense.")
        st.stop()

    today = pd.Timestamp(date.today())
    this_month = expenses[
        (expenses["expense_date"].dt.month == today.month)
        & (expenses["expense_date"].dt.year == today.year)
    ]

    total_spent = expenses["amount"].sum()
    month_spent = this_month["amount"].sum()
    transaction_count = len(expenses)
    average_expense = expenses["amount"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total spent", f"₹{total_spent:,.2f}")
    col2.metric("This month", f"₹{month_spent:,.2f}")
    col3.metric("Transactions", f"{transaction_count}")
    col4.metric("Average expense", f"₹{average_expense:,.2f}")

    # Monthly Budget Progress Bar & Alert
    st.divider()
    st.subheader("🎯 Monthly budget status")
    budget_ratio = month_spent / current_budget if current_budget > 0 else 0
    progress_value = min(budget_ratio, 1.0)
    remaining = current_budget - month_spent

    st.progress(progress_value)
    if remaining < 0:
        st.error(
            f"⚠️ You have exceeded your monthly budget of ₹{current_budget:,.2f} "
            f"by ₹{abs(remaining):,.2f}!"
        )
    elif budget_ratio >= 0.8:
        st.warning(
            f"Heads up! You've used {budget_ratio * 100:.1f}% of your ₹{current_budget:,.2f} budget. "
            f"Remaining: ₹{remaining:,.2f}."
        )
    else:
        st.success(
            f"On track! {budget_ratio * 100:.1f}% used. "
            f"Remaining this month: ₹{remaining:,.2f} (out of ₹{current_budget:,.2f})."
        )

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Spending by category")
        category_totals = (
            expenses.groupby("category", as_index=False)["amount"]
            .sum()
            .sort_values("amount", ascending=False)
        )
        fig = px.pie(
            category_totals,
            names="category",
            values="amount",
            hole=0.48,
            title="All-time category breakdown",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Monthly spending")
        monthly = expenses.copy()
        monthly["month"] = monthly["expense_date"].dt.to_period("M").astype(str)
        monthly_totals = (
            monthly.groupby("month", as_index=False)["amount"]
            .sum()
            .sort_values("month")
        )
        fig = px.bar(
            monthly_totals,
            x="month",
            y="amount",
            labels={"month": "Month", "amount": "Amount (₹)"},
            title="Expenses over time",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent transactions")
    recent = expenses.head(5).copy()
    recent["expense_date"] = recent["expense_date"].dt.strftime("%d %b %Y")
    recent["amount"] = recent["amount"].map(lambda value: f"₹{value:,.2f}")
    st.dataframe(
        recent[["expense_date", "category", "description", "amount"]],
        use_container_width=True,
        hide_index=True,
    )


# -----------------------------
# 5. Add Expense page
# -----------------------------
elif page == "Add Expense":
    st.title("➕ Add a new expense")
    st.write("Enter the details below and save your transaction.")

    with st.form("add_expense_form", clear_on_submit=True):
        expense_date = st.date_input("Expense date", value=date.today())
        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=100.0,
            step=10.0,
            format="%.2f",
        )
        category = st.selectbox("Category", CATEGORIES)
        description = st.text_input(
            "Description",
            placeholder="Example: Lunch at college",
            max_chars=100,
        )
        submitted = st.form_submit_button("Save expense", type="primary")

        if submitted:
            add_expense(expense_date, amount, category, description)
            st.success("Expense saved successfully!")
            st.balloons()


# -----------------------------
# 6. Manage Expenses page
# -----------------------------
elif page == "Manage Expenses":
    st.title("🧾 Manage expenses")
    st.write("Search, filter, edit, export or delete saved transactions.")

    if expenses.empty:
        st.info("No expenses available yet. Add your first expense to get started.")
        st.stop()

    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        selected_categories = st.multiselect(
            "Filter by category",
            options=CATEGORIES,
            default=CATEGORIES,
        )
    with filter_col2:
        search_text = st.text_input("Search description", placeholder="Type a keyword")

    filtered = expenses[expenses["category"].isin(selected_categories)].copy()

    if search_text.strip():
        filtered = filtered[
            filtered["description"].fillna("").str.contains(
                search_text.strip(), case=False, na=False
            )
        ]

    display = filtered.copy()
    display["expense_date"] = display["expense_date"].dt.strftime("%d %b %Y")
    display["amount"] = display["amount"].map(lambda value: f"₹{value:,.2f}")

    st.dataframe(
        display[["id", "expense_date", "category", "description", "amount"]],
        use_container_width=True,
        hide_index=True,
    )

    csv_data = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered expenses as CSV",
        data=csv_data,
        file_name="spendwise_expenses.csv",
        mime="text/csv",
    )

    st.divider()
    expense_ids = filtered["id"].tolist()

    if not expense_ids:
        st.caption("No expenses match the current filters.")
        st.stop()

    # Edit aur Delete ke liye clean tabs
    tab_edit, tab_delete = st.tabs(["✏️ Edit Expense", "🗑️ Delete Expense"])

    with tab_edit:
        edit_id = st.selectbox(
            "Select expense to edit",
            options=expense_ids,
            key="edit_select",
            format_func=lambda item: f"ID {item} — "
            f"{filtered.loc[filtered['id'] == item, 'category'].iloc[0]} — "
            f"₹{filtered.loc[filtered['id'] == item, 'amount'].iloc[0]:,.2f}",
        )
        row = filtered.loc[filtered["id"] == edit_id].iloc[0]
        default_cat_index = (
            CATEGORIES.index(row["category"]) if row["category"] in CATEGORIES else 0
        )

        with st.form("edit_expense_form"):
            new_date = st.date_input("Expense date", value=row["expense_date"].date())
            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(row["amount"]),
                step=10.0,
                format="%.2f",
            )
            new_category = st.selectbox("Category", CATEGORIES, index=default_cat_index)
            new_description = st.text_input(
                "Description",
                value=str(row["description"] or ""),
                max_chars=100,
            )
            update_submitted = st.form_submit_button("Update expense", type="primary")

            if update_submitted:
                update_expense(edit_id, new_date, new_amount, new_category, new_description)
                st.success(f"Expense ID {edit_id} updated successfully!")
                st.rerun()

    with tab_delete:
        delete_id = st.selectbox(
            "Select expense ID to delete",
            options=expense_ids,
            key="delete_select",
            format_func=lambda item: f"ID {item} — "
            f"{filtered.loc[filtered['id'] == item, 'category'].iloc[0]} — "
            f"₹{filtered.loc[filtered['id'] == item, 'amount'].iloc[0]:,.2f}",
        )
        if st.button("Delete selected expense", type="secondary"):
            delete_expense(delete_id)
            st.success(f"Expense ID {delete_id} deleted.")
            st.rerun()


# -----------------------------
# 7. Footer
# -----------------------------
st.sidebar.divider()
st.sidebar.caption("Built with Python, Streamlit, SQLite and Plotly.")