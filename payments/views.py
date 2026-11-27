"""Checkout, payment status, the simulated phone, and the provider callback."""

import hashlib
import hmac
import json
import logging

from django.conf import settings
from django.contrib import messages
from django.http import Http404, HttpResponseBadRequest, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from accounts.mixins import VerifiedRequiredMixin
from accounts.validators import local_phone
from orders.models import Order

from . import services
from .forms import CheckoutForm, SimulatedApprovalForm
from .models import Payment
from .providers import get_provider

logger = logging.getLogger(__name__)


class CheckoutView(VerifiedRequiredMixin, View):
    """The buyer chooses MTN or Airtel and the number to pay from."""

    template_name = "payments/checkout.html"

    def get_order(self, request, reference):
        order = get_object_or_404(Order.objects.select_related("seller", "safe_zone", "listing__category"),
                                  reference=reference, buyer=request.user)
        return order

    def get(self, request, reference):
        order = self.get_order(request, reference)
        if order.status != Order.Status.PLACED:
            messages.info(request, "This order has already been paid or closed.")
            return redirect(order)
        pending = order.payments.filter(kind=Payment.Kind.COLLECTION, status=Payment.Status.PENDING).first()
        if pending:
            return redirect("payments:status", reference=pending.reference)
        form = CheckoutForm(initial={"network": request.user.network or "MTN", "phone": local_phone(request.user.phone)})
        return render(request, self.template_name, {"order": order, "form": form})

    def post(self, request, reference):
        order = self.get_order(request, reference)
        form = CheckoutForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {"order": order, "form": form})
        try:
            payment = services.start_collection(order, form.cleaned_data["network"], form.cleaned_data["phone"])
        except services.PaymentError as exc:
            messages.error(request, str(exc))
            return redirect(order)
        return redirect("payments:status", reference=payment.reference)


def payment_for_user(request, reference):
    payment = get_object_or_404(Payment.objects.select_related("order", "order__seller"), reference=reference)
    if payment.order.buyer_id != request.user.pk and not request.user.is_staff:
        raise Http404
    return payment


class PaymentStatusView(VerifiedRequiredMixin, View):
    """Waiting for approval, success or failure. Shows the simulated phone in the prototype."""

    def get(self, request, reference):
        payment = payment_for_user(request, reference)
        if payment.status == Payment.Status.SUCCESSFUL and payment.kind == Payment.Kind.COLLECTION:
            messages.success(request, f"Payment received. UGX {payment.order.amount:,} is now held in escrow.")
            return redirect(payment.order)
        simulated = payment.provider == "simulated" and payment.is_pending
        return render(request, "payments/status.html", {
            "payment": payment, "order": payment.order, "simulated": simulated, "form": SimulatedApprovalForm(),
        })


class SimulatedApprovalView(VerifiedRequiredMixin, View):
    """Stands in for the buyer's phone: enter a PIN to approve, or decline."""

    def post(self, request, reference):
        payment = payment_for_user(request, reference)
        if payment.provider != "simulated" or payment.order.buyer_id != request.user.pk:
            raise Http404
        form = SimulatedApprovalForm(request.POST)
        if not form.is_valid() or not payment.is_pending:
            return redirect("payments:status", reference=payment.reference)
        if form.cleaned_data["decision"] == "decline":
            services.apply_result(payment, Payment.Status.FAILED, "You declined the payment on your phone.")
        else:
            result = get_provider("simulated").approve(payment, form.cleaned_data["pin"] or "")
            if result.status == Payment.Status.PENDING:
                messages.error(request, result.failure_reason)
            else:
                services.apply_result(payment, result.status, result.failure_reason)
        return redirect("payments:status", reference=payment.reference)


def sign(body):
    secret = (settings.PAYMENT_CALLBACK_SECRET or settings.SECRET_KEY).encode()
    return hmac.new(secret, body, hashlib.sha256).hexdigest()


@csrf_exempt
def provider_callback(request, provider):
    """Where a mobile money provider reports the final result of a payment.

    Body: {"reference": "<our payment UUID>", "status": "SUCCESSFUL" | "FAILED", "reason": "..."}
    signed with HMAC-SHA256 in the X-CampusCart-Signature header.
    """
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    if not hmac.compare_digest(sign(request.body), request.headers.get("X-CampusCart-Signature", "")):
        logger.warning("Rejected a payment callback with a bad signature")
        return HttpResponseForbidden("Bad signature")
    try:
        data = json.loads(request.body)
        payment = Payment.objects.get(reference=data["reference"], provider=provider)
        status = data["status"]
    except (ValueError, KeyError, Payment.DoesNotExist):
        return HttpResponseBadRequest("Unknown payment")
    if status not in (Payment.Status.SUCCESSFUL, Payment.Status.FAILED):
        return HttpResponseBadRequest("Unknown status")
    payment = services.apply_result(payment, status, data.get("reason", ""))
    return JsonResponse({"reference": str(payment.reference), "status": payment.status})
