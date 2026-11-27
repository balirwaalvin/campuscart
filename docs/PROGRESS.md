# CampusCart progress

Ten-day prototype plan. Day 1 is Fri 27 Nov 2026, Day 10 is Sun 6 Dec 2026, and the buffer runs to Thu 10 Dec 2026.
Tick each item in the same commit that finishes it.

## Day 1: foundation and accounts
- [x] Django project, environment settings, Postgres, CI and Render blueprint
- [x] Base layout, landing page and "How it works" page
- [x] Email-based user model; only @ucu.ac.ug addresses may register
- [x] Email verification link; unverified users cannot buy or sell
- [x] Profile with MTN/Airtel mobile money number; open a vendor shop
- [x] Tests for sign-up, verification, login and shops

## Day 2: catalogue
- [x] Categories (textbooks, electronics, hostel equipment, other) and listings with photo, condition, price and stock
- [x] Browse, keyword search and filters (category, condition, price); listings stay until sold
- [x] Vendors create, edit, pause and restock listings
- [x] Demo seed data (`seed_demo`) and catalogue tests

## Day 3: orders and safe zones
- [x] Campus safe zones for hand-overs
- [x] Place an order ("Buy now") with quantity and safe zone; stock is reserved
- [x] Order workflow module: every status change goes through `move()` with allowed roles
- [x] Buyer "My orders" and seller "Incoming orders" pages; tests

## Day 4: mobile money checkout
- [x] Payment provider interface with a simulated MTN MoMo / Airtel Money provider
- [x] Checkout page: pick network and number, approve the (simulated) prompt
- [x] Payment callback marks the order PAID and opens an escrow hold
- [x] Tests for success, failure and duplicate callbacks

## Day 5: hand-over and escrow
- [x] Seller marks the order ready for hand-over at the safe zone
- [x] Buyer approves (release to seller) or rejects with a reason (dispute)
- [x] Payout to the seller's number on release; refund to the buyer when a dispute is upheld
- [x] Escrow ledger tests: money is never released twice

## Day 6: vendor dashboard
- [ ] Stats: items in stock, open orders, sales this week, money in escrow
- [ ] Inventory view with low-stock warnings
- [ ] Order pipeline by stage and Chart.js daily sales chart
- [ ] Sales reconciliation report and CSV export; payout history

## Day 7: oversight and notifications
- [ ] Admin dispute queue: uphold (refund) or dismiss (release)
- [ ] Transaction ledger for administrators
- [ ] Email and in-app notifications at each order stage
- [ ] Management commands: cancel unpaid orders, remind about overdue hand-overs

## Day 8: polish and demo data
- [ ] Final seed data that tells the demo story
- [ ] Mobile layout and accessibility pass
- [ ] Seller ratings after completed orders (Should)

## Day 9: security and testing
- [ ] Logged-out and cross-user access is refused everywhere
- [ ] Walk through as buyer, seller and administrator
- [ ] Fix the bugs found

## Day 10: release
- [ ] Deploy to Render and check the live site
- [ ] Demo script (`docs/DEMO.md`)
- [ ] README and short user guide

## Buffer (Could)
- [ ] Real MTN MoMo and Airtel Money sandbox adapters
- [ ] Wish list and saved searches
- [ ] Project report
