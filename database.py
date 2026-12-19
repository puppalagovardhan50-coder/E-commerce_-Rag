import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().with_name("shop.db")


def get_connection():
    return sqlite3.connect(str(DB_PATH))


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            price REAL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]

    if count == 0:
        products = [
            ("Laptop", "Electronics",
             "Laptop with 16GB RAM and 512GB SSD", 45000),
            ("Smartphone", "Electronics",
             "Smartphone with 128GB storage and 5G", 25000),
            ("Headphones", "Accessories",
             "Wireless noise cancelling headphones", 3000),
            ("Keyboard", "Accessories",
             "Mechanical wireless keyboard", 1500),
            ("Mouse", "Accessories",
             "Wireless optical mouse", 800)
        ]

        cursor.executemany("""
            INSERT INTO products
            (name, category, description, price)
            VALUES (?, ?, ?, ?)
        """, products)

    conn.commit()
    conn.close()


def get_all_products():
    init_db()

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, category, description, price
        FROM products
    """)

    products = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return products