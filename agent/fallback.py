"""Keyword-based fallback so core demo questions work with no internet or API key."""
import re

RULES = [
    (r"(?:top\s*)?(\d+)?\s*products?.*(?:revenue|sales|earn)",
     lambda n: f"""SELECT p.name AS product, ROUND(SUM(oi.quantity*oi.unit_price),2) AS revenue
FROM order_items oi JOIN products p ON p.product_id=oi.product_id
JOIN orders o ON o.order_id=oi.order_id WHERE o.status!='cancelled'
GROUP BY p.name ORDER BY revenue DESC LIMIT {n or 5}"""),
    (r"revenue.*(month|monthly)|monthly.*(revenue|sales)",
     lambda n: """SELECT strftime('%Y-%m', o.order_date) AS month,
ROUND(SUM(oi.quantity*oi.unit_price),2) AS revenue
FROM orders o JOIN order_items oi ON oi.order_id=o.order_id WHERE o.status!='cancelled'
GROUP BY month ORDER BY month"""),
    (r"revenue.*categor|categor.*(revenue|sales)",
     lambda n: """SELECT p.category, ROUND(SUM(oi.quantity*oi.unit_price),2) AS revenue
FROM order_items oi JOIN products p ON p.product_id=oi.product_id
JOIN orders o ON o.order_id=oi.order_id WHERE o.status!='cancelled'
GROUP BY p.category ORDER BY revenue DESC"""),
    (r"(how many|number of|count).*customer",
     lambda n: "SELECT COUNT(*) AS total_customers FROM customers"),
    (r"(how many|number of|count).*order",
     lambda n: "SELECT COUNT(*) AS total_orders FROM orders"),
    (r"customers?.*(per|by|each)\s*city|city.*customer",
     lambda n: "SELECT city, COUNT(*) AS customers FROM customers GROUP BY city ORDER BY customers DESC"),
    (r"total.*(revenue|sales)",
     lambda n: """SELECT ROUND(SUM(oi.quantity*oi.unit_price),2) AS total_revenue
FROM order_items oi JOIN orders o ON o.order_id=oi.order_id WHERE o.status!='cancelled'"""),
]


def fallback_sql(question):
    q = question.lower()
    for pattern, build in RULES:
        m = re.search(pattern, q)
        if m:
            n = m.group(1) if m.groups() and m.group(1) else None
            return build(n)
    return None
