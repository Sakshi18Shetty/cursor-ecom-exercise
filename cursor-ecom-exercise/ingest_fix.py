# ingest_fix.py
import sqlite3
import csv
import os
from pathlib import Path
DB = "ecom.db"

def create_tables(cur):
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
      user_id INTEGER PRIMARY KEY,
      name TEXT, email TEXT, signup_date TEXT, city TEXT
    );
    CREATE TABLE IF NOT EXISTS categories (
      category_id INTEGER PRIMARY KEY,
      category_name TEXT
    );
    CREATE TABLE IF NOT EXISTS products (
      product_id INTEGER PRIMARY KEY,
      name TEXT, category_id INTEGER, price REAL, stock INTEGER
    );
    CREATE TABLE IF NOT EXISTS orders (
      order_id INTEGER PRIMARY KEY, user_id INTEGER, order_date TEXT, total_amount REAL
    );
    CREATE TABLE IF NOT EXISTS order_items (
      order_item_id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER, quantity INTEGER, unit_price REAL
    );
    """)

def load_csv_to_table(cur, csv_path, table, columns):
    print(f"Loading {csv_path} -> {table} ({len(columns)} columns)")
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            # pick only requested columns (and keep ordering)
            rows.append(tuple(r.get(c, None) for c in columns))
        if rows:
            placeholders = ",".join("?" for _ in columns)
            cur.executemany(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})", rows)
            print(f"  inserted {len(rows)} rows into {table}")
        else:
            print(f"  no rows to insert for {table}")

def main():
    cwd = Path.cwd()
    print("Working folder:", cwd)
    required_files = {
      "users.csv": ("users", ["user_id","name","email","signup_date","city"]),
      "categories.csv": ("categories", ["category_id","category_name"]),
      "products.csv": ("products", ["product_id","name","category_id","price","stock"]),
      "orders.csv": ("orders", ["order_id","user_id","order_date","total_amount"]),
      "order_items.csv": ("order_items", ["order_item_id","order_id","product_id","quantity","unit_price"])
    }

    # check presence
    missing = [f for f in required_files if not (cwd / f).exists()]
    if missing:
        print("Missing CSV files:", missing)
        return

    # create DB and import
    if os.path.exists(DB):
        print("Existing DB found, will open and append:", DB)
    else:
        print("Creating new DB:", DB)

    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    create_tables(cur)
    conn.commit()

    for fname, (table, cols) in required_files.items():
        path = cwd / fname
        try:
            load_csv_to_table(cur, str(path), table, cols)
            conn.commit()
        except Exception as e:
            print("Error loading", fname, "->", e)

    # sanity counts
    for t in ["users","products","orders","order_items","categories"]:
        try:
            c = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"{t}: {c} rows")
        except Exception as e:
            print(f"{t}: error ->", e)

    conn.close()
    print("Done. DB at:", cwd / DB)


if __name__ == "__main__":
    main()
