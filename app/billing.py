from app.database import get_balance, deduct_credit


def process_billing(customer_id, billable):

    if not billable:
        return {
            "success": True,
            "message": "No billing required."
        }

    balance = get_balance(customer_id)

    if balance is None or balance < 1:
        return {
            "success": False,
            "idto_code": "IDTO_402",
            "message": "Insufficient balance."
        }

    deduct_credit(customer_id)

    return {
        "success": True,
        "message": "Billing successful."
    }