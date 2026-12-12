import sqlite3
import os

DB_NAME = "shopmate.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # TABLE 1: Products - Stock ke liye
    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT,
        price REAL NOT NULL,
        stock INTEGER NOT NULL
    )
    """)

    # TABLE 2: Orders - Order ke liye
    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT NOT NULL,
        total REAL NOT NULL,
        status TEXT DEFAULT 'Pending',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # TABLE 3: Order Items - Kis order me kya tha
    cur.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        price REAL,
        FOREIGN KEY(order_id) REFERENCES orders(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    )
    """)

    # Sample Data - Pehle se 5 products daal dete hain
    cur.execute("SELECT COUNT(*) as c FROM products")
    if cur.fetchone()["c"] == 0:
        products = [
            ("Classic White T-Shirt", "Clothing", 1500, 50),
            ("Denim Jeans", "Clothing", 3500, 20),
            ("Running Shoes", "Shoes", 6000, 15),
            ("Leather Handbag", "Bags", 8000, 10),
            ("Sports Cap", "Accessories", 1200, 100),
        ]
        cur.executemany("INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)", products)

    conn.commit()
    conn.close()
    print("Database Ready!")

if __name__ == "__main__":
    init_db()