"""A pretend MTN MoMo / Airtel Money service for the prototype. No real money moves.

- Collections stay PENDING until the buyer approves or declines on the
  simulated phone screen in CampusCart.
- Numbers ending in 999 always fail, to demonstrate a declined payment
  (for example, not enough money on the wallet).
- Payouts and refunds succeed at once, except to numbers ending in 999.
"""

import uuid

from .base import PaymentProvider, ProviderResult

FAILING_SUFFIX = "999"


class SimulatedProvider(PaymentProvider):
    name = "simulated"
    approves_on_site = True

    def request_payment(self, payment):
        return ProviderResult("PENDING", provider_reference=f"SIM-{uuid.uuid4().hex[:12].upper()}")

    def send_money(self, payment):
        reference = f"SIM-{uuid.uuid4().hex[:12].upper()}"
        if payment.phone.endswith(FAILING_SUFFIX):
            return ProviderResult("FAILED", reference, "The receiving wallet could not be credited.")
        return ProviderResult("SUCCESSFUL", reference)

    def approve(self, payment, pin):
        """The buyer entered a PIN on the simulated phone."""
        if payment.phone.endswith(FAILING_SUFFIX):
            return ProviderResult("FAILED", payment.provider_reference, "Not enough money on the wallet.")
        if not (pin.isdigit() and 4 <= len(pin) <= 5):
            return ProviderResult("PENDING", payment.provider_reference, "Enter a 4 or 5 digit PIN.")
        return ProviderResult("SUCCESSFUL", payment.provider_reference)
