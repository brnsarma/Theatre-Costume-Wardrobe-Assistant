import sqlite3

conn = sqlite3.connect(
    "database/wardrobe.db"
)

with open(
    "database/schema.sql",
    "r"
) as file:

    schema = file.read()

conn.executescript(schema)

print("Schema created successfully")

conn.close()