import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DB_PATH = ROOT / "database" / "wardrobe.db"

DATASET_PATH = ROOT / "datasets"

conn = sqlite3.connect(DB_PATH)

tables = [
    "performers",
    "costumes",
    "scenes",
    "assignments",
    "alterations"
]

for table in tables:

    df = pd.read_csv(
        DATASET_PATH / f"{table}.csv"
    )

    df.to_sql(
        table,
        conn,
        if_exists="replace",
        index=False
    )

print("Database initialized successfully.")

conn.close()