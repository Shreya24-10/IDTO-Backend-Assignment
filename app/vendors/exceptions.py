class VendorTimeout(Exception):
    """Raised by a vendor client when the (simulated) call times out.

    A real HTTP client would raise this on a socket/read timeout; the mock
    clients raise it for a dedicated sentinel PAN so the timeout -> IDTO_408
    path is reachable through the public endpoint contract, exactly like
    every other scenario.
    """
