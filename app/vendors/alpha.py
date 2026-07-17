"""
Mock client + normalizer for vendor ALPHA.

ALPHA signals success with a boolean `success` flag and nests its payload
under `data`. It is keyed by an integer-free txn_id and uses its own
vocabulary for PAN status.

The four scenarios from the spec (A1-A4) are wired to fixed "sentinel" PAN
values below. There is no real vendor to call, so a request's `pan` field
doubles as the selector for which canned response to return -- this keeps
every scenario reachable through the real public endpoint
(POST /v2/verify/pan) instead of through a hidden test-only parameter.
See README "Testing the mock scenarios" for the full sentinel table.
"""

from app.vendors.exceptions import VendorTimeout

ALPHA_RESPONSES = {
    # A1 - valid
    "ABCDE1234F": {
        "success": True,
        "data": {
            "pan": "ABCDE1234F",
            "full_name": "RAHUL KUMAR",
            "pan_status": "VALID",
            "aadhaar_seeding": "Y",
        },
        "txn_id": "A-1001",
    },
    # A2 - no record
    "NORECPAN01": {
        "success": False,
        "error_code": "NO_RECORD",
        "message": "PAN not found",
        "txn_id": "A-1002",
    },
    # A3 - success-with-error: success=true, but the PAN is deactivated
    "DEACTPAN01": {
        "success": True,
        "data": {"pan": "ABCDE1234F", "pan_status": "INVALID"},
        "message": "PAN is deactivated",
        "txn_id": "A-1003",
    },
    # A4 - vendor 500
    "ERRORPAN01": {
        "success": False,
        "message": "Internal Server Error",
    },
}


class AlphaVendor:
    name = "alpha"

    def call(self, pan: str) -> dict:
        if pan == "TIMEOUTPAN":
            raise VendorTimeout("alpha vendor timed out")
        # Unknown PANs fall back to the valid response so ad-hoc testing
        # with a real-looking PAN "just works"; use the sentinels above to
        # deliberately hit the other branches.
        return ALPHA_RESPONSES.get(pan, ALPHA_RESPONSES["ABCDE1234F"])

    def normalize(self, raw: dict, requested_pan: str) -> dict:
        success = raw.get("success", False)
        data = raw.get("data") or {}
        pan_status = data.get("pan_status")

        if success and pan_status == "VALID":
            return {
                "status": "success",
                "message": raw.get("message", "PAN verification successful."),
                "idto_code": "IDTO_200",
                "billable": True,
                "result": {
                    "pan": data.get("pan", requested_pan),
                    "name": data.get("full_name"),
                    "pan_status": "VALID",
                    "aadhaar_seeded": data.get("aadhaar_seeding") == "Y",
                },
            }

        if success and pan_status == "INVALID":
            # A3 - see README for the full justification of this call.
            # Short version: the vendor completed the lookup and returned a
            # definitive, conclusive answer (this PAN exists and is
            # deactivated) -- that consumed a real vendor credit just like a
            # valid check would, so we bill it the same way.
            return {
                "status": "success",
                "message": raw.get("message", "PAN found but deactivated."),
                "idto_code": "IDTO_202",
                "billable": True,
                "result": {
                    "pan": data.get("pan", requested_pan),
                    "name": data.get("full_name"),
                    "pan_status": "INVALID",
                    "aadhaar_seeded": None,
                },
            }

        if not success and raw.get("error_code") == "NO_RECORD":
            return {
                "status": "failure",
                "message": raw.get("message", "PAN not found."),
                "idto_code": "IDTO_103",
                "billable": False,
                "result": {
                    "pan": requested_pan,
                    "name": None,
                    "pan_status": "NOT_FOUND",
                    "aadhaar_seeded": None,
                },
            }

        # A4 and anything else unrecognized: vendor/internal error.
        return {
            "status": "failure",
            "message": raw.get("message", "Vendor error."),
            "idto_code": "IDTO_500",
            "billable": False,
            "result": {
                "pan": requested_pan,
                "name": None,
                "pan_status": None,
                "aadhaar_seeded": None,
            },
        }
