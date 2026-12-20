
import os
import sqlite3
import pandas as pd

from flask import Flask, render_template, jsonify, request
from cleaning import clean_data, load_dataset
from analysis import get_summary, get_chart_data, get_insights
from database import init_db, save_data


# -----------------------------------
# 1. Application configuration
# -----------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "restaurant.db")

RAW_CSV_PATH = os.path.join(DATA_DIR, "restaurant.csv")

CLEAN_CSV_PATH = os.path.join(
    DATA_DIR, "cleaned_restaurant.csv"
)

# Also support cleaned CSV in the main project folder
ROOT_CLEAN_CSV = os.path.join(
    BASE_DIR, "cleaned_restaurant.csv"
)

app = Flask(__name__)


# -----------------------------------
# 2. Load dataset and create database
# -----------------------------------

def refresh():

    if os.path.exists(CLEAN_CSV_PATH):

        clean = pd.read_csv(CLEAN_CSV_PATH)

    elif os.path.exists(ROOT_CLEAN_CSV):

        clean = pd.read_csv(ROOT_CLEAN_CSV)

        clean.to_csv(CLEAN_CSV_PATH, index=False)

    elif os.path.exists(RAW_CSV_PATH):

        df = load_dataset(RAW_CSV_PATH)

        clean = clean_data(df)

        clean.to_csv(CLEAN_CSV_PATH, index=False)

    else:

        raise FileNotFoundError(
            "Restaurant dataset not found. "
            "Please add cleaned_restaurant.csv "
            "inside the data folder."
        )

    save_data(clean, DB_PATH)

    print("Database created successfully!")
    print("Total restaurant records:", len(clean))


# -----------------------------------
# 3. Initialize SQLite database
# -----------------------------------

init_db(DB_PATH)
refresh()


# -----------------------------------
# 4. Home page
# -----------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# -----------------------------------
# 5. Dashboard summary API
# -----------------------------------

@app.route("/api/summary")
def api_summary():

    return jsonify(get_summary(DB_PATH))


# -----------------------------------
# 6. Visualization API
# -----------------------------------

@app.route("/api/charts")
def api_charts():

    return jsonify(get_chart_data(DB_PATH))


# -----------------------------------
# 7. SQL insights API
# -----------------------------------

@app.route("/api/insights")
def api_insights():

    return jsonify(get_insights(DB_PATH))


# -----------------------------------
# 8. Restaurant records API
# -----------------------------------

@app.route("/api/restaurants")
def api_restaurants():

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql_query(
            "SELECT * FROM restaurants "
            "ORDER BY rate DESC LIMIT 100",
            conn
        )

        return jsonify(
            df.fillna("").to_dict(orient="records")
        )

    finally:
        conn.close()


# -----------------------------------
# 9. Upload new restaurant dataset
# -----------------------------------

@app.route("/api/upload", methods=["POST"])
def upload():

    file = request.files.get("file")

    if not file or not file.filename.lower().endswith(".csv"):

        return jsonify({
            "error": "Please upload a valid CSV file."
        }), 400

    try:

        file.save(RAW_CSV_PATH)

        df = load_dataset(RAW_CSV_PATH)

        clean = clean_data(df)

        clean.to_csv(CLEAN_CSV_PATH, index=False)

        save_data(clean, DB_PATH)

        return jsonify({
            "message": "Dataset uploaded, cleaned and saved successfully."
        })

    except Exception as error:

        return jsonify({
            "error": str(error)
        }), 400


# -----------------------------------
# 10. Start Flask application
# -----------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
