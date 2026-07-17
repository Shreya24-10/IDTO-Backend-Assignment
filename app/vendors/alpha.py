def get_alpha_response(scenario):

    responses = {

        "A1": {
            "success": True,
            "data": {
                "pan": "ABCDE1234F",
                "full_name": "RAHUL KUMAR",
                "pan_status": "VALID",
                "aadhaar_seeding": "Y"
            },
            "txn_id": "A-1001"
        },

        "A2": {
            "success": False,
            "error_code": "NO_RECORD",
            "message": "PAN not found",
            "txn_id": "A-1002"
        },

        "A3": {
            "success": True,
            "data": {
                "pan": "ABCDE1234F",
                "pan_status": "INVALID"
            },
            "message": "PAN is deactivated",
            "txn_id": "A-1003"
        },

        "A4": {
            "success": False,
            "message": "Internal Server Error"
        }

    }

    return responses.get(scenario)