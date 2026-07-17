def normalize_alpha(response):

    if response.get("success"):

        data = response.get("data", {})

        return {
            "success": True,
            "pan_number": data.get("pan"),
            "full_name": data.get("full_name"),
            "message": response.get(
                "message",
                "PAN verification successful"
            )
        }

    return {
        "success": False,
        "pan_number": None,
        "full_name": None,
        "message": response.get(
            "message",
            "PAN verification failed"
        )
    }


def normalize_bravo(response):

    if isinstance(response, str):
        return {
            "success": False,
            "pan_number": None,
            "full_name": None,
            "message": "Vendor service unavailable"
        }

    status_code = response.get("statuscode")

    if status_code == 200:

        result = response.get("result", {})

        if result.get("pan_number") and result.get("name"):

            return {
                "success": True,
                "pan_number": result.get("pan_number"),
                "full_name": result.get("name"),
                "message": "PAN verification successful"
            }

    return {
        "success": False,
        "pan_number": None,
        "full_name": None,
        "message": response.get(
            "message",
            "PAN verification failed"
        )
    }


def normalize_response(vendor_name, response):

    if vendor_name.lower() == "alpha":
        return normalize_alpha(response)

    if vendor_name.lower() == "bravo":
        return normalize_bravo(response)

    raise ValueError("Unsupported vendor")