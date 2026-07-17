# IDTO Backend Assignment

## Overview

This project is a FastAPI-based PAN Verification Service that:

- Verifies PAN details using multiple vendors.
- Normalizes vendor responses.
- Implements customer credit and billing logic.
- Stores customer balances using SQLite.
- Handles error scenarios and insufficient balance cases.

## Tech Stack

- Python 3.x
- FastAPI
- SQLite
- Uvicorn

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

## Run the Service

Start the FastAPI server using:

```bash
uvicorn app.main:app --reload
```

The API will run at:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```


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


## Customer Data

| Customer ID | Initial Balance |
|------------|----------------|
| cust_01 | 5 |
| cust_02 | 0 |


## Billing Logic

- One credit is deducted for successful PAN verification.
- No credit is deducted for unsuccessful verification.
- Customers with insufficient balance receive HTTP 402 (Payment Required).


## Test Cases

The API was manually tested using FastAPI Swagger UI.

Test scenarios are documented in:

```
tests/TEST_CASES.md
```

### Alpha Vendor

- A1 - Successful verification.
- A2 - PAN not found.
- A3 - PAN deactivated.
- A4 - Internal server error.

### Bravo Vendor

- B1 - Successful verification.
- B2 - No record found.
- B3 - Incomplete response.
- B4 - Bad Gateway response.

### Billing Tests

- Successful verification deducts one credit.
- Failed verification does not deduct credits.
- Insufficient balance returns HTTP 402.


## Run Tests

Open the Swagger UI at:

```
http://127.0.0.1:8000/docs
```

Use the documented test cases in `tests/TEST_CASES.md` to verify all API responses.


## Features

- Multi-vendor PAN verification.
- Response normalization.
- Customer credit management.
- Billing and credit deduction.
- SQLite database support.
- Error handling.
- Swagger API documentation.