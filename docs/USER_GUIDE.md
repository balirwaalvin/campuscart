# CampusCart user guide

CampusCart is a marketplace for Uganda Christian University students. You can buy and sell second-hand textbooks, electronics and hostel equipment with other verified students, pay by MTN Mobile Money or Airtel Money, and your money is protected by escrow until you have seen the item.

> This is a student project prototype. It uses sample data and **simulated** payments: no real money moves. It is not an official UCU service.

**Site:** https://campuscart.treez.tech

## Contents

1. [Getting started](#1-getting-started)
2. [Buying](#2-buying)
3. [Paying with mobile money](#3-paying-with-mobile-money)
4. [Meeting, inspecting and approving](#4-meeting-inspecting-and-approving)
5. [Selling](#5-selling)
6. [Your shop dashboard](#6-your-shop-dashboard)
7. [For administrators](#7-for-administrators)
8. [Questions and answers](#8-questions-and-answers)

## 1. Getting started

### Create your account

1. Open the site and choose **Join with your UCU email**.
2. Enter your name, your **@ucu.ac.ug** email address, your MTN or Airtel mobile money number, and a password. Your student number and hall or hostel are optional.
3. Choose **Create my account**.

Only `@ucu.ac.ug` addresses are accepted. This is what keeps anonymous sellers and scammers out.

### Confirm your email

We send a confirmation link to your university inbox. Open it to confirm your address. Until you do, a yellow strip at the top of every page reminds you, and you can browse but not buy or sell. If the email doesn't arrive, choose **Send the link again** on that strip.

### Sign in and out

Sign in with your university email and password. To sign out, open the menu under your initials (top right) and choose **Sign out**. If you forget your password, choose **Forgotten your password?** on the sign-in page.

### Your profile

Open the menu under your initials and choose **My profile** to change your name, mobile money number, student number or hall. Your number tells CampusCart which network you use: numbers starting 076, 077 or 078 are MTN, and 070, 074 or 075 are Airtel.

## 2. Buying

### Find an item

- **Browse** shows everything for sale. Listings stay up until the item is sold out or the seller pauses it, so nothing disappears after 24 hours like a WhatsApp status.
- Use the **search box** at the top of any page, for example `calculus`, `charger` or `kettle`.
- Narrow the results by **category** (Textbooks, Laptops and electronics, Hostel equipment, Other), **condition** (New, Like new, Good, Fair) and **price**, and sort by newest or price.

### Look at a listing

Each listing shows its photos (click the thumbnails or arrows to see them all), price, condition, how many are in stock, the description and the seller. Every seller is a verified UCU student, and their star rating from past buyers is shown when they have one.

### Place an order

1. On the listing, choose the quantity (if there is more than one), the **campus safe zone** where you'd like to meet, and add a note for the seller if you like (for example "I'm free after 4 pm").
2. Choose **Buy now**.

The item is now reserved for you, so nobody else can buy it. If you don't pay within 24 hours, the order is cancelled and the item goes back on sale. You can also cancel it yourself before paying, from the order page.

### Follow your orders

**My orders** lists everything you've bought. Each order page shows a progress bar (Placed, Paid, Hand-over, Approved, Completed), what happens next, the full history and every mobile money payment on the order.

## 3. Paying with mobile money

1. On the order page, choose **Pay**.
2. Choose **MTN MoMo** or **Airtel Money** and check the number. The number must belong to the network you chose.
3. Choose **Pay**. A payment prompt is sent to your phone. In the prototype it appears on a **simulated phone** on the screen.
4. Enter your PIN and press **Send** within 2 minutes, or the prompt expires.
5. The payment takes a few seconds to process. The page updates by itself; don't pay twice.
6. A confirmation SMS with a transaction ID arrives, and you're taken back to your order. It now says **Paid, held in escrow**.

Your money is now held by CampusCart, **not** by the seller. The seller can see the order is paid but cannot touch the money yet.

**In the prototype:** any 4 or 5 digit PIN works. `0000` counts as a wrong PIN, and three wrong tries cancel the payment. Pressing **Cancel** on the phone declines it. Numbers ending in `999` always fail with "not enough money", so you can see what a failed payment looks like. A failed payment never charges you, and you can try again.

## 4. Meeting, inspecting and approving

### Safe zones

Hand-overs happen at busy, supervised places on campus, chosen when you order:

| Safe zone | Where | Hours |
|---|---|---|
| Main gate security desk | Inside the main gate, beside the security office | Open 24 hours |
| University library entrance | The bench area outside the main library doors | 8 am to 10 pm |
| Student Guild canteen | The front tables of the Guild canteen | 7 am to 9 pm |
| Chapel forecourt | The open space in front of the university chapel | 8 am to 6 pm |

### The hand-over

1. When the seller is ready, they mark the order **Ready for hand-over** and you get a notification.
2. Meet at the safe zone and **inspect the item carefully**: switch electronics on, flick through books, check for damage.
3. If you're happy, open the order on your phone and choose **I've inspected it: approve and pay the seller**. The money is released to the seller within a few seconds, and the order is completed.
4. You can then rate the seller from 1 to 5 stars, with a short comment. This helps other students.

**Only approve once you have the item in your hands.** Approval releases the money and can't be undone.

### If something is wrong

If the item is fake, damaged or not as described, don't approve it. On the order page, open **Something wrong with the item? Reject it**, explain what's wrong, and choose **Reject and raise a dispute**. If the seller never turns up, you can raise a dispute on a paid order in the same way.

The money stays in escrow while a CampusCart administrator reviews the dispute. They either **uphold** it, and you get a full refund to the number you paid from, or **dismiss** it, and the seller is paid. Both of you see the decision and the reason on the order page.

## 5. Selling

### Open your shop

Any student with a confirmed email can sell. Choose **Start selling**, give your shop a name and a short description, and check your **payout number**: the MTN or Airtel number where your money is sent after each sale.

### List an item

1. Choose **My shop → New listing**.
2. Fill in the title, category, condition, price (whole shillings, at least UGX 500), how many you have, and a clear description.
3. Add **up to five photos** at once. You'll see previews before saving. The first photo is the cover. Photos are shrunk and stripped of hidden data, such as the location where they were taken, before they're stored.
4. Choose **Publish listing**.

### Manage your listings

**My shop → My listings** shows everything you sell, with stock and status.

- **Edit** to change the details or price, or to **restock** by changing the quantity.
- In the edit form you can choose a different **cover** photo, tick photos to **remove**, and add more, up to five in total.
- **Pause** hides a listing from buyers without deleting it; **Activate** brings it back.
- A listing with 0 in stock shows as sold out and is hidden from buyers until you restock.

### Handle an order

1. When an order is paid, you get a notification and it appears under **My shop → Incoming orders → Needs action**. The money is in escrow.
2. Arrange to meet the buyer at the safe zone they chose, then open the order and choose **Ready for hand-over**.
3. Meet the buyer and let them inspect the item. When they approve it, the money is sent to your payout number within a few seconds, and you receive a confirmation SMS (shown on the order page in the prototype).

If you can't sell the item after all, open the order and choose **Can't sell it after all? Refund the buyer**, with a short reason. The buyer gets all their money back.

Paid orders that wait more than 3 days for a hand-over get a reminder, at most once a day.

## 6. Your shop dashboard

**My shop → Dashboard** shows your shop at a glance:

- **Items in stock**, live listings and sold-out items.
- **Needs action**: paid orders waiting for you, orders at hand-over and any disputes.
- **Sales this week** and the total paid out to you.
- **In escrow**: money buyers have paid that is released when they approve.
- A chart of **daily sales** for the last 14 days, the **order pipeline** by stage, the latest orders and **low-stock** warnings.

**Sales reconciliation** (from the dashboard or the My shop menu) lists every mobile money movement on your orders for a date range: payments into escrow, payouts to you and refunds, each matched to its order, with the network, number, status and provider reference. The totals show what was paid in, paid out, refunded and is still in escrow. Choose **CSV** to download it for a spreadsheet.

## 7. For administrators

Staff accounts see a **Manage** menu.

- **Disputes** lists every disputed order with the buyer's reason and how long it has waited, plus any payouts or refunds that failed and need a retry.
- To decide a dispute, open the order, write a decision note (both parties see it) and choose **Uphold: refund the buyer** or **Dismiss: pay the seller**.
- If a payout or refund failed (for example, a wrong number), fix the cause and choose **Retry** on the order page.
- **Transaction ledger** lists every mobile money movement on CampusCart, with filters and search, and shows the total collected, paid out, refunded and held in escrow now.
- **Django admin** gives read-only views of orders and payments, and full access to users, categories, listings and safe zones.

Money is never released or refunded twice: the database refuses a second release for the same order.

## 8. Questions and answers

**Why do I need a UCU email?**
So that every buyer and seller is a real member of the university. It removes anonymous accounts, which are behind most scams in WhatsApp trading.

**Does CampusCart charge a fee?**
No. In the prototype there are no fees for buyers or sellers.

**When does the seller get my money?**
Only when you approve the item after inspecting it, or when an administrator dismisses a dispute.

**What if I paid but the seller can't deliver?**
The seller can refund you from the order page. If they don't respond, raise a dispute and an administrator will refund you.

**I approved by mistake. Can I undo it?**
No. Approval releases the money at once. Only approve when you have the item and are happy with it.

**My payment failed. Was I charged?**
No. A failed or expired payment never takes money. Go back to the order and pay again.

**Can I change the meeting place?**
Agree a change with the other person. The safe zone on the order is the one chosen when it was placed.

**How do I get notified?**
The bell at the top of the page shows unread notifications for every step of your orders, and each one is also sent to your university email.

**Who sees my phone number?**
Your number is used for mobile money payments and payouts. It appears in your own orders' payment records and in the seller's reconciliation for orders you paid. It is never shown on listings.

**Is this real money?**
No. This prototype simulates MTN Mobile Money and Airtel Money. No real money moves, and all the data is sample data.
