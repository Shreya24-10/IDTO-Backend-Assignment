# IDTO Backend Take-Home — Vendor Normalization & Billing

A FastAPI service that sits in front of two mock PAN-verification vendors
(ALPHA, BRAVO), normalizes their responses into one canonical schema, maps
outcomes to a shared IDTO error taxonomy, and applies charge-on-success
billing with atomic balance deduction.

## Tech stack

Python 3.12, FastAPI, SQLite (stdlib `sqlite3`), pytest + httpx for tests.

## Project structure

```
app/
├── main.py              # POST /v2/verify/pan, GET /v2/balance/{id}
├── billing.py            # charge-on-success decision
├── database.py           # persistence + atomic credit deduction
├── schemas.py             # request/response models (canonical schema)
└── vendors/
    ├── registry.py        # config-driven vendor seam
    ├── alpha.py            # ALPHA mock client + normalizer
    ├── bravo.py            # BRAVO mock client + normalizer
    └── exceptions.py       # VendorTimeout
tests/
├── conftest.py             # isolated test DB + balance reset fixture
├── test_api.py             # one test per scenario (A1-A4, B1-B4, timeout, billing, validation)
└── test_billing_concurrency.py  # proves atomic deduction under concurrent charges
```

## Install & run

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Service: `http://127.0.0.1:8000` · Docs: `http://127.0.0.1:8000/docs`

## Run tests

```bash
pytest -v
```

16 tests, all passing: every ALPHA/BRAVO scenario, the timeout path, both
billing branches, input validation, and two concurrency tests.

## API

```
POST /v2/verify/pan
{ "customer_id": "cust_01", "pan": "ABCDE1234F", "vendor": "alpha" | "bravo" }
```

```
GET /v2/balance/{customer_id}
```

### Testing the mock scenarios

There's no real vendor to call, so each vendor's mock client is keyed by a
fixed set of "sentinel" PAN values — this keeps every scenario reachable
through the real, documented request body instead of a hidden test-only
field. Any PAN not in the table below returns the valid (A1/B1) response.

| Sentinel PAN   | ALPHA scenario       | BRAVO scenario         |
|----------------|-----------------------|-------------------------|
| `ABCDE1234F`   | A1 — valid            | B1 — valid              |
| `NORECPAN01`   | A2 — no record        | B2 — no record          |
| `DEACTPAN01`   | A3 — deactivated      | *(falls back to valid)* |
| `PARTIALPAN`   | *(falls back to valid)* | B3 — partial/malformed |
| `ERRORPAN01`   | A4 — vendor 500       | B4 — non-JSON body      |
| `TIMEOUTPAN`   | simulated timeout → `IDTO_408` (both vendors) | |

## Canonical schema

Every vendor, every outcome, flattens into:

```json
{
  "status": "success" | "failure",
  "message": "human-readable",
  "idto_code": "IDTO_200",
  "billable": true,
  "result": { "pan": "...", "name": "...|null", "pan_status": "VALID|INVALID|NOT_FOUND|null", "aadhaar_seeded": true|false|null }
}
```

Both vendors implement `normalize(raw, pan) -> canonical_dict`, so a caller
of the endpoint never needs to know ALPHA nests data under `data` while
BRAVO nests it under `result`, or that BRAVO can return a raw HTML string
instead of JSON. Fields we can't fill (e.g. BRAVO never reports Aadhaar
seeding) are `null`, never omitted or guessed.

## The A3 decision

A3 is ALPHA returning `success: true` with `pan_status: INVALID` — the PAN
exists but is deactivated. This maps to `IDTO_202`, `status: success`
(per the given taxonomy), and **we chose `billable: true`**.

Reasoning: billing here represents the cost of a completed vendor lookup,
not a judgment on whether the customer liked the answer. ALPHA did its job
— it queried its records and returned a conclusive, actionable result
("this PAN is deactivated"). That's fundamentally different from A2/B2
(`IDTO_103`, not billable), where the vendor couldn't find anything to
answer with at all. Charging on A2/B2 would mean charging for a call that
produced zero information; charging on A3 means charging for a call that
produced real information, just not the outcome the customer hoped for.
We pass that vendor cost through in both success and A3 cases, and only
waive it when the vendor genuinely returned nothing (no record) or failed
on IDTO's/the vendor's own side (timeout, 500, malformed, non-JSON).

## Billing atomicity

The original design was a classic read-modify-write race:

```python
balance = get_balance(customer_id)   # read
if balance >= 1:
    deduct_credit(customer_id)       # separate write, no guard
```

Two concurrent requests for the same customer could both read
`balance == 1`, both pass the check, and both deduct — over-charging and
letting the balance go negative.

The fix is a single atomic SQL statement that does the check and the write
together, with no gap between them for a second request to land in:

```sql
UPDATE customers
SET balance = balance - 1
WHERE customer_id = ? AND balance >= 1
```

SQLite takes a write lock for the duration of this statement, so two
concurrent callers are serialized at the database level — only one can
ever "win" when `balance == 1`, and `cursor.rowcount` tells the caller
whether it did. No application-level locking is needed.

This is proven, not just asserted: `tests/test_billing_concurrency.py`
fires two (and separately, five) concurrent charges at a customer seeded
with exactly 1 credit and asserts exactly one charge succeeds and the
final balance is `0`, never negative.

## Config-driven vendor design

`app/vendors/registry.py` maps a vendor name to an object implementing
`call(pan)` and `normalize(raw, pan)`. `main.py` only ever talks to that
interface — it never branches on vendor name. Adding a third vendor means:

1. Create `app/vendors/charlie.py` with a `CharlieVendor` class.
2. Add one line to `VENDOR_REGISTRY`.

No changes to `main.py`, `billing.py`, or the other vendors' files.

## Design choices worth flagging

- **Endpoint always returns HTTP 200** for verification outcomes (including
  `IDTO_402`/insufficient balance and `IDTO_500`/vendor failure). The
  `idto_code` field inside the canonical body is the source of truth for
  the outcome — that's the point of normalizing everything into one shape.
  `404`/`400` are reserved for actual bad requests (unknown customer,
  unsupported vendor), which aren't verification outcomes at all.
- **In-memory-equivalent SQLite** was used over a docker-only Postgres to
  keep the take-home zero-setup; the swap-out path is confined entirely to
  `app/database.py` (same function signatures, different connection/driver).

## Not implemented (stretch goals)

Idempotency keys and structured request/response logging were left out to
stay inside the 3–4 hour timebox; happy to talk through how I'd add them.
