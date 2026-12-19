import sqlite3, pandas as pd

def read_sql(query,path):
    with sqlite3.connect(path) as conn:
        return pd.read_sql_query(query,conn)

def get_summary(path):
    d=read_sql("SELECT COUNT(*) total, ROUND(AVG(rate),2) avg_rating, ROUND(AVG(cost),0) avg_cost, SUM(online_order) online_count FROM restaurants",path)
    total=int(d.iloc[0]["total"] or 0)
    online=int(d.iloc[0]["online_count"] or 0)
    return {"total":total,"rating":d.iloc[0]["avg_rating"] or 0,"cost":d.iloc[0]["avg_cost"] or 0,
            "online_pct":round(online*100/total,1) if total else 0}

def get_chart_data(path):
    cuisines=read_sql("SELECT cuisines, COUNT(*) total FROM restaurants GROUP BY cuisines ORDER BY total DESC LIMIT 8",path)
    locations=read_sql("SELECT location, COUNT(*) total FROM restaurants GROUP BY location ORDER BY total DESC LIMIT 8",path)
    ratings=read_sql("SELECT ROUND(rate,1) rating, COUNT(*) total FROM restaurants GROUP BY ROUND(rate,1) ORDER BY rating",path)
    cost=read_sql("SELECT CASE WHEN cost<250 THEN 'Below ₹250' WHEN cost<500 THEN '₹250–₹499' WHEN cost<750 THEN '₹500–₹749' ELSE '₹750+' END price_band, COUNT(*) total FROM restaurants GROUP BY price_band",path)
    return {"cuisines":{"labels":cuisines.cuisines.tolist(),"values":cuisines.total.tolist()},
            "locations":{"labels":locations.location.tolist(),"values":locations.total.tolist()},
            "ratings":{"labels":ratings.rating.astype(str).tolist(),"values":ratings.total.tolist()},
            "cost":{"labels":cost.price_band.tolist(),"values":cost.total.tolist()}}

def get_insights(path):
    queries=[
      ("Top rated restaurants","SELECT name, location, rate, votes FROM restaurants ORDER BY rate DESC, votes DESC LIMIT 5"),
      ("Most restaurant-rich locations","SELECT location, COUNT(*) total FROM restaurants GROUP BY location ORDER BY total DESC LIMIT 5"),
      ("Average cost by location","SELECT location, ROUND(AVG(cost),0) avg_cost FROM restaurants GROUP BY location ORDER BY avg_cost DESC LIMIT 5"),
      ("Online ordering availability","SELECT online_order, COUNT(*) total FROM restaurants GROUP BY online_order"),
      ("Popular cuisines","SELECT cuisines, COUNT(*) total FROM restaurants GROUP BY cuisines ORDER BY total DESC LIMIT 5"),
      ("Rating and vote overview","SELECT ROUND(AVG(rate),2) avg_rating, ROUND(AVG(votes),0) avg_votes FROM restaurants")
    ]
    result=[]
    for title,q in queries:
        result.append({"title":title,"rows":read_sql(q,path).fillna("").to_dict(orient="records")})
    return result
