import os
import pandas as pd
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

db_path = os.path.join(BASE_DIR, "database", "books.db")
csv_path = os.path.join(BASE_DIR, "database", "books_preprocessed.csv")

df = pd.read_csv(csv_path)

# Keep only relevant columns (prevents unexpected extras later)
df = df[["book_id", "Book", "Author", "Genres", "Description"]]

df = df.rename(columns={
    "Book": "title",
    "Author": "author",
    "Genres": "genres",
    "Description": "description"
})

conn = sqlite3.connect(db_path)

df.to_sql(
    "books",
    conn,
    if_exists="append",
    index=False
)

conn.commit()
conn.close()

print(f"Imported {len(df)} books successfully!")

