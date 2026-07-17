import sqlite3

DATABASE_NAME = "customers.db"


def get_connection():
    # timeout: let a writer wait for the lock instead of immediately raising
    # "database is locked" when two requests land on the same customer at
    # the same time.
    conn = sqlite3.connect(DATABASE_NAME, timeout=10)
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


def create_table():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            balance INTEGER NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def seed_customers():
    conn = get_connection()
    conn.executemany(
        "INSERT OR IGNORE INTO customers (customer_id, balance) VALUES (?, ?)",
        [("cust_01", 5), ("cust_02", 0)],
    )
    conn.commit()
    conn.close()


def customer_exists(customer_id: str) -> bool:
    return get_balance(customer_id) is not None


def get_balance(customer_id: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT balance FROM customers WHERE customer_id = ?", (customer_id,)
    ).fetchone()
    conn.close()
    return row[0] if row else None


def try_deduct_credit(customer_id: str) -> bool:
    """
    Atomically deduct exactly 1 credit iff the customer exists and has
    balance >= 1.

    The old implementation did a separate SELECT (read balance) followed by
    an unconditional UPDATE (write). Under two concurrent requests for the
    same customer, both could read balance=1, both pass the check, and both
    deduct -- an over-charge / double-spend.

    Here the check and the decrement happen inside a single UPDATE
    statement. SQLite takes a write lock for the duration of a write
    statement, so a second concurrent caller cannot interleave between the
    "read the balance" and "write the new balance" steps -- there is no gap
    for it to land in. Whichever request's UPDATE runs first sees the
    pre-decrement balance and wins; the second sees balance already at 0
    (if it was 1) and its WHERE clause matches zero rows.

    Returns True iff a row was actually decremented.
    """
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            UPDATE customers
            SET balance = balance - 1
            WHERE customer_id = ? AND balance >= 1
            """,
            (customer_id,),
        )
        conn.commit()
        return cursor.rowcount == 1
    finally:
        conn.close()
