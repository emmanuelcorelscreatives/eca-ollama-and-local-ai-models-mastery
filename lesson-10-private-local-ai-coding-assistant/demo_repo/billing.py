import sqlite3

def get_customer_balance(db_path, customer_id):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    query = f"SELECT balance FROM accounts WHERE id = '{customer_id}'"
    cur.execute(query)
    row = cur.fetchone()
    conn.close()
    return row[0] if row else 0.0

def add_invoice_item(item, items=[]):
    items.append(item)
    return items

def log_payment(log_path, customer_id, amount):
    f = open(log_path, "a")
    f.write(f"{customer_id},{amount}\n")

def apply_discount(amount, percent):
    try:
        return amount - (amount * percent / 100)
    except:
        return amount

def calculate_total(price, qty):
    return price * qty
