from flask import Flask, render_template, jsonify, request
import sqlite3, os, pandas as pd
from cleaning import clean_data, load_dataset
from analysis import get_summary, get_chart_data, get_insights
from database import init_db, save_data

app = Flask(__name__)
DB_PATH = os.path.join("data", "restaurant.db")
CSV_PATH = os.path.join("data", "restaurant.csv")
os.makedirs("data", exist_ok=True)

def refresh():
    df = load_dataset(CSV_PATH)
    clean = clean_data(df)
    save_data(clean, DB_PATH)
    clean.to_csv(os.path.join("data", "cleaned_restaurant.csv"), index=False)

init_db(DB_PATH)
if not os.path.exists(CSV_PATH):
    # Sample data lets the project run immediately; replace with your Kaggle CSV.
    sample = pd.DataFrame([
        ["Cafe Aroma","Indiranagar","North Indian, Cafe",4.2,450,1,1,320],
        ["Spice Route","Koramangala","South Indian",4.0,380,1,0,250],
        ["Urban Bites","Whitefield","Fast Food, Cafe",3.8,210,1,1,400],
        ["Taste Hub","Jayanagar","North Indian, Chinese",4.5,620,0,1,550],
        ["Green Bowl","HSR Layout","Healthy Food",4.1,190,1,0,350],
        ["Royal Dine","MG Road","North Indian, Mughlai",4.6,800,0,1,700],
        ["Pizza Corner","Marathahalli","Pizza, Italian",3.7,270,1,0,450],
        ["Dosa House","Malleshwaram","South Indian",4.3,510,1,1,180],
        ["Sweet Treats","BTM","Desserts, Bakery",3.9,160,1,0,220],
        ["Family Kitchen","Banashankari","North Indian",4.0,300,0,1,390],
        ["Noodle Box","Electronic City","Chinese, Asian",3.6,130,1,0,280],
        ["Coffee Cloud","Indiranagar","Cafe, Beverages",4.4,720,1,1,200],
        ["Food Square","Whitefield","Multi Cuisine",3.5,110,0,0,500],
        ["Sizzle Grill","Koramangala","Continental",4.2,430,1,1,650],
        ["Biryani Express","HSR Layout","Biryani, Andhra",4.1,390,1,0,300],
        ["The Pancake Place","MG Road","Desserts, Cafe",4.0,250,1,1,420],
        ["Veg Delight","Jayanagar","South Indian, Veg",4.3,340,0,1,240],
        ["Burger Station","BTM","Burger, Fast Food",3.8,280,1,0,360],
        ["Ocean Seafood","Marathahalli","Seafood",4.5,560,0,1,800],
        ["Chai Junction","Malleshwaram","Cafe, Beverages",4.2,600,1,0,150],
    ], columns=["name","location","cuisines","rate","votes","online_order","book_table","cost"])
    sample.to_csv(CSV_PATH,index=False)
refresh()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/summary")
def api_summary():
    return jsonify(get_summary(DB_PATH))

@app.route("/api/charts")
def api_charts():
    return jsonify(get_chart_data(DB_PATH))

@app.route("/api/insights")
def api_insights():
    return jsonify(get_insights(DB_PATH))

@app.route("/api/restaurants")
def api_restaurants():
    conn=sqlite3.connect(DB_PATH)
    df=pd.read_sql_query("SELECT * FROM restaurants ORDER BY rate DESC LIMIT 100",conn)
    conn.close()
    return jsonify(df.fillna("").to_dict(orient="records"))

@app.route("/api/upload", methods=["POST"])
def upload():
    f=request.files.get("file")
    if not f or not f.filename.lower().endswith(".csv"):
        return jsonify({"error":"Please upload a CSV file."}),400
    f.save(CSV_PATH)
    try:
        refresh()
        return jsonify({"message":"Dataset uploaded, cleaned and saved to SQLite."})
    except Exception as e:
        return jsonify({"error":str(e)}),400

if __name__=="__main__":
    app.run(debug=True)
