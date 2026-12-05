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
