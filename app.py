from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    add_expense,
    create_table,
    delete_category_budget,
    delete_expense,
    get_category_budgets,
    get_monthly_budget,
    load_expenses,
    set_category_budget,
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
    ["Dashboard", "Add Expense", "Manage Expenses", "Category Budgets"],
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
if st.sidebar.button("Save budget", width="stretch"):
    set_monthly_budget(new_budget)
    st.sidebar.success("Budget saved!")
    st.rerun()

st.sidebar.divider()
st.sidebar.info("Your expenses are stored locally in a SQLite database on this computer.")


# -----------------------------
# 3. Load data
# -----------------------------
expenses = load_expenses()
category_budgets = get_category_budgets()

if not expenses.empty:
    expenses["expense_date"] = pd.to_datetime(expenses["expense_date"])
    expenses["amount"] = pd.to_numeric(expenses["amount"])


def current_month_expenses(df):
    """Sirf current month ke expenses filter karta hai."""
    if df.empty:
        return df
    today_ts = pd.Timestamp(date.today())
    return df[
        (df["expense_date"].dt.month == today_ts.month)
        & (df["expense_date"].dt.year == today_ts.year)
    ]


def compute_smart_insights(df, month_df):
    """Pandas se top category, average daily spend aur projected month-end spend nikalta hai."""
    today_ts = pd.Timestamp(date.today())
    days_elapsed = today_ts.day
    days_in_month = today_ts.days_in_month

    source = month_df if not month_df.empty else df
    top = source.groupby("category")["amount"].sum().sort_values(ascending=False)
    top_category = top.index[0] if not top.empty else "—"
    top_amount = float(top.iloc[0]) if not top.empty else 0.0
    top_share = (top_amount / top.sum() * 100) if top.sum() > 0 else 0.0

    month_total = float(month_df["amount"].sum()) if not month_df.empty else 0.0
    avg_daily = month_total / days_elapsed if days_elapsed else 0.0
    projected = avg_daily * days_in_month

    return {
        "top_category": top_category,
        "top_amount": top_amount,
        "top_share": top_share,
        "top_scope": "this month" if not month_df.empty else "all time",
        "avg_daily": avg_daily,
        "projected": projected,
        "days_elapsed": days_elapsed,
        "days_in_month": days_in_month,
    }


# -----------------------------
# 4. Dashboard page
# -----------------------------
if page == "Dashboard":
    st.title("📊 Expense Dashboard")
    st.write("Understand where your money goes.")

    if expenses.empty:
        st.info("No expenses yet. Open **Add Expense** from the sidebar to record your first expense.")
        st.stop()

    this_month = current_month_expenses(expenses)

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

    # Smart Insights (Pandas)
    st.divider()
    st.subheader("🧠 Smart Insights")
    insights = compute_smart_insights(expenses, this_month)
    ins1, ins2, ins3 = st.columns(3)
    ins1.metric(
        f"Top category ({insights['top_scope']})",
        insights["top_category"],
        f"₹{insights['top_amount']:,.2f} · {insights['top_share']:.0f}% of spend",
        delta_color="off",
    )
    ins2.metric(
        "Average daily spend",
        f"₹{insights['avg_daily']:,.2f}",
        f"over {insights['days_elapsed']} day(s) this month",
        delta_color="off",
    )
    projected_delta = insights["projected"] - current_budget
    ins3.metric(
        "Projected month-end spend",
        f"₹{insights['projected']:,.2f}",
        f"₹{projected_delta:+,.2f} vs budget",
        delta_color="inverse",
    )
    if insights["projected"] > current_budget:
        st.warning(
            f"At your current pace you'll spend about ₹{insights['projected']:,.2f} by month-end, "
            f"exceeding your ₹{current_budget:,.2f} budget."
        )

    # Category-wise budget status
    st.divider()
    st.subheader("📂 Category budgets")
    if not category_budgets:
        st.caption("No category budgets set. Open **Category Budgets** in the sidebar to add some.")
    else:
        month_by_cat = this_month.groupby("category")["amount"].sum()
        for cat, limit in sorted(category_budgets.items()):
            spent = float(month_by_cat.get(cat, 0.0))
            ratio = spent / limit if limit > 0 else (1.0 if spent > 0 else 0.0)
            st.markdown(f"**{cat}** — ₹{spent:,.2f} / ₹{limit:,.2f} ({ratio * 100:.0f}%)")
            st.progress(min(ratio, 1.0))
            if spent > limit:
                st.error(f"⚠️ Overspent on {cat} by ₹{spent - limit:,.2f}!")
            elif ratio >= 0.8:
                st.warning(f"{cat}: {ratio * 100:.0f}% used — only ₹{limit - spent:,.2f} left.")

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
        st.plotly_chart(fig, width="stretch")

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
        st.plotly_chart(fig, width="stretch")

    st.subheader("Recent transactions")
    recent = expenses.head(5).copy()
    recent["expense_date"] = recent["expense_date"].dt.strftime("%d %b %Y")
    recent["amount"] = recent["amount"].map(lambda value: f"₹{value:,.2f}")
    st.dataframe(
        recent[["expense_date", "category", "description", "amount"]],
        width="stretch",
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
        width="stretch",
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
# 7. Category Budgets page
# -----------------------------
elif page == "Category Budgets":
    st.title("📂 Category budgets")
    st.write("Set a monthly spending limit for each category. Leave at 0 and remove to clear.")

    this_month = current_month_expenses(expenses)
    month_by_cat = (
        this_month.groupby("category")["amount"].sum() if not this_month.empty else pd.Series(dtype=float)
    )

    cat = st.selectbox("Category", CATEGORIES)
    with st.form("category_budget_form"):
        limit = st.number_input(
            "Monthly limit (₹)",
            min_value=0.0,
            value=float(category_budgets.get(cat, 1000.0)),
            step=100.0,
            format="%.2f",
            key=f"limit_{cat}",
        )
        if st.form_submit_button("Save category budget", type="primary"):
            set_category_budget(cat, limit)
            st.success(f"Budget for {cat} saved!")
            st.rerun()

    st.divider()
    if not category_budgets:
        st.info("No category budgets yet.")
    else:
        summary = pd.DataFrame(
            [
                {
                    "Category": c,
                    "Budget (₹)": l,
                    "Spent this month (₹)": float(month_by_cat.get(c, 0.0)),
                }
                for c, l in sorted(category_budgets.items())
            ]
        )
        summary["Remaining (₹)"] = summary["Budget (₹)"] - summary["Spent this month (₹)"]
        summary["Status"] = summary["Remaining (₹)"].map(
            lambda r: "🔴 Over budget" if r < 0 else "🟢 OK"
        )
        st.dataframe(summary, width="stretch", hide_index=True)

        remove_cat = st.selectbox("Remove a category budget", sorted(category_budgets))
        if st.button("Remove budget", type="secondary"):
            delete_category_budget(remove_cat)
            st.success(f"Budget for {remove_cat} removed.")
            st.rerun()


# -----------------------------
# 8. Footer
# -----------------------------
st.sidebar.divider()
st.sidebar.caption("Built with Python, Streamlit, SQLite and Plotly.")