
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import os

# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

print("=" * 55)
print("       NETFLIX CSV TO MYSQL IMPORT")
print("=" * 55)

# ==========================================
# 2. LOAD CSV DATASET
# ==========================================

df = pd.read_csv("Dataset/netflix_visualization_cleaned.csv")

# Convert date_added into MySQL-compatible dates
df["date_added"] = pd.to_datetime(
    df["date_added"], errors="coerce"
).dt.date

# Replace pandas missing values with Python None
df = df.astype(object).where(pd.notna(df), None)

print("\nCSV loaded successfully!")
print("Dataset Shape:", df.shape)

# ==========================================
# 3. CONNECT TO MYSQL
# ==========================================

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    print("\nMySQL connection successful!")

    # ==========================================
    # 4. PREPARE INSERT QUERY
    # ==========================================

    columns = list(df.columns)

    column_names = ", ".join(
        f"`{column}`" for column in columns
    )

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    query = f"""
        INSERT INTO netflix_titles ({column_names})
        VALUES ({placeholders})
    """

    # ==========================================
    # 5. INSERT DATA IN BATCHES
    # ==========================================

    records = [
        tuple(row)
        for row in df.itertuples(index=False, name=None)
    ]

    batch_size = 500

    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]

        cursor.executemany(query, batch)
        connection.commit()

        print(
            f"Imported {min(start + batch_size, len(records))}"
            f" / {len(records)} records"
        )

    # ==========================================
    # 6. VERIFY IMPORT
    # ==========================================

    cursor.execute(
        "SELECT COUNT(*) FROM netflix_titles"
    )

    total_records = cursor.fetchone()[0]

    print("\nImport completed successfully!")
    print("Total records in MySQL:", total_records)

except mysql.connector.Error as error:
    print("\nMySQL Error:", error)

finally:
    if "cursor" in locals():
        cursor.close()

    if "connection" in locals() and connection.is_connected():
        connection.close()

    print("\nMySQL connection closed.")

print("\n" + "=" * 55)
print("             PROCESS FINISHED")
print("=" * 55)
