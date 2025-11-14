import sqlite3, os, sys

DB = "ecom.db"
print("cwd:", os.getcwd())
print("db exists:", os.path.exists(DB))

if not os.path.exists(DB):
    print("=> ecom.db not found in current folder. Stop.")
    sys.exit(1)

conn = sqlite3.connect(DB)
cur = conn.cursor()

# list tables
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("tables:", tables)

# show counts for expected tables
for t in ["users","products","orders","order_items","categories"]:
    try:
        c = cur.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        print(f"{t}: {c} rows")
    except Exception as e:
        print(f"{t}: ERROR ->", e)

# show first 3 rows of users (if exists)
try:
    rows = cur.execute("SELECT * FROM users LIMIT 3").fetchall()
    print("\nsample users (up to 3):")
    for r in rows:
        print(r)
except Exception as e:
    print("sample users: ERROR ->", e)

conn.close()
