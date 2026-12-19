# Restaurant Business Analysis – FDE Mini Project

## Run in VS Code
1. Install Python 3.10+.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment (optional but recommended):
   `python -m venv .venv`
5. Activate on Windows:
   `.venv\\Scripts\\activate`
6. Install packages:
   `pip install -r requirements.txt`
7. Run:
   `python app.py`
8. Open the local URL shown in terminal, usually http://127.0.0.1:5000

The project creates a sample restaurant CSV and SQLite database automatically, so it starts without a downloaded dataset. Replace `data/restaurant.csv` with your Kaggle CSV or upload a CSV from the dashboard. Ensure your CSV contains restaurant name, location, cuisines, rating, votes, online order, table booking, and cost columns. Cleaning code maps common Zomato column names.

## Project components
- cleaning.py: missing values, duplicate removal, standardization, numeric conversion, IQR outlier capping, encoding
- database.py: SQLite table creation and storage
- analysis.py: dashboard KPI data, chart data, six SQL-based insight groups
- app.py: Flask routes/API and CSV upload
- templates/index.html + static/: dashboard interface and charts
- sql/queries.sql: six example SQL queries

## Important
The included sample dataset is for testing the app layout and workflow only. For academic submission, replace it with a real Kaggle dataset, record its source/link, run preprocessing, and use actual calculated results in your PPT. Do not claim sample results as real business findings.
