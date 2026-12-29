import os
import csv
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# CONFIGURATION
# ============================================================

DB_CONFIG = {
    "host": os.environ["host"],
    "port": int(os.environ.get("port", 3306)),
    "database": os.environ["database"],
    "user": os.environ["user"],
    "password": os.environ["password"],
}

CSV_DIR = "data"


# ============================================================
# DATABASE CONNECTION
# ============================================================

conn = mysql.connector.connect(**DB_CONFIG)
conn.autocommit = False

cursor = conn.cursor()

print("Connected to MySQL")


# ============================================================
# CREATE TABLES
# ============================================================

create_tables_sql = [
    # 1. USERS
    """
    CREATE TABLE IF NOT EXISTS users (
        user_id INT PRIMARY KEY,
        first_name VARCHAR(100) NOT NULL,
        last_name VARCHAR(100) NOT NULL,
        email VARCHAR(255) NOT NULL UNIQUE,
        phone VARCHAR(50),
        city VARCHAR(100),
        province VARCHAR(50),
        user_type VARCHAR(20) NOT NULL,
        signup_date DATE,
        is_active BOOLEAN
    );
    """,

    # 2. VEHICLES
    """
    CREATE TABLE IF NOT EXISTS vehicles (
        vehicle_id INT PRIMARY KEY,
        driver_id INT NOT NULL,
        make VARCHAR(50),
        model VARCHAR(50),
        year INT,
        license_plate VARCHAR(20) UNIQUE,
        color VARCHAR(30),
        is_active BOOLEAN,
        FOREIGN KEY (driver_id) REFERENCES users(user_id)
    );
    """,

    # 3. RIDES
    """
    CREATE TABLE IF NOT EXISTS rides (
        ride_id INT PRIMARY KEY,
        rider_id INT NOT NULL,
        driver_id INT NOT NULL,
        requested_at DATETIME,
        pickup_time DATETIME,
        dropoff_time DATETIME,
        pickup_latitude DECIMAL(9,6),
        pickup_longitude DECIMAL(9,6),
        dropoff_latitude DECIMAL(9,6),
        dropoff_longitude DECIMAL(9,6),
        distance_km DECIMAL(10,2),
        fare DECIMAL(10,2),
        surge_multiplier DECIMAL(4,2),
        status VARCHAR(30),
        cancellation_reason VARCHAR(100),
        FOREIGN KEY (rider_id) REFERENCES users(user_id),
        FOREIGN KEY (driver_id) REFERENCES users(user_id)
    );
    """,

    # 4. PAYMENTS
    """
    CREATE TABLE IF NOT EXISTS payments (
        payment_id INT PRIMARY KEY,
        ride_id INT NOT NULL,
        user_id INT NOT NULL,
        amount DECIMAL(10,2),
        payment_method VARCHAR(50),
        payment_status VARCHAR(30),
        transaction_id VARCHAR(100) UNIQUE,
        payment_time DATETIME,
        FOREIGN KEY (ride_id) REFERENCES rides(ride_id),
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    """,

    # 5. RATINGS
    """
    CREATE TABLE IF NOT EXISTS ratings (
        rating_id INT PRIMARY KEY,
        ride_id INT NOT NULL,
        rider_id INT NOT NULL,
        driver_id INT NOT NULL,
        rating INT,
        comment TEXT,
        rated_at DATETIME,
        FOREIGN KEY (ride_id) REFERENCES rides(ride_id),
        FOREIGN KEY (rider_id) REFERENCES users(user_id),
        FOREIGN KEY (driver_id) REFERENCES users(user_id),
        CHECK (rating BETWEEN 1 AND 5)
    );
    """,
]

for query in create_tables_sql:
    cursor.execute(query)

print("Tables created successfully")


# ============================================================
# CLEAR EXISTING DATA (SAFE FOR FOREIGN KEYS)
# ============================================================

cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
for table in ["ratings", "payments", "rides", "vehicles", "users"]:
    cursor.execute(f"TRUNCATE TABLE {table};")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

print("Existing data cleared")


# ============================================================
# SIMPLE FUNCTION TO LOAD CSV INTO MYSQL    
# ============================================================

def load_csv(table_name, csv_file, columns):
    file_path = os.path.join(CSV_DIR, csv_file)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    # Build simple INSERT query, e.g. INSERT INTO users (user_id, first_name) VALUES (%s, %s)
    cols = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))
    insert_sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"

    rows = []
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cleaned_row = []
            for col in columns:
                value = row[col]
                # Convert empty strings to None (SQL NULL)
                if value == "":
                    cleaned_row.append(None)
                # Convert CSV true/false text to 1/0 for MySQL BOOLEAN
                elif value.lower() == "true":
                    cleaned_row.append(1)
                elif value.lower() == "false":
                    cleaned_row.append(0)
                else:
                    cleaned_row.append(value)
            rows.append(tuple(cleaned_row))

    cursor.executemany(insert_sql, rows)
    print(f"Loaded {csv_file} ({len(rows)} rows)")


# ============================================================
# LOAD ALL CSV FILES
# ============================================================

load_csv("users", "users.csv", [
    "user_id", "first_name", "last_name", "email", "phone",
    "city", "province", "user_type", "signup_date", "is_active"
])

load_csv("vehicles", "vehicles.csv", [
    "vehicle_id", "driver_id", "make", "model", "year",
    "license_plate", "color", "is_active"
])

load_csv("rides", "rides.csv", [
    "ride_id", "rider_id", "driver_id", "requested_at", "pickup_time",
    "dropoff_time", "pickup_latitude", "pickup_longitude",
    "dropoff_latitude", "dropoff_longitude", "distance_km", "fare",
    "surge_multiplier", "status", "cancellation_reason"
])

load_csv("payments", "payments.csv", [
    "payment_id", "ride_id", "user_id", "amount",
    "payment_method", "payment_status", "transaction_id", "payment_time"
])

load_csv("ratings", "ratings.csv", [
    "rating_id", "ride_id", "rider_id", "driver_id",
    "rating", "comment", "rated_at"
])

# ============================================================
# DELETING ALL RECORDS FROM TABLES (FOR TESTING PURPOSES)
# ============================================================
#cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

#cursor.execute("TRUNCATE TABLE ratings;")
#cursor.execute("TRUNCATE TABLE payments;")
#cursor.execute("TRUNCATE TABLE rides;")
#cursor.execute("TRUNCATE TABLE vehicles;")
#cursor.execute("TRUNCATE TABLE users;")

#cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")


# ============================================================
# VERIFY RECORD COUNTS
# ============================================================

print("\nRecord counts:")
print("-" * 40)

for table in ["users", "vehicles", "rides", "payments", "ratings"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table:<15} {count:>10,}")


# ============================================================
# COMMIT & CLOSE
# ============================================================

conn.commit()
print("\nData loaded successfully!")

cursor.close()
conn.close()
print("MySQL connection closed.")