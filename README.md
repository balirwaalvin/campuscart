# CampusCart

**An integrated campus e-business platform for Uganda Christian University (UCU).**

CampusCart replaces WhatsApp statuses, noticeboards and social media groups with one trusted marketplace for second-hand textbooks, electronics and hostel equipment:

- **Verified students only.** Accounts need a confirmed `@ucu.ac.ug` email address.
- **Mobile money checkout.** MTN Mobile Money and Airtel Money (simulated in the prototype).
- **Escrow.** Money is held until the buyer inspects and approves the item at a campus safe zone.
- **Vendor tools.** Inventory, order routing, sales reconciliation and automated payouts.

> This is a student project prototype with sample data. Payments are simulated. It is not an official UCU service.

## Run it locally

1. Install Python 3.12 and PostgreSQL 16, and create a database called `campuscart`.
2. Copy `.env.example` to `.env` and adjust `DATABASE_URL` and `SECRET_KEY`.
3. Install and start:

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_demo
   python manage.py runserver
   ```

4. Sign in with a demo account (below), or create your own administrator with `python manage.py createsuperuser` (use a `@ucu.ac.ug` address).

New accounts get an email confirmation link. Locally, `EMAIL_BACKEND` is the console backend, so the email (and its link) is printed in the terminal running `runserver`.

## Demo accounts

`seed_demo` creates these fictional users. Every password is `cart12345`.

| Email | Who |
|---|---|
| `buyer@ucu.ac.ug` | Grace, a student buyer |
| `seller@ucu.ac.ug` | Brian, sells textbooks (Brian's Book Corner) |
| `techseller@ucu.ac.ug` | Sarah, sells laptops and electronics (Atim Gadgets) |
| `hostelseller@ucu.ac.ug` | David, sells hostel equipment (Moving-Out Sale) |
| `buyer2@ucu.ac.ug` | Isaac, whose past purchases give the sellers two weeks of sales history |
| `admin@ucu.ac.ug` | Administrator (can open `/admin/`) |

## Features so far

- Sign-up limited to `@ucu.ac.ug` emails, with an email confirmation link. Unconfirmed users cannot buy or sell.
- Profiles with an MTN or Airtel mobile money number; any verified user can open a shop.
- Catalogue in four categories with condition, price, stock and **up to five photos per listing**, uploaded several at once with previews. Sellers choose the cover and remove photos when editing; buyers see a gallery. Photos are stored on Cloudflare R2 in production (on disk locally); each upload is resized and stripped of hidden data such as GPS location. Listings stay up until sold out or paused.
- Browse, keyword search, filters (category, condition, price) and sorting.
- Vendors list, edit, restock and pause their own items.
- "Buy now" orders that reserve stock, with a meeting point chosen from four campus safe zones.
- An order workflow (`orders/workflow.py`): placed → paid → ready for hand-over → approved → completed, plus cancel, dispute and refund. Each change is checked against the buyer, seller, administrator or system role and recorded in the order's history.
- "My orders" for buyers and "Incoming orders" for sellers, grouped by stage.
- Mobile money checkout: choose MTN MoMo or Airtel Money (the number's prefix must match the network) and approve the payment. The money is then held in escrow.
- A payment ledger (`payments.Payment`) records every collection, payout and refund. Database constraints stop an order being collected twice or released twice, and repeated provider callbacks change nothing.

- Hand-over: the seller marks the order ready; the buyer meets them at the safe zone, inspects the item and either approves it (the seller is paid at once) or rejects it with a reason (a dispute). A seller who can't fulfil a paid order refunds the buyer.
- Administrators resolve disputes from the order page: uphold (refund the buyer) or dismiss (pay the seller), and can retry a failed payout or refund.
- Every order page shows its stage, its history and the money movements in escrow.

- Vendor dashboard (`/sell/`): items in stock, orders needing action, sales this week, money in escrow, the order pipeline, low-stock warnings and a Chart.js chart of daily sales.
- Sales reconciliation (`/sell/reconciliation/`): every collection, payout and refund on the vendor's orders for a date range, with totals and a CSV export.

- Notifications at every order stage, in the app (the bell) and by email, sent to everyone affected except the person who acted.
- Administrator pages: a dispute queue (with payouts or refunds that need a retry) at `/manage/disputes/`, and the full transaction ledger with escrow totals at `/manage/ledger/`.
- Buyers rate the seller (1 to 5 stars, with an optional comment) once an order is completed; the average shows on every listing.
- Housekeeping commands, run on every deploy: `cancel_unpaid_orders` (unpaid after 24 hours, stock goes back on sale) and `remind_handovers` (nudges after 3 days, at most once a day).

The demo buyer (`buyer@ucu.ac.ug`) has an order at every stage: completed, ready for hand-over, paid (the seller `techseller@ucu.ac.ug` must mark it ready), awaiting payment, and disputed (for `admin@ucu.ac.ug` to resolve).

## Payments in the prototype

`PAYMENT_PROVIDER=simulated` (the default) uses a pretend MTN MoMo / Airtel Money service. No money moves and no API keys are needed, but it behaves like the real networks, waiting included:

1. **Prompt.** After checkout a **simulated phone** shows the mobile money prompt. It expires after 2 minutes if no PIN is entered.
2. **PIN.** Any 4 or 5 digit PIN approves; `0000` is a wrong PIN (three wrong tries cancel the payment); **Cancel** declines.
3. **Processing.** The network then takes 5 to 12 seconds to confirm. The page updates by itself.
4. **SMS.** A confirmation text with a transaction ID appears on the phone, the money is held in escrow, and the buyer is taken to the order.
5. **Payouts and refunds** also take a few seconds; the order page shows a progress banner and refreshes when the money lands, with the seller's (or buyer's) SMS.

Numbers ending in **999** fail with "not enough money", to show a declined payment.

Pending payments are settled as the site is used (a small middleware) and by `python manage.py settle_payments`, so no background worker is needed. All payment code goes through one provider interface (`payments/providers/`), with a signed callback at `/payments/callback/<provider>/`, ready for real MTN and Airtel sandbox adapters and their API keys later.

## Project layout

```
accounts/        Email sign-in, @ucu.ac.ug check, email confirmation, profiles, shop set-up, access mixins
catalog/         Categories, listings and photos; browse, search and filters; images.py prepares uploads
orders/          Safe zones, orders, reviews; workflow.py (every status change); housekeeping commands
payments/        The escrow ledger; providers/ (simulated, plus a placeholder for MTN and Airtel); checkout and callback
vendors/         Shop dashboard, sales reconciliation and CSV export (reports.py)
notifications/   In-app notifications and emails at each order stage
core/            Home and "How it works" pages, the staff dispute queue and ledger, seed_demo
config/          Settings from the environment, URLs, storage.py (R2 or local disk for photos)
templates/       Shared templates (base.html, form card, pagination, sign-in and password pages)
static/          app.css and the logo
docs/            User guide, demo script, architecture, testing, deploy notes and the report
build.sh         Render build: install, collect static, migrate, seed, housekeeping
render.yaml      Render Blueprint: the web service and its PostgreSQL database
```

Each app keeps its own templates in `<app>/templates/<app>/` and its tests in `<app>/tests.py`. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) explains how the apps fit together.

## Management commands

Run each with `python manage.py <command>`. `build.sh` runs all four on every Render deploy, and each is safe to run again.

| Command | What it does |
|---|---|
| `seed_demo` | Creates the demo users, listings, cover images and orders at every stage, plus two weeks of sales history. It never duplicates and never resets passwords of existing users. |
| `settle_payments` | Finishes simulated payments whose waiting time is over: expired PIN prompts, completed processing, payouts and refunds. |
| `cancel_unpaid_orders` | Cancels orders still unpaid after `UNPAID_ORDER_HOURS` (24 by default), so the stock goes back on sale. It settles due payments first. |
| `remind_handovers` | Notifies sellers whose orders were paid, and buyers whose orders are ready for hand-over, more than `HANDOVER_REMINDER_DAYS` (3) ago. At most one reminder per order per person each day. |

## Environment variables

Settings are read from the environment (`config/settings.py`); locally they come from `.env`. Only `SECRET_KEY` and `DATABASE_URL` need changing to get started. Never commit `.env` or real keys.

| Variable | Default | Meaning |
|---|---|---|
| `SECRET_KEY` | a development-only key | Django's signing key; set a long random value in production |
| `DEBUG` | `False` | `True` for local work (also serves uploaded photos from `media/`) |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names the site answers to |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma-separated `https://` origins, needed for a custom domain |
| `DATABASE_URL` | `postgres://postgres:postgres@localhost:5432/campuscart` | PostgreSQL connection |
| `UNIVERSITY_EMAIL_DOMAIN` | `ucu.ac.ug` | The only email domain allowed to register |
| `EMAIL_BACKEND` | console backend | Set to Django's SMTP backend to send real emails |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | empty, `587`, empty, empty, `True` | SMTP settings |
| `DEFAULT_FROM_EMAIL` | `CampusCart <no-reply@campuscart.local>` | Sender of notification emails |
| `PAYMENT_PROVIDER` | `simulated` | Payment service; `simulated` needs no keys |
| `PAYMENT_CALLBACK_SECRET` | empty (uses `SECRET_KEY`) | Signs provider callbacks |
| `SIMULATED_PIN_TIMEOUT_SECONDS`, `SIMULATED_PROCESSING_SECONDS`, `SIMULATED_TRANSFER_SECONDS` | `120`, `5,12`, `6,15` | Timings of the simulated phone (see [`docs/DEPLOY.md`](docs/DEPLOY.md)) |
| `UNPAID_ORDER_HOURS` | `24` | When `cancel_unpaid_orders` cancels an unpaid order |
| `HANDOVER_REMINDER_DAYS` | `3` | When `remind_handovers` nudges a waiting hand-over |
| `R2_ACCOUNT_ID`, `R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | empty | Store listing photos on Cloudflare R2; without all four, photos stay on disk |
| `R2_PUBLIC_DOMAIN` | empty | Optional public domain for the bucket; without it photos use signed links that expire after an hour |
| `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS` | `False`, `0` | Optional HTTPS hardening |

## Tests

```bash
python manage.py check
python manage.py test
```

GitHub Actions runs the same checks against PostgreSQL 16 on every push. [`docs/TESTING.md`](docs/TESTING.md) lists what the 152 tests cover and a manual release checklist.

## Deploy

Live at **https://campuscart.treez.tech** (also https://campuscart-ishl.onrender.com).

CampusCart runs on Render's free plan with Cloudflare in front for the domain. `render.yaml` is a Render Blueprint (one web service and one free PostgreSQL database); `build.sh` installs packages, collects static files, migrates, loads the demo data and runs the housekeeping commands. Every push to `main` redeploys.

Step-by-step instructions, including the Cloudflare DNS and SSL settings: [`docs/DEPLOY.md`](docs/DEPLOY.md).

## User guide

[`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) explains CampusCart for buyers, sellers and administrators: signing up, buying, paying with mobile money, the hand-over and escrow, disputes, selling and the shop dashboard.

## Architecture

[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) covers the apps, the data model, the order workflow (with a state diagram), the payment ledger and escrow guarantees, security and deployment.

## Demo

[`docs/DEMO.md`](docs/DEMO.md) is a 10-minute script that walks through the whole journey with the demo accounts.

## Project report

[`docs/REPORT.md`](docs/REPORT.md) is the project report: problem, objectives, methodology, requirements, design, implementation, testing, results, limitations and future work.

## Documentation

| Document | For |
|---|---|
| [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) | Buyers, sellers and administrators |
| [`docs/DEMO.md`](docs/DEMO.md) | Presenting the prototype in ten minutes |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Developers and examiners |
| [`docs/TESTING.md`](docs/TESTING.md) | Running and checking the tests |
| [`docs/DEPLOY.md`](docs/DEPLOY.md) | Deploying on Render, Cloudflare and R2 |
| [`docs/REPORT.md`](docs/REPORT.md) | The project report |
| [`docs/PROGRESS.md`](docs/PROGRESS.md) | The day-by-day plan and what is done |

## Progress

See [`docs/PROGRESS.md`](docs/PROGRESS.md) for the day-by-day plan.
