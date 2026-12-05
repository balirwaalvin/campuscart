# Testing CampusCart

## Running the tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The suite needs PostgreSQL (the partial unique constraints on payments are PostgreSQL features). GitHub Actions runs the same three commands against PostgreSQL 16 on every push and pull request, and nothing is pushed to `main` while they fail.

While testing:

- simulated payments settle at once (`SIMULATED_*` delays are zero) unless a test asks for a delay;
- uploaded files go to a throwaway folder, never the project's `media/`;
- a fast password hasher is used;
- test clients send `HTTP_HOST="localhost"`.

## What the 152 automated tests cover

| Area | Tests | What they check |
|---|---|---|
| `accounts` | 14 | `@ucu.ac.ug`-only sign-up, case-insensitive duplicate emails, phone formats and network detection, the confirmation link (and that it can't be reused or forged), sign-in by email, opening a shop |
| `catalog` | 18 | Browse, search, filters and sorting; paused, sold-out and closed-shop listings hidden; vendors create, edit, restock and pause only their own listings; minimum price; the demo seed is repeatable |
| `orders` | 29 | Placing orders reserves stock and copies the price; no buying your own or unavailable items; every workflow transition and wrong-role refusal; reasons required; cancellation returns stock; order pages visible only to buyer, seller and staff; seller ratings |
| `payments` | 42 | Collections, failures and retries; one pending collection at a time; duplicate results ignored; late payments refunded; database limits on double collection and double release; payouts and refunds; failed payouts retried by staff only; checkout form rules; the simulated PIN prompt, wrong PINs, expiry, processing delay and SMS; the status endpoint's access rules; the settling middleware; signed callbacks |
| `vendors` | 9 | Dashboard figures, 14-day sales, reconciliation totals that balance, CSV export with only the vendor's own orders, bad dates, buyers refused |
| `notifications` | 14 | Who is told at each stage (never the person who acted), emails sent, the bell count, read and unread, staff dispute queue and ledger, 24-hour cancellation of unpaid orders, once-a-day hand-over reminders |
| `core` (security sweep) | 8 | Every private page sends signed-out visitors to sign in; strangers can't see or change others' orders, payments, listings or reports; staff pages refused to students; unsigned callbacks refused; security headers |
| `core` (storage and photos) | 18 | R2 settings (signed links or a public domain), photos resized and stripped of EXIF/GPS, up to five photos per listing, the total limit, removing and adding in one edit, choosing the cover, removed files deleted, other vendors refused, the gallery, demo images seeded once |

## Manual checks

Things the automated tests can't see, checked in a browser before each release. Use the demo accounts (password `cart12345`).

### Every page

- [ ] The prototype banner is visible at the top.
- [ ] Layout works at phone width (about 390 px): no sideways scrolling, buttons reachable.
- [ ] Icons, fonts and photos load.

### Buyer (`buyer@ucu.ac.ug`)

- [ ] Search, filter and sort the catalogue; open a listing and step through its photos.
- [ ] Buy now, then pay: the prompt countdown runs, `0000` gives "Wrong PIN", a real PIN shows "processing", and the page moves on by itself to the SMS and the order.
- [ ] A number ending in `999` fails cleanly, and paying again works.
- [ ] Approve a "ready" order: the payout banner appears and the page refreshes to "Completed"; rate the seller.
- [ ] Reject a "ready" order with a reason; the money stays in escrow.

### Seller (`techseller@ucu.ac.ug`)

- [ ] The bell shows new paid orders; "Ready for hand-over" works.
- [ ] Create a listing with several photos at once: previews show, and choosing more than five is refused.
- [ ] Edit a listing: change the cover, remove a photo and add one in a single save.
- [ ] The dashboard chart, pipeline and low-stock list look right; reconciliation totals balance and the CSV downloads.

### Administrator (`admin@ucu.ac.ug`)

- [ ] Disputes lists the seeded dispute; uphold or dismiss it with a note, and the Money panel shows the refund or payout.
- [ ] The transaction ledger filters by type and status.

### Live site

- [ ] https://campuscart.treez.tech loads over HTTPS, and sign-in works on that domain.
- [ ] Listing photos load from `campuscart-media.treez.tech`.
