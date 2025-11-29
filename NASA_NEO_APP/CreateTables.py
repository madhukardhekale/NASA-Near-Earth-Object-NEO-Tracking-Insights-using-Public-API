import mysql.connector
import json

# -------------------------------
# 1. Connect to MySQL
# -------------------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Kavita123!@#",
    database="nasa_asteroids_db"
)

cursor = conn.cursor()

# -------------------------------
# 2. Create asteroids table
# -------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS asteroids (
    asteroid_id INT AUTO_INCREMENT PRIMARY KEY,
    neo_id INT,                                 
    name VARCHAR(255),
    absolute_magnitude_h FLOAT,
    estimated_diameter_min_km FLOAT,
    estimated_diameter_max_km FLOAT,
    is_potentially_hazardous_asteroid BOOLEAN
)
""")

# -------------------------------
# 3. Create close_approach table
# -------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS close_approach (
    approach_id INT AUTO_INCREMENT PRIMARY KEY,
    asteroid_id INT,
    close_approach_date DATE,
    relative_velocity_kmph FLOAT,
    astronomical FLOAT,
    miss_distance_km FLOAT,
    miss_distance_lunar FLOAT,
    orbiting_body VARCHAR(255),
    FOREIGN KEY (asteroid_id) REFERENCES asteroids(asteroid_id)
)
""")

# -------------------------------
# 4. Load JSON file
# -------------------------------
with open("cleaned_neo.json") as f:
    data = json.load(f)   # data is a LIST

# -------------------------------
# 5. Insert each flat object
# -------------------------------
for neo in data:

    # Insert asteroid data
    cursor.execute("""
        INSERT INTO asteroids (
            neo_id, name, absolute_magnitude_h,
            estimated_diameter_min_km, estimated_diameter_max_km,
            is_potentially_hazardous_asteroid
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        neo["id"],
        neo["name"],
        neo["absolute_magnitude_h"],
        neo["estimated_diameter_min_km"],
        neo["estimated_diameter_max_km"],
        neo["is_potentially_hazardous_asteroid"]
    ))

    asteroid_id = cursor.lastrowid  # surrogate FK

    # Insert close approach data
    cursor.execute("""
        INSERT INTO close_approach (
            asteroid_id, close_approach_date,
            relative_velocity_kmph, astronomical,
            miss_distance_km, miss_distance_lunar,
            orbiting_body
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        asteroid_id,
        neo["close_approach_date"],
        neo["relative_velocity_kmph"],
        neo["astronomical"],
        neo["miss_distance_km"],
        neo["miss_distance_lunar"],
        neo["orbiting_body"]
    ))

# -------------------------------
# 6. Commit and Close
# -------------------------------
conn.commit()
cursor.close()
conn.close()

print("Data inserted successfully!")