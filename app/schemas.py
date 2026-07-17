from pydantic import BaseModel


class PANVerificationRequest(BaseModel):
    customer_id: str
    vendor: str
    scenario: str


class CanonicalResponse(BaseModel):
    success: bool
    pan_number: str | None = None
    full_name: str | None = None
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    message: str