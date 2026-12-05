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
