from app.database import try_deduct_credit


def charge_if_billable(customer_id: str, billable: bool) -> bool:
    """
    Charge-on-success billing.

    Returns True if the outcome is settled and the caller should return the
    normal canonical response (nothing was owed, or the charge succeeded).

    Returns False only when billable=True and the customer had insufficient
    balance -- the caller should respond with IDTO_402 and charge nothing.
    Non-billable outcomes (IDTO_103 / 408 / 500) never touch the balance.
    """
    if not billable:
        return True
    return try_deduct_credit(customer_id)
