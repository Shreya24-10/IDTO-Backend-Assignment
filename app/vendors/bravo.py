"""
Mock client + normalizer for vendor BRAVO.

BRAVO signals success with an integer `statuscode` inside the body (HTTP
transport status is not reliable -- see B2) and nests its payload under
`result`. It can also return a non-JSON body outright (B4).

Same sentinel-PAN approach as ALPHA -- see app/vendors/alpha.py and README.
"""

from app.vendors.exceptions import VendorTimeout

BRAVO_RESPONSES = {
    # B1 - valid
    "ABCDE1234F": {
        "statuscode": 200,
        "result": {
            "pan_number": "ABCDE1234F",
            "name": "RAHUL KUMAR",
            "status": "Existing and Valid",
        },
        "requestId": "B-77",
    },
    # B2 - no record (HTTP is 200, but the body statuscode says otherwise)
    "NORECPAN01": {
        "statuscode": 101,
        "message": "No record found",
        "result": {},
    },
    # B3 - partial / malformed: name and status are missing
    "PARTIALPAN": {
        "statuscode": 200,
        "result": {"pan_number": "ABCDE1234F"},
    },
    # B4 - non-JSON body (the vendor returned an HTML error page)
    "ERRORPAN01": "<html><body>502 Bad Gateway</body></html>",
}


class BravoVendor:
    name = "bravo"

    def call(self, pan: str):
        if pan == "TIMEOUTPAN":
            raise VendorTimeout("bravo vendor timed out")
        return BRAVO_RESPONSES.get(pan, BRAVO_RESPONSES["ABCDE1234F"])

    def normalize(self, raw, requested_pan: str) -> dict:
        # B4: vendor returned a non-JSON body (e.g. an HTML error page).
        # A real HTTP client would fail response.json() here; our mock
        # returns the raw string directly to simulate that.
        if not isinstance(raw, dict):
            return {
                "status": "failure",
                "message": "Vendor returned a non-JSON response.",
                "idto_code": "IDTO_500",
                "billable": False,
                "result": {
                    "pan": requested_pan,
                    "name": None,
                    "pan_status": None,
                    "aadhaar_seeded": None,
                },
            }

        statuscode = raw.get("statuscode")
        result = raw.get("result") or {}

        if statuscode == 200:
            name = result.get("name")
            status_text = result.get("status")

            if name and status_text:
                pan_status = "VALID" if "valid" in status_text.lower() else "INVALID"
                return {
                    "status": "success",
                    "message": "PAN verification successful.",
                    "idto_code": "IDTO_200",
                    "billable": True,
                    "result": {
                        "pan": result.get("pan_number", requested_pan),
                        "name": name,
                        "pan_status": pan_status,
                        "aadhaar_seeded": None,  # Bravo never reports this
                    },
                }

            # B3: statuscode says OK, but the payload is missing fields we
            # need. HTTP-level "success" does not mean the data is usable --
            # treat it as a malformed vendor response, not a real result.
            return {
                "status": "failure",
                "message": "Vendor returned an incomplete payload.",
                "idto_code": "IDTO_500",
                "billable": False,
                "result": {
                    "pan": result.get("pan_number", requested_pan),
                    "name": None,
                    "pan_status": None,
                    "aadhaar_seeded": None,
                },
            }

        if statuscode == 101:
            return {
                "status": "failure",
                "message": raw.get("message", "No record found."),
                "idto_code": "IDTO_103",
                "billable": False,
                "result": {
                    "pan": requested_pan,
                    "name": None,
                    "pan_status": "NOT_FOUND",
                    "aadhaar_seeded": None,
                },
            }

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
