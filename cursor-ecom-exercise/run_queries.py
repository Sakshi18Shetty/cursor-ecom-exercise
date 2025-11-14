import sqlite3
from pathlib import Path
import textwrap

DB = "ecom.db"
SQL_FILE = "queries.sql"

def run_select(cursor, sql):
    cursor.execute(sql)
    rows = cursor.fetchall()
    cols = [d[0] for d in cursor.description] if cursor.description else []
    # Print header
    if cols:
        print(" | ".join(cols))
        print("-" * max(20, sum(len(c)+3 for c in cols)))
    for r in rows:
        print(" | ".join(str(x) for x in r))
    print("\n")

def main():
    if not Path(DB).exists():
        print(f"Database {DB} not found.")
        return
    if not Path(SQL_FILE).exists():
        print(f"SQL file {SQL_FILE} not found.")
        return

    sql_text = Path(SQL_FILE).read_text(encoding="utf-8")
    # crude split on semicolons to separate statements
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    for i, stmt in enumerate(statements, start=1):
        first_word = stmt.split(None, 1)[0].lower()
        print(f"--- Statement #{i} (starts with: {first_word}) ---")
        if first_word == "select" or first_word.startswith("with"):
            try:
                run_select(cur, stmt)
            except Exception as e:
                print("Error executing SELECT:", e)
        else:
            try:
                cur.executescript(stmt + ";")
                conn.commit()
                print("Executed successfully.\n")
            except Exception as e:
                print("Error executing statement:", e)

    conn.close()

if __name__ == "__main__":
    main()
