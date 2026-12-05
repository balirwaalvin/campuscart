# CampusCart: an integrated campus e-business platform

**Project report**

Balirwa Alvin Daniel · BSIT, Uganda Christian University · December 2026

Live prototype: https://campuscart.treez.tech · Source: https://github.com/balirwaalvin/campuscart

## Abstract

Students at Uganda Christian University (UCU) buy and sell pre-owned textbooks, laptops, hostel equipment and electronics every semester through WhatsApp statuses, physical noticeboards and unorganised social media groups. Listings vanish within a day, buyers have no protection against scams and fake items, and student sellers have no tools to track stock, orders or mobile money sales. CampusCart is a web-based campus e-business platform that addresses all three problems. It admits only users with a confirmed `@ucu.ac.ug` email, takes payment through MTN Mobile Money and Airtel Money, holds the money in escrow until the buyer has inspected and approved the item at a campus safe zone, and gives student vendors a dashboard for inventory, order routing, sales reconciliation and automated payouts. The prototype is built with Django and PostgreSQL, deployed on Render behind Cloudflare, stores photos on Cloudflare R2, and simulates the mobile money networks realistically. It is covered by 152 automated tests.

## 1. Introduction

### 1.1 Background

Peer-to-peer trade is part of student life: books are handed down each semester, students leaving hostels sell mattresses and kettles, and laptops and chargers change hands constantly. At UCU this trade runs on channels designed for conversation, not commerce.

### 1.2 Problem statement

1. **Listings disappear.** WhatsApp statuses expire after 24 hours and group posts are buried within minutes. Nothing is searchable, so buyers miss items and sellers repost endlessly.
2. **Buyers carry all the risk.** Payment is sent to strangers in advance, with no protection against fake items, items not as described, or sellers who never appear.
3. **Sellers have no tools.** Student sellers track stock and orders in their heads or notebooks, and cannot reconcile daily mobile money receipts with sales.

### 1.3 Proposed solution

CampusCart is a verified, searchable marketplace for UCU students with built-in mobile money checkout, escrow protection and vendor back-office tools, framed as an e-business system rather than a simple classifieds board.

## 2. Objectives and scope

### 2.1 Main objective

To build and deploy a working prototype of a campus e-business platform that makes peer-to-peer student trade at UCU searchable, safe and manageable.

### 2.2 Specific objectives

1. Restrict trading to verified members of the university community through `@ucu.ac.ug` email confirmation.
2. Provide persistent, searchable listings with categories, filters and photos.
3. Integrate mobile money checkout (MTN Mobile Money and Airtel Money) behind a single provider interface.
4. Protect buyers with escrow: hold payment until the buyer inspects and approves the item at a designated campus safe zone, with a dispute process when something is wrong.
5. Give student vendors an operational dashboard: real-time inventory, multi-stage order routing, digital sales reconciliation and automated payouts.
6. Provide oversight for administrators: dispute resolution and a complete transaction ledger.

### 2.3 Scope

**In scope:** web application for desktop and phone browsers; buyer, seller and administrator roles; four categories (textbooks, electronics, hostel equipment, other); simulated mobile money with realistic behaviour; email and in-app notifications; deployment with a custom domain.

**Out of scope for the prototype:** real money movement (the MTN and Airtel sandbox adapters are designed but await API keys), delivery or courier services, native mobile apps, and fees or commissions. The prototype uses sample data only and states clearly that it is not an official UCU service.

## 3. Methodology

The prototype was developed iteratively over a ten-day plan (Friday 27 November to Sunday 6 December 2026, with a buffer to 10 December), one working increment per day, each ending with passing tests and a deployable build:

| Day | Increment |
|---|---|
| 1 | Project foundation, verified accounts and email confirmation |
| 2 | Catalogue: categories, listings, search, filters, vendor listing management |
| 3 | Orders, campus safe zones and the role-checked order workflow |
| 4 | Mobile money checkout and the payment ledger |
| 5 | Hand-over, approval, disputes, payouts and refunds (escrow) |
| 6 | Vendor dashboard and sales reconciliation |
| 7 | Notifications, administrator dispute queue and ledger, housekeeping |
| 8 | Seller ratings, phone layouts and final demo data |
| 9 | Security sweep, walkthroughs and the demo script |
| 10 | Deployment to Render with Cloudflare, user guide |

Later increments added a realistic mobile money simulation (PIN prompt, expiry, processing delay, SMS), photo storage on Cloudflare R2, and up to five photos per listing.

**Practices.** Work was committed in small, focused steps to a GitHub repository. Continuous integration (GitHub Actions) ran system checks, a migrations check and the full test suite against PostgreSQL on every push, and a push to `main` was only made when everything passed. Progress was tracked against the plan in `docs/PROGRESS.md`.

**Tools and technologies.** Python 3.12, Django 5.2, PostgreSQL 16, Bootstrap 5.3, Chart.js, django-crispy-forms, django-auditlog, django-storages (S3 API for Cloudflare R2), Pillow, WhiteNoise, gunicorn; GitHub and GitHub Actions; Render (hosting and database); Cloudflare (DNS and R2 object storage).

## 4. Requirements

### 4.1 Users

| Role | Can do |
|---|---|
| Student buyer | Register with a UCU email, search and browse, order, pay by mobile money, approve or dispute at hand-over, rate sellers |
| Student vendor | Everything a buyer can, plus open a shop, manage listings and photos, hand over orders, see the dashboard and reconciliation, receive payouts |
| Administrator | Resolve disputes, retry failed payouts and refunds, view the transaction ledger, manage data in the admin |
| The system | Confirm payments, release escrow after approval, cancel unpaid orders, send reminders and notifications |

### 4.2 Functional requirements

1. Only `@ucu.ac.ug` email addresses can register, and an email must be confirmed before its owner can buy or sell.
2. Listings have a category, condition, price, stock and up to five photos, and remain visible until sold out or paused.
3. Buyers can search by keyword and filter by category, condition and price.
4. Placing an order reserves stock; unpaid orders are cancelled after 24 hours.
5. Buyers pay with MTN Mobile Money or Airtel Money; the money is held in escrow.
6. The seller is paid only when the buyer approves the item, or when an administrator dismisses a dispute.
7. Buyers can dispute with a reason; administrators uphold (refund) or dismiss (pay the seller).
8. Every order shows its stage, its history and every money movement.
9. Vendors see stock, open orders, weekly sales, money in escrow, a sales chart and a reconciliation report with CSV export.
10. Buyers, sellers and administrators are notified at each stage, in the app and by email.

### 4.3 Non-functional requirements

- **Integrity:** escrow money can never be collected twice or released twice.
- **Security:** object-level access control, role-checked state changes, signed provider callbacks, HTTPS, an audit trail of changes.
- **Privacy:** photo metadata (including GPS location) removed; sample data only.
- **Usability:** works on phone browsers; plain British English; clear next steps on every order.
- **Maintainability:** one provider interface for payments; small, tested modules; continuous integration.
- **Cost:** runs on free tiers (Render, Cloudflare R2 within its free allowance).

## 5. System design

The system is a server-rendered Django application with a PostgreSQL database, organised into seven apps (accounts, catalog, orders, payments, vendors, notifications, core). [`ARCHITECTURE.md`](ARCHITECTURE.md) gives the full design, including the entity–relationship diagram, the order state diagram and the payment sequence diagram. The key design decisions were:

1. **A single, role-checked order workflow.** Every status change passes through one function that locks the order, checks the transition and the user's role, records a history event and sends notifications. This makes the escrow rules enforceable and auditable.
2. **A payment ledger rather than a balance.** Every collection, payout and refund is a separate record. Database constraints guarantee at most one successful collection and at most one release per order, so race conditions and repeated callbacks cannot move money twice.
3. **A provider interface for mobile money.** The rest of the system does not know which network or provider is used. The simulated provider behaves like the real networks, so swapping in the MTN and Airtel sandboxes needs no changes outside `payments/providers/`.
4. **No background worker.** Pending payments are settled as the site is used, by the payment status page and by a command run on each deploy. This keeps the prototype on free hosting.
5. **Copied order terms.** An order copies the listing's title and price when it is placed, so later edits cannot change a deal already made.

## 6. Implementation

### 6.1 Verified accounts

Users sign in with their email address instead of a username. Sign-up validates the domain and sends a single-use confirmation link. Phone numbers are normalised to `2567XXXXXXXX`, and the network (MTN or Airtel) is detected from the prefix.

### 6.2 Catalogue

Listings belong to one of four categories and carry condition, price, stock and up to five photos. Each uploaded photo is resized to at most 1600 pixels, turned upright and re-encoded as JPEG, which also removes metadata such as GPS location. Photos are stored on Cloudflare R2 in production and served from a custom domain with long-lived caching.

### 6.3 Mobile money checkout

The buyer chooses a network and number (checked to match), and the simulated provider sends a PIN prompt shown on an on-screen phone. A wrong PIN can be retried twice; the prompt expires after two minutes; after the PIN the payment "processes" for 5–12 seconds before a confirmation SMS with a transaction ID arrives. The page updates itself by polling a JSON status endpoint.

### 6.4 Escrow and hand-over

Paid money sits in escrow. The seller marks the order ready, the buyer meets them at one of four campus safe zones, inspects the item and approves it, after which a payout is sent to the seller's number and the order completes. A buyer who rejects the item raises a dispute; an administrator upholds it (refund to the paying number) or dismisses it (payout to the seller). A seller who cannot deliver refunds the buyer.

### 6.5 Vendor back office

The dashboard shows items in stock, orders needing action, sales this week, money in escrow, the order pipeline, low-stock warnings and a 14-day sales chart. The reconciliation page lists every money movement on the vendor's orders for a date range, with totals that balance (paid in − paid out − refunded = still in escrow), and exports to CSV.

### 6.6 Oversight and housekeeping

Administrators have a dispute queue (which also lists failed payouts and refunds to retry) and a transaction ledger with filters and escrow totals. Commands run on each deploy settle due payments, cancel orders unpaid after 24 hours (returning the stock) and send at most one hand-over reminder a day after three days. Notifications go to everyone affected by a change except the person who made it.

## 7. Testing

The prototype has **152 automated tests**, run on every push by GitHub Actions against PostgreSQL 16. They cover sign-up and email confirmation; the catalogue and vendor listing management; every order transition and every wrong-role refusal; the payment ledger, including attempts to collect or release money twice; the realistic payment simulation (wrong PINs, expiry, processing delays, failed payments); vendor reports; notifications and housekeeping; photo storage and up to five photos per listing; and a security sweep that confirms every private page refuses signed-out visitors and users who are not party to an order. [`TESTING.md`](TESTING.md) has the full breakdown and the manual release checklist.

Manual testing walked through the system as a buyer, a seller and an administrator in desktop and phone layouts, including a full purchase with real waiting times in a browser, and was repeated on the live site after deployment. Bugs found and fixed this way included a stale seller phone number being used for a payout, order references wrapping on narrow screens, the payment status label for payouts, and photo positions after removing a photo.

## 8. Results and evaluation

| Objective | Result |
|---|---|
| 1. Verified users only | Met. Only confirmed `@ucu.ac.ug` accounts can buy or sell. |
| 2. Persistent, searchable listings | Met. Listings stay until sold out or paused; keyword search, filters, sorting and photo galleries. |
| 3. Mobile money checkout | Met for the prototype. MTN and Airtel checkout behind one provider interface, with a realistic simulation; live sandbox adapters remain. |
| 4. Escrow protection | Met. Money is released only on buyer approval or an administrator's decision; disputes and refunds work; the database prevents double release. |
| 5. Vendor dashboard | Met. Inventory, order pipeline, sales chart, reconciliation with CSV export, automated payouts. |
| 6. Oversight | Met. Dispute queue, retry of failed payouts, transaction ledger, audit trail. |

The prototype is live at https://campuscart.treez.tech with demo accounts and sample orders at every stage, and [`DEMO.md`](DEMO.md) is a ten-minute walkthrough of the full journey.

As an e-business system, CampusCart moves campus trade from informal messaging to a structured digital process: a catalogue instead of statuses, electronic payment instead of cash or unprotected transfers, a trusted intermediary (escrow) instead of trust between strangers, and digital records and reconciliation instead of memory and notebooks.

## 9. Limitations and future work

**Limitations**

- Payments are simulated. No real money moves until the MTN MoMo and Airtel Money sandbox (and later production) adapters are built and their keys added.
- The free Render plan sleeps when idle, so the first visit after a quiet period can take up to a minute.
- Notifications are in the app and by email only; there are no SMS alerts beyond the simulated payment messages.
- Safe zones are a fixed list, and meeting times are arranged outside the system.
- The prototype has been tested with sample data, not with real students.

**Future work**

1. MTN MoMo (Collections and Disbursements) and Airtel Money adapters behind the existing provider interface, using the signed callback endpoint.
2. SMS notifications for key order stages.
3. A wish list and saved searches with alerts when matching items are listed.
4. Seller verification badges based on completed sales, and reporting of suspicious listings.
5. In-app messaging between buyer and seller to agree hand-over times.
6. A pilot with a small group of UCU students to measure fraud, time to sell and satisfaction.

## 10. Conclusion

CampusCart shows that the problems of informal student trade at UCU (vanishing listings, scams and the lack of seller tools) can be addressed with a focused e-business platform: verified accounts, persistent searchable listings, mobile money checkout, escrow with a fair dispute process, and a real back office for student vendors. The prototype is deployed, documented and tested, and its provider interface leaves a clear path to real mobile money once API access is available.

## References

- Django Software Foundation. *Django 5.2 documentation.* https://docs.djangoproject.com/en/5.2/
- PostgreSQL Global Development Group. *PostgreSQL 16 documentation: unique indexes and partial indexes.* https://www.postgresql.org/docs/16/
- Cloudflare. *R2 documentation (S3 API compatibility, custom domains).* https://developers.cloudflare.com/r2/
- Render. *Blueprint specification (render.yaml).* https://render.com/docs/blueprint-spec
- MTN. *MoMo Developer portal (Collections and Disbursements APIs).* https://momodeveloper.mtn.com/
- Airtel Africa. *Developer portal (Collection and Disbursement APIs).* https://developers.airtel.africa/
- Bootstrap. *Bootstrap 5.3 documentation.* https://getbootstrap.com/docs/5.3/

## Appendices

- A. User guide: [`USER_GUIDE.md`](USER_GUIDE.md)
- B. Architecture: [`ARCHITECTURE.md`](ARCHITECTURE.md)
- C. Testing: [`TESTING.md`](TESTING.md)
- D. Deployment: [`DEPLOY.md`](DEPLOY.md)
- E. Demo script: [`DEMO.md`](DEMO.md)
- F. Day-by-day progress: [`PROGRESS.md`](PROGRESS.md)
