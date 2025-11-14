# create_ecom_db.py
import sqlite3, csv
from pathlib import Path

DB = "ecom.db"
cwd = Path.cwd()
print("Working folder:", cwd)

def create_schema(cur):
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
      user_id INTEGER PRIMARY KEY,
      name TEXT,
      email TEXT,
      signup_date TEXT,
      city TEXT
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS categories (
      category_id INTEGER PRIMARY KEY,
      category_name TEXT
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
      product_id INTEGER PRIMARY KEY,
      name TEXT,
      category_id INTEGER,
      price REAL
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
      order_id INTEGER PRIMARY KEY,
      user_id INTEGER,
      total_amount REAL,
      order_date TEXT
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
      order_item_id INTEGER PRIMARY KEY,
      order_id INTEGER,
      product_id INTEGER,
      quantity INTEGER,
      unit_price REAL
    );""")

def load_csv_to_table(cur, csv_file, table, columns):
    with open(csv_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            rows.append(tuple(r.get(col, None) for col in columns))
        if rows:
            placeholders = ",".join("?" for _ in columns)
            cur.executemany(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})", rows)
            return len(rows)
    return 0

def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    create_schema(cur)
    conn.commit()

    # set columns to match your CSV header names exactly
    counts = {}
    counts['users'] = load_csv_to_table(cur, 'users.csv', 'users', ['user_id','name','email','signup_date','city'])
    counts['categories'] = load_csv_to_table(cur, 'categories.csv', 'categories', ['category_id','category_name'])
    counts['products'] = load_csv_to_table(cur, 'products.csv', 'products', ['product_id','name','category_id','price'])
    counts['orders'] = load_csv_to_table(cur, 'orders.csv', 'orders', ['order_id','user_id','total_amount','order_date'])
    counts['order_items'] = load_csv_to_table(cur, 'order_items.csv', 'order_items', ['order_item_id','order_id','product_id','quantity','unit_price'])

    conn.commit()
    for t,c in counts.items():
        print(f"{t}: inserted {c} rows")
    conn.close()
    print("Done. DB:", DB)

if __name__ == "__main__":
    main()
