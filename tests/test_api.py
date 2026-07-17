"""
One test per branch: every ALPHA scenario (A1-A4), every BRAVO scenario
(B1-B4), the vendor-timeout path, the A3 billable decision, insufficient
balance, and basic input validation. See README for the sentinel-PAN table
these tests rely on.
"""


def verify(client, customer_id="cust_01", pan="ABCDE1234F", vendor="alpha"):
    return client.post(
        "/v2/verify/pan",
        json={"customer_id": customer_id, "pan": pan, "vendor": vendor},
    )


# ---------------------------------------------------------------- ALPHA ---

def test_alpha_valid_success(client):
    body = verify(client, pan="ABCDE1234F", vendor="alpha").json()
    assert body["status"] == "success"
    assert body["idto_code"] == "IDTO_200"
    assert body["billable"] is True
    assert body["result"]["pan_status"] == "VALID"
    assert body["result"]["name"] == "RAHUL KUMAR"
    assert body["result"]["aadhaar_seeded"] is True


def test_alpha_no_record(client):
    body = verify(client, pan="NORECPAN01", vendor="alpha").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_103"
    assert body["billable"] is False
    assert body["result"]["pan_status"] == "NOT_FOUND"


def test_alpha_deactivated_a3_is_billable(client):
    """A3: success=true but the PAN is deactivated. Our decision: bill it,
    because the vendor returned a conclusive answer (see README)."""
    body = verify(client, pan="DEACTPAN01", vendor="alpha").json()
    assert body["status"] == "success"
    assert body["idto_code"] == "IDTO_202"
    assert body["billable"] is True
    assert body["result"]["pan_status"] == "INVALID"


def test_alpha_vendor_500(client):
    body = verify(client, pan="ERRORPAN01", vendor="alpha").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_500"
    assert body["billable"] is False


# ---------------------------------------------------------------- BRAVO ---

def test_bravo_valid_success(client):
    body = verify(client, pan="ABCDE1234F", vendor="bravo").json()
    assert body["status"] == "success"
    assert body["idto_code"] == "IDTO_200"
    assert body["billable"] is True
    assert body["result"]["pan_status"] == "VALID"
    assert body["result"]["name"] == "RAHUL KUMAR"


def test_bravo_no_record(client):
    body = verify(client, pan="NORECPAN01", vendor="bravo").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_103"
    assert body["billable"] is False


def test_bravo_partial_payload_is_malformed(client):
    """B3: statuscode 200 but name/status missing -> treated as malformed,
    not as a usable result."""
    body = verify(client, pan="PARTIALPAN", vendor="bravo").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_500"
    assert body["billable"] is False


def test_bravo_non_json_body(client):
    """B4: vendor returns a raw HTML string instead of JSON. Must not 500
    the service."""
    body = verify(client, pan="ERRORPAN01", vendor="bravo").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_500"
    assert body["billable"] is False


# -------------------------------------------------------------- TIMEOUT ---

def test_vendor_timeout(client):
    body = verify(client, pan="TIMEOUTPAN", vendor="alpha").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_408"
    assert body["billable"] is False


# --------------------------------------------------------------- BILLING --

def test_insufficient_balance_returns_402(client):
    body = verify(client, customer_id="cust_02", pan="ABCDE1234F", vendor="alpha").json()
    assert body["status"] == "failure"
    assert body["idto_code"] == "IDTO_402"
    assert body["billable"] is False


def test_billable_success_deducts_exactly_one_credit(client):
    before = client.get("/v2/balance/cust_01").json()["balance"]
    verify(client, pan="ABCDE1234F", vendor="alpha")
    after = client.get("/v2/balance/cust_01").json()["balance"]
    assert after == before - 1


def test_non_billable_outcome_does_not_deduct(client):
    before = client.get("/v2/balance/cust_01").json()["balance"]
    verify(client, pan="NORECPAN01", vendor="alpha")
    after = client.get("/v2/balance/cust_01").json()["balance"]
    assert after == before


# ---------------------------------------------------------- VALIDATION ---

def test_unknown_customer_returns_404(client):
    resp = verify(client, customer_id="ghost")
    assert resp.status_code == 404


def test_unsupported_vendor_returns_400(client):
    resp = verify(client, vendor="charlie")
    assert resp.status_code == 400
