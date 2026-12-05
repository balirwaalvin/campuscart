# CampusCart architecture

A technical overview for developers and examiners: how the system is put together, how an order moves, how money is kept safe, and how it is deployed.

## 1. Overview

CampusCart is a server-rendered **Django 5.2** web application on **Python 3.12** with a **PostgreSQL 16** database. Pages are Django templates styled with **Bootstrap 5.3** (from a CDN), with a little plain JavaScript for live payment updates, photo previews and the sales chart (**Chart.js**). There is no single-page front end and no background worker.

```mermaid
flowchart LR
    B[Student's browser] -->|HTTPS| CF[Cloudflare DNS<br>campuscart.treez.tech]
    CF --> R[Render web service<br>gunicorn + Django]
    R --> DB[(Render PostgreSQL)]
    R -->|S3 API| R2[(Cloudflare R2<br>campuscart-media)]
    B -->|listing photos| R2D[campuscart-media.treez.tech]
    R2D --> R2
    R -->|provider interface| P[Mobile money provider<br>simulated MTN / Airtel]
    R -->|SMTP or console| M[University email]
```

## 2. Django apps

| App | Responsibility |
|---|---|
| `accounts` | Email-based `User` (no username), `@ucu.ac.ug` validation, email confirmation tokens, profile and shop details, access mixins (`VerifiedRequiredMixin`, `VendorRequiredMixin`) |
| `catalog` | `Category`, `Listing` and `ListingPhoto`; browse, search and filters; vendors' listing management; photo preparation (`images.py`) |
| `orders` | `SafeZone`, `Order`, `OrderEvent` and `Review`; placing orders (`services.py`); the order workflow (`workflow.py`); buyer and seller order pages; housekeeping commands |
| `payments` | The `Payment` ledger; the provider interface and simulated MTN/Airtel provider (`providers/`); collection, payout and refund services; checkout, payment status, callback; the settling middleware |
| `vendors` | Shop dashboard, sales reconciliation and CSV export (`reports.py`) |
| `notifications` | In-app `Notification`s and emails at each order stage |
| `core` | Home and "How it works" pages, staff dispute queue and ledger, `seed_demo`, money and phone template filters |

Settings live in `config/settings.py` and come from environment variables; `config/storage.py` chooses where photos are stored.

## 3. Data model

```mermaid
erDiagram
    USER ||--o{ LISTING : sells
    CATEGORY ||--o{ LISTING : groups
    LISTING ||--o{ LISTING_PHOTO : "has up to 5"
    USER ||--o{ ORDER : "buys (buyer)"
    USER ||--o{ ORDER : "sells (seller)"
    LISTING ||--o{ ORDER : "is ordered in"
    SAFE_ZONE ||--o{ ORDER : "hand-over at"
    ORDER ||--o{ ORDER_EVENT : "history"
    ORDER ||--o{ PAYMENT : "money movements"
    ORDER ||--o| REVIEW : "rated in"
    USER ||--o{ NOTIFICATION : receives
```

- **User:** university email (unique, lower case), `email_verified`, mobile money `phone` (stored as `2567XXXXXXXX`), optional student number and residence, and shop fields (`is_vendor`, `shop_name`, `shop_description`).
- **Listing:** title, description, condition, `price` and `quantity` (whole shillings and items), status (active or paused). `Listing.objects.available()` returns what buyers may see: active, in stock, from an active vendor.
- **ListingPhoto:** an image and a `position`; the lowest position is the cover.
- **Order:** a unique reference (`CC-` plus six characters, without look-alike letters), buyer, seller, listing, and the **title, unit price, quantity and amount copied at ordering time**, so later edits to the listing don't change the deal. It also holds the safe zone, the buyer's note, the status, a timestamp per stage and the reason for a cancellation, dispute or refund.
- **OrderEvent:** one row per status change, with the actor (empty when the system acted) and the note. This is the history shown on the order page.
- **Payment:** see section 5.
- **Review:** one per completed order, 1–5 stars (enforced by a database check), optional comment.

Every model is registered with `django-auditlog`, so each change is also recorded with who made it (passwords and last-login times excluded).

## 4. The order workflow

Every status change goes through one function, `orders.workflow.move(order, target, user=None, reason="")`. It:

1. locks the order row (`SELECT … FOR UPDATE`) so two requests can't move it at once;
2. checks the change is in `TRANSITIONS` and that the user holds an allowed role (**buyer**, **seller**, **staff**, or **system** when `user` is `None`);
3. requires a reason for cancelling, disputing or refunding;
4. saves the status and stage timestamp, gives the stock back if an unpaid order is cancelled, writes an `OrderEvent`, and sends notifications.

```mermaid
stateDiagram-v2
    [*] --> PLACED: buyer orders (stock reserved)
    PLACED --> PAID: system, payment confirmed
    PLACED --> CANCELLED: buyer, seller, staff or system
    PAID --> READY: seller
    PAID --> REFUNDED: seller or staff
    PAID --> DISPUTED: buyer
    READY --> APPROVED: buyer
    READY --> DISPUTED: buyer
    DISPUTED --> REFUNDED: staff upholds
    DISPUTED --> APPROVED: staff dismisses
    APPROVED --> COMPLETED: system, payout confirmed
    COMPLETED --> [*]
    REFUNDED --> [*]
    CANCELLED --> [*]
```

| From → to | Who | When |
|---|---|---|
| Placed → Paid | System | The mobile money collection succeeds |
| Placed → Cancelled | Buyer, seller, staff, system | Before payment; the system cancels after 24 hours unpaid (`cancel_unpaid_orders`) |
| Paid → Ready | Seller | Ready to meet at the safe zone |
| Paid → Refunded | Seller, staff | The seller can't fulfil the order |
| Paid → Disputed | Buyer | For example, the seller never turns up |
| Ready → Approved | Buyer | Inspected and accepted: escrow is released to the seller |
| Ready → Disputed | Buyer | Item missing, fake or not as described |
| Disputed → Refunded | Staff | Dispute upheld |
| Disputed → Approved | Staff | Dispute dismissed: escrow is released to the seller |
| Approved → Completed | System | The payout succeeds |

Views never set `order.status` directly; the admin shows orders read-only for the same reason.

## 5. Payments and escrow

### The ledger

Every money movement is a `Payment` row with a **kind**:

| Kind | Money moves | Created by |
|---|---|---|
| `COLLECTION` | Buyer's wallet → CampusCart escrow | Checkout (`services.start_collection`) |
| `PAYOUT` | Escrow → seller's wallet | Buyer approval or a dismissed dispute (`services.pay_seller`) |
| `REFUND` | Escrow → the number the buyer paid from | Seller refund, upheld dispute, or a payment that arrived after the order was cancelled (`services.send_refund`) |

Each payment is `PENDING`, `SUCCESSFUL` or `FAILED`, with our UUID reference, the provider's reference and any failure reason. Two partial unique constraints in PostgreSQL guarantee that an order has **at most one successful collection** and its escrow is **released at most once** (one successful payout *or* refund). Provider results are applied by `services.apply_result`, which locks the payment and ignores anything after the first final answer, so repeated callbacks or double clicks change nothing.

### Providers

All provider-specific code sits behind `payments.providers.base.PaymentProvider`:

- `request_payment(payment)`: ask the buyer's phone to approve a collection;
- `send_money(payment)`: send a payout or refund;
- `check_status(payment)`: ask where a pending payment has got to.

`PAYMENT_PROVIDER` chooses the provider. The default, `simulated`, behaves like the real networks:

```mermaid
sequenceDiagram
    actor Buyer
    participant CC as CampusCart
    participant Sim as Simulated MTN / Airtel
    Buyer->>CC: Pay (network, number)
    CC->>Sim: request_payment
    Sim-->>Buyer: PIN prompt (expires after 2 minutes)
    Buyer->>Sim: PIN and Send
    Note over Sim: processing for 5 to 12 seconds
    CC->>Sim: check_status (each page poll or request)
    Sim-->>CC: SUCCESSFUL, transaction ID and SMS
    CC->>CC: apply_result: order PLACED → PAID
    CC-->>Buyer: confirmation SMS, money held in escrow
```

A wrong PIN (`0000`) can be retried twice; numbers ending in `999` fail for lack of funds. Payouts and refunds also take a few seconds. Progress is kept in `Payment.provider_state`, and timings come from the `SIMULATED_*` settings (zero in tests).

There is no background worker: `SettleDuePaymentsMiddleware` settles due payments at most every two seconds while the site is used, the status page polls a JSON endpoint, and `python manage.py settle_payments` runs on each deploy. Real providers report results to a signed callback, `/payments/callback/<provider>/`, checked with HMAC-SHA256. Adapters for the MTN MoMo and Airtel Money sandboxes are planned in `providers/live.py`; their keys will be set on Render, never in the code.

## 6. Security and privacy

- **Verified accounts only.** Sign-up accepts only `@ucu.ac.ug` addresses. Buying and selling need a confirmed email (`VerifiedRequiredMixin`); selling needs an open shop (`VendorRequiredMixin`). Email confirmation uses single-use, expiring tokens.
- **Object-level access.** Order, payment and listing-editing views only load objects the user is buyer, seller or owner of (staff see everything), so anyone else gets "404 Not Found". A test sweep (`core/tests.py`) checks every private page for signed-out and cross-user access.
- **Role-checked state changes.** All order changes go through `workflow.move()`, which checks the user's role on that order.
- **Money integrity.** Row locks, idempotent result handling and database constraints prevent double collection and double release.
- **Signed callbacks.** Provider callbacks must carry a valid HMAC signature.
- **Photo privacy.** Uploads are re-encoded (`catalog/images.prepare_photo`): resized to at most 1600 px, turned upright and stripped of metadata such as GPS location, with random file names.
- **Transport and headers.** HTTPS with HSTS and secure cookies in production, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, CSRF protection on every form.
- **Audit trail.** `django-auditlog` records who changed what, on every model.
- **Secrets.** Keys live in environment variables on Render; `.env` is never committed.

## 7. Photos

`config/storage.py` returns Django storage settings for Cloudflare R2 when the `R2_*` variables are set, and the app falls back to the local `media/` folder otherwise (and always in tests). In production, photos are in the private bucket `campuscart-media`, served from the public custom domain `campuscart-media.treez.tech` with long cache headers. Without a public domain, signed links that expire after an hour are used instead.

## 8. Deployment

- **Render** runs the web service from `render.yaml` (a Blueprint) with a free PostgreSQL database. `build.sh` installs packages, collects static files (served by WhiteNoise), migrates, runs `seed_demo`, settles payments and runs the housekeeping commands.
- **Cloudflare** hosts DNS for `treez.tech`: `campuscart.treez.tech` is a CNAME to the Render service, and `campuscart-media.treez.tech` serves the R2 bucket.
- **GitHub Actions** runs `check`, `makemigrations --check` and the test suite against PostgreSQL 16 on every push; every push to `main` redeploys.

Full steps are in [`DEPLOY.md`](DEPLOY.md).
