"""Generate a synthetic retail dataset and build the SQLite database.

Run: python build_database.py
Uses only the Python standard library.
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path


HERE = Path(__file__).parent
DB_FILE = HERE / "retail.db"
random.seed(11)

STORES = [
    (1, "Sandton Mall", "Johannesburg", "Gauteng"),
    (2, "V&A Waterfront", "Cape Town", "Western Cape"),
    (3, "Gateway", "Durban", "KwaZulu-Natal"),
    (4, "Menlyn Park", "Pretoria", "Gauteng"),
    (5, "Greenacres", "Gqeberha", "Eastern Cape"),
]

PRODUCTS = [
    (1, "Wireless Mouse", "Electronics", 120, 249),
    (2, "USB-C Charger", "Electronics", 150, 329),
    (3, "Bluetooth Speaker", "Electronics", 380, 799),
    (4, "Notebook A5", "Stationery", 15, 39),
    (5, "Gel Pen Pack", "Stationery", 20, 55),
    (6, "Desk Organiser", "Stationery", 70, 159),
    (7, "Running Shoes", "Clothing", 350, 899),
    (8, "Cotton T-Shirt", "Clothing", 60, 159),
    (9, "Rain Jacket", "Clothing", 280, 649),
    (10, "Water Bottle", "Home", 45, 119),
    (11, "Coffee Mug Set", "Home", 80, 199),
    (12, "LED Desk Lamp", "Home", 140, 349),
]

FIRST = [
    "Thandi", "Sipho", "Lerato", "Pieter", "Aisha", "Kagiso",
    "Naledi", "Johan", "Zanele", "Themba", "Fatima", "Bongani",
    "Lindiwe", "Ruan", "Nomsa", "Tebogo",
]
LAST = [
    "Mokoena", "Dlamini", "Nkosi", "van Wyk", "Patel", "Molefe",
    "Khumalo", "Botha", "Naidoo", "Mahlangu", "Jacobs", "Sithole",
    "Pillay", "Maseko", "Venter", "Zulu",
]


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
    PRAGMA foreign_keys = ON;
    CREATE TABLE stores (
        store_id INTEGER PRIMARY KEY,
        store_name TEXT NOT NULL,
        city TEXT NOT NULL,
        province TEXT NOT NULL
    );
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_cost REAL NOT NULL,
        unit_price REAL NOT NULL
    );
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        joined_date TEXT NOT NULL
    );
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
        store_id INTEGER NOT NULL REFERENCES stores(store_id),
        order_date TEXT NOT NULL
    );
    CREATE TABLE order_items (
        order_id INTEGER NOT NULL REFERENCES orders(order_id),
        product_id INTEGER NOT NULL REFERENCES products(product_id),
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        unit_price REAL NOT NULL,
        PRIMARY KEY (order_id, product_id)
    );
    CREATE INDEX idx_orders_customer ON orders(customer_id);
    CREATE INDEX idx_orders_date ON orders(order_date);
    CREATE INDEX idx_items_product ON order_items(product_id);
    """)


def load_data(conn: sqlite3.Connection) -> None:
    conn.executemany("INSERT INTO stores VALUES (?,?,?,?)", STORES)
    conn.executemany("INSERT INTO products VALUES (?,?,?,?,?)", PRODUCTS)

    customers = []
    for customer_id in range(1, 301):
        name = f"{random.choice(FIRST)} {random.choice(LAST)}"
        joined = date(2024, 1, 1) + timedelta(days=random.randint(0, 540))
        customers.append((customer_id, name, joined.isoformat()))
    conn.executemany("INSERT INTO customers VALUES (?,?,?)", customers)

    orders, items = [], []
    start = date(2025, 1, 1)
    end = date(2025, 12, 14)
    span = (end - start).days

    for order_id in range(1, 2001):
        order_day = start + timedelta(days=random.randint(0, span))
        if random.random() < 0.2:
            order_day = date(2025, 10, 1) + timedelta(days=random.randint(0, 73))

        customer = random.choice(customers)
        store = random.choice(STORES)
        orders.append((order_id, customer[0], store[0], order_day.isoformat()))

        for product in random.sample(PRODUCTS, random.randint(1, 4)):
            items.append((
                order_id,
                product[0],
                random.randint(1, 3),
                product[4],
            ))

    conn.executemany("INSERT INTO orders VALUES (?,?,?,?)", orders)
    conn.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)


def main() -> None:
    if DB_FILE.exists():
        DB_FILE.unlink()
    conn = sqlite3.connect(DB_FILE)
    create_schema(conn)
    load_data(conn)
    conn.commit()
    for table in ("stores", "products", "customers", "orders", "order_items"):
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(f"{table:12s} {count:>6} rows")
    conn.close()
    print(f"\nDatabase saved as {DB_FILE.name}")


if __name__ == "__main__":
    main()
