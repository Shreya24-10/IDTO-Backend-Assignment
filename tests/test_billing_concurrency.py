"""
Proves the atomicity fix directly at the database layer: fire two
concurrent deductions at a customer with exactly 1 credit and assert that
exactly one succeeds and the balance never goes negative.

This talks to database.try_deduct_credit() directly (rather than through
HTTP) so the test isolates the thing that actually needs to be atomic --
if this passes, the endpoint built on top of it is safe too.
"""

import os
import threading

import pytest

from app import database

RACE_DB = "test_race_customers.db"


@pytest.fixture
def customer_with_one_credit():
    if os.path.exists(RACE_DB):
        os.remove(RACE_DB)

    original_db = database.DATABASE_NAME
    database.DATABASE_NAME = RACE_DB
    database.create_table()

    conn = database.get_connection()
    conn.execute(
        "INSERT INTO customers (customer_id, balance) VALUES ('cust_race', 1)"
    )
    conn.commit()
    conn.close()

    yield "cust_race"

    database.DATABASE_NAME = original_db
    if os.path.exists(RACE_DB):
        os.remove(RACE_DB)


def test_two_concurrent_charges_never_double_spend(customer_with_one_credit):
    customer_id = customer_with_one_credit
    results = []
    results_lock = threading.Lock()

    def charge():
        outcome = database.try_deduct_credit(customer_id)
        with results_lock:
            results.append(outcome)

    threads = [threading.Thread(target=charge) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Exactly one of the two concurrent charges should have won.
    assert sorted(results) == [False, True]

    # Balance should be 0, never -1 (over-charge) and never 1 (under-charge).
    assert database.get_balance(customer_id) == 0


def test_five_concurrent_charges_against_balance_of_one(customer_with_one_credit):
    """A slightly harsher version of the same test with more contention."""
    customer_id = customer_with_one_credit
    results = []
    results_lock = threading.Lock()

    def charge():
        outcome = database.try_deduct_credit(customer_id)
        with results_lock:
            results.append(outcome)

    threads = [threading.Thread(target=charge) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert results.count(True) == 1
    assert results.count(False) == 4
    assert database.get_balance(customer_id) == 0
