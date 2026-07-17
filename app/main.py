from fastapi import FastAPI, HTTPException

from app.billing import charge_if_billable
from app.database import create_table, customer_exists, get_balance, seed_customers
from app.schemas import CanonicalResponse, PANVerificationRequest
from app.vendors.exceptions import VendorTimeout
from app.vendors.registry import VENDOR_REGISTRY

create_table()
seed_customers()

app = FastAPI(title="IDTO Vendor Normalization & Billing")


def _empty_result(pan: str) -> dict:
    return {"pan": pan, "name": None, "pan_status": None, "aadhaar_seeded": None}


@app.post("/v2/verify/pan", response_model=CanonicalResponse)
def verify_pan(request: PANVerificationRequest):
    if not customer_exists(request.customer_id):
        raise HTTPException(
            status_code=404,
            detail=f"Unknown customer_id '{request.customer_id}'.",
        )

    vendor = VENDOR_REGISTRY.get(request.vendor.lower())
    if vendor is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported vendor '{request.vendor}'. "
            f"Supported vendors: {sorted(VENDOR_REGISTRY)}.",
        )

    try:
        raw_response = vendor.call(request.pan)
    except VendorTimeout:
        # Not charged: a timeout is a failure on IDTO's side of the call,
        # not a billable vendor outcome.
        return CanonicalResponse(
            status="failure",
            message="Vendor request timed out.",
            idto_code="IDTO_408",
            billable=False,
            result=_empty_result(request.pan),
        )

    canonical = vendor.normalize(raw_response, request.pan)

    charged = charge_if_billable(request.customer_id, canonical["billable"])

    if not charged:
        return CanonicalResponse(
            status="failure",
            message="Insufficient balance to complete a billable verification.",
            idto_code="IDTO_402",
            billable=False,
            result=_empty_result(request.pan),
        )

    return CanonicalResponse(**canonical)


@app.get("/v2/balance/{customer_id}")
def read_balance(customer_id: str):
    balance = get_balance(customer_id)
    if balance is None:
        raise HTTPException(
            status_code=404, detail=f"Unknown customer_id '{customer_id}'."
        )
    return {"customer_id": customer_id, "balance": balance}
