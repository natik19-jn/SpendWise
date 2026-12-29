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

## Testing
Manually verified the following flows locally and on the live Streamlit Cloud deployment:
- Adding, editing, and deleting expenses (confirmed SQLite persistence locally)
- Setting, updating, and removing category-wise monthly budgets
- Dashboard progress bars and alert triggers (80% warning & over-budget red alert)
- Smart Insights calculations (top category, average daily spend, and projected month-end spend)
- Search, category filters, and CSV export functionality

## Future Improvements
- **User Authentication & Cloud DB:** Migrate from local SQLite to PostgreSQL/Supabase with user login for multi-user support and persistent cloud storage
- **Recurring Expenses:** Automatic monthly entries for rent, subscriptions, and bills
- **AI Receipt Scanning:** Upload bill images (OCR/LLM) to auto-fill expense details
- **PDF Reports:** Generate downloadable monthly spending summary reports


## Screenshots

### Dashboard
<img width="1919" height="932" alt="Dashboard" src="https://github.com/user-attachments/assets/c1b281fd-3fe2-408e-ba03-c98241b9836b" />

### Category Budgets
<img width="1911" height="888" alt="Category Budgets" src="https://github.com/user-attachments/assets/451f5a39-9a47-4934-af3b-d71ec1ec451f" />

## Tech stack

Python · Streamlit · SQLite · Pandas · Plotly
