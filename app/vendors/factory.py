from app.vendors.alpha import get_alpha_response
from app.vendors.bravo import get_bravo_response


def get_vendor_response(vendor, scenario):

    if vendor.lower() == "alpha":
        return get_alpha_response(scenario)

    if vendor.lower() == "bravo":
        return get_bravo_response(scenario)

    return None