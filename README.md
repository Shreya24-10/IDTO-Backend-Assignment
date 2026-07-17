# IDTO Backend Assignment

## Overview

This project is a FastAPI-based PAN Verification Service that:

- Verifies PAN details using multiple vendors.
- Normalizes vendor responses.
- Implements customer credit and billing logic.
- Stores customer balances using SQLite.
- Handles error scenarios and insufficient balance cases.

---

## Tech Stack

- Python 3.x
- FastAPI
- SQLite
- Uvicorn

---

## Project Structure

```
IDTO_Backend_Assignment/

├── app/
│   ├── billing.py
│   ├── database.py
│   ├── main.py
│   ├── normalizer.py
│   ├── schemas.py
│   └── vendors/
│
├── tests/
│   └── TEST_CASES.md
│
├── customers.db
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Shreya24-10/IDTO-Backend-Assignment.git
```

2. Move into the project directory:

```bash
cd IDTO-Backend-Assignment
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment (Windows):

```bash
venv\Scripts\activate
```

5. Install all required dependencies:

```bash
pip install -r requirements.txt
```

---

## Run the Service

Start the FastAPI server using:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

## API Endpoint

### POST /verify-pan

Sample Request:

```json
{
    "customer_id": "cust_01",
    "vendor": "alpha",
    "scenario": "A1"
}
```

---

## Customer Data

| Customer ID | Initial Balance |
|-------------|----------------|
| cust_01 | 5 |
| cust_02 | 0 |

---

## Billing Logic

- One credit is deducted for successful PAN verification.
- No credit is deducted for unsuccessful verification.
- Customers with insufficient balance receive HTTP 402 (Payment Required).

---

## Test Cases

The API was tested using FastAPI Swagger UI by executing all vendor and billing scenarios.

Test scenarios are documented in:

```
tests/TEST_CASES.md
```

### Alpha Vendor

- A1 - Successful PAN verification.
- A2 - PAN not found.
- A3 - PAN deactivated.
- A4 - Internal server error.

### Bravo Vendor

- B1 - Successful PAN verification.
- B2 - No record found.
- B3 - Incomplete response.
- B4 - Bad Gateway response.

### Billing Tests

- Successful verification deducts one customer credit.
- Failed verification does not deduct any credit.
- Insufficient balance returns HTTP 402 (Payment Required).

---

## Run Tests

1. Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

2. Open Swagger UI:

```
http://127.0.0.1:8000/docs
```

3. Execute the test scenarios documented in:

```
tests/TEST_CASES.md
```

4. Verify the API responses for:

- Alpha Vendor (A1 - A4)
- Bravo Vendor (B1 - B4)
- Billing Logic
- Customer Credit Deduction
- Insufficient Balance Handling

---

## Features

- Multi-vendor PAN verification.
- Vendor response normalization.
- Customer credit management.
- Billing and credit deduction.
- SQLite database support.
- Error handling.
- Swagger API documentation.
