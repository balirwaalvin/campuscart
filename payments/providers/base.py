"""The interface every mobile money provider implements."""

from dataclasses import dataclass


@dataclass
class ProviderResult:
    """What a provider said about a request.

    ``status`` is "PENDING" (the customer must approve on their phone),
    "SUCCESSFUL" or "FAILED".
    """

    status: str
    provider_reference: str = ""
    failure_reason: str = ""


class PaymentProvider:
    name = "base"
    # True when the customer approves the payment on a CampusCart page instead of a real phone.
    approves_on_site = False

    def request_payment(self, payment):
        """Ask the buyer's phone to approve a payment into escrow (a "collection")."""
        raise NotImplementedError

    def send_money(self, payment):
        """Send money from escrow to a phone (a payout or a refund)."""
        raise NotImplementedError
