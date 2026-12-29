# SpendWise 💸

A beginner-friendly personal expense tracker built with Python, Streamlit, SQLite, Pandas and Plotly.

## Live Demo
**[Open SpendWise App](https://spendwise-natik.streamlit.app/)**

## Features
- Add, edit, and delete expenses with date, amount, category, and description
- Store expenses locally in SQLite with parameterized queries
- **Category-wise monthly budgets** with progress bars and overspending alerts (80% warning & over-budget alert)
- **Smart Insights** powered by Pandas (top spending category, average daily spend, and projected month-end spend)
- Dashboard with total spending, current-month spending, transaction count, and average expense
- Interactive Plotly charts (category-wise donut chart & monthly spending bar chart)
- Search, category filters, and one-click CSV export

## Requirements

- Python 3.10 or newer
- pip

## Run locally (Windows)

1. Open this folder in VS Code.
2. Open Terminal → New Terminal.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

6. Open the local URL shown in the terminal (usually http://localhost:8501).

## Data storage

The app creates `spendwise.db` automatically in the project folder. This database is local to your computer and is intentionally excluded from GitHub by `.gitignore`.

## Future improvements

- Edit expenses
- Monthly budget limits and alerts
- Date-range filters
- Recurring expenses
- User authentication and cloud database
- Unit tests

## Tech stack

Python · Streamlit · SQLite · Pandas · Plotly
