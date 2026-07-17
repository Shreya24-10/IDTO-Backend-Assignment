from fastapi import FastAPI, HTTPException

from app.schemas import PANVerificationRequest
from app.database import (
    get_balance,
    create_table,
    seed_customers
)
from app.billing import process_billing
from app.vendors.factory import get_vendor_response
from app.normalizer import normalize_response


create_table()
seed_customers()

app = FastAPI()


@app.post("/verify-pan")
def verify_pan(request: PANVerificationRequest):

    balance = get_balance(request.customer_id)

    if balance is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    raw_response = get_vendor_response(
        request.vendor,
        request.scenario
    )

    if raw_response is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid vendor or scenario."
        )

    normalized_response = normalize_response(
        request.vendor,
        raw_response
    )

    billing_response = process_billing(
        request.customer_id,
        normalized_response["success"]
    )

    if not billing_response["success"]:
        raise HTTPException(
            status_code=402,
            detail=billing_response["message"]
        )

    return normalized_response