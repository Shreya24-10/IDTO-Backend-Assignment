# API Test Cases

## Alpha Vendor

- A1 - Successful PAN verification.
- A2 - PAN not found.
- A3 - PAN deactivated.
- A4 - Internal server error.

## Bravo Vendor

- B1 - Successful PAN verification.
- B2 - No record found.
- B3 - Incomplete PAN details.
- B4 - Vendor service unavailable.

## Billing Tests

- Successful PAN verification deducts one customer credit.
- Failed PAN verification does not deduct any credit.
- Customer with insufficient balance receives HTTP 402 Payment Required.

## Customer Data

- cust_01 : Initial balance = 5 credits.
- cust_02 : Initial balance = 0 credits.

## API Endpoint

POST /verify-pan

Example Request:

{
    "customer_id": "cust_01",
    "vendor": "alpha",
    "scenario": "A1"
}