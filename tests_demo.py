"""Quick self-test (no API key needed): python tests_demo.py"""
import os
from agent.db_setup import create_database
from agent.validator import validate_sql
from agent.core import DataAnalystAgent

create_database("sales.db")
tables = ["customers", "products", "orders", "order_items"]

bad = ["DROP TABLE orders", "SELECT * FROM orders; DELETE FROM orders",
       "UPDATE orders SET status='x'", "PRAGMA table_info(orders)",
       "SELECT * FROM secrets", "INSERT INTO customers VALUES (1,'a','b','c')"]
good = ["SELECT * FROM orders", "WITH t AS (SELECT * FROM orders) SELECT * FROM t",
        "SELECT name FROM customers WHERE name = 'DROP ME';"]
for s in bad:
    assert not validate_sql(s, tables)[0], s
for s in good:
    assert validate_sql(s, tables)[0], s
print("validator: OK")

class FlakyLLM:
    """Fails twice (bad table, bad column) then succeeds - tests the retry loop."""
    n = 0
    def generate_sql(self, q, schema, today, history=None):
        self.n += 1
        return ["SELECT * FROM sales", "SELECT nope FROM orders",
                "SELECT status, COUNT(*) AS orders FROM orders GROUP BY status"][self.n - 1]
    def summarize(self, q, sql, df): return "stub summary"

a = DataAnalystAgent("sales.db", llm=FlakyLLM())
r = a.ask("orders by status")
assert r["ok"] and r["attempts"] == 3 and r["chart"], r
print("retry loop: OK (succeeded on attempt 3)")

a = DataAnalystAgent("sales.db", use_llm=False)
for q, shape in [("Which 5 products earned the most revenue?", "category_number"),
                 ("show monthly revenue", "date_number"),
                 ("What is the total revenue?", "single"),
                 ("how many customers?", "single")]:
    r = a.ask(q)
    assert r["ok"] and r["shape"] == shape, (q, r)
    print(f"fallback '{q}' -> {shape} OK")
assert not a.ask("what is the weather")["ok"]
print("ALL TESTS PASSED")
