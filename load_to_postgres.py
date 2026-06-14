import pandas as pd
import psycopg2

df = pd.read_csv("data/raw/cleaned_debt_data.csv")

conn = psycopg2.connect(
    host="localhost",
    database="debt_db",
    user="postgres",
    password="smz123"
    )
cursor = conn.cursor()

countries = df[["Country Name", "Country Code"]].drop_duplicates()

for _, row in countries.iterrows():
    cursor.execute(
        "INSERT INTO countries (country_name, country_code) VALUES (%s,%s)",
        (row["Country Name"], row["Country Code"])
    )
    
indicators = df[["Series Name", "Series Code"]].drop_duplicates()

for _, row in indicators.iterrows():
    try:
        cursor.execute(
            """
            INSERT INTO indicators (indicator_name, indicator_code)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
            """,
            (row["Series Name"], row["Series Code"])
        )
    except Exception as e:
        print("Row error:", e)
        conn.rollback()   

conn.commit()
print("Indicators inserted successfully")

cursor.execute("SELECT country_id, country_name FROM countries")
country_map = {name: cid for cid, name in cursor.fetchall()}

cursor.execute("SELECT indicator_id, indicator_name FROM indicators")
indicator_map = {name: iid for iid, name in cursor.fetchall()}

for _, row in df.iterrows():
    try:
        cursor.execute(
            """
            INSERT INTO debt_data (country_id, indicator_id, year, debt)
            VALUES (%s, %s, %s, %s)
            """,
            (
                country_map[row["Country Name"]],
                indicator_map[row["Series Name"]],
                row["Year"],
                row["Debt_Value"]
            )
        )
    except KeyError as e:
        print("Missing key:", e)
    except Exception as e:
        print("Other error:", e)
        conn.rollback()

conn.commit()   