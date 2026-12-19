-- 1. Top-rated restaurants
SELECT name, location, rate, votes FROM restaurants ORDER BY rate DESC, votes DESC LIMIT 10;

-- 2. Restaurant count by location
SELECT location, COUNT(*) AS restaurant_count FROM restaurants GROUP BY location ORDER BY restaurant_count DESC;

-- 3. Average rating
SELECT ROUND(AVG(rate),2) AS average_rating FROM restaurants;

-- 4. Online ordering count
SELECT online_order, COUNT(*) AS total FROM restaurants GROUP BY online_order;

-- 5. Average cost by location
SELECT location, ROUND(AVG(cost),0) AS average_cost FROM restaurants GROUP BY location ORDER BY average_cost DESC;

-- 6. Most common cuisines
SELECT cuisines, COUNT(*) AS total FROM restaurants GROUP BY cuisines ORDER BY total DESC LIMIT 10;
