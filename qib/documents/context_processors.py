from typing import Dict
from django.http import HttpRequest


def nav_permissions(request: HttpRequest) -> Dict[str, dict]:
    user = getattr(request, "user", None)
    can_invoices = can_receipts = can_payments = can_deliveries = False
    if user and user.is_authenticated:
        # Admins see all sections
        if user.is_superuser:
            can_invoices = can_receipts = can_payments = can_deliveries = True
        else:
            profile = getattr(user, "employee_profile", None)
            if profile:
                can_invoices = bool(profile.can_create_invoices)
                can_receipts = bool(profile.can_create_receipts)
                can_payments = bool(profile.can_create_payment_vouchers)
                can_deliveries = bool(profile.can_create_delivery_notes)
            else:
                # Staff without profile: hide all by default
                can_invoices = can_receipts = can_payments = can_deliveries = False
    return {
        "nav": {
            "invoices": can_invoices,
            "receipts": can_receipts,
            "payments": can_payments,
            "deliveries": can_deliveries,
        }
    }


