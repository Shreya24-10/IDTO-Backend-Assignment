"""
Config-driven vendor seam.

Every vendor implements two methods:
    call(pan)              -> raw vendor response (dict or str)
    normalize(raw, pan)    -> canonical response dict

To add a third vendor:
    1. Create app/vendors/charlie.py with a CharlieVendor class implementing
       call() and normalize().
    2. Add one line to VENDOR_REGISTRY below.
No changes to app/main.py, app/billing.py, or any other vendor are needed.
"""

from app.vendors.alpha import AlphaVendor
from app.vendors.bravo import BravoVendor

VENDOR_REGISTRY = {
    "alpha": AlphaVendor(),
    "bravo": BravoVendor(),
}
