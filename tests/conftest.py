import os

import pytest

TEST_DB = "test_customers.db"


@pytest.fixture(scope="session")
def client():
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    # Point the app at a dedicated test database before it's imported, so
    # create_table()/seed_customers() (called at import time in app.main)
    # run against the test DB, not the real customers.db.
    from app import database

    database.DATABASE_NAME = TEST_DB

    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


@pytest.fixture(autouse=True)
def reset_balances(client):
    """Reset both seeded customers to their spec-defined starting balances
    before every test, so tests can run in any order without bleeding
    billing state into each other."""
    from app import database

    conn = database.get_connection()
    conn.execute("UPDATE customers SET balance = 5 WHERE customer_id = 'cust_01'")
    conn.execute("UPDATE customers SET balance = 0 WHERE customer_id = 'cust_02'")
    conn.commit()
    conn.close()
    yield
