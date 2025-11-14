# ingest_force.py
# Robust importer: auto-detects headers and inserts CSV rows into ecom.db in the current folder.
import sqlite3, csv, os
from pathlib import Path

DB = "ecom.db"
cwd = Path.cwd()
print("Working folder:", cwd)

# mapping: CSV file -> SQL table name (file must exist)
csv_to_table = {
    "users.csv": "users",
    "categories.csv": "categories",
    "products.csv": "products",
    "orders.csv": "orders",
    "order_items.csv": "order_items"
}

def create_table_if_not_exists(cur, table, columns):
    cols_sql = ", ".join(f"'{c}' TEXT" for c in columns)
    sql = f"CREATE TABLE IF NOT EXISTS {table} ({cols_sql});"
    cur.execute(sql)

def load_csv(cur, csv_path, table):
    print(f"Processing {csv_path} -> {table}")
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        if not headers:
            print("  WARNING: no header row — skipping file.")
            return 0

        create_table_if_not_exists(cur, table, headers)

        placeholders = ", ".join("?" for _ in headers)
        insert_sql = f"INSERT INTO {table} ({', '.join(headers)}) VALUES ({placeholders})"

        count = 0
        for row in reader:
            values = tuple(row.get(h, None) for h in headers)
            try:
                cur.execute(insert_sql, values)
                count += 1
            except Exception as e:
                print("  ERROR inserting row:", e)

        return count

def main():
    print("Starting ingestion… creating", DB)
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    totals = {}

    for fname, table in csv_to_table.items():
        path = cwd / fname
        if not path.exists():
            print("  MISSING:", fname, "-> skipping")
            continue

        print("Reading:", fname)
        try:
            n = load_csv(cur, str(path), table)
            conn.commit()
            totals[table] = n
        except Exception as e:
            print("  ERROR:", e)

    print("\nFinal row counts:")
    for table in csv_to_table.values():
        try:
            c = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table}: {c}")
        except:
            print(f"  {table}: (table missing)")

    conn.close()
    print("\nDONE. Created DB at:", cwd / DB)

if __name__ == "__main__":
    main()
