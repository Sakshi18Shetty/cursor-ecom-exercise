import csv
import sqlite3
from pathlib import Path


def create_database(db_path: Path) -> sqlite3.Connection:
    """Create or connect to SQLite database."""
    conn = sqlite3.connect(db_path)
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """Create all required tables if they don't exist."""
    cursor = conn.cursor()
    
    # Create categories table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT NOT NULL
        )
    """)
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            signup_date TEXT NOT NULL,
            city TEXT NOT NULL
        )
    """)
    
    # Create products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(category_id)
        )
    """)
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Create order_items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)
    
    conn.commit()


def clear_tables(conn: sqlite3.Connection) -> None:
    """Clear existing data from tables to allow re-insertion."""
    cursor = conn.cursor()
    # Delete in reverse order of dependencies
    cursor.execute("DELETE FROM order_items")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM categories")
    conn.commit()


def insert_csv_data(conn: sqlite3.Connection, csv_path: Path, table_name: str) -> None:
    """Read CSV file and insert all rows into the specified table."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    cursor = conn.cursor()
    
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        # Get column names from CSV header
        columns = reader.fieldnames
        if not columns:
            print(f"Warning: {csv_path} has no columns, skipping...")
            return
        
        # Create placeholders for SQL INSERT
        placeholders = ','.join(['?' for _ in columns])
        columns_str = ','.join(columns)
        
        # Prepare INSERT statement
        insert_sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"
        
        # Read and insert all rows
        rows_inserted = 0
        for row in reader:
            values = [row[col] for col in columns]
            cursor.execute(insert_sql, values)
            rows_inserted += 1
        
        conn.commit()
        print(f"Inserted {rows_inserted} rows into {table_name}")


def main() -> None:
    """Main function to create database and ingest CSV data."""
    script_dir = Path(__file__).resolve().parent
    db_path = script_dir / "ecom.db"
    
    # CSV file paths
    csv_files = {
        "categories": script_dir / "categories.csv",
        "users": script_dir / "users.csv",
        "products": script_dir / "products.csv",
        "orders": script_dir / "orders.csv",
        "order_items": script_dir / "order_items.csv",
    }
    
    print(f"Connecting to database: {db_path}")
    conn = create_database(db_path)
    
    try:
        print("Creating tables...")
        create_tables(conn)
        
        # Clear existing data to allow re-running the script
        print("Clearing existing data...")
        clear_tables(conn)
        
        # Insert data in order of dependencies
        print("\nInserting data from CSV files...")
        insert_csv_data(conn, csv_files["categories"], "categories")
        insert_csv_data(conn, csv_files["users"], "users")
        insert_csv_data(conn, csv_files["products"], "products")
        insert_csv_data(conn, csv_files["orders"], "orders")
        insert_csv_data(conn, csv_files["order_items"], "order_items")
        
        # Verify data insertion
        cursor = conn.cursor()
        print("\nVerifying data insertion:")
        for table_name in ["categories", "users", "products", "orders", "order_items"]:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"  {table_name}: {count} rows")
        
        print(f"\nDatabase created successfully: {db_path}")
        
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()

