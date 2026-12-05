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
