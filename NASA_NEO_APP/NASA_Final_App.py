import streamlit as st
import mysql.connector
import pandas as pd

# ------------------------------------------
# 1. MySQL Connection Function
# ------------------------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kavita123!@#",
        database="nasa_asteroids_db"
    )

def run_query(query, params=None):
    conn = get_connection()
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df


# ------------------------------------------
# 2. Streamlit UI Layout
# ------------------------------------------
st.set_page_config(page_title="NASA Asteroid Dashboard", layout="wide")
st.title("🌍 NASA Near-Earth Objects — Streamlit Dashboard")


# -----------------------------------------------------
# 3. Sidebar — NEW 15 SQL QUERIES
# -----------------------------------------------------
st.sidebar.header("📌 Select Predefined Query")

queries = {
    "1) Count how many times each asteroid has approached Earth": """
        SELECT 
            a.name,
            COUNT(c.asteroid_id) AS approach_count
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE c.orbiting_body = 'Earth'
        GROUP BY a.name
        ORDER BY approach_count DESC;
    """,

    "2) Average velocity of each asteroid over multiple approaches": """
        SELECT 
            a.name,
            AVG(c.relative_velocity_kmph) AS avg_velocity_kmph
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        GROUP BY a.name
        ORDER BY avg_velocity_kmph DESC;
    """,

    "3) Top 10 fastest asteroids": """
        SELECT 
            a.name,
            MAX(c.relative_velocity_kmph) AS max_velocity
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        GROUP BY a.name
        ORDER BY max_velocity DESC
        LIMIT 10;
    """,

    "4) Hazardous asteroids with more than 3 approaches": """
        SELECT 
            a.name,
            COUNT(c.asteroid_id) AS approach_count
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE a.is_potentially_hazardous_asteroid = 1
          AND c.orbiting_body = 'Earth'
        GROUP BY a.name
        HAVING approach_count > 3;
    """,

    "5) Month with the most asteroid approaches": """
        SELECT 
            MONTH(c.close_approach_date) AS month,
            COUNT(*) AS total_approaches
        FROM close_approach c
        GROUP BY MONTH(c.close_approach_date)
        ORDER BY total_approaches DESC
        LIMIT 1;
    """,

    "6) Asteroid with the fastest ever approach speed": """
        SELECT 
            a.name,
            c.relative_velocity_kmph
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        ORDER BY c.relative_velocity_kmph DESC
        LIMIT 1;
    """,

    "7) Sort asteroids by maximum estimated diameter": """
        SELECT 
            name,
            estimated_diameter_max_km
        FROM asteroids
        ORDER BY estimated_diameter_max_km DESC;
    """,

    "8) Asteroid getting closer over time": """
        SELECT 
            a.name,
            c.close_approach_date,
            c.miss_distance_km
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE c.orbiting_body = 'Earth'
        ORDER BY a.name, c.close_approach_date, c.miss_distance_km;
    """,

    "9) Closest approach of each asteroid": """
        SELECT 
            a.name,
            c.close_approach_date,
            c.miss_distance_km
        FROM asteroids a
        JOIN close_approach c 
        ON a.asteroid_id = c.asteroid_id
        WHERE (a.asteroid_id, c.miss_distance_km) IN (
            SELECT asteroid_id, MIN(miss_distance_km)
            FROM close_approach
            GROUP BY asteroid_id
        )
        ORDER BY c.miss_distance_km ASC;
    """,

    "10) Asteroids with velocity > 50,000 km/h": """
        SELECT 
            a.name,
            c.close_approach_date,
            c.relative_velocity_kmph
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE c.relative_velocity_kmph > 50000
        ORDER BY c.relative_velocity_kmph DESC;
    """,

    "11) Number of approaches per month": """
        SELECT 
            YEAR(c.close_approach_date) AS year,
            MONTH(c.close_approach_date) AS month,
            COUNT(*) AS total_approaches
        FROM close_approach c
        GROUP BY year, month
        ORDER BY year, month;
    """,

    "12) Asteroid with highest brightness (lowest magnitude)": """
        SELECT 
            name,
            absolute_magnitude_h
        FROM asteroids
        ORDER BY absolute_magnitude_h ASC
        LIMIT 1;
    """,

    "13) Hazardous vs non-hazardous asteroid count": """
        SELECT 
            is_potentially_hazardous_asteroid AS hazardous,
            COUNT(*) AS count
        FROM asteroids
        GROUP BY is_potentially_hazardous_asteroid;
    """,

    "14) Asteroids passing closer than 1 Lunar Distance": """
        SELECT 
            a.name,
            c.close_approach_date,
            c.miss_distance_lunar
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE c.miss_distance_lunar < 1
        ORDER BY c.miss_distance_lunar ASC;
    """,

    "15) Asteroids within 0.05 AU": """
        SELECT 
            a.name,
            c.close_approach_date,
            c.astronomical
        FROM asteroids a
        JOIN close_approach c ON a.asteroid_id = c.asteroid_id
        WHERE c.astronomical < 0.05
        ORDER BY c.astronomical ASC;
    """
}

selected_query_name = st.sidebar.selectbox("Choose a SQL Query", list(queries.keys()))
selected_query = queries[selected_query_name]

st.subheader(f"📄 Results: {selected_query_name}")
st.dataframe(run_query(selected_query))


# ------------------------------------------
# 4. FILTER SECTION (Dynamic Query)
# ------------------------------------------
st.header("🔍 Filter Asteroid Approaches")

date_range = st.date_input("Close Approach Date Range", [])
astronomical = st.slider("Astronomical Distance (AU)", 0.0, 1.0, (0.0, 1.0))
lunar = st.slider("Lunar Distance", 0.0, 500.0, (0.0, 500.0))
velocity = st.slider("Relative Velocity (kmph)", 0.0, 150000.0, (0.0, 150000.0))
diameter = st.slider("Estimated Diameter Max (km)", 0.0, 5.0, (0.0, 5.0))
hazardous = st.selectbox("Hazardous?", ["Both", "Yes", "No"])

conditions = []
params = []

conditions.append("c.astronomical BETWEEN %s AND %s")
params.extend([astronomical[0], astronomical[1]])

conditions.append("c.miss_distance_lunar BETWEEN %s AND %s")
params.extend([lunar[0], lunar[1]])

conditions.append("c.relative_velocity_kmph BETWEEN %s AND %s")
params.extend([velocity[0], velocity[1]])

conditions.append("a.estimated_diameter_max_km BETWEEN %s AND %s")
params.extend([diameter[0], diameter[1]])

if hazardous == "Yes":
    conditions.append("a.is_potentially_hazardous_asteroid = 1")
elif hazardous == "No":
    conditions.append("a.is_potentially_hazardous_asteroid = 0")

if len(date_range) == 2:
    conditions.append("c.close_approach_date BETWEEN %s AND %s")
    params.extend([date_range[0], date_range[1]])

filter_query = f"""
SELECT 
    a.name,
    a.estimated_diameter_max_km,
    c.close_approach_date,
    c.relative_velocity_kmph,
    c.astronomical,
    c.miss_distance_km,
    c.miss_distance_lunar,
    c.orbiting_body
FROM asteroids a
JOIN close_approach c ON a.asteroid_id = c.asteroid_id
WHERE {" AND ".join(conditions)}
ORDER BY c.close_approach_date ASC
"""

st.subheader("📊 Filtered Results")
st.dataframe(run_query(filter_query, params=params))