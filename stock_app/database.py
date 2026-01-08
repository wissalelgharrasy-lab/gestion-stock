import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "inventory.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    # Products Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            quantity INTEGER DEFAULT 0,
            min_quantity INTEGER DEFAULT 5
        )
    ''')
    
    # Transactions Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            type TEXT,  -- 'IN', 'OUT'
            quantity INTEGER,
            date TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_product(name, category, price, quantity, min_quantity):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO products (name, category, price, quantity, min_quantity) VALUES (?, ?, ?, ?, ?)",
              (name, category, price, quantity, min_quantity))
    conn.commit()
    conn.close()

def update_stock(product_id, quantity_change, transaction_type):
    """
    quantity_change: positive integer
    transaction_type: 'IN' or 'OUT'
    """
    conn = get_connection()
    c = conn.cursor()
    
    if transaction_type == 'OUT':
        change = -quantity_change
    else:
        change = quantity_change
        
    c.execute("UPDATE products SET quantity = quantity + ? WHERE id = ?", (change, product_id))
    
    c.execute("INSERT INTO transactions (product_id, type, quantity, date) VALUES (?, ?, ?, ?)",
              (product_id, transaction_type, quantity_change, datetime.now()))
    
    conn.commit()
    conn.close()

def get_products():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df

def get_transactions():
    conn = get_connection()
    query = """
    SELECT t.id, p.name, t.type, t.quantity, t.date 
    FROM transactions t 
    JOIN products p ON t.product_id = p.id
    ORDER BY t.date DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
