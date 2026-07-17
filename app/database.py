import sqlite3

DATABASE_NAME = "customers.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers(
        customer_id TEXT PRIMARY KEY,
        balance INTEGER
    )
    """)

    connection.commit()
    connection.close()


def seed_customers():
    connection = get_connection()
    cursor = connection.cursor()

    customers = [
        ("cust_01", 5),
        ("cust_02", 0)
    ]

    cursor.executemany("""
    INSERT OR IGNORE INTO customers(customer_id, balance)
    VALUES (?, ?)
    """, customers)

    connection.commit()
    connection.close()


def get_balance(customer_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    SELECT balance FROM customers
    WHERE customer_id = ?
    """, (customer_id,))

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return None


def deduct_credit(customer_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE customers
    SET balance = balance - 1
    WHERE customer_id = ?
    """, (customer_id,))

    connection.commit()
    connection.close()