"""Creates the sample SQLite database (sales.db)."""
import random
import sqlite3
from datetime import date, timedelta

CATEGORIES = {
    "Electronics": [("Wireless Mouse", 25), ("Mechanical Keyboard", 70), ("USB-C Hub", 35),
                    ("Headphones", 90), ("Webcam", 55)],
    "Stationery": [("Notebook", 4), ("Gel Pens (10 pack)", 6), ("Desk Organizer", 15),
                   ("Highlighters", 5)],
    "Furniture": [("Office Chair", 150), ("Standing Desk", 320), ("Bookshelf", 110)],
    "Accessories": [("Laptop Bag", 45), ("Phone Stand", 12), ("Water Bottle", 10)],
}
CITIES = ["Lahore", "Karachi", "Islamabad", "Gujrat", "Faisalabad", "Multan"]
FIRST = ["Ali", "Sara", "Hamza", "Ayesha", "Usman", "Fatima", "Bilal", "Zainab", "Hassan",
         "Maryam", "Omar", "Hira", "Talha", "Noor", "Imran", "Sana", "Daniyal", "Iqra"]
LAST = ["Khan", "Ahmed", "Malik", "Butt", "Sheikh", "Raza", "Chaudhry", "Iqbal"]

SCHEMA = """
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    signup_date TEXT NOT NULL
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price REAL NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);
"""


def create_database(path="sales.db", seed=42):
    """Build a fresh database. Dates are relative to today so 'last month' has data."""
    rng = random.Random(seed)
    today = date.today()
    conn = sqlite3.connect(path)
    conn.executescript("DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;"
                       "DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS customers;")
    conn.executescript(SCHEMA)

    for i in range(1, 41):
        signup = today - timedelta(days=rng.randint(200, 700))
        conn.execute("INSERT INTO customers VALUES (?,?,?,?)",
                     (i, f"{rng.choice(FIRST)} {rng.choice(LAST)}", rng.choice(CITIES),
                      signup.isoformat()))

    pid, prices = 1, {}
    for cat, items in CATEGORIES.items():
        for name, price in items:
            conn.execute("INSERT INTO products VALUES (?,?,?,?)", (pid, name, cat, price))
            prices[pid] = price
            pid += 1

    item_id = 1
    for oid in range(1, 401):
        order_date = today - timedelta(days=rng.randint(0, 180))
        status = rng.choices(["completed", "cancelled", "pending"], [85, 8, 7])[0]
        conn.execute("INSERT INTO orders VALUES (?,?,?,?)",
                     (oid, rng.randint(1, 40), order_date.isoformat(), status))
        for p in rng.sample(list(prices), rng.randint(1, 4)):
            conn.execute("INSERT INTO order_items VALUES (?,?,?,?,?)",
                         (item_id, oid, p, rng.randint(1, 5), prices[p]))
            item_id += 1
    conn.commit()
    conn.close()
    return path


if __name__ == "__main__":
    print("Created", create_database())
