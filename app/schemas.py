from typing import Literal, Optional

from pydantic import BaseModel


class PANVerificationRequest(BaseModel):
    customer_id: str
    pan: str
    vendor: str


class VerificationResult(BaseModel):
    pan: str
    name: Optional[str] = None
    pan_status: Optional[Literal["VALID", "INVALID", "NOT_FOUND"]] = None
    aadhaar_seeded: Optional[bool] = None


class CanonicalResponse(BaseModel):
    status: Literal["success", "failure"]
    message: str
    idto_code: str
    billable: bool
    result: VerificationResult
