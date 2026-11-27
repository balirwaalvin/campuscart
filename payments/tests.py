"""Tests for checkout, the simulated provider, callbacks and the escrow ledger."""

import json

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from catalog.models import Category, Listing
from orders import workflow
from orders.models import Order, SafeZone
from orders.services import place_order

from . import services
from .models import Payment
from .views import sign

PASSWORD = "Campus-pass-2026"
H = {"HTTP_HOST": "localhost"}
S = Order.Status
P = Payment.Status


class PaymentTestCase(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(email="seller@ucu.ac.ug", password=PASSWORD, email_verified=True,
                                               is_vendor=True, shop_name="Books", phone="0750000001")
        self.buyer = User.objects.create_user(email="buyer@ucu.ac.ug", password=PASSWORD, email_verified=True,
                                              phone="0770000002")
        self.listing = Listing.objects.create(
            seller=self.seller, category=Category.objects.get(slug="textbooks"), title="Calculus",
            description="Stewart", price=40000, quantity=2,
        )
        self.order = place_order(self.buyer, self.listing, 1, SafeZone.objects.first())

    def pay(self, phone="256770000002", network="MTN"):
        payment = services.start_collection(self.order, network, phone)
        return services.apply_result(payment, P.SUCCESSFUL)

    def refresh(self):
        self.order.refresh_from_db()
        return self.order


class CollectionTests(PaymentTestCase):
    def test_collection_starts_pending(self):
        payment = services.start_collection(self.order, "MTN", "256770000002")
        self.assertEqual(payment.status, P.PENDING)
        self.assertEqual(payment.amount, 40000)
        self.assertTrue(payment.provider_reference.startswith("SIM-"))
        self.assertEqual(self.refresh().status, S.PLACED)

    def test_success_moves_order_to_paid(self):
        self.pay()
        self.assertEqual(self.refresh().status, S.PAID)
        self.assertTrue(self.order.money_in_escrow)

    def test_failure_leaves_order_unpaid_and_allows_retry(self):
        payment = services.start_collection(self.order, "MTN", "256770000002")
        services.apply_result(payment, P.FAILED, "Declined")
        self.assertEqual(self.refresh().status, S.PLACED)
        self.pay()
        self.assertEqual(self.refresh().status, S.PAID)

    def test_only_one_pending_collection(self):
        services.start_collection(self.order, "MTN", "256770000002")
        with self.assertRaises(services.PaymentError):
            services.start_collection(self.order, "MTN", "256770000002")

    def test_duplicate_result_is_ignored(self):
        payment = self.pay()
        services.apply_result(payment, P.FAILED, "late failure")
        payment.refresh_from_db()
        self.assertEqual(payment.status, P.SUCCESSFUL)
        self.assertEqual(self.order.events.filter(to_status=S.PAID).count(), 1)

    def test_cannot_pay_closed_order(self):
        workflow.move(self.order, S.CANCELLED, user=self.buyer, reason="Changed my mind")
        with self.assertRaises(services.PaymentError):
            services.start_collection(self.order, "MTN", "256770000002")

    def test_payment_arriving_after_cancel_is_refunded(self):
        payment = services.start_collection(self.order, "MTN", "256770000002")
        workflow.move(self.order, S.CANCELLED, user=self.buyer, reason="Changed my mind")
        services.apply_result(payment, P.SUCCESSFUL)
        refund = self.order.payments.get(kind=Payment.Kind.REFUND)
        self.assertEqual(refund.status, P.SUCCESSFUL)
        self.assertEqual(refund.phone, "256770000002")
        self.assertEqual(self.refresh().status, S.CANCELLED)

    def test_database_allows_only_one_successful_collection(self):
        self.pay()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(order=self.order, kind=Payment.Kind.COLLECTION, network="MTN",
                                   phone="256770000002", amount=1, provider="simulated", status=P.SUCCESSFUL)


class EscrowReleaseTests(PaymentTestCase):
    def approve(self):
        self.pay()
        workflow.move(self.order, S.READY, user=self.seller)
        workflow.move(self.order, S.APPROVED, user=self.buyer)

    def test_payout_completes_order(self):
        self.approve()
        payout = services.pay_seller(self.order)
        self.assertEqual(payout.status, P.SUCCESSFUL)
        self.assertEqual(payout.phone, "256750000001")
        self.assertEqual(payout.network, "AIRTEL")
        self.assertEqual(self.refresh().status, S.COMPLETED)

    def test_cannot_pay_out_twice(self):
        self.approve()
        services.pay_seller(self.order)
        with self.assertRaises(services.PaymentError):
            services.send_refund(self.order, payment_only=True)

    def test_payout_needs_approval(self):
        self.pay()
        with self.assertRaises(services.PaymentError):
            services.pay_seller(self.order)

    def test_failed_payout_keeps_order_approved(self):
        self.seller.phone = "0750000999"
        self.seller.save()
        self.approve()
        payout = services.pay_seller(self.order)
        self.assertEqual(payout.status, P.FAILED)
        self.assertEqual(self.refresh().status, S.APPROVED)
        # It can be retried once the number is fixed.
        self.seller.phone = "0750000001"
        self.seller.save()
        self.order.seller.refresh_from_db()
        self.assertEqual(services.pay_seller(self.order).status, P.SUCCESSFUL)

    def test_refund_goes_to_paying_number(self):
        self.pay(phone="256780000003")
        workflow.move(self.order, S.REFUNDED, user=self.seller, reason="Sold elsewhere, sorry")
        refund = services.send_refund(self.order)
        self.assertEqual(refund.phone, "256780000003")
        self.assertEqual(refund.status, P.SUCCESSFUL)

    def test_cannot_refund_unpaid_order(self):
        with self.assertRaises(services.PaymentError):
            services.send_refund(self.order, payment_only=True)


class CheckoutPageTests(PaymentTestCase):
    def test_checkout_page_prefills_buyer_number(self):
        self.client.force_login(self.buyer)
        response = self.client.get(reverse("payments:checkout", args=[self.order.reference]), **H)
        self.assertContains(response, "0770 000002")
        self.assertContains(response, "UGX 40,000")

    def test_network_must_match_number(self):
        self.client.force_login(self.buyer)
        response = self.client.post(reverse("payments:checkout", args=[self.order.reference]),
                                    {"network": "AIRTEL", "phone": "0772000002"}, **H)
        self.assertContains(response, "MTN Mobile Money number")
        self.assertFalse(Payment.objects.exists())

    def test_full_simulated_checkout(self):
        self.client.force_login(self.buyer)
        response = self.client.post(reverse("payments:checkout", args=[self.order.reference]),
                                    {"network": "MTN", "phone": "0772000002"}, **H)
        payment = Payment.objects.get()
        self.assertRedirects(response, reverse("payments:status", args=[payment.reference]))
        self.assertContains(self.client.get(response.url, **H), "Simulated phone")
        self.client.post(reverse("payments:simulate", args=[payment.reference]),
                         {"decision": "approve", "pin": "12345"}, **H)
        self.assertEqual(self.refresh().status, S.PAID)

    def test_bad_pin_keeps_payment_pending(self):
        payment = services.start_collection(self.order, "MTN", "256772000002")
        self.client.force_login(self.buyer)
        self.client.post(reverse("payments:simulate", args=[payment.reference]), {"decision": "approve", "pin": "1"}, **H)
        payment.refresh_from_db()
        self.assertEqual(payment.status, P.PENDING)

    def test_decline_fails_payment(self):
        payment = services.start_collection(self.order, "MTN", "256772000002")
        self.client.force_login(self.buyer)
        self.client.post(reverse("payments:simulate", args=[payment.reference]), {"decision": "decline"}, **H)
        payment.refresh_from_db()
        self.assertEqual(payment.status, P.FAILED)
        self.assertEqual(self.refresh().status, S.PLACED)

    def test_number_ending_999_fails(self):
        payment = services.start_collection(self.order, "MTN", "256772000999")
        self.client.force_login(self.buyer)
        self.client.post(reverse("payments:simulate", args=[payment.reference]), {"decision": "approve", "pin": "1234"}, **H)
        payment.refresh_from_db()
        self.assertEqual(payment.status, P.FAILED)

    def test_seller_and_strangers_cannot_pay_or_approve(self):
        payment = services.start_collection(self.order, "MTN", "256772000002")
        self.client.force_login(self.seller)
        self.assertEqual(self.client.get(reverse("payments:checkout", args=[self.order.reference]), **H).status_code, 404)
        self.assertEqual(self.client.post(reverse("payments:simulate", args=[payment.reference]),
                                          {"decision": "approve", "pin": "1234"}, **H).status_code, 404)
        payment.refresh_from_db()
        self.assertEqual(payment.status, P.PENDING)


class CallbackTests(PaymentTestCase):
    def post(self, body, signature=None):
        raw = json.dumps(body).encode()
        return self.client.post(reverse("payments:callback", args=["simulated"]), raw, content_type="application/json",
                                HTTP_X_CAMPUSCART_SIGNATURE=signature if signature is not None else sign(raw), **H)

    def test_signed_callback_confirms_payment(self):
        payment = services.start_collection(self.order, "MTN", "256772000002")
        response = self.post({"reference": str(payment.reference), "status": "SUCCESSFUL"})
        self.assertEqual(response.json()["status"], "SUCCESSFUL")
        self.assertEqual(self.refresh().status, S.PAID)
        # Repeating the callback is harmless.
        self.post({"reference": str(payment.reference), "status": "SUCCESSFUL"})
        self.assertEqual(self.order.events.filter(to_status=S.PAID).count(), 1)

    def test_bad_signature_rejected(self):
        payment = services.start_collection(self.order, "MTN", "256772000002")
        response = self.post({"reference": str(payment.reference), "status": "SUCCESSFUL"}, signature="forged")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.refresh().status, S.PLACED)

    def test_unknown_payment_rejected(self):
        response = self.post({"reference": "00000000-0000-0000-0000-000000000000", "status": "SUCCESSFUL"})
        self.assertEqual(response.status_code, 400)


class EscrowPageFlowTests(PaymentTestCase):
    """The full hand-over through the order page buttons."""

    def setUp(self):
        super().setUp()
        self.staff = User.objects.create_user(email="admin@ucu.ac.ug", password=PASSWORD, email_verified=True,
                                              is_staff=True)
        self.pay()
        workflow.move(self.order, S.READY, user=self.seller)

    def act(self, person, action, reason=""):
        self.client.force_login(person)
        return self.client.post(reverse("orders:action", args=[self.order.reference, action]),
                                {"reason": reason}, **H)

    def test_buyer_approves_and_seller_is_paid(self):
        self.act(self.buyer, "approve")
        self.assertEqual(self.refresh().status, S.COMPLETED)
        payout = self.order.payments.get(kind=Payment.Kind.PAYOUT)
        self.assertEqual((payout.status, payout.amount), (P.SUCCESSFUL, 40000))

    def test_seller_cannot_approve_own_sale(self):
        self.act(self.seller, "approve")
        self.assertEqual(self.refresh().status, S.READY)
        self.assertFalse(self.order.payments.filter(kind=Payment.Kind.PAYOUT).exists())

    def test_dispute_needs_reason_and_holds_money(self):
        self.act(self.buyer, "dispute")
        self.assertEqual(self.refresh().status, S.READY)
        self.act(self.buyer, "dispute", "Pages missing")
        self.assertEqual(self.refresh().status, S.DISPUTED)
        self.assertTrue(self.order.money_in_escrow)

    def test_staff_upholds_dispute_and_buyer_refunded(self):
        self.act(self.buyer, "dispute", "Fake item")
        self.act(self.seller, "refund", "I'll refund")  # Only staff may decide a dispute.
        self.assertEqual(self.refresh().status, S.DISPUTED)
        self.act(self.staff, "refund", "Upheld: the item was not as described")
        self.assertEqual(self.refresh().status, S.REFUNDED)
        refund = self.order.payments.get(kind=Payment.Kind.REFUND)
        self.assertEqual((refund.status, refund.phone), (P.SUCCESSFUL, "256770000002"))
        self.assertFalse(self.order.payments.filter(kind=Payment.Kind.PAYOUT).exists())

    def test_staff_dismisses_dispute_and_seller_paid(self):
        self.act(self.buyer, "dispute", "Changed my mind")
        self.act(self.staff, "dismiss", "Item matches the listing")
        self.assertEqual(self.refresh().status, S.COMPLETED)
        self.assertEqual(self.order.payments.get(kind=Payment.Kind.PAYOUT).status, P.SUCCESSFUL)

    def test_seller_refunds_paid_order_before_hand_over(self):
        order = place_order(self.buyer, self.listing, 1, SafeZone.objects.first())
        services.apply_result(services.start_collection(order, "MTN", "256770000002"), P.SUCCESSFUL)
        self.client.force_login(self.seller)
        self.client.post(reverse("orders:action", args=[order.reference, "refund"]), {"reason": "Lost it"}, **H)
        order.refresh_from_db()
        self.assertEqual(order.status, S.REFUNDED)
        self.assertEqual(order.payments.get(kind=Payment.Kind.REFUND).status, P.SUCCESSFUL)

    def test_failed_payout_can_be_retried_by_staff_only(self):
        self.seller.phone = "0750000999"
        self.seller.save()
        response = self.act(self.buyer, "approve")
        self.assertEqual(self.refresh().status, S.APPROVED)
        self.assertContains(self.client.get(response.url, **H), "transfer failed")
        self.seller.phone = "0750000001"
        self.seller.save()
        self.act(self.buyer, "retry")
        self.assertEqual(self.refresh().status, S.APPROVED)
        self.act(self.staff, "retry")
        self.assertEqual(self.refresh().status, S.COMPLETED)
        self.assertEqual(self.order.payments.filter(kind=Payment.Kind.PAYOUT, status=P.SUCCESSFUL).count(), 1)

    def test_approving_twice_pays_once(self):
        self.act(self.buyer, "approve")
        self.act(self.buyer, "approve")
        self.assertEqual(self.order.payments.filter(kind=Payment.Kind.PAYOUT).count(), 1)

    def test_order_page_shows_money_ledger(self):
        self.client.force_login(self.buyer)
        response = self.client.get(self.order.get_absolute_url(), **H)
        self.assertContains(response, "Payment into escrow")
        self.assertContains(response, "approve and pay the seller")
