import sqlite3
import pandas as pd

def init_db(path):
    with sqlite3.connect(path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, location TEXT, cuisines TEXT,
            rate REAL, votes REAL, online_order INTEGER,
            book_table INTEGER, cost REAL
        )""")

def save_data(df,path):
    with sqlite3.connect(path) as conn:
        df.to_sql("restaurants",conn,if_exists="replace",index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_location ON restaurants(location)")
