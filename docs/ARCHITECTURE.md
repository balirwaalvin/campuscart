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
