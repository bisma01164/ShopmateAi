import sqlite3
import os
from database import get_connection

# TOOL 1: READ ONLY - Search Products & Check Stock
def search_products(query=""):
    conn = get_connection()
    cur = conn.cursor()
    if query:
        cur.execute("SELECT * FROM products WHERE name LIKE ? OR category LIKE ?", (f"%{query}%", f"%{query}%"))
    else:
        cur.execute("SELECT * FROM products")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        return "No products found."
    result = "Products Found:\n"
    for r in rows:
        result += f"- ID: {r['id']}, Name: {r['name']}, Price: {r['price']} PKR, Stock: {r['stock']}\n"
    return result

# TOOL 2: READ ONLY - Check Order Status
def get_order_status(order_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    order = cur.fetchone()
    if not order:
        conn.close()
        return f"Order ID {order_id} not found."
    cur.execute("""
        SELECT p.name, oi.quantity, oi.price 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE oi.order_id = ?
    """, (order_id,))
    items = cur.fetchall()
    conn.close()
    result = f"Order ID: {order['id']}\nCustomer: {order['customer_name']}\nTotal: {order['total']} PKR\nStatus: {order['status']}\nItems:\n"
    for it in items:
        result += f"- {it['name']} x {it['quantity']} = {it['price']} PKR\n"
    return result

# TOOL 3: WRITE - Create Order (Only after confirmation)
def create_order(customer_name, product_id, quantity):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cur.fetchone()
    if not product:
        conn.close()
        return "Error: Product not found."
    if product["stock"] < quantity:
        conn.close()
        return f"Error: Not enough stock. Available stock is {product['stock']}, you asked for {quantity}."
    if quantity <= 0:
        conn.close()
        return "Error: Quantity must be greater than 0."

    total = product["price"] * quantity
    cur.execute("INSERT INTO orders (customer_name, total, status) VALUES (?, ?, 'Confirmed')", (customer_name, total))
    order_id = cur.lastrowid
    cur.execute("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)", (order_id, product_id, quantity, total))
    cur.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (quantity, product_id))
    conn.commit()
    conn.close()
    return f"Success! Order Created. Order ID: {order_id}, Customer: {customer_name}, Total: {total} PKR, Status: Confirmed."

# RAG TOOL: Search Knowledge Base
def search_knowledge(query):
    query = query.lower()
    results = []
    folder = "knowledge"
    for file in os.listdir(folder):
        path = os.path.join(folder, file)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            # Simple keyword match
            if any(word in content.lower() for word in query.split() if len(word) > 3):
                results.append(f"Source: {file}\n{content[:800]}")
    if not results:
        return "No relevant document found."
    return "\n\n---\n\n".join(results)